# Lexicity

[English](README.md) | **Português**

Plataforma de vocabulário de inglês para brasileiros, construída sobre um **grafo de conhecimento léxico**. O aluno explora uma cidade, entra num lugar e toca nos objetos para ver cada palavra com significado, nível CEFR, tradução e frase de exemplo.

**Demonstração: <https://lexicity.vercel.app>** (funciona sem rede depois da primeira visita)

![Mapa da cidade, com 21 lugares](docs/img/city.jpg)

![Cenários com objetos clicáveis, cartão de palavra e nota de gramática](docs/img/screens.jpg)

## A ideia

Um modelo de linguagem escreve milhares de frases de exemplo, mas ninguém sabe quais estão erradas. Aqui o modelo nunca é a fonte de verdade: dados léxicos publicados (WordNet, níveis CEFR, OpenWN-PT) ficam num grafo Neo4j, o conteúdo gerado é conferido contra ele, e as taxas de erro são medidas e publicadas, inclusive as desfavoráveis.

## O que existe

| Parte | Tamanho |
|---|---|
| Sentidos de palavras com nível CEFR | 10.644 |
| Sentidos com frase de exemplo visível no app | 10.628 dos 11.609 que receberam uma |
| Lugares | 21, cada um com ao menos 30 substantivos e 30 verbos |
| Lugares com cenários ilustrados | 3 (floresta, cozinha, escritório): 9 cenários, 94 objetos clicáveis |
| Notas de gramática | 29, cada uma com suas fontes |

## Aba Estudo

Revisão espaçada (caixas de Leitner) sobre os lugares e níveis CEFR que você escolher: palavra nova mostra o cartão, revisão pede a palavra que falta na frase. O progresso fica no aparelho; um código aleatório o sincroniza entre aparelhos por uma função da Vercel e um Redis da Upstash, sem login. Os reportes de frase vão para o mesmo banco e são revisados à mão (`lexicity reports`). Detalhes em [specs/ESTUDO.md](specs/ESTUDO.md).

## Arquitetura

```mermaid
flowchart LR
  A[WordNet 3.0<br>CEFR-Annotated WordNet<br>OpenWN-PT] -->|ingest| G[(Neo4j<br>grafo léxico)]
  G -->|sentidos a ilustrar| K[LLMs abertos em<br>GPU gratuita do Kaggle]
  K -->|frases| V[Validador por regras]
  V --> G
  G -->|todas as frases| J[Dois LLMs juízes]
  J -->|esconde suspeitas| G
  G -->|export| W[App web estático<br>JSON + SVG]
  G --> C[CLI e Streamlit]
```

- **O significado fica no sentido, não na palavra.** `break` é A2 como "separar em pedaços" e C2 como "revelar um segredo"; por isso nível, tradução e frase pertencem ao sentido.
- **A geração roda em lote, antes do uso.** O app nunca chama um modelo, então não tem custo por acesso. O único código de servidor é a função opcional de sincronização e reportes.
- **O app web é HTML, CSS e JavaScript puros**, sem framework nem build. O mapa e os cenários são SVG.

## Resultados medidos

**Grafo contra busca vetorial em perguntas estruturais** (50 âncoras cada, embeddings `all-MiniLM-L6-v2`). O gabarito são as arestas do próprio WordNet, então o grafo acerta 100% por construção; a tabela mostra quanto dessa estrutura os embeddings recuperam.

| Pergunta | R-precision do vetor | Recall@20 do vetor |
|---|---|---|
| Hipônimos | 15,8% | 37,2% |
| Sinônimos | 74,0% | 100,0% |
| Antônimos | 30,0% | 76,0% |

**Qualidade das frases geradas**

