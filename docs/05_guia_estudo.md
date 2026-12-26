# Lexicity: guia de estudo do projeto

Escrito em 2026-12-22 e revisado em 2026-12-26. Os links apontam para os arquivos do repositório e abrem no VS Code (no preview do Markdown, `Ctrl+Shift+V`).

---

## 0. Onde paramos

**Fase 2 e Fase 2b encerradas em 23/12/2026.** A correção de frases terminou em 26/12/2026 e o app está em <https://lexicity.vercel.app>, com a cidade e 3 lugares ilustrados. Próxima: Fase 3 (ML).

| O que existe no grafo | Quanto | Onde ver |
|---|---|---|
| Sentidos com frase de exemplo e tradução | 11.609, dos quais 10.628 têm uma frase visível; os outros 981 só têm frases escondidas (suspeitas ou reprovadas) | [eval/fase2_validacao.md](../eval/fase2_validacao.md) |
| Cenas | 21, com ao menos 30 substantivos e 30 verbos cada | `lexicity scene kitchen` |
| Palavras, ou sentidos de palavras, que o WordNet não tem | 108 na Fase 2 (software, IA, casa) e 106 na 2b (conectivos, phrasal verbs, expressões) | [lexico_extra.jsonl](../lexico_extra.jsonl) |
| Notas de gramática | 29, em 7 temas | [grammar.toml](../grammar.toml), `lexicity word in` |

**O que os 99% não dizem:** o validador confere se a palavra está na frase, não se o sentido é o certo. Na leitura de 100 frases de B2 a C2, 8 tinham erro sério e o validador aprovou as 8 ([eval/fase2_leitura_b2c2.md](../eval/fase2_leitura_b2c2.md)). Essa leitura foi feita pelo Claude, não por uma pessoa.

O modelo que escreveu as frases é o Gemma 4 12B, escolhido na sua leitura às cegas ([eval/fase2_leitura_humana.md](../eval/fase2_leitura_humana.md)).

**Cuidado:** rodar `pilot/score.py` de novo sobrescreve o `leitura.md` e apaga as anotações; recupere pelo git se acontecer.

---

## 1. O que é o projeto e por que existe

Uma plataforma de aprendizado de inglês cujo núcleo é um **grafo léxico**: palavras, os sentidos de cada uma, as relações entre eles, o nível de dificuldade e a tradução para português. A ideia final é uma cidade 2D em que clicar num lugar (cozinha, parque) mostra o vocabulário daquele contexto, com um tutor que decide o que ensinar.

Ele junta três objetivos:

1. Um projeto de NLP com grafos (GraphDB e GraphRAG).
2. Machine learning: treinar um modelo você mesmo (Fase 3).
3. A sua ideia de software para aprender línguas.

E serve de peça de portfólio. O argumento não é "fiz um app de vocabulário", e sim **"conteúdo gerado por LLM, verificado contra um grafo, com a taxa de erro medida"**.

### Onde ver as fases

| Documento | O que tem |
|---|---|
| [README.md](../README.md) | Visão geral e comandos |
| [specs/BRAINSTORM.md](../specs/BRAINSTORM.md) | Visão do projeto inteiro, hipóteses H1 a H5, riscos |
| [docs/roadmap.md](roadmap.md) | Estado das fases e plano das que faltam |
| [specs/SHIPPED.md](../specs/SHIPPED.md) | Fase 1 como foi entregue (requisitos e testes) |
| [specs/DEFINE.md](../specs/DEFINE.md) | Requisitos da Fase 2 (R1 a R12) |
| [specs/DESIGN.md](../specs/DESIGN.md) | Como a Fase 2 é construída. |
| [specs/FASE_2B.md](../specs/FASE_2B.md) | Fase 2b: notas de gramática, `a`/`an` e palavras novas, com fontes e licenças |
| [docs/limitations.md](limitations.md) | Limites conhecidos |
| [specs/MAPA_V2.md](../specs/MAPA_V2.md) | O app web: cidade, cenários e gramática |
| [docs/04_compute.md](04_compute.md) | GPU externa, com os tempos medidos |

| Fase | Conteúdo | Estado |
|---|---|---|
| 1 | Grafo léxico no Neo4j | Entregue (tag `fase-1`) |
| 2 | Conteúdo gerado por LLM e validado pelo grafo | Entregue em 2026-12-23 |
| 2b | Notas de gramática, `a`/`an` e palavras que o WordNet não tem | Entregue em 2026-12-23 |
| 3 | Modelo de ML treinado por você (transformer de flexão verbal) | Não começou |
| 4 | Agente tutor | Não começou |
| 5 | Interface de cidade 2D | Cidade e 3 lugares ilustrados publicados em 2026-12-26 |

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

Lendo da esquerda para a direita:

1. `ingest.py` lê os três arquivos publicados por terceiros e grava o grafo no banco. Roda uma vez.
2. Quatro coisas leem o grafo: as consultas que o usuário faz, o benchmark, o validador e o sorteio da amostra do piloto.
3. O LLM roda fora da sua máquina (no Kaggle), produz texto em arquivos `.jsonl` (um objeto JSON por linha) e esses arquivos voltam para o `score.py`, que passa cada item pelo validador.

### O papel do LLM

O grafo tem palavras, definições, relações, nível e tradução. Ele **não tem** frases de exemplo em quantidade, nem tradução de frases, nem lista de vocabulário por cena. O LLM entra só para escrever isso.

| | LLM | Grafo |
|---|---|---|
| Entrada | Lema, classe gramatical, definição e nível de **um** sentido | Os três arquivos publicados |
| Produz | Frase em inglês, tradução da frase, tradução da palavra | Sentidos, relações, níveis, PT |
| Quando roda | Uma vez, em lote, antes de o app existir | Sempre que alguém consulta |
| É tratado como | Proposta a conferir | Referência |

Ou seja: o aluno nunca conversa com o LLM nesta fase. O texto é gerado antes, conferido, guardado no banco e só então exibido. O LLM também não lê o grafo sozinho: o script consulta o grafo, monta o pedido e manda.

A regra que atravessa tudo: **o LLM nunca é a fonte de verdade**. A referência é o grafo, que tem seus próprios erros (ver 6.3 e 7.5), mas vem de dados publicados e versionados.

---

## 3. Conceitos que você precisa

### 3.1 WordNet, OpenWN-PT e o que é `omw-en:1.4`

