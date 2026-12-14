# DESIGN: Lexicity, Fase 1 (grafo léxico)

**Status:** aprovado em 2026-12-13
**Data:** 2026-12-13
**Implementa:** `DEFINE.md` (R1 a R12)

## O que já existe pronto (e é usado em vez de reescrito)

| Necessidade | Peça pronta | Como entra |
|---|---|---|
| Ler WordNet inglês e PT, sense keys, ILI, relações | Pacote `wn` 1.1.1 (MIT): `wn.download`, `Wordnet("omw-en:1.4")`, `sense.metadata()["identifier"]` (sense key), `synset.translate(lexicon="omw-pt:1.4")`, `sense.get_related("antonym")`, `synset.hypernyms()` | Chamado na ingestão. Todas essas chamadas foram rodadas em 2026-12-13 |
| CEFR por sentido | `data/wordnet_sensekey_cefr.tsv` do zip Zenodo 17395388 | Lido linha a linha; sem parser próprio |
| Escrita em lote no Neo4j | Driver `neo4j` 6.4.1: `Driver.execute_query(query, params, database_=...)` com `UNWIND $rows AS r MERGE ...` | Padrão de importação em lote da documentação do Neo4j |
| Banco | Imagem Docker oficial `neo4j` (Community) | `docker-compose.yml` só com porta, volume, senha e memória |
| Interface | Streamlit | Uma página, sem estado próprio |

Nenhuma implementação de referência WordNet→Neo4j foi lida em código: as encontradas (`redsk/neo_wordnet`, `wordnet2neo4j`) são antigas (Neo4j 2.x) e usam RDF ou WordNet bruto. O orçamento abaixo é **estimativa por escopo**, não medido contra referência.

## Modelo do grafo

```
(:Word {id:"en|kitchen|n", lemma, lang, pos})
   -[:HAS_SENSE]->
(:Sense {id:"omw-en-kitchen-03619890-n", lang, sense_key, cefr:["A1"]})
   -[:IN_SYNSET]->
(:Synset {id:"omw-en-03619890-n", ili, pos, definition})

(:Synset)-[:HYPERNYM]->(:Synset)
(:Sense)-[:ANTONYM]->(:Sense)
(:Ingest {run_id, at, git_sha, sources, counts})
```

Decisões:

- **Um só `Synset` por conceito, o inglês.** Os sentidos PT ligam no mesmo `Synset` inglês, casados pelo ILI. Assim, sinônimo e tradução viram a mesma consulta (`Word→Sense→Synset←Sense←Word`), só que filtrada por `lang`. O synset PT original não vira nó.
- **Sinônimo não é aresta:** é "outro sentido no mesmo synset". Uma aresta explícita duplicaria o que o modelo já expressa.
- **`cefr` é lista:** 3% dos sentidos têm dois ou três níveis no TSV. O filtro "nível ≤ L" usa o menor nível da lista.
- **Só `hypernym` e `antonym` na Fase 1.** `instance_hypernym`, merônimos e derivações ficam de fora até uma consulta precisar deles (provável na definição das cenas, Fase 2).
- **IDs em string única por nó** (`Word.id = lang|lemma|pos`). Assim a unicidade é uma constraint simples, sem depender de constraint composta.
- **Profundidade em R9** entra no texto da consulta como inteiro validado (1 a 5). O Cypher não aceita parâmetro no limite de caminho variável.

## Fluxo e arquivos

```
lexicity download  → baixa omw-en:1.4 e omw-pt:1.4 (wn) e o zip do Zenodo; confere MD5 (R5)
lexicity ingest    → constraints; synsets; sentidos+palavras EN; CEFR; PT por ILI; arestas; nó Ingest (R1-R4, R6)
lexicity word X    → R7/R8
lexicity hyponyms SYNSET --depth N --max-level L → R9
lexicity stats     → eval/fase1_cobertura.md (R11)
streamlit run app.py → R7 e R9 na mesma tela (R10)
```

