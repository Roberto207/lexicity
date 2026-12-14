# SHIPPED: Lexicity, Fase 1 (grafo léxico)

**Entregue em:** 2026-12-13
**CI:** verde em https://github.com/Roberto207/lexicity/actions/runs/49188976865 (3min04s; 9 testes)
**Spec completa:** `DEFINE.md` (requisitos em EARS) e `DESIGN.md` (modelo, orçamento, pilares) estão na tag `fase-1`.
Para ler: `git show fase-1:specs/DEFINE.md` e `git show fase-1:specs/DESIGN.md`.

## Problema

O Lexicity precisava de uma base de conteúdo antes de qualquer cena, LLM ou tutor: palavras inglesas com sentido, nível CEFR, relações e tradução PT, consultáveis por relação e não por texto.

## Solução implementada

Um grafo Neo4j carregado a partir de três fontes abertas de versão fixa, com consultas expostas por CLI e por uma página Streamlit:

```
(:Word)-[:HAS_SENSE]->(:Sense {sense_key, cefr})-[:IN_SYNSET]->(:Synset {definition})
(:Synset)-[:HYPERNYM]->(:Synset)      (:Sense)-[:ANTONYM]->(:Sense)
```

Inglês e português ligam no mesmo `Synset`, casados pelo ILI. Por isso, sinônimo e tradução são a mesma consulta filtrada por idioma.

| Fonte | Versão | Licença |
|---|---|---|
| WordNet 3.0 via OMW | `omw-en:1.4` | WordNet 3.0 |
| CEFR por sentido (Kikuchi et al., LREC 2026) | Zenodo 17395388, MD5 `e92707225747f54dc15f943e2d9a9685` | CC BY 4.0 |
| OpenWN-PT | `omw-pt:1.4` | CC BY-SA |

## Onde está implementado

| Arquivo | Responsabilidade |
|---|---|
| `lexicity/ingest.py` | Download, conferência do MD5, carga idempotente em lotes, registro `Ingest` |
| `lexicity/queries.py` | `word_info`, `hyponyms`, `stats`, `write_report` |
| `lexicity/cli.py` | `lexicity download / ingest / word / hyponyms / stats` |
| `app.py` | Página Streamlit com as mesmas duas consultas |
| `tests/test_phase1.py` | Testes de aceite contra o Neo4j real |
| `.github/workflows/ci.yml` | Neo4j como service container, ingestão completa, pytest |

Total: ~570 linhas, igual ao orçamento do DESIGN.

## Comportamento (requisitos e como cada um é verificado)

| Req. | O que garante | Verificação |
|---|---|---|
| R1 | Carrega EN inteiro e PT casado por ILI: 117.659 synsets; 206.978 + 74.012 sentidos; 156.584 + 54.932 palavras | `test_r1_counts` |
| R2 | Níveis CEFR do TSV gravados em 10.642 chaves (10.644 sentidos) | `test_r2_cefr_on_senses` |
| R3 | Chaves sem par não viram sentido e ficam registradas (`earth%1:17:02::`, `sun%1:17:02::`) | `test_r3_r6_ingest_record` |
| R4 | Segunda ingestão termina com as mesmas contagens | `test_r4_ingest_is_idempotent` (lento) |
| R5 | MD5 diferente aborta sem ingerir, com código de saída 1 | `test_r5_bad_md5_aborts` |
| R6 | Nó `Ingest` com `run_id`, data, `git_sha`, fontes e contagens | `test_r3_r6_ingest_record` |
| R7 | Lema → sentidos com classe, definição, CEFR, sinônimos, antônimos, hiperônimos e PT | `test_r7_word_info` (`hot`, `kitchen`) |
| R8 | Sentido sem rótulo aparece como "sem nível", nunca inferido | `test_r8_no_level_is_not_inferred` |
| R9 | Hipônimos até a profundidade N com nível ≤ L; *room*, N = 2, L = B1 devolve 13 sentidos | `test_r9_hyponyms_of_room` |
| R10 | R7 e R9 no CLI e no Streamlit, pelas mesmas funções | `AppTest` do Streamlit, rodado manualmente |
| R11 | `eval/fase1_cobertura.md` com a cobertura medida | `test_r11_report` |
| R12 | CI sobe Neo4j, ingere e testa a cada push | Execução linkada no topo |

## Resultado medido (`eval/fase1_cobertura.md`)

Dos 10.644 sentidos com nível CEFR: 77,8% têm tradução PT, 69,2% têm hiperônimo e só 13,7% têm antônimo. No WordNet, antônimo é quase só de adjetivo e advérbio.

## Desvios da spec aprovada

- **R2:** o número esperado era 10.642 sentidos; o certo é 10.642 chaves, que dão 10.644 sentidos. `Earth`/`earth` e `Sun`/`sun` são sentidos distintos com a mesma chave minúscula do WordNet 3.0. Corrigido na spec antes da tag; o comportamento exigido não mudou.
- **Hiperônimos:** a ingestão usa `get_related("hypernym")` e não `hypernyms()` do `wn`, que também percorre `instance_hypernym`. O exemplo de R9 foi recalculado e continua com 13 sentidos.
- **`cli.py`:** foi adiantado do passo 2 para o passo 1, para que a ingestão pudesse ser verificada.

## Mudanças após a entrega

- **2026-12-14, formas flexionadas:** `word` aceita formas flexionadas (`went` → `go`, `mice` → `mouse`, `better` → `better`, `good`, `well`). Formas regulares saem das regras do Morphy (`wn.morphy`, sem wordnet, instantâneo), e o grafo descarta candidatos que não existem. As irregulares vêm da nova propriedade `Word.forms`, gravada na ingestão a partir de `word.forms()` do `omw-en:1.4` (3.254 palavras, 4.677 formas). Teste: `test_inflected_forms_find_their_lemmas`.

## O que NÃO mudou (fora da Fase 1)

Nenhuma chamada a LLM, cena, tutor, interface da cidade, frequência de palavras ou FastAPI. Os lemas PT ruidosos (`quartodebanho`, `Classe escolar`) continuam como vieram da fonte.

## Passa para a Fase 2

- Limpar ou marcar os lemas PT ruidosos na camada de validação.
- Escrever os prompts de geração (frases, notas de gramática, cenas) e de validação com `/prompt-engineering`, testando contra o grafo.
- Decidir como uma cena se liga ao grafo; os merônimos do WordNet são candidatos (pergunta 2 do `BRAINSTORM.md`).
- Proveniência por campo no grafo, quando conteúdo gerado por LLM conviver com dado aberto (débito registrado no DESIGN).

## Verificação

```bash
docker compose up -d && .venv/bin/lexicity download && .venv/bin/lexicity ingest
.venv/bin/pytest -q
```