**WordNet** é um banco de dados léxico do inglês feito em Princeton. Ele não é organizado por palavra em ordem alfabética, como um dicionário comum, e sim por **conceito**: cada conceito tem uma definição, a lista das palavras que o expressam e ligações para outros conceitos (mais geral, mais específico, parte de, oposto). É um conjunto de arquivos, não um modelo: não tem pesos e não "gera" nada.

**OMW** (Open Multilingual Wordnet) é um projeto que distribui wordnets de várias línguas num formato comum. **OpenWN-PT** é o wordnet de português dessa coleção.

`omw-en:1.4` é o identificador que a biblioteca Python `wn` usa, no formato `pacote:versão`:

| Parte | Significado |
|---|---|
| `omw-en` | O pacote de inglês do OMW. O conteúdo dele é o **WordNet 3.0** |
| `1.4` | A versão do **pacote OMW**, não a do WordNet |

`omw-pt:1.4` é o mesmo para o português. Fixar a versão no código ([ingest.py](../lexicity/ingest.py#L17)) garante que quem rodar o projeto carregue exatamente os mesmos dados.

### 3.2 Lema, synset e sentido

- **Lema** é a forma de dicionário: `go`, não `went` nem `goes`.
- **Synset** (conjunto de sinônimos) é **um conceito**: uma definição e todas as palavras que o nomeiam.
- **Sentido** (*sense*) é o par **uma palavra + um synset**: "esta palavra, usada com este significado".

Exemplo: A palavra `car` tem vários sentidos, porque aparece em vários synsets:

| Sentido | Definição do synset | Outras palavras no synset | CEFR deste sentido |
|---|---|---|---|
| `car` (automóvel) | a motor vehicle with four wheels... | auto, automobile, machine, motorcar | A1 |
| `car` (vagão) | a wheeled vehicle adapted to the rails of railroad | railcar, railway car, railroad car | sem nível |
| `car` (cabine do elevador) | where passengers ride up and down | elevator car | sem nível |

E `break` (verbo) mostra por que isso importa para ensinar:

| Definição | PT no grafo | CEFR |
|---|---|---|
| become separated into pieces or fragments | dividir, separar | A2 |
| interrupt a continued activity | (nenhum) | B1 |
| make known to the public... a secret | divulgar, revelar | C2 |

Um aluno A2 deve ver o primeiro, não o último. Se o nível ficasse na palavra `break`, não daria para separar. Por isso tudo o que depende do significado (nível, tradução, antônimo, frase de exemplo) fica ligado ao sentido ou ao synset, nunca à palavra.

### 3.3 Sense key e ILI

São dois identificadores, para dois cruzamentos diferentes entre as três fontes.

**Sense key** é o código que o WordNet 3.0 dá a cada **sentido**. Exemplo: `kitchen%1:06:00::`. O arquivo de CEFR é uma lista de `sense_key → nível`, então é por esse código que o nível chega ao sentido certo.

**ILI** (Interlingual Index) é um código dado a cada **conceito**, independente de língua. O synset inglês e o synset português do mesmo conceito carregam o mesmo ILI:

```
synset inglês     ILI i55397    lemas: kitchen     definição: a room equipped for preparing meals
synset português  ILI i55397    lemas: cozinha
```

Sem o ILI não haveria como saber que `cozinha` corresponde a `kitchen` sem traduzir. Com ele, a ligação já vem pronta nos dados.

### 3.4 Demais termos

| Termo | Definição | Exemplo |
|---|---|---|
| **Hiperônimo** | O conceito mais geral ("é um tipo de") | `room` é hiperônimo de `kitchen` |
| **Hipônimo** | O inverso: o conceito mais específico | `kitchen` é hipônimo de `room` |
| **CEFR** | Escala europeia de proficiência, de A1 (iniciante) a C2 | `car` (automóvel) = A1 |
| **Neo4j** | Banco de dados de grafo: guarda nós e arestas, e seguir arestas é a operação básica | ver 4.2 |
| **Cypher** | A linguagem de consulta do Neo4j. Desenha o padrão a procurar: `(nó)-[:ARESTA]->(nó)` | `MATCH (a)-[:HYPERNYM]->(b) RETURN a, b` |
| **MERGE** | Comando Cypher que cria só se ainda não existir. Torna a ingestão **idempotente**: rodar duas vezes dá o mesmo banco | ver 4.3 |

---

## 4. Fase 1: o grafo léxico

### 4.1 As três fontes

| Fonte | Versão fixa | Fornece |
|---|---|---|
| WordNet 3.0 (`omw-en:1.4`) | pacote `wn` | Palavras, sentidos, definições, relações |
| CEFR-Annotated WordNet | Zenodo 17395388, MD5 conferido | Nível A1 a C2 por sense key. Os autores **estimaram os níveis com LLM**, então são estimativa |
| OpenWN-PT (`omw-pt:1.4`) | pacote `wn` | Lemas em português |

Zenodo é um repositório público de dados de pesquisa. MD5 é uma impressão digital do arquivo: se um byte mudar, o valor muda.

Foi escolhido o WordNet 3.0, apesar de antigo, porque casa 10.642 de 10.644 sense keys do arquivo de CEFR. A alternativa mais nova (`oewn:2024`) casava zero sem uma conversão de identificadores.

### 4.2 O modelo do grafo

#### As peças

Um grafo tem **nós** (as coisas) e **arestas** (ligações com nome e direção entre duas coisas). Na notação do Cypher, `(:Word)` é um nó do tipo `Word`, `-[:HAS_SENSE]->` é uma aresta do tipo `HAS_SENSE`, e `{id, lemma}` são as propriedades guardadas nele.

| Nó | O que é | Propriedades |
|---|---|---|
| `Word` | Uma palavra numa língua e classe gramatical | `id`, `lemma`, `lang` (`en`/`pt`), `pos` (`n` substantivo, `v` verbo, `a`/`s` adjetivo, `r` advérbio), `forms` (flexões irregulares) |
| `Sense` | Um significado de uma palavra | `id`, `lang`, `sense_key`, `cefr` |
| `Synset` | Um conceito | `id`, `ili`, `pos`, `definition` |
| `Ingest` | O registro da última carga; não se liga a nada | `run_id`, data, `git_sha`, fontes, contagens |

| Aresta | De → para | Lê-se |
|---|---|---|
| `HAS_SENSE` | `Word` → `Sense` | "esta palavra tem este significado" |
| `IN_SYNSET` | `Sense` → `Synset` | "este significado é este conceito" |
| `HYPERNYM` | `Synset` → `Synset` | "este conceito é um tipo daquele" (a seta aponta para o mais geral) |
| `ANTONYM` | `Sense` → `Sense` | "estes significados são opostos" |

`HYPERNYM` liga conceitos porque "cozinha é um tipo de cômodo" vale para qualquer sinônimo. `ANTONYM` liga sentidos porque oposição é entre palavras específicas: no WordNet, `come` é antônimo do sentido "ir embora" de `go`, não de `depart`, que está no mesmo synset.

#### Como ler um pedaço real

```
 Word kitchen (en)                                     Word cozinha (pt)
      │ HAS_SENSE                                           │ HAS_SENSE
      ▼                                                     ▼
 Sense kitchen%1:06:00:: [A1]                          Sense (pt)
      │ IN_SYNSET                                           │ IN_SYNSET
      └────────────▶ Synset i55397 "a room equipped ◀───────┘
                     for preparing meals"
                          │ HYPERNYM
                          ▼
                     Synset i58265 "an area within a building     ◀── IN_SYNSET ── room (en), quarto, sala,
                     enclosed by walls and floor and ceiling"                      aposento, câmara (pt)
                          │ HYPERNYM
                          ▼
                     Synset "area" ...
```

Para ler: comece numa palavra, desça por `HAS_SENSE` até o significado, por `IN_SYNSET` até o conceito. A partir do conceito há dois caminhos: **voltar** por `IN_SYNSET`/`HAS_SENSE` para achar outras palavras do mesmo conceito, ou **seguir** `HYPERNYM` para generalizar (e no sentido contrário para especificar).

Nos nós, os ids reais têm esta cara:

```
Word  {id: 'en|kitchen|n', lemma: 'kitchen', lang: 'en', pos: 'n'}
Sense {id: 'omw-en-kitchen-03619890-n', sense_key: 'kitchen%1:06:00::', cefr: ['A1']}
```

Tamanho medido: 211.516 `Word`, 280.990 `Sense`, 117.659 `Synset`, 89.089 arestas `HYPERNYM`, 7.979 `ANTONYM`.

#### A decisão central: inglês e português no mesmo synset

O WordNet português tem os seus próprios synsets. Na ingestão eles **não viram nós**: cada palavra portuguesa é pendurada no synset inglês que tem o mesmo ILI (o desenho acima).

A alternativa seria um synset por língua mais uma aresta de tradução entre eles (`(synset_en)-[:TRANSLATES]->(synset_pt)`), ou uma tabela `kitchen → cozinha`.

Com o synset compartilhado, sinônimo e tradução viram **a mesma caminhada no grafo**, mudando só o filtro de língua. Partindo do sentido "automóvel" de `car`:

```cypher
// sinônimos
MATCH (:Sense {id: $sentido})-[:IN_SYNSET]->(y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(w:Word {lang: 'en'})
RETURN w.lemma        // car, auto, automobile, machine, motorcar

// tradução: muda só 'en' para 'pt'
MATCH (:Sense {id: $sentido})-[:IN_SYNSET]->(y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(w:Word {lang: 'pt'})
RETURN w.lemma        // auto, automóvel, carro, veículo, viatura, máquina, ...
```

E a tradução já sai **por significado**. Para o sentido "vagão" de `car`, a mesma consulta devolve `carro, comboio, trem, vagão`. Uma tabela por palavra (`car → carro`) não distinguiria os dois.

O preço: o grafo só consegue dizer o que os dois wordnets alinharam. Sentido sem synset português correspondente fica sem tradução (22% dos que têm CEFR), e o ruído do português vem junto (`automovel` sem acento, `Carro de cabos`).

`cefr` é uma lista porque 3% das chaves do arquivo têm mais de um nível (por exemplo `['A1', 'A2']` num sentido de `do`).

### 4.3 Ingestão: [lexicity/ingest.py](../lexicity/ingest.py)

Ingestão é o processo de ler as fontes e gravá-las no banco.

| Passo | Função | O que faz e por quê |
|---|---|---|
| Baixar | [`download`](../lexicity/ingest.py#L72) | Baixa os dois wordnets e o zip do CEFR, se ainda não estiverem no disco |
| Conferir | [`check_zip`](../lexicity/ingest.py#L65) | Aborta se o MD5 for diferente, para nunca carregar dados trocados |
| Ler níveis | [`read_cefr`](../lexicity/ingest.py#L85) | Monta o dicionário `sense_key -> [níveis]` |
| Carregar | [`ingest`](../lexicity/ingest.py#L126) | Synsets, sentidos EN, sentidos PT (casados pelo ILI), arestas, registro |

A ordem importa: a aresta `IN_SYNSET` só pode ser criada se o `Synset` já existir, por isso os synsets entram primeiro.

O trecho que cria palavra, sentido e ligação ([`Q_SENSES`](../lexicity/ingest.py#L32)):

```cypher
UNWIND $rows AS r                      // recebe uma lista de 5.000 linhas e processa uma a uma
MERGE (w:Word {id: r.word_id})         // cria a palavra só se não existir
SET w.lemma = r.lemma, ...
MERGE (s:Sense {id: r.id})
MERGE (w)-[:HAS_SENSE]->(s)
```

- **Por que `MERGE`:** `kitchen` aparece em várias linhas (uma por sentido). Com `CREATE` nasceriam várias palavras `kitchen`; com `MERGE`, uma só, com várias arestas. E rodar a ingestão de novo não duplica nada.
- **Restrições de unicidade** ([linha 23](../lexicity/ingest.py#L23)): obrigam o `id` a ser único e criam um índice sobre ele. Sem índice, cada `MERGE` percorreria todos os nós para saber se já existe.
- **Lotes de 5.000:** uma transação por lote em vez de uma por linha, o que reduz drasticamente as idas ao banco.
- **Hiperônimos:** usa `get_related("hypernym")`, que não inclui `instance_hypernym`, a relação de um indivíduo com a classe (um rio específico é uma instância de rio, não um tipo de rio).
- **Proveniência:** o nó `Ingest` guarda `run_id` (identificador único daquela execução), data, `git_sha` (o commit do código), fontes e contagens. Responde "com qual código e quais dados este banco foi montado?".

### 4.4 Consultas: [lexicity/queries.py](../lexicity/queries.py)

Todo o Cypher de leitura fica aqui. O CLI (linha de comando) e o Streamlit (a página web) chamam as mesmas funções.

| Função | Responde |
|---|---|
| [`word_info`](../lexicity/queries.py#L90) | Tudo de uma palavra, um registro por sentido |
| [`lemmas`](../lexicity/queries.py#L100) | De uma forma flexionada para os lemas |
| [`hyponyms`](../lexicity/queries.py#L109) | Palavras abaixo de um conceito, até a profundidade N e o nível L |
| [`stats`](../lexicity/queries.py#L122) | Cobertura do grafo |
| [`clean_pt`](../lexicity/queries.py#L64) | Limpa o português **na exibição** |

**Flexão (`went` → `go`).** O grafo só tem lemas, então a forma digitada precisa ser convertida. São duas vias somadas:

| Via | Como funciona | Exemplo |
|---|---|---|
| Regular | O Morphy (algoritmo do WordNet) aplica regras de sufixo e gera candidatos; o que não existe no grafo some na consulta | `kitchens` → `kitchen`; `running` → `runn`, `runne` (nenhum existe) |
| Irregular | A propriedade `Word.forms`, gravada na ingestão com as exceções do WordNet, lida uma vez por conexão e guardada em memória | `go` tem `gone`, `went`; `mouse` tem `mice` |

A resposta pode ter mais de um lema: `better` é forma de `good` e de `well`, além de ser palavra própria.

**Hipônimos** ([`Q_HYPONYMS`](../lexicity/queries.py#L39)). O padrão `<-[:HYPERNYM*1..2]-` é um caminho de tamanho variável: siga de 1 a 2 arestas `HYPERNYM` ao contrário, ou seja, filhos e netos. Com `room`, profundidade 2 e nível máximo B1:

```
profundidade 1: bathroom (A1), bedroom (A1), classroom (A1), kitchen (A1), hall (A2), bar (A2), cabin (B1), study (B1), ...
profundidade 2: disco (A2), restroom (A2)
fora do resultado: lobby (B2), lounge (C1), pantry (sem nível)
```

O número da profundidade é escrito dentro do texto da consulta porque o Cypher não aceita parâmetro nesse lugar. Como montar consulta com texto abre espaço para injeção, o valor é validado antes (inteiro de 1 a 5).

**Sinônimos, antônimos e hiperônimos de uma vez** ([`Q_WORD`](../lexicity/queries.py#L26)). Cada lista é uma subconsulta `COLLECT { }`. A forma ingênua (vários `OPTIONAL MATCH` seguidos) devolveria todas as combinações: 4 sinônimos × 2 hiperônimos × 9 traduções = 72 linhas para um sentido. Com subconsultas, sai uma linha com três listas.

**Português limpo.** 13% dos lemas PT vêm com maiúscula indevida (`Nutrientes`). `clean_pt` baixa a inicial e remove duplicatas, preserva siglas (`DNA`) e nomes próprios (quando o synset inglês tem lema com maiúscula), e **não altera o grafo**: se a regra estiver errada, corrige-se a função sem reingerir.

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

Primeira linha: lema, classe gramatical, id do synset (é o que o comando `hyponyms` recebe) e nível.

### 4.6 O que foi medido ([eval/fase1_cobertura.md](../eval/fase1_cobertura.md))

A pergunta era a hipótese H2: os dados abertos já cobrem o núcleo, sem LLM? Dos 10.644 sentidos com nível:

| Informação | Cobertura |
|---|---|
| Tradução PT | 77,8% |
| Hiperônimo | 69,2% |
| Antônimo | 13,7% (no WordNet, antônimo é quase só de adjetivo e advérbio) |

---

## 5. Fase 2, parte 1: por que grafo e não busca vetorial

### 5.1 O que é busca vetorial

Um **modelo de embeddings** é uma rede neural que recebe um texto e devolve uma lista de números de tamanho fixo (um vetor). Ele foi treinado para que textos de significado parecido recebam vetores que apontam para direções próximas. A **similaridade de cosseno** mede o ângulo entre dois vetores: perto de 1 significa muito parecidos.

Busca vetorial é: transformar todos os documentos em vetores uma vez; na hora da pergunta, transformar a pergunta em vetor e devolver os documentos de maior cosseno. É a base do RAG comum, e é a alternativa natural que alguém proporia para este projeto, por dispensar banco de grafo e modelagem.

### 5.2 Como o benchmark funciona ([lexicity/bench.py](../lexicity/bench.py))

1. Cada um dos 10.644 sentidos vira o texto `"lema: definição"`.
2. O modelo `all-MiniLM-L6-v2` (pequeno, roda na CPU) transforma cada texto num vetor de 384 números.
3. A pergunta vira texto e depois vetor, com um molde por tipo ([`TEMPLATE`](../lexicity/bench.py#L29)). Exemplo: `"kinds of room: an area within a building enclosed by walls and floor and ceiling"`.
4. O gabarito são as arestas do grafo ([`Q_GOLD`](../lexicity/bench.py#L15)), em 50 perguntas por tipo, sorteadas com semente fixa (o sorteio é o mesmo em toda execução).

| Métrica | Definição |
|---|---|
| **R-precision** | Se há k respostas certas, qual fração delas está entre os k primeiros resultados |
| **recall@20** | Qual fração das respostas certas está entre os 20 primeiros |

### 5.3 Onde a busca vetorial falha, com casos reais

Os três casos abaixo foram reproduzidos em 23/12 com o mesmo modelo, o mesmo texto e os mesmos moldes do `bench.py`, lendo os sentidos direto do pacote `wn`.

**Caso 1: "quais são os tipos de `room`?"** O grafo tem 19 sentidos com CEFR até profundidade 2 (kitchen, bedroom, bathroom, classroom, hall, ...). Os primeiros resultados do vetor:

```
1. indoors   2. floor   3. indoor   4. spacious   5. apartment
6. bedroom ✓   7. hall   8. hall ✓   9. floor   10. inside  ...
```

Só 5 dos 19 certos entre os 20 primeiros (26%). `kitchen` aparece em 27º, `bathroom` em 31º, `classroom` em 74º, `restroom` em 267º.

O motivo: a definição de `kitchen` ("a room equipped for preparing meals") fala de cozinhar, e a de `indoors` fala de dentro de um prédio. O vetor mede **assunto parecido**. "É um tipo de" é uma relação dirigida entre dois conceitos, e não está escrita no texto de forma que o cosseno consiga ler. No grafo é seguir arestas, com resposta exata.

**Caso 2: "qual o oposto de `hot`?"** Resposta certa: `cold`. Ordem do vetor: `warm`, `heat`, `temperature`, `cool`, `warm`, e só então `cold`, em 6º. Palavras opostas aparecem nos mesmos contextos, então seus vetores ficam próximos, e os quase sinônimos ficam ainda mais perto. A similaridade não tem como expressar "o contrário de".

**Caso 3: sinônimos, onde o vetor parece ir bem.** `swimming` e `swim` viram os textos `"swimming: the act of swimming"` e `"swim: the act of swimming"`. Como sinônimos compartilham a definição do synset, os textos são quase idênticos e o cosseno os acha trivialmente.

| Pergunta (50 de cada) | Vetor: R-precision | Vetor: recall@20 |
|---|---|---|
| Hipônimos | 15,8% | 37,2% |
| Sinônimos | 74,0% | 100% |
| Antônimos | 30,0% | 76,0% |

O número de sinônimos é **inflado** pelo caso 3.

### 5.4 A conclusão, e o que ela não prova

O grafo foi escolhido porque o que o projeto precisa perguntar é **relacional**:

| Pergunta do app | Precisa de | Vetor | Grafo |
|---|---|---|---|
| "O que existe de cômodo até o nível B1?" | Hierarquia + filtro por nível | Devolve assunto parecido, sem garantia de completude | Exato |
| "Qual o oposto?" | Relação de oposição | Mistura com sinônimos | Exato quando a aresta existe |
| "Como se diz este sentido em português?" | Alinhamento entre línguas | Precisaria de um modelo multilíngue, sem garantia | Exato quando o ILI alinhou |
| "Esta palavra que o LLM propôs existe neste sentido?" | Resposta sim ou não | Sempre devolve o mais parecido, nunca diz "não existe" | Sim ou não |

A última linha é a que sustenta o validador.

**Objeção que a banca vai levantar:** o grafo acerta 100% por construção, porque o gabarito vem dele ([eval/fase2_grafo_vs_vetor.md](../eval/fase2_grafo_vs_vetor.md) declara isso). O benchmark **não** mostra que o grafo está certo sobre o inglês. Mostra que quem só tem similaridade de texto não recupera essas relações. Também foi testado um único modelo de embeddings, pequeno, e sem nenhum ajuste.

Vetor não é inútil aqui: para "palavras sobre o tema cozinha", onde não há aresta (ver 6), similaridade seria um bom candidato. Isso está previsto como opção para a Fase 4.

---

## 6. Fase 2, parte 2: o validador

**O que é:** um conjunto de funções Python em [lexicity/validate.py](../lexicity/validate.py) que recebe um texto proposto pelo LLM e devolve um rótulo (`aprovado`, `reprovado`, `pt_divergente`...), consultando o grafo. Não usa LLM nem aleatoriedade: a mesma entrada dá sempre a mesma saída.

**Por que existe:** sem ele, a única forma de saber se 4.032 itens prestam seria ler todos. Com ele, os erros verificáveis por regra são filtrados automaticamente e a taxa de cada um vira número publicável.

### 6.1 Um item passando pelo validador

Entrada real de um dos modelos (sentido `picture`, nível A1):

```json
{"text": "I want to hang a picture of my family in the living room.",
 "pt": "Eu quero pendurar um quadro da minha família na sala de estar.",
 "word_pt": "quadro"}
```

| Checagem | Como decide | Resultado |
|---|---|---|
| Tamanho | 13 palavras, limite 20 | ok |
| Usa o lema? | `picture` está na frase | `aprovado` |
| Palavras acima do nível A1 | `hang` (B1), `in` (A2), `living` (B2) entre as 6 com nível | `acima_do_nivel = 0,5` |
| Tradução da palavra | `quadro` não está em {desenho, figura, fotografia, ilustração, imagem, ícone} | `pt_divergente` |

`pt` (a tradução da frase) não é conferida por nada.

### 6.2 Frase de exemplo: [`example`](../lexicity/validate.py#L69)

| Condição | Resultado |
|---|---|
| Mais de 20 palavras | `reprovado`, motivo `longa` |
| Não usa o lema nem uma forma flexionada | `reprovado`, motivo `sem_o_lema` |
| Senão | `aprovado` |

[`_contains`](../lexicity/validate.py#L58) usa `lemmas()` para aceitar flexões (`broke` conta como `break`) e trata expressões (`living rooms`): as primeiras palavras têm de bater exatamente e a última pode estar flexionada. Lemas com hífen ou ponto (`well-known`, `e-mail`, `A.M.`) são procurados direto no texto; antes dessa correção, o lote teve 16 reprovações falsas por causa deles.

No piloto houve reprovação no sentido "também não" de `either`: a frase usava **nor** ou **neither** no lugar da palavra pedida. É boa em inglês e não serve como exemplo de `either`: é exatamente o que a regra deve pegar.

**Acima do nível** é registrado e não reprova. **Limite importante dessa métrica:** o nível usado para cada palavra da frase é o menor entre os sentidos dela que têm CEFR, sem saber qual sentido a frase usou. E o WordNet não tem palavras funcionais (preposições, verbos modais). Então `in` recebe o A2 do advérbio "para dentro", `on` recebe B2, e o `will` de futuro recebe o B2 do substantivo "vontade". Isso **superestima** a fração. O número serve para comparar modelos entre si, não para afirmar "14% das palavras são difíceis demais".

### 6.3 Tradução da palavra: [`pt_status`](../lexicity/validate.py#L48)

| Status | Significado |
|---|---|
| `pt_ok` | A tradução está entre os lemas PT do synset |
| `pt_divergente` | Não está. **Não prova erro** |
| `pt_ausente_no_grafo` | O synset não tem PT (22% dos sentidos com CEFR) |

Casos reais de `pt_divergente` no piloto mostram as duas situações:

| Palavra | LLM disse | Grafo tem | Quem errou |
|---|---|---|---|
| `healthy` | saudável | salubre | Grafo incompleto |
| `shampoo` | shampoo | champô, xampu | Grafia; o grafo mistura português europeu |
| `damage` | dano | injúria | Grafo ruim |
| `curly` | cabelo | cacheado, encaracolado | **LLM errou** |
| `smooth` | superfície | liso, macio | **LLM errou** |

A regra não separa os dois casos. Por isso o requisito R11 pede auditoria manual de 50 itens para corrigir a taxa.

### 6.4 Palavra de cena: [`scene_item`](../lexicity/validate.py#L36)

Uma **cena** é um lugar da cidade (cozinha, parque). Seu vocabulário não sai das relações do WordNet: entre os hipônimos e partes de `kitchen` há **zero** palavras com CEFR. Então o LLM propõe e o grafo confere.

**Grounding** (ancorar a resposta em dados fornecidos): em vez de o LLM inventar um identificador de sentido, o script manda a lista dos sentidos que existem no grafo e o LLM escolhe um. Exemplo do que se pediria:

```
Cena: kitchen. Palavra proposta: "stove". Escolha o sentido:
  1) <id> a kitchen appliance used for cooking food
  2) <id> any heating apparatus
```

| Status | Quando |
|---|---|
| `aprovado` | O lema existe, o sentido é dele e tem CEFR |
| `fora_do_lexico` | A palavra não existe no grafo |
| `sentido_invalido` | O id escolhido não é um sentido dessa palavra |
| `sem_nivel` | Existe, mas sem CEFR |

As 21 cenas estão em [scenes.toml](../scenes.toml), cada uma ancorada num synset. O LLM propõe as palavras, o grafo lista os sentidos de cada uma e o LLM escolhe um da lista. Assim ele não consegue inventar um sentido. As correções da revisão ficam em [eval/fase2_cenas_revisao.tsv](../eval/fase2_cenas_revisao.tsv) e são reaplicadas a cada carga.

### 6.5 O que o validador NÃO confere

- Se a frase usa a palavra **no sentido certo**. "We took a break" passaria como exemplo de `break` = arruinar, porque a regra só procura a palavra.
- Se a **tradução da frase** está correta.
- Se o inglês e o português são naturais. Um item com "parou de funcionar ontem **a causa da** tempestade" foi aprovado.

Por isso a leitura humana existe.

---

## 7. Fase 2, parte 3: o piloto de geração

### 7.1 Objetivo

Um **piloto** é uma execução pequena antes da grande. Serve para escolher o modelo aberto antes de gerar 4.032 itens (os sentidos A1 a B1). **Modelo aberto** é um modelo cujos pesos podem ser baixados e executados por você. Você decidiu **não usar API paga**. A comparação com o Claude Sonnet é só referência de qualidade.

### 7.2 Os arquivos

| Arquivo | Papel |
|---|---|
| [pilot/prompt.txt](../pilot/prompt.txt) | As instruções ao modelo, **iguais** para os três geradores |
| [pilot/sample.py](../pilot/sample.py) | Sorteia 100 sentidos (semente 42) e monta `out/kaggle_pilot.py`, um arquivo único com prompt, amostra e código |
| [pilot/kaggle_body.py](../pilot/kaggle_body.py) | O código que roda no Kaggle |
| [pilot/score.py](../pilot/score.py) | Passa as saídas pelo validador e monta a leitura às cegas |
| [pilot/out/senses.jsonl](../pilot/out/senses.jsonl) | A amostra |
| `pilot/out/<modelo>.jsonl` | Uma saída por gerador |
| [eval/fase2_piloto.md](../eval/fase2_piloto.md) | A tabela de resultados |

Cada item tem três campos: `text` (frase em inglês), `pt` (tradução da frase) e `word_pt` (tradução da palavra).

Notebook no Kaggle (privado): [Lexicity: piloto Fase 2](https://www.kaggle.com/code/robertocaetano/lexicity-piloto-fase-2-qwen3-5-vs-gemma-4), versão 5.

### 7.3 Kaggle e llama.cpp: máquina e programa

Não são alternativas. **Kaggle** é o serviço que empresta a máquina (um notebook com 2 GPUs NVIDIA T4, de graça, cerca de 30 horas por semana). **[llama.cpp](https://github.com/ggml-org/llama.cpp)** é o programa que roda **dentro** dessa máquina e executa o modelo. É escrito em C++, lê os pesos de um arquivo e faz as multiplicações de matrizes na GPU. Usamos o binário oficial, versão `b13638`, e o componente `llama-server`, que expõe uma API HTTP local no formato da API da OpenAI.

Outros programas fazem o mesmo papel (`transformers`, vLLM, Ollama). Os motivos para o llama.cpp, que não foram comparados experimentalmente com as alternativas:

- modelos já publicados em formato GGUF quantizado, prontos para baixar;
- divide as camadas do modelo entre as duas T4 sozinho;
- já restringe a saída a um JSON schema;
- um binário só, sem instalar ambiente Python para inferência (a compilação falhou no Kaggle; o binário pronto funcionou).

A máquina local não serve: não tem GPU NVIDIA.

### 7.4 Quantização: o que há dentro do arquivo

Um modelo é um conjunto de bilhões de números, os **pesos**. O Gemma 4 12B e o Qwen3.5-9B são distribuídos em **BF16**, um formato de ponto flutuante de 16 bits (2 bytes por peso). Para o Gemma isso daria cerca de 24 GB.

**GGUF** é o formato de arquivo do llama.cpp. **Quantizar** é guardar os pesos com menos bits. No formato usado, **Q8_0**, os pesos **não são ponto flutuante**: são **inteiros de 8 bits**. Não é float16.

Os pesos são agrupados em blocos de 32. Cada bloco guarda:

| Conteúdo | Tipo | Bytes |
|---|---|---|
| 1 escala `d`, comum ao bloco | float16 | 2 |
| 32 pesos `q`, de -127 a 127 | int8 | 32 |
| **Total** | | **34 bytes para 32 pesos = 8,5 bits por peso** |

Então a resposta a "quantos pontos flutuantes há no modo quantizado" é: **um float16 a cada 32 pesos**. No Gemma, algo como 12 bilhões de inteiros e 370 milhões de escalas (estimativa pelo tamanho do arquivo). Alguns vetores pequenos do modelo costumam ficar em float32; isso não foi inspecionado nesses arquivos.

Como se converte um bloco:

```
d = maior valor absoluto do bloco / 127
q = arredonda(peso / d)
peso aproximado = q × d

exemplo: maior |peso| do bloco = 0,635  →  d = 0,005
         peso 0,2137  →  q = arredonda(42,74) = 43  →  volta como 0,215  (erro 0,0013)
```

A escala por bloco é o que mantém o erro pequeno: um peso enorme só piora a precisão dos 31 vizinhos dele, não do modelo inteiro.

Tamanhos dos arquivos usados: Gemma 4 12B Q8_0 = 12,7 GB; Qwen3.5-9B Q8_0 = 9,53 GB.

**Sobre a T4:** ela não tem suporte nativo a BF16 (tem FP16, que também ocupa 2 bytes, mas divide os bits de outra forma, com faixa de valores muito menor). Usar pesos Q8 reduz a memória e contorna o problema.

### 7.5 O que acontece em cada pedido

Para cada sentido, o script manda ao servidor duas mensagens: o [prompt](../pilot/prompt.txt) (igual para todos) e os dados do sentido:

```
lemma: break
part of speech: v
definition: cause the failure or ruin of
CEFR level: A2
```

| Peça | O que faz | Por que |
|---|---|---|
| 4 pedidos em paralelo | `-np 4` no servidor, 4 threads no [laço](../pilot/kaggle_body.py#L45) | A GPU processa vários textos juntos quase no tempo de um |
| `-ngl 99` | Coloca até 99 camadas na GPU (ou seja, todas) | Na CPU seria muito mais lento |
| `-c 8192` | Contexto total de 8.192 tokens (2.048 por pedido) | Token é o pedaço de texto que o modelo lê e gera, em média menor que uma palavra |
| **JSON schema** ([`SCHEMA`](../pilot/kaggle_body.py#L11)) | A cada token, o servidor bloqueia os que quebrariam o formato | A saída é sempre um JSON com os três campos. Os 200 itens dos modelos abertos saíram válidos |
| `temperature 0.7` | Quanto o sorteio do próximo token se afasta do mais provável (0 = sempre o mais provável) | Frases variadas sem perder coerência |
| `seed 42` | Fixa o sorteio | Facilita reproduzir |
| `max_tokens 300` | Teto por resposta | Impede geração sem fim |
| `--reasoning off` | Desliga o *thinking* | Ver abaixo |
| Checagem de memória | Aborta se a GPU tiver menos de 5.000 MiB ocupados | Evita rodar horas na CPU sem perceber |

O JSON schema garante o **formato**, não o conteúdo: `{"text": "...", "pt": "...", "word_pt": "cabelo"}` é válido mesmo com a tradução errada.

**Por que thinking desligado.** *Thinking* é o modelo gerar um raciocínio em texto antes da resposta. Ajuda em problemas de vários passos, mas aqui a tarefa é escrever uma frase. As respostas tiveram em média 50 a 60 tokens; um raciocínio costuma ter centenas, o que multiplicaria o tempo do lote de 4.032 itens e poderia estourar o teto de 300 tokens, cortando o JSON. Isso é um argumento de custo: **não foi medido** se o thinking melhoraria a qualidade.

Uma ressalva que afeta os três geradores: algumas definições do WordNet não combinam com o nível atribuído (`break` = arruinar marcado como A2). O nível é estimativa de LLM feita pelos autores do arquivo.

### 7.6 Resultados

| Medida (100 itens) | Gemma 4 12B | Qwen3.5-9B | Sonnet |
|---|---|---|---|
| Aprovadas | 99 | 99 | 100 |
| `pt_ok` | 72 | 67 | 72 |
| `pt_divergente` | 14 | 19 | 14 |
| `pt_ausente_no_grafo` | 14 | 14 | 14 |
| Acima do nível (menor é melhor; ver ressalva em 6.2) | 14,2% | 17,2% | 12,5% |
| Tempo | 212 s | 146 s | não comparável |
| Memória de GPU (soma das duas) | 14.692 MiB | 9.034 MiB | não se aplica |

A memória usada é maior que o arquivo no Gemma porque, além dos pesos, há o **KV cache**: o estado de atenção dos tokens já lidos, que ocupa espaço proporcional ao contexto.

Projeção para 4.032 itens: cerca de 2,4 h com o Gemma e 1,6 h com o Qwen.

**Como ler:** com 100 itens, 5 pontos de diferença podem ser acaso. A leitura humana desempatou: em 30 sentidos, itens com problema foram 2 no Gemma, 6 no Qwen e 2 no Sonnet ([eval/fase2_leitura_humana.md](../eval/fase2_leitura_humana.md)).

### 7.7 O subagente

Um subagente é uma segunda instância do Claude, iniciada sem o histórico da conversa. Recebeu só o prompt e a amostra e escreveu os 100 itens. Serve de **referência de qualidade**; não faz parte do pipeline e outra pessoa não consegue reproduzir exatamente.

### 7.8 As cinco versões do notebook

Cada versão é uma execução do mesmo piloto. Só a 5 gerou resultados.

| Versão | O que houve | Lição |
|---|---|---|
| 1 | CMake (ferramenta que prepara a compilação) não achou a `libcuda`, a biblioteca do driver da GPU | A imagem do Kaggle não usa o caminho padrão |
| 2 | Cancelada, sem saída | Script longo precisa imprimir progresso |
| 3 | Cancelada: biblioteca de versão errada escolhida | Há várias cópias de `libcuda` na imagem |
| 4 | Cancelada: compilação não terminava | Usar o binário oficial antes de compilar |
| 5 | Funcionou | |

Gasto aproximado: 1 hora das cerca de 30 semanais de GPU.

---

## 8. Como rodar

### 8.1 Preparação (uma vez)

**1. Senha do banco**

```bash
cp .env.example .env        # edite e defina NEO4J_PASSWORD (mínimo de 8 caracteres)
```

O Neo4j exige autenticação: não sobe sem senha. **Você inventa** essa senha, não vem de serviço nenhum. O [docker-compose.yml](../docker-compose.yml) a lê do `.env` para configurar o servidor, e o Python a lê do mesmo arquivo para conectar. O `.env` fica fora do git para a senha não ir para o GitHub. Ela só é aplicada na **primeira** criação do banco: trocar no `.env` depois não muda a senha gravada.

**2. Subir o banco**

```bash
docker compose up -d
```

O Docker baixa a **imagem** do Neo4j (o pacote com o programa e tudo de que ele depende) e cria um **contêiner** (o processo rodando a partir dela, isolado do sistema). `-d` deixa em segundo plano. Abre duas portas: `7474` (Neo4j Browser, a interface web, usuário `neo4j`) e `7687` (Bolt, o protocolo que o Python usa). Os dados ficam num **volume** (`neo4j_data`), que sobrevive a desligar o contêiner.

**3. Ambiente Python**

```bash
python -m venv .venv && .venv/bin/pip install -e ".[dev]"
```

Cria um ambiente virtual (bibliotecas isoladas deste projeto) e instala o pacote. `-e` faz o comando `lexicity` usar o código da pasta, então editar um arquivo vale na hora. `[dev]` inclui o `pytest`.

**4. Baixar e carregar os dados**

```bash
.venv/bin/lexicity download     # baixa os dois wordnets e o zip do CEFR, confere o MD5
.venv/bin/lexicity ingest       # lê os arquivos e grava o grafo no Neo4j, cerca de 1,5 min
```

É aqui que o banco vazio vira o grafo da seção 4.

### 8.2 Uso

| Comando | O que faz |
|---|---|
| `.venv/bin/lexicity word kitchen` | Todos os sentidos da palavra |
| `.venv/bin/lexicity word went` | O mesmo, partindo de uma forma flexionada |
| `.venv/bin/lexicity hyponyms omw-en-04105893-n --depth 2 --max-level B1` | Tipos de `room` até B1 (o id vem do comando `word`) |
| `.venv/bin/lexicity stats` | Recalcula a cobertura e grava `eval/fase1_cobertura.md` |
| `.venv/bin/lexicity generate export` | Monta `data/kaggle_generate.py` com os 4.032 sentidos de A1 a B1, para rodar no Kaggle |
| `.venv/bin/lexicity generate load <arquivo.jsonl>` | Valida cada frase gerada e grava no grafo, inclusive as reprovadas |
| `.venv/bin/lexicity generate load frases_extra.jsonl` | Grava as frases escritas à mão para sentidos sem nível, que o lote não cobre (ex.: `lean`, enxuto) |
| `.venv/bin/lexicity generate export --missing` | O mesmo, só para os sentidos que ainda não têm frase |
| `.venv/bin/lexicity scene kitchen --max-level B1` | Palavras de uma cena até um nível |
| `.venv/bin/lexicity scenes extra` | Grava as palavras novas de `lexico_extra.jsonl` |
| `.venv/bin/lexicity grammar` | Grava as notas de `grammar.toml`; depois, `lexicity word in` as mostra |
| `.venv/bin/lexicity article hour` | `an hour`: escolhe pelo som, com o dicionário de pronúncia CMUdict |
| `.venv/bin/lexicity bench` | Benchmark da seção 5 (exige as dependências `[bench]`, ver [README.md](../README.md)) |
| `.venv/bin/streamlit run app.py` | A página web das mesmas consultas ([app.py](../app.py)) |
| `.venv/bin/pytest -q -m "not slow"` | Testes, pulando o que reingere o banco |

Os subcomandos estão definidos em [lexicity/cli.py](../lexicity/cli.py#L22).

### 8.3 Piloto

| Passo | O que acontece |
|---|---|
| `.venv/bin/python pilot/sample.py` | Consulta o grafo, sorteia 100 sentidos, grava `senses.jsonl` e monta `pilot/out/kaggle_pilot.py` |
| No Kaggle: File > Import Notebook; GPU T4 x2; internet ligada; Save Version > Save & Run All | Baixa o llama.cpp e os modelos, gera os itens, grava um `.jsonl` por modelo |
| Baixar os `.jsonl` para `pilot/out/` | Traz o resultado de volta |
| `.venv/bin/python pilot/score.py` | Valida os itens contra o grafo e grava `eval/fase2_piloto.md`, `leitura.md` e `gabarito.txt`. Consulta o banco para quase cada palavra de cada frase. **Sobrescreve suas anotações no `leitura.md`** |

### 8.4 Desligar e ver o grafo

```bash
docker compose stop      # para o contêiner; os dados ficam no volume
```

Para ver o grafo desenhado, abra http://localhost:7474 e rode:

```cypher
MATCH p = (:Word {id: 'en|kitchen|n'})-[:HAS_SENSE]->()-[:IN_SYNSET]->()-[:HYPERNYM*1..2]->() RETURN p
```

Lê-se: partindo da palavra `kitchen`, siga o sentido, o conceito e até dois "é um tipo de", e desenhe o caminho.

---

## 9. Testes e CI

- [tests/test_phase1.py](../tests/test_phase1.py): aceite da Fase 1 contra um Neo4j real. Fixa as contagens esperadas, então uma mudança nas fontes ou na ingestão quebra o teste.
- [tests/test_phase2.py](../tests/test_phase2.py): limpeza do PT e validador, com itens escritos à mão que devem passar e que devem reprovar.
- [tests/test_phase2b.py](../tests/test_phase2b.py): `a`/`an` pelo som, notas completas e ligadas às palavras, e classes novas no léxico extra.
- [tests/test_export.py](../tests/test_export.py): os JSON do app só levam frases aprovadas, e cenário com palavra ou arte inexistente faz o export falhar.
- [.github/workflows/ci.yml](../.github/workflows/ci.yml): **CI** (integração contínua). A cada push, o GitHub cria uma máquina limpa, sobe um Neo4j, ingere tudo do zero e roda os testes. Prova que o projeto funciona fora da sua máquina.

O `pilot/` não tem teste.

Repositório: https://github.com/Roberto207/lexicity

---

## 10. O que falta

**Fase 3 (ML), Fase 4 (tutor) e os cenários dos outros 18 lugares.** A Fase 3 ainda não tem spec.

Pendências conhecidas das Fases 2 e 2b:

- Cerca de 3% das frases visíveis (entre 1% e 8,5%, pela amostra de 100) têm erro sério de sentido, tradução ou inglês, e não se sabe quais ([leitura](../eval/fase2_leitura_final.md)). Dois LLMs julgaram cada frase; as 2.689 suspeitas foram reescritas e julgadas de novo, e 1.717 voltaram ao app ([spec](../specs/CORRECAO_FRASES.md)). As erradas que as leituras acharam foram reescritas em [correcoes_frases.jsonl](../correcoes_frases.jsonl).
- Os 2.829 verbos compostos do WordNet não têm nível, então não receberam frase. Falta uma lista de frequência para escolher os que valem a pena.
- O nível das palavras novas e das notas é estimado, não medido.

**Pergunta em aberto para a Fase 4:** o tutor precisa de um LLM respondendo ao vivo, sem API paga e sem GPU na sua máquina. Ainda não há solução escolhida.

---

## 11. Perguntas para testar se você entendeu

1. Qual a diferença entre palavra, sentido e synset?
2. Por que sinônimo e tradução são a mesma consulta?
3. Por que o nível CEFR fica no sentido e não na palavra?
4. Por que o vetor erra "tipos de `room`" e acerta sinônimos?
5. Por que o grafo acertar 100% no benchmark não é, sozinho, uma vitória?
6. Uma frase `aprovado` está correta? O que fica sem conferir?
7. Por que `pt_divergente` não conta como alucinação?
8. O que o JSON schema garante e o que ele não garante?
9. Em Q8_0, o que é inteiro e o que é ponto flutuante?

Respostas: 1) 3.2; 2) 4.2; 3) 3.2; 4) 5.3; 5) 5.4; 6) 6.5; 7) 6.3; 8) 7.5; 9) 7.4.
