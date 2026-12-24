# Lexicity (working name)

A language-learning platform built on a **lexical knowledge graph**. The user picks a target language and explores a city (2D first, 3D maybe later). Clicking a place shows the words for that context with translation, meaning, synonyms, antonyms, CEFR level and grammar notes. A tutor agent decides what to teach next, and the user can ask the LLM questions inside the app.

> Status: **Phase 1 (lexical graph) implemented** (2026-12-13): Neo4j graph with WordNet 3.0, per-sense CEFR levels and Portuguese translations, a CLI and a Streamlit page. Spec in `specs/`, measured coverage in [eval/fase1_cobertura.md](eval/fase1_cobertura.md). Phase 2 in progress: steps 1 and 2 done (graph vs vector benchmark, validator for generated content); generation is paused until an open model is chosen, see `specs/DESIGN.md` "Onde paramos". The name "Lexicity" is a placeholder and can be renamed.

## How to run (Phase 1)

Needs Docker and Python 3.11+. No GPU.

```bash
cp .env.example .env              # then set NEO4J_PASSWORD
docker compose up -d              # Neo4j at http://localhost:7474 (user neo4j)
python -m venv .venv && .venv/bin/pip install -e ".[dev]"

.venv/bin/lexicity download       # omw-en:1.4, omw-pt:1.4 and the Zenodo CEFR file (MD5 checked)
.venv/bin/lexicity ingest         # ~1.5 min, idempotent
.venv/bin/lexicity word kitchen   # senses, CEFR, synonyms, antonyms, hypernyms, Portuguese
.venv/bin/lexicity hyponyms omw-en-04105893-n --depth 2 --max-level B1   # words under "room" up to B1
.venv/bin/lexicity stats          # writes eval/fase1_cobertura.md
# Phase 2 benchmark (CPU embeddings, ~1.5 min):
# .venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu && .venv/bin/pip install -e ".[bench]"
.venv/bin/lexicity bench          # writes eval/fase2_grafo_vs_vetor.md
# Phase 2 example sentences: export runs on a Kaggle GPU (T4 x2, internet on), load validates the result
.venv/bin/lexicity generate export            # writes data/kaggle_generate.py
.venv/bin/lexicity generate load FILE.jsonl   # validates against the graph and stores every item
.venv/bin/lexicity scenes words                # scene vocabulary: Kaggle file that proposes words
.venv/bin/lexicity scenes senses WORDS.jsonl   # Kaggle file that picks each word's sense from the graph
.venv/bin/lexicity scenes load WORDS.jsonl SENSES.jsonl && .venv/bin/lexicity generate export --missing
.venv/bin/lexicity scene kitchen --max-level B1
.venv/bin/lexicity generate report            # status rates and the manual audit sample, in eval/
.venv/bin/streamlit run app.py    # the same two queries in a page
.venv/bin/pytest -q               # acceptance tests (add -m "not slow" to skip the re-ingest test)
```

Data licenses are in [NOTICE](NOTICE). No downloaded data is committed.

## Why this project exists

It was chosen to combine three paths Roberto wanted at once:

1. A NLP project that is different from the recent agent work, covering the unfinished NLP roadmap points (graphs first).
2. A machine learning project: train a model (a transformer or another NN) himself.
3. His own idea of a scene-based language-learning software.

Full context in [docs/00_context.md](docs/00_context.md).

## Documents

| File | What it holds |
|---|---|
| [specs/BRAINSTORM.md](specs/BRAINSTORM.md) | Vision of the whole project, hypotheses, risks, data measured on 2026-12-13 |
| [specs/SHIPPED.md](specs/SHIPPED.md) | Phase 1 as delivered: requirements R1-R12 and how each is tested, deviations, what moves to Phase 2. Full spec (DEFINE/DESIGN) in the `fase-1` tag |
| [eval/fase1_cobertura.md](eval/fase1_cobertura.md) | Phase 1 measured result: CEFR, translation, antonym and hypernym coverage |
| [docs/00_context.md](docs/00_context.md) | What Roberto wanted, where his NLP studies stopped, what already exists on this machine |
| [docs/01_plan.md](docs/01_plan.md) | Details of Phases 2 to 5 (until each gets a spec), alternatives considered |
| [docs/02_next_steps.md](docs/02_next_steps.md) | Saved to-do: `criar-estudo` for Neo4j and graphs, and the courses to take |
| [docs/03_caveats.md](docs/03_caveats.md) | Risks and honest limits, to re-read before each phase |
| [docs/04_compute.md](docs/04_compute.md) | External GPU plan: free options first, paid options listed, what actually needs a GPU |

## Conventions

- Every phase must offer a documented terminal run (separable steps) and a local interactive interface (Streamlit until the city UI exists), both reusing the same domain logic. This follows `~/dev/estudos/projetos_estudo/AGENTS.md`.
- Each phase must produce something that stands alone as a portfolio piece, with at least one measured result in `eval/`.

## Decisions already made

- **Target language for v1: English** (decided 2026-10-02). More languages can come later.
- **Compute: external GPUs, free first** (Kaggle, Colab, Lightning AI), with paid options as fallback. The local machine has no NVIDIA GPU. See [docs/04_compute.md](docs/04_compute.md).
- **No paid LLM API** (decided 2026-12-14). Generated content comes from an open model on a free GPU or locally.
- Generic Docker and CI/CD courses are skipped in favor of learning them inside this project (see the next-steps file for the one optional course).

## Status of `jurisprudente` (undecided)

Earlier on 2026-10-02 Roberto struck `jurisprudente` (the public RAG legal flagship) out of the journey. Later the same day he said he would **think about resuming it**. It is now **being reconsidered, with no decision yet**. Do not assume it is dropped or active. If both go ahead, see the portfolio-math caveat in [docs/03_caveats.md](docs/03_caveats.md). Notes in the vault (`obsidian/carreira/trilhas_estudo/projeto_flagship_jurisprudente.md`, the carreira-ia agent memory) still describe it as proposed.

## Still open

- Whether `jurisprudente` resumes, and if so how it shares time with this project.
- Whether the Kaggle, Colab and Lightning limits in `04_compute.md` still hold (they come from third-party blogs and were not checked on the providers' own pages).