| Conferência | Resultado |
|---|---|
| Validador por regras | 99% aprovadas, mas ele confere se a palavra está na frase, não se o sentido é o certo |
| Leitura de 100 frases de B2 a C2 | 8 tinham erro sério, e o validador tinha aprovado as 8 |
| Dois LLMs juízes, contra 306 frases já lidas | Pegam 10 dos 16 erros sérios e marcam por engano 15,4% das boas |
| Reescrita | 2.689 frases suspeitas reescritas e julgadas de novo: 1.717 aprovadas, 972 seguem escondidas |
| Leitura de 100 frases visíveis depois disso, de todos os níveis | 3 tinham erro sério (intervalo de 95%: cerca de 1% a 8,5%); corrigidas em seguida |

As duas leituras foram feitas pelo Claude, não por uma pessoa, e cobrem níveis diferentes, então 8 e 3 não se comparam diretamente. Os relatórios estão em [eval/](eval/) e os limites em [docs/limitations.md](docs/limitations.md).

## Como rodar

Exige Docker e Python 3.11+. Não precisa de GPU.

```bash
cp .env.example .env              # depois defina NEO4J_PASSWORD
docker compose up -d              # Neo4j em http://localhost:7474
python -m venv .venv && .venv/bin/pip install -e ".[dev]"

.venv/bin/lexicity download       # dados de origem, conferidos por MD5
.venv/bin/lexicity ingest         # cerca de 1,5 min, idempotente
.venv/bin/lexicity grammar        # notas de gramática
.venv/bin/lexicity word kitchen   # sentidos, nível, relações, português
.venv/bin/lexicity hyponyms omw-en-04105893-n --depth 2 --max-level B1
.venv/bin/lexicity article hour   # an hour
.venv/bin/streamlit run app.py    # as mesmas consultas numa página
.venv/bin/pytest -q               # com -m "not slow", pula o teste de reingestão
```

As frases e o vocabulário dos lugares são gerados em GPU e não estão no repositório. Cada comando que precisa de GPU escreve um script completo para o Kaggle, e um segundo comando carrega a saída:

| Etapa | Comandos |
|---|---|
| Vocabulário de cada lugar | `scenes words`, `scenes senses`, `scenes load`, `scenes extra` |
| Frases de exemplo | `generate export`, `generate load` |
| Julgamento e reescrita | `generate judge`, `generate mark`, `generate regen` |
| Relatórios | `stats`, `bench` (exige o extra `bench`), `generate report` |

Com o vocabulário dos lugares e as frases carregados, gere e sirva o app web (o `export` para se um cenário usar palavra que não está no grafo):

```bash
.venv/bin/lexicity export                # grava web/data/*.json
python3 -m http.server -d web            # http://localhost:8000
```

## Repositório

| Caminho | Conteúdo |
|---|---|
| [lexicity/](lexicity/) | Pacote Python: ingestão, consultas, validador, geração, juízes, export |
| [web/](web/) | O app publicado |
| [tests/](tests/) | Testes de aceite contra um Neo4j real; o CI refaz o grafo do zero a cada push |
| [eval/](eval/) | Resultados medidos |
| [specs/](specs/) | O que cada fase tinha de entregar e como foi verificada |
| [loops/](loops/) | Contratos e registros das sessões de trabalho autônomo com agente de IA |
| [notebooks/](notebooks/README.md) | Todos os notebooks que rodaram no Kaggle, com a saída |
| [docs/](docs/) | [Roadmap](docs/roadmap.md) e [limites](docs/limitations.md) (em inglês), [computação](docs/04_compute.md) (em inglês) e [guia de estudo](docs/05_guia_estudo.md) |

## Dados e licenças

O código e a arte própria estão sob a [licença MIT](LICENSE). As notas de gramática (`grammar.toml`) estão sob CC BY-SA 4.0, como as fontes delas.

Os dados baixados não são versionados. O dicionário publicado inclui lemas do OpenWN-PT e é distribuído sob CC BY-SA. Parte dos objetos dos cenários vem do Fluent Emoji, da Microsoft (MIT); o resto da arte foi feito para este projeto. Detalhes no [NOTICE](NOTICE).