| Arquivo | Responsabilidade | Linhas (estimativa) |
|---|---|---|
| `docker-compose.yml`, `.env.example` | Neo4j Community com volume, senha do `.env`, heap 1 GB e page cache 512 MB (a máquina tem 7,4 GB de RAM) | 25 |
| `pyproject.toml` | Dependências (`wn`, `neo4j`, `streamlit`, `pytest`) e o comando `lexicity` | 25 |
| `lexicity/ingest.py` | Download, conferência de MD5 e toda a escrita no banco em lotes de 5.000 | 170 |
| `lexicity/queries.py` | `word_info`, `hyponyms`, `stats`: as funções que o CLI e o Streamlit chamam | 90 |
| `lexicity/cli.py` | Subcomandos acima (argparse) | 60 |
| `app.py` | Página Streamlit | 60 |
| `tests/test_phase1.py` | R1 a R9 e R11 contra o Neo4j real, com as contagens e exemplos do `DEFINE.md` | 90 |
| `.github/workflows/ci.yml` | Neo4j como service container, cache do `~/.wn_data`, download, ingest, pytest (R12) | 35 |
| `NOTICE` | Atribuições: CC BY 4.0 (CEFR), licença WordNet 3.0, CC BY-SA (OpenWN-PT) | 15 |
| **Total** | | **~570** |

## Passos de implementação (cada um ≤ ~400 linhas de diff)

1. **Banco e ingestão** (~235 linhas): compose, pyproject, `ingest.py`, `NOTICE`. Verificação: contagens por rótulo no `cypher-shell`, segunda execução idêntica (R4) e MD5 errado abortando (R5).
2. **Consultas, CLI e testes** (~240 linhas): `queries.py`, `cli.py`, `tests/`. Verificação: `pytest` local passando os exemplos de `hot`, `kitchen` e `room`.
3. **Streamlit, CI e estatísticas** (~110 linhas mais o `eval/`): `app.py`, workflow, README atualizado. Verificação: CI verde no GitHub e `eval/fase1_cobertura.md` gerado.

## Os três pilares de produção

| Pilar | Como esta fase resolve | Débito consciente |
|---|---|---|
| Identidade | Nó `Ingest` com `run_id`, data, `git_sha`, versão de cada fonte e MD5 do Zenodo. Versões das fontes são fixas no código, nunca "a mais recente" | Nós não guardam qual execução os criou (o `MERGE` não reescreve isso). Basta um único `Ingest` vigente enquanto o banco é recriado do zero |
| Observabilidade | Ingestão registra contagem e duração por etapa; `stats` gera o relatório de cobertura; os testes travam as contagens esperadas, e uma mudança de fonte quebra o CI | Sem métrica de latência de consulta (não há requisito de desempenho na Fase 1) |
| Rastreabilidade | Cada campo vem de uma fonte única e nomeada (WordNet, Zenodo, OpenWN-PT), e o Streamlit mostra as fontes no rodapé. Sense keys sem par ficam listadas no relatório (R3) | Sem proveniência por campo no grafo. Entra na Fase 2, quando houver conteúdo gerado por LLM convivendo com dado aberto |

## Fora desta fase (e o que traria cada item de volta)

| Item | Entra quando |
|---|---|
| Frequência de palavras (EFLLex ou `wordfreq`) | O tutor (Fase 4) ou o classificador (Fase 3b) precisar ordenar palavras do mesmo nível |
| Cenas e merônimos | Spec da Fase 2, ao definir como uma cena se liga ao grafo |
| Prompts de geração e de validação (`/prompt-engineering`) | Spec da Fase 2. A Fase 1 não tem nenhuma chamada a LLM |
| Limpeza de lemas PT ruidosos | Validação da Fase 2 |
| Migração para Open English WordNet | Se faltar vocabulário recente. Exige converter as sense keys do WordNet 3.0 |
| Subconjunto de dados no CI | Se a ingestão completa passar de ~10 minutos no GitHub Actions |
| FastAPI | Quando a interface da cidade (Fase 5) precisar consumir o grafo por HTTP |

## Verificado em 2026-12-13

- `wn` 1.1.1 e `neo4j` 6.4.1 instalados num venv de rascunho; as chamadas da tabela inicial existem e rodaram.
- Zenodo 17395388 baixado; MD5 `e92707225747f54dc15f943e2d9a9685` confere com o publicado; formato `sense_key<TAB>nível`, 10.995 linhas.
- Casamento de sense keys: 10.642/10.644 com `omw-en:1.4`, 0 com `oewn:2024`.
- Cobertura PT por ILI, contagem de antônimos e hiperônimos, e o resultado de R9 para *room* (13 pares), calculados direto pelo `wn`.

## Não verificado

- Nada rodou contra um Neo4j: o daemon Docker não estava ativo nesta máquina. Tempo de ingestão, uso de memória com heap de 1 GB e duração do CI são desconhecidos.
- Tag exata da imagem Neo4j Community a fixar: escolher e testar no passo 1.
- Licença do `omw-pt:1.4` lida só do metadado do `wn` (CC BY-SA, sem versão). Conferir no repositório do OpenWN-PT antes de publicar qualquer dado derivado.
