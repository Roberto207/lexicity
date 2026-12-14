# Caveats

Re-read before starting each phase.

## Scope and portfolio

- **The 3D city is the biggest scope risk.** Building the interface first is the classic way this kind of project dies. Do the graph, content and model first, with a 2D scene next. 3D only at the end.
- **Portfolio math.** Roberto's own strategy file (`estrategia_publicacao_portfolio.md`) says three strong projects beat twelve weak ones. This project was planned as a main build, not an extra. If `jurisprudente` resumes, two big builds in parallel will both move slowly. Decide an order (one first, the other after a milestone) rather than splitting time evenly.
- **A language app can read as a side project.** The mitigation is to make the story the graph plus the measured validation, not the app: for example "LLM-generated vocabulary checked against WordNet, with a measured hallucination rate".

## Prior art

- Similar tools exist: DIY-MKG-style multilingual knowledge-graph tools and several spaced-repetition vocabulary apps came up in search. This was seen only through search snippets and none were opened. The differentiators would be the scene-based interface, grammar coverage, the tutor agent and the measured validation. Check these tools properly before claiming novelty.

## Content quality

- **LLM-generated language content can be wrong**: invented translations, wrong grammar rules, unnatural example sentences. Every generated field must be validated against the graph or another source, and the error rate published. This reuses the Block 2 validation layer.
- Pre-generate and cache content instead of calling the LLM live, to control cost and keep results reproducible.
- Grammar rules (for example "a" vs "an") need a trusted source, not only LLM output.

## Compute

- The local machine has no NVIDIA GPU, so GPU work depends on free external quotas that were not checked on the providers' own pages. Figures came from third-party blogs and change often.
- Free sessions are not persistent and can stop mid-run. Save checkpoints and outputs often, and write jobs as scripts so they run the same on any provider.
- Free GPU capacity can be unavailable at peak times (Colab especially). Do not make a milestone depend on a specific session being available.
- SageMaker Studio Lab was reported deprecated. Do not plan around it.

## ML

- **Phase 3(a) is not verified feasible.** A tiny character-level transformer for inflection should fit on a free T4, but dataset size and training time were not tested. Run a small test job on Kaggle first.
- The transformer may lose to a plain rule baseline on regular languages. That is a valid, publishable result if measured honestly.
- Phase 3(b) is the fallback if (a) stalls. Phase 3(c), the GNN, is probably the hardest.
- Per Roberto's earlier feedback, existing ML vault files are not evidence he studied them. Treat the ML vault as a starting point and expect to study before implementing.

## What this project does not cover

- **Block 5, fine-tuning**, is left out of v1.
- **Coreference and relation-extraction theory** stays uncovered. It has no notes in the vault and this project does not need it.
- Block 4 is only partly covered (validation measurement and a CI gate). It is not a full RAGAS and golden-dataset harness.

## Process

- Free data sources (WordNet, CEFRLex, CEFR-annotated WordNet) were found by search and not yet inspected for licenses, coverage per language, or format. Check licenses before publishing derived data.
- Notes elsewhere in the vault still list `jurisprudente` as proposed. They were not edited in this session.
