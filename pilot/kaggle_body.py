# Geração no Kaggle (T4 x2 ou, sem GPU, a CPU da máquina de TPU; internet ligada): baixa o llama.cpp, roda cada modelo de MODELS nos ITEMS
# e grava /kaggle/working/<modelo>.jsonl. As variáveis em maiúsculas vêm do cabeçalho
# montado por lexicity/generate.py (serve às frases, às cenas e ao piloto).
#
# Sozinho este arquivo não roda: build_script() escreve antes dele, no mesmo arquivo, as variáveis
#   PROMPT          instruções ao modelo, iguais para todos os itens (pilot/prompt*.txt)
#   PROMPT_VERSION  hash do PROMPT, para saber com qual texto cada item foi gerado
#   MODELS          nome -> (repositório no Hugging Face, arquivo GGUF, commit)
#   ITEMS           pedidos: key (identifica o item e volta na saída), user (texto) e, às vezes, schema
#   SCHEMA          formato obrigatório da resposta, usado quando o item não traz o seu
#   TEMPERATURE, MAX_TOKENS
# Os dados vão embutidos porque o Kaggle não tem acesso ao Neo4j local.
#
# Ordem de execução: (1) baixa o llama.cpp; (2) para cada modelo, sobe um servidor HTTP local com ele
# na GPU; (3) manda um pedido por item, SLOTS de cada vez; (4) grava uma linha JSON por resposta.
import json, os, shutil, subprocess, time, urllib.request, uuid
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import hf_hub_download

URL = "http://127.0.0.1:8080"  # o servidor roda na própria máquina do Kaggle
# Pedidos simultâneos. Medido em 23/12 com o Gemma, 200 itens, T4 x2: 4 vagas = 349 s, 8 = 209 s,
# 16 = 147 s, 32 = 127 s (11,7 GB por GPU). Nenhuma resposta saiu sem JSON válido.
# Com 32 vagas o Gemma 4 26B não coube na memória em 24/12 (o contexto cresce com as vagas); 16 custa pouco tempo a mais.
SLOTS = 16
CONTEXT = 1536  # tokens por pedido: prompt, item e resposta; o juiz é a tarefa mais longa
GPU = shutil.which("nvidia-smi") is not None  # a TPU não roda CUDA: na máquina dela o modelo vai para a CPU
CPU_LIMIT = 7.5 * 3600  # segundos; acima disso o lote arrisca não caber na sessão de TPU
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
CUDA = (f"llama-{BUILD}-bin-ubuntu-cuda-12.8-x64.tar.gz", f"cudart-llama-{BUILD}-bin-ubuntu-cuda-12.8-x64.tar.gz")
for asset in CUDA if GPU else (f"llama-{BUILD}-bin-ubuntu-x64.tar.gz",):
    sh(f"curl -fsSL {RELEASE}/{asset} | tar -xz -C /tmp/llama")
# Procura o executável dentro do que foi descompactado e informa ao Linux (LD_LIBRARY_PATH)
# em quais pastas estão as bibliotecas .so de que ele precisa.
files = [os.path.join(d, f) for d, _, fs in os.walk("/tmp/llama") for f in fs]
SERVER = next(f for f in files if f.endswith("/llama-server"))
os.environ["LD_LIBRARY_PATH"] = ":".join(sorted({os.path.dirname(f) for f in files if ".so" in f})) + ":" + os.environ.get("LD_LIBRARY_PATH", "")
# Falha cedo se há GPU e o programa não a enxerga: o lote rodaria na CPU de uma máquina com poucos núcleos.
devices = subprocess.run([SERVER, "--list-devices"], capture_output=True, text=True)
print(devices.stdout, devices.stderr[-2000:], flush=True)
assert not GPU or "CUDA" in devices.stdout, "o binário não enxerga a GPU"
print("GPU" if GPU else f"CPU com {os.cpu_count()} núcleos", flush=True)

