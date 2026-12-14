# Next steps (saved to-do)

Nothing here has been run yet. These were saved on 2026-10-02 so they can be picked up later.

**2026-12-13:** Roberto decided not to study graphs now. Phase 1 starts without the study folder or the courses, learning Neo4j while building it (shipped 2026-12-13, see `specs/SHIPPED.md`). Items 1 and 2 stay here as optional.

## 1. Run `criar-estudo` for Neo4j and graphs

Goal: a study folder in the Obsidian vault covering graph databases and knowledge graphs, before or alongside Phase 1. Block 3 currently has no study material at all.

Suggested flow, matching the existing roadmap convention (`buscar-fontes` first, then `criar-estudo`):

> `buscar-fontes` Tema="GraphRAG" Foco="Neo4j, knowledge graph RAG, GraphRAG Microsoft, multi-hop reasoning, RAG vetorial vs grafo"

Suggested focus for this project specifically: graph modeling for a lexicon (WordNet-style relations such as synonym, antonym, hypernym, translation), Cypher including multi-hop queries, idempotent ingestion with `MERGE`, and when graph retrieval beats vector retrieval.

Suggested sources, already listed in `trilha_nlp.md` (Block 3):
- Edge et al. (Microsoft, 2024), GraphRAG paper: https://arxiv.org/abs/2404.16130
- microsoft/graphrag repository: https://github.com/microsoft/graphrag
- Neo4j blog, "From legal documents to knowledge graphs": https://neo4j.com/blog/developer/from-legal-documents-to-knowledge-graphs/
- LangChain graph databases how-to (Neo4jGraph, natural language to Cypher): https://python.langchain.com/docs/how_to/#graph-databases
- pyvis for graph visualization: https://pyvis.readthedocs.io/

Notes when generating it:
- Follow the existing `criar-estudo` rules (inline source citations, define each term at first use, no forward references, manual flashcards tab).
- Coreference and relation-extraction theory is a separate known gap and is not covered by this folder.

## 2. Courses to take

Roberto asked to keep the courses on his list.

**Take (free):**
1. Neo4j GraphAcademy, Neo4j Fundamentals (nodes, relationships, properties, basic Cypher): https://graphacademy.neo4j.com/courses/neo4j-fundamentals/
2. Neo4j GraphAcademy, Cypher Fundamentals (MATCH/WHERE/RETURN, CREATE, MERGE, multi-hop queries): https://graphacademy.neo4j.com/courses/cypher-fundamentals/

Both have free certificates, which also suit the portfolio. Do them before Phase 1.

**Optional, one only:** a GitHub Actions course. Reason: Docker already appears in four of his projects and `clarus` already has a deploy workflow, so a generic Docker or CI/CD course is mostly redundant. The real gap is CI that runs tests plus an evaluation gate, which is built in this project.

**Skipped on purpose:** a generic Docker course and a generic CI/CD course.

## 3. Compute checks (new, from `04_compute.md`)

- Confirm current Kaggle, Colab and Lightning AI limits on the providers' own pages.
- Run a small test job on Kaggle (a tiny training loop, and an Ollama or vLLM session) before committing to it for Phases 2 and 3.
- Check Hugging Face Spaces for hosting the final demo.

## 4. Open questions

- Whether `jurisprudente` resumes (see README) and how it would share time with this project.

Answered on 2026-10-02: target language is English, and GPUs will be external (free first).
