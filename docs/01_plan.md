# Plan

Recommendation from the 2026-10-02 session: build a language-learning platform whose core is a **lexical knowledge graph**.

Since 2026-12-13 the vision, hypotheses and data sources live in `specs/BRAINSTORM.md`, and Phase 1 shipped as described in `specs/SHIPPED.md` (full spec in the `fase-1` git tag). This file keeps only the details of Phases 2 to 5 until each one gets its own spec.

## Fixed choices

- **Target language: English** for v1. WordNet, CEFRLex (EFLLex) and the CEFR-annotated WordNet are all English-first, so data is richest here. The "a" vs "an" example from the original idea fits.
- **Compute: external GPUs.** Generation and training run as scripts on Kaggle first, with Colab and Lightning AI as backups, and paid GPUs only if a free quota blocks a milestone. See `04_compute.md`. Everything else runs locally.

## Phases

Each phase must stand alone as a portfolio piece, so stopping at any point leaves something usable. Phase 1 (lexical graph) is in `specs/`.

### Phase 2: LLM-generated content, validated (about 2 weeks)
- Pre-generate scenes, example sentences and grammar notes with an open model (free GPU or local), cached in the database. No paid LLM API (decided 2026-12-14).
- Validate every generated translation, synonym and antonym against the graph. This reuses the anti-hallucination validation layer from the Block 2 project.
- Publish the measured hallucination rate in `eval/`. This partly closes Block 4.
- Add a grammar-question feature and compare vector RAG against graph RAG on it (a small `graphrag_vs_vector_bench`).

### Phase 3: One real ML model (2 to 3 weeks), choose one
- **(a) Tiny transformer for verb inflection.** Character-level model trained from scratch on a small morphology dataset. Ties to the "how verbs work in the language" idea. Compare against a rule baseline and an LLM. Preferred option.
- **(b) Word-difficulty / CEFR classifier.** Classic ML with embeddings, following the Alura workflow. Safer, less impressive. Use as a safety net if (a) stalls.
- **(c) Link prediction with a GNN** over the graph, predicting missing translations or synonyms. Most "graphs + NN", probably hardest.

Plan: do (a), keep (b) as fallback.

### Phase 4: Tutor agent
- Goal-directed loop (LangGraph) with tools: graph query, spaced-repetition scheduler, exercise generator, answer grader.
- Maintains a learner model and decides what to teach next.
- The "ask the LLM inside the app" feature lives here.

### Phase 5: City UI
- Clickable **2D** scene first (React with SVG or Canvas).
- 3D (three.js) only if everything else works.

## Cross-cutting

- Docker and CI/CD are learned by doing: `docker-compose` with Neo4j, GitHub Actions for tests, then an evaluation gate that fails the build when a metric drops.
- Git and GitHub from the start: public repo, README with problem, solution, trade-offs and measured results.

## Alternatives considered

- **`legal_knowledge_graph`:** load the existing 544 triples from `ner_triplas_pipeline` into Neo4j. Lowest risk and a direct continuation, but legal domain again, which Roberto wants to move away from.
- **ML-focused only:** a TextGCN document classifier or link prediction on a public knowledge graph. Good for learning, weak as a standalone portfolio story.
- **`jurisprudente`:** struck out, then being reconsidered. Undecided, see 00_context.md.
- Fine-tuning (Block 5) is deliberately left out of v1. It could be added later, for example LoRA-tuned exercise generation.

## Sources

- [CEFR-Annotated WordNet, arXiv 2510.18466](https://arxiv.org/html/2510.18466v2)
- [CEFRLex graded lexical resources](https://cental.uclouvain.be/cefrlex)
- [Understanding Graph Convolutional Networks for Text Classification, arXiv 2203.16060](https://arxiv.org/pdf/2203.16060)
- [gpt-from-scratch example repo](https://github.com/kevinpdev/gpt-from-scratch)
- [DIY-MKG and related language-learning tools (search result)](https://llm.dataforseo.com/wordup/)