# ----- 2. um pedido ao modelo -----
def generate(item):
    """Manda um pedido ao modelo e devolve a resposta junto com a key do item e os tokens gastos.
    É a unidade de trabalho do lote, e nunca levanta exceção de rede ou de JSON para não derrubá-lo."""
    # O llama-server bloqueia, token a token, o que sairia do schema. Garante a forma, não o conteúdo.
    schema = item.get("schema") or SCHEMA
    # "system" é a instrução fixa; "user" são os dados deste item.
    # temperature: quanto o sorteio do próximo token se afasta do mais provável; seed: fixa o sorteio;
    # max_tokens: teto da resposta; response_format: aplica o schema.
    body = {"messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": item["user"]}],
            "temperature": TEMPERATURE, "seed": 42, "max_tokens": MAX_TOKENS,
            "response_format": {"type": "json_schema", "json_schema": {"name": "answer", "strict": True, "schema": schema}}}
    # Mesmo formato da API da OpenAI, que o llama-server imita.
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    tokens, content = 0, ""
    try:  # um pedido que falha vira item reprovado na carga, sem derrubar o lote inteiro
        reply = json.load(urllib.request.urlopen(req, timeout=600))
        content, tokens = reply["choices"][0]["message"]["content"], reply["usage"]["completion_tokens"]
        answer = json.loads(content)
    except (OSError, ValueError) as e:
        answer = {"raw": content or repr(e)}
    return {**item["key"], "tokens": tokens, **answer}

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
        #   -c     contexto total em tokens, repartido entre as vagas (CONTEXT por pedido)
        #   -np    vagas: quantos pedidos o servidor processa ao mesmo tempo
        #   --jinja            usa o molde de conversa que vem com o modelo
        #   --reasoning off    responde direto, sem gerar raciocínio antes
        log = open(f"/kaggle/working/{name}.server.log", "w")
        server = subprocess.Popen([SERVER, "-m", path, "-ngl", "99" if GPU else "0", "-c", str(CONTEXT * SLOTS),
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
        used = subprocess.check_output("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits", shell=True, text=True).split() if GPU else []
        print(name, "memória GPU em MiB:", used, flush=True)
        if GPU and sum(map(int, used)) < 5000:
            raise RuntimeError("o modelo não está na GPU")
        # ----- 4. o lote -----
        start, items = time.time(), []
        provenance = {"model": name, "model_revision": revision, "prompt_version": PROMPT_VERSION, "run_id": RUN_ID}
        # Cada item é gravado assim que chega: uma sessão interrompida não perde o que já saiu.
        # Uma thread por vaga (-np): SLOTS pedidos em andamento. pool.map devolve os resultados
        # na ordem de ITEMS, então um item lento segura a gravação dos que vêm depois dele.
        with ThreadPoolExecutor(SLOTS) as pool, open(f"/kaggle/working/{name}.jsonl", "w") as f:
            for item in pool.map(generate, ITEMS):
                # |= junta dicionários: o item ganha os campos de proveniência e a hora (UTC).
                item |= provenance | {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                items.append(item)
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
                f.flush()
                if len(items) % 10 == 0:
                    print(name, len(items), f"itens em {time.time() - start:.0f} s", flush=True)
                if not GPU and len(items) == 50:  # a velocidade na CPU não é conhecida: mede e desiste cedo se não couber
                    total = (time.time() - start) / 50 * len(ITEMS)
                    print(name, f"previsão: {total / 3600:.1f} h", flush=True)
                    if total > CPU_LIMIT:
                        pool.shutdown(wait=False, cancel_futures=True)
                        raise RuntimeError("não cabe na sessão")
        # Resumo da execução (tempo, tokens, memória), usado para estimar o custo de outros lotes.
        seconds = time.time() - start
        gpu = subprocess.check_output("nvidia-smi --query-gpu=memory.used --format=csv,noheader", shell=True, text=True).split("\n") if GPU else []
        meta = {"model": name, "llama_cpp": BUILD, "seconds": round(seconds, 1),
                "tokens": sum(i["tokens"] for i in items), "gpu_mem": [g for g in gpu if g]}
        print(json.dumps(meta))
        with open(f"/kaggle/working/{name}.meta.json", "w") as f:
            json.dump(meta, f)
        server.terminate(); server.wait()  # libera a GPU e a porta para o próximo modelo
        os.remove(os.path.realpath(path))  # e o disco: dois modelos de 21 GB podem não caber juntos
    except Exception as e:  # um modelo que não carrega não pode derrubar o outro
        # Mostra o fim do log do servidor, onde costuma estar a causa, e mata o que tiver ficado vivo.
        print(name, "FALHOU:", e)
        sh(f"tail -30 /kaggle/working/{name}.server.log || true")
        subprocess.run("pkill llama-server", shell=True)
