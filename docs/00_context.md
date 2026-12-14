# Context: what Roberto wanted and where things stand

Written 2026-10-02 from a planning session. Facts below were checked against files on this machine unless marked otherwise.

## The request

Roberto wanted to choose a new study/portfolio project. His NLP studies stopped at **graphs** (confirmed). He also considered two quick courses, CI/CD and Docker, noting they can be practiced in almost every project. Three paths, possibly combined:

1. **NLP project, different from recent work.** He has been building a lot of agents, but none feel much like a real AI agent. He wanted an NLP project covering the unfinished points of his NLP plan (like graphs).
2. **Machine learning.** He likes ML but has not studied the area formally. He wanted a related project, good for the portfolio, possibly bringing NLP and ML together, and mentioned wanting to train a transformer or another type of neural network.
3. **A language-learning software for himself.** Core idea: pick a target language and be in a 3D or 2D space like a city, clicking places to see words for that context with translation, meaning, synonyms, antonyms and other scientifically useful things. LLMs (local, or Claude) pre-generate these fields and generate phrases. Buttons like "generate a phrase with these words". Grammatical definitions (how verbs work in that language, when to use "a" vs "an" in English). An LLM he can ask inside the app. Possibly uniting graphs, NN, agents, NLP concepts, Docker, git and GitHub.

## Where the NLP roadmap stands

Source: `~/obsidian/carreira/trilhas_estudo/roadmap_nlp.md` and `projetos_portfolio_nlp.md`.

| Block | Topic | Status |
|---|---|---|
| 0 | Representation fundamentals | Done. Projects `text_preprocessing_pipeline`, `nlp_representation_from_scratch` |
| 1 | Classical NLP, topic modeling | Done. `legal_topic_explorer`; parsing folded into `ner_triplas_pipeline/structure/` |
| 2 | NER and relation extraction | Practical criteria done (F1 micro 0.69 spaCy vs 0.05 LLM few-shot; 544 triples, 69.5% accepted by validation). Coreference not implemented (no PT-BR support in `coreferee`); coreference and relation-extraction theory has no notes in the vault |
| **3** | **GraphDB + GraphRAG** | **Pending. This is where he stopped.** Nothing for Neo4j or Cypher exists on disk. Only `obsidian/nlp/rag/tecnicas_modernas/GraphRAG.md` (RAG-level theory) |
| 4 | Evaluation and CI gating (RAGAS, golden dataset) | Pending |
| 5 | Fine-tuning review | Pending |

The three finished projects live in `~/dev/estudos/projetos_estudo/`.

## What already exists on this machine

- **Docker:** `agente_jusbrasil`, `clarus` (compose), `agente_questoes_enem` (compose), the Alura classification API.
- **CI:** `~/dev/clarus/.github/workflows/deploy-oracle.yml`. No test or evaluation gate anywhere yet.
- **ML material:** the `~/obsidian/machine_learning/` vault (fundamentals, deep nets, LLMs, fine-tuning), plus transcripts of micrograd, makemore, nanoGPT, and the attention and LoRA papers. Per his earlier feedback, file existence is not proof he studied it. The Alura bank-classification notebooks and a deployed model API show hands-on classical ML.
- **Agents:** `agente_estudos`, `agente_questoes_enem`, `agente_jusbrasil`, Clarus/Synthera. His hard-skills file names LangGraph as the next step.
- **Convention:** `~/dev/estudos/projetos_estudo/AGENTS.md` asks for a terminal run plus a local interactive interface (Streamlit preferred) sharing the same domain logic.

## `jurisprudente`: dropped, then reconsidered

`jurisprudente` (public RAG legal flagship over JurisTCU) was never started. Roberto struck it out of the journey on 2026-10-02, then said later that day he would **think about resuming it**. Status: undecided.

## Decisions added later on 2026-10-02

- Target language for v1: **English**.
- Compute: **external GPUs, free first**, paid listed as fallback. Local machine has no NVIDIA GPU (Intel iGPU, 7.4 GB RAM, 12 threads). See `04_compute.md`.
