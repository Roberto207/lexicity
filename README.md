# Lexicity

**English** | [Português](README.pt-BR.md)

An English-vocabulary platform for Brazilian learners, built on a **lexical knowledge graph**. The learner explores a city, enters a place and taps its objects to see each word with its meaning, CEFR level, translation and an example sentence.

**Live demo: <https://lexicity.vercel.app>** (interface in Portuguese; works offline after the first visit)

![The city map, with 21 places](docs/img/city.jpg)

![Scenes with clickable objects, a word card and a grammar note](docs/img/screens.jpg)

## The idea

A language model can write thousands of example sentences, but nobody knows which ones are wrong. Here the model never acts as the source of truth: published lexical data (WordNet, CEFR levels, OpenWN-PT) sits in a Neo4j graph, generated content is checked against it, and the error rates are measured and published, including the unfavourable ones.

## What is in it

| Part | Size |
|---|---|
| Word senses with a CEFR level | 10,644 |
| Senses with an example sentence shown in the app | 10,628 of the 11,609 that received one |
| Places | 21, each with at least 30 nouns and 30 verbs |
| Places with illustrated scenes | 3 (forest, kitchen, office): 9 scenes, 94 clickable objects |
| Grammar notes | 29, each with its sources |

## Study tab

Spaced repetition (Leitner boxes) over the places and CEFR levels you pick: new words show their card, reviews ask for the missing word in the sentence. Progress stays on the device; a random code syncs it across devices through one Vercel function and Upstash Redis, with no login. Sentence reports reach the same store and are reviewed by hand (`lexicity reports`). Details in [specs/ESTUDO.md](specs/ESTUDO.md) (in Portuguese).

## Architecture

```mermaid
flowchart LR
  A[WordNet 3.0<br>CEFR-Annotated WordNet<br>OpenWN-PT] -->|ingest| G[(Neo4j<br>lexical graph)]
  G -->|senses to illustrate| K[Open LLMs on a<br>free Kaggle GPU]
  K -->|sentences| V[Rule validator]
  V --> G
  G -->|every sentence| J[Two LLM judges]
  J -->|hide suspects| G
  G -->|export| W[Static web app<br>JSON + SVG]
  G --> C[CLI and Streamlit]
```

- **Meaning is attached to senses, not words.** `break` is A2 as "separate into pieces" and C2 as "make known a secret", so level, translation and sentence belong to the sense.
- **Generation runs in batch, before use.** The app never calls a model, so it costs nothing to serve. The only server code is the optional sync and report function.
- **The web app is plain HTML, CSS and JavaScript**, with no framework or build step. The map and scenes are SVG.

## Measured results

**Graph against vector search on structural questions** (50 anchors each, `all-MiniLM-L6-v2` embeddings). The answer key is WordNet's own edges, so the graph scores 100% by construction; the table shows how much of that structure embeddings recover.

| Question | Vector R-precision | Vector recall@20 |
|---|---|---|
| Hyponyms | 15.8% | 37.2% |
| Synonyms | 74.0% | 100.0% |
| Antonyms | 30.0% | 76.0% |

**Quality of the generated sentences**

| Check | Result |
|---|---|
| Rule validator | 99% approved, but it checks that the word is present, not that its sense is right |
| Reading of 100 B2-C2 sentences | 8 had a serious error, and the validator had approved all 8 |
| Two LLM judges, against 306 sentences already read | Catch 10 of the 16 serious errors and wrongly flag 15.4% of the good ones |
| Rewriting | 2,689 suspect sentences rewritten and judged again: 1,717 approved, 972 still hidden |
| Reading of 100 shown sentences after that, all levels | 3 had a serious error (95% interval: about 1% to 8.5%); fixed afterwards |

Both readings were done by Claude, not by a person, and they cover different levels, so 8 and 3 are not directly comparable. Reports are in [eval/](eval/), and the limits are discussed in [docs/limitations.md](docs/limitations.md).

## Run it

Needs Docker and Python 3.11+. No GPU.

```bash
cp .env.example .env              # then set NEO4J_PASSWORD
docker compose up -d              # Neo4j at http://localhost:7474
python -m venv .venv && .venv/bin/pip install -e ".[dev]"

.venv/bin/lexicity download       # source data, checked by MD5
.venv/bin/lexicity ingest         # about 1.5 min, idempotent
.venv/bin/lexicity grammar        # grammar notes
.venv/bin/lexicity word kitchen   # senses, level, relations, Portuguese
.venv/bin/lexicity hyponyms omw-en-04105893-n --depth 2 --max-level B1
.venv/bin/lexicity article hour   # an hour
.venv/bin/streamlit run app.py    # the same queries in a page
.venv/bin/pytest -q               # add -m "not slow" to skip the re-ingest test
```

The sentences and the place vocabulary are generated on a GPU and are not in the repository. Each command that needs one writes a self-contained Kaggle script, and a second command loads its output:

| Step | Commands |
|---|---|
| Vocabulary of each place | `scenes words`, `scenes senses`, `scenes load`, `scenes extra` |
| Example sentences | `generate export`, `generate load` |
| Judging and rewriting | `generate judge`, `generate mark`, `generate regen` |
| Reports | `stats`, `bench` (needs the `bench` extra), `generate report` |

With the place vocabulary and the sentences loaded, build and serve the web app (`export` stops if a scene uses a word that is not in the graph):

```bash
.venv/bin/lexicity export                # writes web/data/*.json
python3 -m http.server -d web            # http://localhost:8000
```

## Repository

| Path | Content |
|---|---|
| [lexicity/](lexicity/) | Python package: ingestion, queries, validator, generation, judges, export |
| [web/](web/) | The published app |
| [tests/](tests/) | Acceptance tests against a real Neo4j; CI rebuilds the graph from scratch on every push |
| [eval/](eval/) | Measured results |
| [specs/](specs/) | What each phase had to deliver and how it was verified (Portuguese) |
| [loops/](loops/) | Contracts and logs of the autonomous AI-agent work sessions (Portuguese) |
| [notebooks/](notebooks/README.md) | Every notebook that ran on Kaggle, with its output |
| [docs/](docs/) | [Roadmap](docs/roadmap.md), [limitations](docs/limitations.md), [compute](docs/04_compute.md) and a [study guide](docs/05_guia_estudo.md) (Portuguese) |

## Data and licences

The code and original art are under the [MIT licence](LICENSE). The grammar notes (`grammar.toml`) are under CC BY-SA 4.0, like their sources.

Downloaded data is not committed. The published dictionary includes OpenWN-PT lemmas and is distributed under CC BY-SA. Some scene objects are from Microsoft's Fluent Emoji (MIT); the remaining art was made for this project. Details in [NOTICE](NOTICE).
