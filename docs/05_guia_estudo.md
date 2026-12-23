# Lexicity: guia de estudo do projeto

Escrito em 2026-12-22, ao fim do piloto da Fase 2. Os links apontam para os arquivos do repositório e abrem no VS Code (no preview do Markdown, `Ctrl+Shift+V`).

---

## 0. Onde paramos

**Pendência atual: a sua leitura às cegas de 30 itens.**

- Arquivo para ler: **[pilot/out/leitura.md](../pilot/out/leitura.md)**
- **Não abra** `pilot/out/gabarito.txt` antes de anotar. Ele diz qual modelo é A, B e C em cada item.
- Como anotar: uma linha por item, por exemplo `1: B ruim` ou `3: melhor A`. Marque sentido errado, português ruim ou tradução que não bate com a frase.
- Depois: cruzamos com o gabarito, fechamos o modelo e escrevemos o `generate.py` (geração dos 4.032 itens).

**Escolha provisória de modelo:** Gemma 4 12B (ver [seção 7](#7-fase-2-parte-3-o-piloto-de-geração)).

**Nada da sessão de hoje tem commit:** `pilot/`, `eval/fase2_piloto.md` e este guia. O `.gitignore` não exclui `pilot/out/`, então decida se as saídas (inclusive o gabarito) entram no repositório.

---

## 1. O que é o projeto e por que existe

Uma plataforma de aprendizado de inglês cujo núcleo é um **grafo léxico**: palavras, sentidos, relações entre eles, nível de dificuldade e tradução para português. A ideia final é uma cidade 2D em que clicar num lugar (cozinha, parque) mostra o vocabulário daquele contexto, com um tutor que decide o que ensinar.

Ele existe para juntar três objetivos seus (registrados em [00_context.md](00_context.md)):

1. Um projeto de NLP diferente dos agentes que você vinha fazendo, cobrindo o Bloco 3 do roadmap (GraphDB e GraphRAG), que é onde os estudos tinham parado.
2. Machine learning: treinar um modelo você mesmo (Fase 3).
3. A sua ideia de software para aprender línguas.

E para ser peça de portfólio. O argumento que o projeto quer sustentar não é "fiz um app de vocabulário", e sim **"conteúdo gerado por LLM, verificado contra um grafo, com a taxa de erro medida"**.

### Onde ver as fases

| Documento | O que tem |
|---|---|
| [README.md](../README.md) | Visão geral e comandos |
| [specs/BRAINSTORM.md](../specs/BRAINSTORM.md) | Visão do projeto inteiro, hipóteses H1 a H5, riscos |
| [docs/01_plan.md](01_plan.md) | Detalhe das Fases 2 a 5 |
| [specs/SHIPPED.md](../specs/SHIPPED.md) | Fase 1 como foi entregue (requisitos e testes) |
| [specs/DEFINE.md](../specs/DEFINE.md) | Requisitos da Fase 2 (R1 a R12) |
| [specs/DESIGN.md](../specs/DESIGN.md) | Como a Fase 2 é construída. A seção "Onde paramos" é de 14/12, **anterior ao piloto** |
| [docs/03_caveats.md](03_caveats.md) | Riscos e limites |
| [docs/04_compute.md](04_compute.md) | Plano de GPU externa (escrito antes do piloto; parte está desatualizada) |

| Fase | Conteúdo | Estado |
|---|---|---|
| 1 | Grafo léxico no Neo4j | Entregue (tag `fase-1`) |
| 2 | Conteúdo gerado por LLM e validado pelo grafo | **Em andamento** |
| 3 | Modelo de ML treinado por você (transformer de flexão verbal) | Não começou |
| 4 | Agente tutor | Não começou |
| 5 | Interface de cidade 2D | Não começou |

---

## 2. Como as peças se ligam

```
 3 fontes abertas              lexicity/ingest.py          Neo4j (Docker)
 WordNet EN, CEFR, WordNet PT ───────────────────────────▶ grafo léxico
                                                              │
              ┌──────────────────────┬────────────────────────┼─────────────────────┐
              ▼                      ▼                        ▼                     ▼
      queries.py              bench.py                 validate.py           pilot/sample.py
      consultas               grafo vs vetor           confere o que         sorteia 100 sentidos
      (CLI e Streamlit)       (eval/...)               o LLM gerou                  │
                                                              ▲                     ▼
                                                              │            Kaggle: llama.cpp
                                                       pilot/score.py ◀──── Gemma e Qwen (GPU)
```

A regra que atravessa tudo: **o LLM nunca é a fonte de verdade**. Ele propõe texto; o grafo, montado a partir de dados publicados por terceiros, confere.

---

## 3. Conceitos que você precisa

| Termo | Definição |
|---|---|
| **Lema** | Forma de dicionário de uma palavra (`go`, não `went`) |
| **Synset** | Conjunto de sinônimos: um conceito, com uma definição. `car` e `automobile` compartilham um synset |
| **Sentido (sense)** | O par palavra + synset. `break` tem um sentido "quebrar" e outro "arruinar" |
| **Hiperônimo / hipônimo** | Relação "é um tipo de". `room` é hiperônimo de `kitchen`; `kitchen` é hipônimo de `room` |
| **CEFR** | Escala de proficiência A1, A2, B1, B2, C1, C2. Aqui o nível é **por sentido**, não por palavra |
| **ILI** | Interlingual Index: identificador de conceito comum a wordnets de línguas diferentes. É o que liga o inglês ao português |
| **Sense key** | Identificador de sentido do WordNet 3.0 (`kitchen%1:06:00::`), usado para casar o arquivo de CEFR |
| **Neo4j** | Banco de dados de grafo: guarda nós e arestas, e percorrer arestas é a operação nativa |
| **Cypher** | Linguagem de consulta do Neo4j. `MATCH (a)-[:HYPERNYM]->(b)` significa "ache nós ligados por essa aresta" |
| **MERGE** | Comando Cypher que cria só se não existir. Torna a ingestão **idempotente** (rodar duas vezes dá o mesmo banco) |

---

## 4. Fase 1: o grafo léxico

### 4.1 As três fontes

| Fonte | Versão fixa | Fornece |
|---|---|---|
| WordNet 3.0 (`omw-en:1.4`) | pacote `wn` | Palavras, sentidos, definições, relações |
| CEFR-Annotated WordNet | Zenodo 17395388, MD5 conferido | Nível A1 a C2 por sense key. Os autores **estimaram os níveis com LLM**, então são estimativa |
| OpenWN-PT (`omw-pt:1.4`) | pacote `wn` | Lemas em português |

Foi escolhido o WordNet 3.0, apesar de antigo, porque casa 10.642 de 10.644 sense keys do arquivo de CEFR; o `oewn:2024` casava zero sem conversão.

### 4.2 O modelo do grafo

```
(:Word {id, lemma, lang, pos, forms})
   -[:HAS_SENSE]->
(:Sense {id, lang, sense_key, cefr})
   -[:IN_SYNSET]->
(:Synset {id, ili, pos, definition})

(:Synset)-[:HYPERNYM]->(:Synset)     conceito -> conceito mais geral
(:Sense)-[:ANTONYM]->(:Sense)        antônimo é entre sentidos, não entre conceitos
(:Ingest)                            registro da última carga
```

Exemplo real do banco:

```
Word  {id: 'en|kitchen|n', lemma: 'kitchen', lang: 'en', pos: 'n'}
Sense {id: 'omw-en-kitchen-03619890-n', sense_key: 'kitchen%1:06:00::', cefr: ['A1']}
```

Tamanho medido hoje: 211.516 `Word`, 280.990 `Sense`, 117.659 `Synset`, 89.089 arestas `HYPERNYM`, 7.979 `ANTONYM`.

**Decisão central:** inglês e português apontam para o **mesmo** synset. Assim não existe tabela de tradução: sinônimo é "outra palavra no mesmo synset, em inglês", e tradução é a mesma consulta filtrando `lang = 'pt'`. `cefr` é uma lista porque 3% das chaves têm mais de um nível.

### 4.3 Ingestão: [lexicity/ingest.py](../lexicity/ingest.py)

| Passo | Função | O que faz e por quê |
|---|---|---|
| Baixar | [`download`](../lexicity/ingest.py#L72) | Baixa os dois wordnets e o zip do CEFR |
| Conferir | [`check_zip`](../lexicity/ingest.py#L65) | Aborta se o MD5 for diferente, para nunca carregar dados trocados |
| Ler níveis | [`read_cefr`](../lexicity/ingest.py#L85) | Dicionário `sense_key -> [níveis]` |
| Carregar | [`ingest`](../lexicity/ingest.py#L126) | Synsets, sentidos EN, sentidos PT (casados pelo ILI), arestas, registro |

Detalhes que valem atenção:

- **Restrições de unicidade** ([linha 23](../lexicity/ingest.py#L23)): criam índice no `id`. Sem índice, cada `MERGE` varreria todos os nós.
- **Lotes de 5.000** linhas via `UNWIND $rows`: uma transação por lote, em vez de uma por linha.
- **Português:** o synset PT não vira nó. A palavra PT é pendurada no synset inglês de mesmo ILI.
- **Hiperônimos:** usa `get_related("hypernym")`, que não inclui `instance_hypernym` (a relação de instância, como um rio específico ser um rio).
- **Proveniência:** o nó `Ingest` guarda `run_id`, data, `git_sha`, fontes e contagens.

### 4.4 Consultas: [lexicity/queries.py](../lexicity/queries.py)

Todo o Cypher de leitura fica aqui. CLI e Streamlit chamam as mesmas funções.

| Função | Responde |
|---|---|
| [`word_info`](../lexicity/queries.py#L90) | Tudo de uma palavra, um registro por sentido |
| [`lemmas`](../lexicity/queries.py#L100) | De uma forma flexionada para os lemas |
| [`hyponyms`](../lexicity/queries.py#L109) | Palavras abaixo de um conceito, até a profundidade N e o nível L |
| [`stats`](../lexicity/queries.py#L122) | Cobertura do grafo |
| [`clean_pt`](../lexicity/queries.py#L64) | Limpa o português **na exibição** |

**Como a flexão é resolvida** (`went` para `go`), em duas vias somadas:

1. Regular: as regras do Morphy (`kitchens` vira candidato `kitchen`). Os candidatos que não existem no grafo somem na consulta.
2. Irregular: a propriedade `Word.forms`, gravada na ingestão com as exceções do WordNet.

**Como os hipônimos funcionam** ([`Q_HYPONYMS`](../lexicity/queries.py#L39)): `<-[:HYPERNYM*1..2]-` é um caminho de tamanho variável, que sobe de 1 a 2 arestas. A profundidade é inserida no texto da consulta porque o Cypher não aceita parâmetro nesse limite; por isso ela é validada antes (1 a 5).

**Português limpo:** 13% dos lemas PT vêm com maiúscula indevida. `clean_pt` baixa a inicial e remove duplicatas, preserva siglas (`DNA`) e nomes próprios, e **não altera o grafo**.

### 4.5 Saída real

```
$ lexicity word kitchen
kitchen [n] omw-en-03619890-n  A1
  a room equipped for preparing meals
  sinônimos: -
  antônimos: -
  hiperônimos: room
  PT: cozinha
```

### 4.6 O que foi medido ([eval/fase1_cobertura.md](../eval/fase1_cobertura.md))

Dos 10.644 sentidos com nível: 77,8% têm tradução PT, 69,2% têm hiperônimo e 13,7% têm antônimo (no WordNet, antônimo é quase só de adjetivo e advérbio).

---

## 5. Fase 2, parte 1: grafo vs busca vetorial

**Pergunta (hipótese H1):** dá para responder "quais são os tipos de X?" só com busca por similaridade de texto, sem as arestas?

**Como funciona** ([lexicity/bench.py](../lexicity/bench.py)):

1. Cada um dos 10.644 sentidos vira o texto `"lema: definição"`.
2. Um modelo de **embeddings** (`all-MiniLM-L6-v2`, roda na CPU) transforma cada texto num vetor de 384 números. Textos de significado parecido ficam com vetores próximos.
3. A pergunta também vira vetor ([`TEMPLATE`](../lexicity/bench.py#L29)), e os sentidos são ordenados pela similaridade de cosseno.
4. O gabarito são as arestas do grafo ([`Q_GOLD`](../lexicity/bench.py#L15)), em 50 perguntas por tipo sorteadas com semente fixa.

**R-precision:** se há k respostas certas, qual fração delas está entre os k primeiros resultados.

| Pergunta | Vetor: R-precision | Vetor: recall@20 |
|---|---|---|
| Hipônimos | 15,8% | 37,2% |
| Sinônimos | 74,0% | 100% |
| Antônimos | 30,0% | 76,0% |

**Leitura:** similaridade recupera mal relações hierárquicas e de oposição. O número de sinônimos é **inflado**, porque sinônimos compartilham a mesma definição no corpus. O grafo dar 100% é por construção (o gabarito vem dele), e o relatório diz isso ([eval/fase2_grafo_vs_vetor.md](../eval/fase2_grafo_vs_vetor.md)). Na banca, essa é a primeira objeção que vão levantar.

---

## 6. Fase 2, parte 2: o validador

**Por que a Fase 2 precisa de um LLM:** o WordNet não tem frases de exemplo suficientes nem vocabulário por cena. A vizinhança de `kitchen` no grafo tem **zero** palavras com CEFR.

**Arquivo:** [lexicity/validate.py](../lexicity/validate.py). É determinístico: não usa LLM.

### 6.1 Frase de exemplo: [`example`](../lexicity/validate.py#L69)

| Checagem | Resultado |
|---|---|
| Mais de 20 palavras | `reprovado`, motivo `longa` |
| Não usa o lema nem forma flexionada | `reprovado`, motivo `sem_o_lema` |
| Senão | `aprovado` |
| Fração das palavras com nível acima do sentido | Só registrada (`acima_do_nivel`), não reprova |

[`_contains`](../lexicity/validate.py#L58) trata expressões (`living rooms`): as primeiras palavras têm de bater exatamente e a última pode estar flexionada.

### 6.2 Tradução da palavra: [`pt_status`](../lexicity/validate.py#L48)

| Status | Significado |
|---|---|
| `pt_ok` | A tradução está entre os lemas PT do synset |
| `pt_divergente` | Não está. **Não prova erro**: o PT do grafo é incompleto |
| `pt_ausente_no_grafo` | O synset não tem PT (22% dos sentidos com CEFR) |

### 6.3 Palavra de cena: [`scene_item`](../lexicity/validate.py#L36)

Status `aprovado`, `fora_do_lexico`, `sentido_invalido` ou `sem_nivel`. A ideia é o LLM **escolher o sentido numa lista vinda do grafo** (isso se chama grounding), em vez de inventar um identificador. As 10 cenas estão em [scenes.toml](../scenes.toml). **Essa parte ainda não foi usada:** o piloto testou só as frases.

### 6.4 O que o validador NÃO confere

- Se a frase usa a palavra **no sentido certo**. `We took a break` passa como exemplo de `break` = arruinar.
- Se a **tradução da frase** está correta.
- Se o inglês é natural.

Por isso a leitura humana existe.

---

## 7. Fase 2, parte 3: o piloto de geração

### 7.1 Objetivo

Escolher o modelo aberto antes de gerar 4.032 itens, e comparar com um subagente meu (Claude Sonnet). Você decidiu **não usar API paga** e manter o caminho do modelo aberto, como a spec pede.

### 7.2 Os arquivos

| Arquivo | Papel |
|---|---|
| [pilot/prompt.txt](../pilot/prompt.txt) | O prompt, **igual** para os três geradores |
| [pilot/sample.py](../pilot/sample.py) | Sorteia 100 dos 4.032 sentidos A1 a B1 (semente 42) e monta `out/kaggle_pilot.py` |
| [pilot/kaggle_body.py](../pilot/kaggle_body.py) | O código que roda no Kaggle |
| [pilot/score.py](../pilot/score.py) | Pontua com o validador e monta a leitura às cegas |
| [pilot/out/senses.jsonl](../pilot/out/senses.jsonl) | A amostra |
| `pilot/out/*.jsonl` | Uma saída por gerador |
| [eval/fase2_piloto.md](../eval/fase2_piloto.md) | A tabela de resultados |

Cada item tem três campos: `text` (frase em inglês), `pt` (tradução da frase) e `word_pt` (tradução da palavra).

Notebook no Kaggle (privado): [Lexicity: piloto Fase 2](https://www.kaggle.com/code/robertocaetano/lexicity-piloto-fase-2-qwen3-5-vs-gemma-4), versão 5.

### 7.3 Como a geração funciona por dentro

1. **[llama.cpp](https://github.com/ggml-org/llama.cpp)** é um programa em C++ que executa LLMs. Usamos o binário oficial, versão `b13638`.
2. Os pesos vêm em formato **GGUF**, **quantizados em 8 bits** (Q8): cada peso ocupa 1 byte em vez de 2, com pouca perda. Isso reduz a memória e evita o problema de a GPU T4 não ter bf16, o formato de 16 bits em que esses modelos são distribuídos.
3. `llama-server` sobe uma API local, e o script manda 4 pedidos em paralelo ([laço principal](../pilot/kaggle_body.py#L45)).
4. **JSON schema** ([`SCHEMA`](../pilot/kaggle_body.py#L11)): o servidor restringe os tokens que o modelo pode gerar, de modo que a saída é sempre um JSON com os três campos. Os 200 itens dos modelos abertos saíram válidos.
5. **Thinking desligado** (`--reasoning off`): o modelo responde sem gerar raciocínio antes.
6. `temperature 0.7` e `seed 42` controlam a aleatoriedade da amostragem.
7. O script aborta se o modelo não estiver na memória da GPU ([linha 45 em diante](../pilot/kaggle_body.py#L45)).

### 7.4 Resultados

| Medida (100 itens) | Gemma 4 12B | Qwen3.5-9B | Sonnet |
|---|---|---|---|
| Aprovadas | 99 | 99 | 100 |
| `pt_ok` | 72 | 67 | 72 |
| `pt_divergente` | 14 | 19 | 14 |
| `pt_ausente_no_grafo` | 14 | 14 | 14 |
| Acima do nível (menor é melhor) | 14,2% | 17,2% | 12,5% |
| Tempo | 212 s | 146 s | não comparável |
| Memória de GPU | cerca de 14,7 GB | cerca de 9 GB | não se aplica |

Projeção para 4.032 itens: cerca de 2,4 h com o Gemma e 1,6 h com o Qwen.

**Como ler:** com 100 itens, 5 pontos de diferença podem ser acaso. A escolha do Gemma é provisória e depende da sua leitura. A frase reprovada de cada modelo aberto não foi examinada.

### 7.5 O subagente

Um subagente é uma segunda instância do Claude, iniciada sem o histórico da conversa. Recebeu só o prompt e a amostra e escreveu os 100 itens. Serve de **referência de qualidade**; não faz parte do pipeline e não é reproduzível por outra pessoa. Ele relatou definições do WordNet estranhas para o nível (por exemplo `break` = arruinar em A2), o que afeta os três geradores.

### 7.6 As cinco versões do notebook

Cada versão é uma execução do mesmo piloto. Só a 5 gerou resultados.

| Versão | O que houve | Lição |
|---|---|---|
| 1 | CMake não achou a `libcuda` (biblioteca do driver da GPU) | A imagem do Kaggle não usa o caminho padrão |
| 2 | Cancelada, sem saída | Script longo precisa imprimir progresso |
| 3 | Cancelada: biblioteca de versão errada escolhida | Há várias cópias de `libcuda` na imagem |
| 4 | Cancelada: compilação não terminava | Usar binário oficial antes de compilar |
| 5 | Funcionou | |

Gasto aproximado: 1 hora das cerca de 30 semanais de GPU.

---

## 8. Como rodar

```bash
# Uma vez
cp .env.example .env                 # defina NEO4J_PASSWORD
docker compose up -d                 # Neo4j em http://localhost:7474 (usuário neo4j)
python -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/lexicity download
.venv/bin/lexicity ingest            # cerca de 1,5 min

# Uso
.venv/bin/lexicity word kitchen
.venv/bin/lexicity word went
.venv/bin/lexicity hyponyms omw-en-04105893-n --depth 2 --max-level B1
.venv/bin/lexicity stats
.venv/bin/streamlit run app.py
.venv/bin/pytest -q -m "not slow"

# Piloto
.venv/bin/python pilot/sample.py     # monta pilot/out/kaggle_pilot.py
# No Kaggle: File > Import Notebook, T4 x2, internet ligada, Save Version > Save & Run All com GPU
.venv/bin/python pilot/score.py      # demora mais de 2 minutos; sobrescreve eval/fase2_piloto.md e leitura.md

docker compose stop                  # desliga o Neo4j
```

O `bench` precisa de dependências extras (ver [README.md](../README.md)). Para ver o grafo desenhado, abra o Neo4j Browser e rode:

```cypher
MATCH p = (:Word {id: 'en|kitchen|n'})-[:HAS_SENSE]->()-[:IN_SYNSET]->()-[:HYPERNYM*1..2]->() RETURN p
```

Comando por comando, a entrada é [lexicity/cli.py](../lexicity/cli.py#L22). A página está em [app.py](../app.py).

---

## 9. Testes e CI

- [tests/test_phase1.py](../tests/test_phase1.py): aceite da Fase 1 contra o Neo4j real. Trava as contagens das fontes.
- [tests/test_phase2.py](../tests/test_phase2.py): limpeza do PT e validador, com itens que devem passar e reprovar.
- [.github/workflows/ci.yml](../.github/workflows/ci.yml): a cada push, o GitHub sobe um Neo4j, ingere tudo do zero e roda os testes.

Os testes não foram rodados na sessão de 22/12. Os arquivos de `lexicity/` não mudaram nela, e o `pilot/` não tem teste.

Repositório: https://github.com/Roberto207/lexicity

---

## 10. O que falta

**Para fechar a Fase 2**

1. Sua leitura de [leitura.md](../pilot/out/leitura.md).
2. Escrever `lexicity/generate.py`: frases A1 a B1 e vocabulário das cenas, gravando no grafo com modelo, versão do prompt, `run_id`, data e status (R9 e R10).
3. Testar o prompt com casos difíceis antes do lote (a spec pede `/prompt-engineering`; o piloto não fez isso).
4. Fixar a revisão dos arquivos dos modelos no Hugging Face. Hoje o script baixa a mais recente, o que atrapalha a reprodução.
5. Publicar `eval/fase2_validacao.md` com as taxas e auditoria manual de 50 itens (R11).
6. Esconder das consultas os itens reprovados (R12).
7. Atualizar "Onde paramos" no [DESIGN.md](../specs/DESIGN.md) e o README.

**Depois:** notas de gramática (2b), Fase 3 (ML), Fase 4 (tutor), Fase 5 (interface).

**Pergunta em aberto para a Fase 4:** o tutor precisa de um LLM respondendo ao vivo, e sua máquina não tem GPU. O [04_compute.md](04_compute.md) ainda supõe uma API, o que contraria a decisão de não pagar.

---

## 11. Perguntas para testar se você entendeu

1. Por que sinônimo e tradução são a mesma consulta?
2. Por que o nível CEFR fica no sentido e não na palavra?
3. Por que o grafo acertar 100% no benchmark não é, sozinho, uma vitória?
4. Uma frase `aprovado` está correta? O que fica sem conferir?
5. Por que `pt_divergente` não conta como alucinação?
6. O que o JSON schema garante e o que ele não garante?

Respostas: 1) seção 4.2; 2) seções 3 e 4.2; 3) seção 5; 4) seção 6.4; 5) seção 6.2; 6) garante o formato, não o conteúdo (seções 6.4 e 7.3).
