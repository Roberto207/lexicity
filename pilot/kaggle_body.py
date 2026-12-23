# Geração no Kaggle (T4 x2, internet ligada): baixa o llama.cpp, roda cada modelo de MODELS nos SENSES
# e grava /kaggle/working/<modelo>.jsonl. PROMPT, PROMPT_VERSION, MODELS e SENSES vêm do cabeçalho
# montado por lexicity/generate.py (usado pelo piloto e pelo lote).
import json, os, subprocess, time, urllib.request, uuid
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import hf_hub_download

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["text", "pt", "word_pt"],
          "properties": {k: {"type": "string"} for k in ("text", "pt", "word_pt")}}
URL = "http://127.0.0.1:8080"
RUN_ID = str(uuid.uuid4())

def sh(cmd):
    subprocess.run(cmd, shell=True, check=True)

# Binário oficial do llama.cpp, versão fixa: compilar com CUDA no Kaggle passou de 25 minutos.
BUILD = "b13638"
RELEASE = f"https://github.com/ggml-org/llama.cpp/releases/download/{BUILD}"
os.makedirs("/tmp/llama", exist_ok=True)
for asset in (f"llama-{BUILD}-bin-ubuntu-cuda-12.8-x64.tar.gz", f"cudart-llama-{BUILD}-bin-ubuntu-cuda-12.8-x64.tar.gz"):
    sh(f"curl -fsSL {RELEASE}/{asset} | tar -xz -C /tmp/llama")
files = [os.path.join(d, f) for d, _, fs in os.walk("/tmp/llama") for f in fs]
SERVER = next(f for f in files if f.endswith("/llama-server"))
os.environ["LD_LIBRARY_PATH"] = ":".join(sorted({os.path.dirname(f) for f in files if ".so" in f})) + ":" + os.environ.get("LD_LIBRARY_PATH", "")
devices = subprocess.run([SERVER, "--list-devices"], capture_output=True, text=True)
print(devices.stdout, devices.stderr[-2000:], flush=True)
assert "CUDA" in devices.stdout, "o binário não enxerga a GPU"

def generate(sense):
    user = f"lemma: {sense['lemma']}\npart of speech: {sense['pos']}\ndefinition: {sense['definition']}\nCEFR level: {sense['cefr']}"
    body = {"messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": user}],
            "temperature": 0.7, "seed": 42, "max_tokens": 300,
            "response_format": {"type": "json_schema", "json_schema": {"name": "example", "strict": True, "schema": SCHEMA}}}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    tokens, content = 0, ""
    try:  # um pedido que falha vira item reprovado na carga, sem derrubar o lote inteiro
        reply = json.load(urllib.request.urlopen(req, timeout=600))
        content, tokens = reply["choices"][0]["message"]["content"], reply["usage"]["completion_tokens"]
        item = json.loads(content)
    except (OSError, ValueError) as e:
        item = {"raw": content or repr(e)}
    return {"sense_id": sense["sense_id"], "tokens": tokens, **item}

for name, (repo, file, revision) in MODELS.items():
    try:
        print(name, "baixando", flush=True)
        path = hf_hub_download(repo, file, revision=revision)
        print(name, "carregando", flush=True)
        log = open(f"/kaggle/working/{name}.server.log", "w")
        server = subprocess.Popen([SERVER, "-m", path, "-ngl", "99", "-c", "8192",
                                   "-np", "4", "--jinja", "--reasoning", "off", "--port", "8080"], stdout=log, stderr=log)
        for _ in range(600):
            if server.poll() is not None:
                raise RuntimeError("llama-server morreu, ver o log")
            try:
                urllib.request.urlopen(URL + "/health", timeout=2)
                break
            except OSError:
                time.sleep(1)
        used = subprocess.check_output("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits", shell=True, text=True).split()
        print(name, "memória GPU em MiB:", used, flush=True)
        if sum(map(int, used)) < 5000:
            raise RuntimeError("o modelo não está na GPU")
        start, items = time.time(), []
        provenance = {"model": name, "model_revision": revision, "prompt_version": PROMPT_VERSION, "run_id": RUN_ID}
        # Cada item é gravado assim que chega: uma sessão interrompida não perde o que já saiu.
        with ThreadPoolExecutor(4) as pool, open(f"/kaggle/working/{name}.jsonl", "w") as f:
            for item in pool.map(generate, SENSES):
                item |= provenance | {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                items.append(item)
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
                f.flush()
                if len(items) % 10 == 0:
                    print(name, len(items), f"itens em {time.time() - start:.0f} s", flush=True)
        seconds = time.time() - start
        gpu = subprocess.check_output("nvidia-smi --query-gpu=memory.used --format=csv,noheader", shell=True, text=True).split("\n")
        meta = {"model": name, "llama_cpp": BUILD, "seconds": round(seconds, 1),
                "tokens": sum(i["tokens"] for i in items), "gpu_mem": [g for g in gpu if g]}
        print(json.dumps(meta))
        with open(f"/kaggle/working/{name}.meta.json", "w") as f:
            json.dump(meta, f)
        server.terminate(); server.wait()
    except Exception as e:  # um modelo que não carrega não pode derrubar o outro
        print(name, "FALHOU:", e)
        sh(f"tail -30 /kaggle/working/{name}.server.log || true")
        subprocess.run("pkill llama-server", shell=True)
