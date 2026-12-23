# Geração no Kaggle (T4 x2, internet ligada): baixa o llama.cpp, roda cada modelo de MODELS nos SENSES
# e grava /kaggle/working/<modelo>.jsonl. PROMPT, PROMPT_VERSION, MODELS e SENSES vêm do cabeçalho
# montado por lexicity/generate.py (usado pelo piloto e pelo lote).
#
# Sozinho este arquivo não roda: build_script() escreve antes dele, no mesmo arquivo, as variáveis
#   PROMPT          instruções ao modelo, iguais para todos os itens (pilot/prompt.txt)
#   PROMPT_VERSION  hash do PROMPT, para saber com qual texto cada frase foi gerada
#   MODELS          nome -> (repositório no Hugging Face, arquivo GGUF, commit)
#   SENSES          lista de sentidos tirada do grafo: sense_id, lemma, pos, definition, cefr
# Os dados vão embutidos porque o Kaggle não tem acesso ao Neo4j local.
#
# Ordem de execução: (1) baixa o llama.cpp; (2) para cada modelo, sobe um servidor HTTP local com ele
# na GPU; (3) manda um pedido por sentido, SLOTS de cada vez; (4) grava uma linha JSON por resposta.
import json, os, subprocess, time, urllib.request, uuid
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import hf_hub_download

# Formato obrigatório da resposta: um objeto só com três strings (frase, tradução, palavra em PT).
# O llama-server bloqueia, token a token, o que sairia desse formato. Garante a forma, não o conteúdo.
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["text", "pt", "word_pt"],
          "properties": {k: {"type": "string"} for k in ("text", "pt", "word_pt")}}
URL = "http://127.0.0.1:8080"  # o servidor roda na própria máquina do Kaggle
# Pedidos simultâneos. Medido em 23/12 com o Gemma, 200 itens, T4 x2: 4 vagas = 349 s, 8 = 209 s,
# 16 = 147 s, 32 = 127 s (11,7 GB por GPU). Nenhuma resposta saiu sem JSON válido.
SLOTS = 32
RUN_ID = str(uuid.uuid4())     # identifica esta execução em todos os itens gerados

def sh(cmd):
    """Roda um comando de shell e interrompe o script se ele falhar.
    Existe porque baixar e descompactar é mais curto em shell (curl | tar) do que em Python."""
    subprocess.run(cmd, shell=True, check=True)

# ----- 1. llama.cpp -----
# Binário oficial do llama.cpp, versão fixa: compilar com CUDA no Kaggle passou de 25 minutos.
# São dois pacotes: o programa e as bibliotecas da CUDA (a plataforma de computação em GPU da NVIDIA).
BUILD = "b13638"
RELEASE = f"https://github.com/ggml-org/llama.cpp/releases/download/{BUILD}"
os.makedirs("/tmp/llama", exist_ok=True)
for asset in (f"llama-{BUILD}-bin-ubuntu-cuda-12.8-x64.tar.gz", f"cudart-llama-{BUILD}-bin-ubuntu-cuda-12.8-x64.tar.gz"):
    sh(f"curl -fsSL {RELEASE}/{asset} | tar -xz -C /tmp/llama")
# Procura o executável dentro do que foi descompactado e informa ao Linux (LD_LIBRARY_PATH)
# em quais pastas estão as bibliotecas .so de que ele precisa.
files = [os.path.join(d, f) for d, _, fs in os.walk("/tmp/llama") for f in fs]
SERVER = next(f for f in files if f.endswith("/llama-server"))
os.environ["LD_LIBRARY_PATH"] = ":".join(sorted({os.path.dirname(f) for f in files if ".so" in f})) + ":" + os.environ.get("LD_LIBRARY_PATH", "")
# Falha cedo se o programa não enxergar a GPU: na CPU o lote levaria muito mais que a sessão.
devices = subprocess.run([SERVER, "--list-devices"], capture_output=True, text=True)
print(devices.stdout, devices.stderr[-2000:], flush=True)
assert "CUDA" in devices.stdout, "o binário não enxerga a GPU"

