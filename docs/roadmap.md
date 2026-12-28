# Roadmap

Each phase produces something usable on its own, with at least one measured result in [eval/](../eval/).

| Phase | Content | State |
|---|---|---|
| 1 | Lexical graph in Neo4j: WordNet, CEFR levels, Portuguese ([spec](../specs/SHIPPED.md)) | Delivered 2026-12-13 |
| 2 | Generated sentences and place vocabulary, validated against the graph ([spec](../specs/DEFINE.md)) | Delivered 2026-12-23 |
| 2b | Grammar notes, `a`/`an` by sound, words WordNet lacks ([spec](../specs/FASE_2B.md)) | Delivered 2026-12-23 |
| 2c | Two LLM judges look for sentences that use the wrong sense ([spec](../specs/CORRECAO_FRASES.md)) | Delivered 2026-12-26 |
| 5b | Study tab: spaced repetition, gap exercises, sync and definitions in Portuguese ([spec](../specs/ESTUDO.md)) | Delivered (2026-12-27) |
| 3 | One trained model | Not started |
| 4 | Tutor agent | Not started |
| 5 | City interface ([spec](../specs/MAPA_V2.md)) | City and 3 illustrated places published; 18 places still open as a word list |

The interface was brought forward so that it could be tested on a phone while the sentences were corrected.

## Phase 3: one trained model

Preferred option: a small character-level transformer for verb inflection, trained from scratch and compared with a rule baseline and an LLM. A CEFR-level classifier is the fallback. Link prediction with a graph neural network is the most ambitious alternative.

## Phase 4: tutor agent

A goal-directed loop with tools (graph query, spaced repetition, exercise generator, answer grader) that keeps a learner model and decides what to teach next. Open question: it needs a model answering live, with no paid API and no local GPU. Spaced repetition and gap exercises, which do not depend on that answer, are in the Study tab.

## Decisions

| Decision | Reason |
|---|---|
| English only in v1 | WordNet and the CEFR data are richest in English |
| WordNet 3.0 (`omw-en:1.4`) rather than a newer edition | It matches 10,642 of the 10,644 sense keys in the CEFR file; `oewn:2024` matches none without conversion |
| No paid LLM API | Open models on a free GPU are enough for batch generation |
| Static web app | Content is generated beforehand, so there is nothing to compute per visit |
| 2D city | 3D adds cost without improving the vocabulary content |
