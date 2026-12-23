# Piloto da Fase 2 no Kaggle (T4 x2, internet ligada): baixa o llama.cpp, roda os dois modelos
# nos mesmos 100 sentidos e grava /kaggle/working/<modelo>.jsonl. PROMPT e SENSES vêm do sample.py.
import json, os, subprocess, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import hf_hub_download

MODELS = {
    "qwen3.5-9b-q8": ("unsloth/Qwen3.5-9B-GGUF", "Qwen3.5-9B-Q8_0.gguf"),
    "gemma-4-12b-q8": ("unsloth/gemma-4-12b-it-GGUF", "gemma-4-12b-it-Q8_0.gguf"),
}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["text", "pt", "word_pt"],
          "properties": {k: {"type": "string"} for k in ("text", "pt", "word_pt")}}
URL = "http://127.0.0.1:8080"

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
    reply = json.load(urllib.request.urlopen(req, timeout=600))
    content = reply["choices"][0]["message"]["content"]
    try:
        item = json.loads(content)
    except json.JSONDecodeError:
        item = {"raw": content}
    return {"sense_id": sense["sense_id"], "tokens": reply["usage"]["completion_tokens"], **item}

for name, (repo, file) in MODELS.items():
    try:
        print(name, "baixando", flush=True)
        path = hf_hub_download(repo, file)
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
        with ThreadPoolExecutor(4) as pool:
            for item in pool.map(generate, SENSES):
                items.append(item)
                if len(items) % 10 == 0:
                    print(name, len(items), f"itens em {time.time() - start:.0f} s", flush=True)
        seconds = time.time() - start
        gpu = subprocess.check_output("nvidia-smi --query-gpu=memory.used --format=csv,noheader", shell=True, text=True).split("\n")
        with open(f"/kaggle/working/{name}.jsonl", "w") as f:
            f.writelines(json.dumps(i, ensure_ascii=False) + "\n" for i in items)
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