# ----- 2. um pedido ao modelo -----
def generate(sense):
    """Pede ao modelo a frase de um sentido e devolve o item gerado, com o sense_id e os tokens gastos.
    É a unidade de trabalho do lote, e nunca levanta exceção de rede ou de JSON para não derrubá-lo."""
    # "system" é a instrução fixa; "user" são os dados deste sentido.
    user = f"lemma: {sense['lemma']}\npart of speech: {sense['pos']}\ndefinition: {sense['definition']}\nCEFR level: {sense['cefr']}"
    # temperature: quanto o sorteio do próximo token se afasta do mais provável; seed: fixa o sorteio;
    # max_tokens: teto da resposta; response_format: aplica o SCHEMA.
    body = {"messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": user}],
            "temperature": 0.7, "seed": 42, "max_tokens": 300,
            "response_format": {"type": "json_schema", "json_schema": {"name": "example", "strict": True, "schema": SCHEMA}}}
    # Mesmo formato da API da OpenAI, que o llama-server imita.
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    tokens, content = 0, ""
    try:  # um pedido que falha vira item reprovado na carga, sem derrubar o lote inteiro
        reply = json.load(urllib.request.urlopen(req, timeout=600))
        content, tokens = reply["choices"][0]["message"]["content"], reply["usage"]["completion_tokens"]
        item = json.loads(content)  # vira {"text": ..., "pt": ..., "word_pt": ...}
    except (OSError, ValueError) as e:
        item = {"raw": content or repr(e)}
    return {"sense_id": sense["sense_id"], "tokens": tokens, **item}

# ----- 3. um modelo por vez -----
for name, (repo, file, revision) in MODELS.items():
    try:
        # flush=True faz a linha aparecer no log do Kaggle na hora, para dar para acompanhar.
        print(name, "baixando", flush=True)
        path = hf_hub_download(repo, file, revision=revision)
        print(name, "carregando", flush=True)
        # Popen inicia o servidor em outro processo e o Python segue; a saída dele vai para um log.
        #   -m     arquivo do modelo
        #   -ngl   camadas colocadas na GPU (99 = todas; llama.cpp divide entre as duas T4)
        #   -c     contexto total em tokens, repartido entre as vagas (1024 por pedido)
        #   -np    vagas: quantos pedidos o servidor processa ao mesmo tempo
        #   --jinja            usa o molde de conversa que vem com o modelo
        #   --reasoning off    responde direto, sem gerar raciocínio antes
        log = open(f"/kaggle/working/{name}.server.log", "w")
        server = subprocess.Popen([SERVER, "-m", path, "-ngl", "99", "-c", str(1024 * SLOTS),
                                   "-np", str(SLOTS), "--jinja", "--reasoning", "off", "--port", "8080"], stdout=log, stderr=log)
        # Carregar o modelo demora: tenta /health uma vez por segundo, por até uns 10 minutos.
        for _ in range(600):
            if server.poll() is not None:
                raise RuntimeError("llama-server morreu, ver o log")
            try:
                urllib.request.urlopen(URL + "/health", timeout=2)
                break
            except OSError:
                time.sleep(1)
        # Confere na placa (nvidia-smi) que os pesos foram mesmo para a GPU, somando as duas.
        used = subprocess.check_output("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits", shell=True, text=True).split()
        print(name, "memória GPU em MiB:", used, flush=True)
        if sum(map(int, used)) < 5000:
            raise RuntimeError("o modelo não está na GPU")
        # ----- 4. o lote -----
        start, items = time.time(), []
        provenance = {"model": name, "model_revision": revision, "prompt_version": PROMPT_VERSION, "run_id": RUN_ID}
        # Cada item é gravado assim que chega: uma sessão interrompida não perde o que já saiu.
        # Uma thread por vaga (-np): SLOTS pedidos em andamento. pool.map devolve os resultados
        # na ordem de SENSES, então um item lento segura a gravação dos que vêm depois dele.
        with ThreadPoolExecutor(SLOTS) as pool, open(f"/kaggle/working/{name}.jsonl", "w") as f:
            for item in pool.map(generate, SENSES):
                # |= junta dicionários: o item ganha os campos de proveniência e a hora (UTC).
                item |= provenance | {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                items.append(item)
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
                f.flush()
                if len(items) % 10 == 0:
                    print(name, len(items), f"itens em {time.time() - start:.0f} s", flush=True)
        # Resumo da execução (tempo, tokens, memória), usado para estimar o custo de outros lotes.
        seconds = time.time() - start
        gpu = subprocess.check_output("nvidia-smi --query-gpu=memory.used --format=csv,noheader", shell=True, text=True).split("\n")
        meta = {"model": name, "llama_cpp": BUILD, "seconds": round(seconds, 1),
                "tokens": sum(i["tokens"] for i in items), "gpu_mem": [g for g in gpu if g]}
        print(json.dumps(meta))
        with open(f"/kaggle/working/{name}.meta.json", "w") as f:
            json.dump(meta, f)
        server.terminate(); server.wait()  # libera a GPU e a porta para o próximo modelo
    except Exception as e:  # um modelo que não carrega não pode derrubar o outro
        # Mostra o fim do log do servidor, onde costuma estar a causa, e mata o que tiver ficado vivo.
        print(name, "FALHOU:", e)
        sh(f"tail -30 /kaggle/working/{name}.server.log || true")
        subprocess.run("pkill llama-server", shell=True)
