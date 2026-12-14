# DESIGN: Lexicity, Fase 2

**Status:** passos 1 e 2 entregues; passo 3 (geração) parado, ver "Onde paramos"
**Data:** 2026-12-14
**Implementa:** `DEFINE.md` (Fase 2, R1 a R12)

## O que já existe pronto

| Necessidade | Peça pronta | Como entra |
|---|---|---|
| Lematizar formas na validação de frases | `queries.lemmas()` (Fase 1, Morphy + `Word.forms`) | Chamada direta |
| Embeddings locais, sem GPU | `sentence-transformers` com `all-MiniLM-L6-v2` (384 dimensões) | Grupo opcional `[bench]`; 10.644 vetores cabem em memória, cosseno com numpy |
| Geração | Modelo aberto em GPU gratuita (Kaggle, Colab) ou local. **Sem API paga** (decisão de Roberto, 2026-12-14) | Modelo e ambiente a escolher no passo 3 |
| JSON garantido | Decodificação restrita por JSON schema no servidor do modelo aberto (a pesquisar com `/basico-bem-feito`) | Um schema por tipo de item |

## Modelo do grafo (acréscimos)

```
(:Scene {id, name, anchor})-[:HAS_ITEM {status, model, prompt_version, run_id, at}]->(:Sense)
(:Example {id, text, pt, status, motivo, acima_do_nivel, model, prompt_version, run_id, at})-[:ILLUSTRATES]->(:Sense)
```

Item reprovado continua no grafo com `status` e `motivo` (é o dado da taxa de R11), mas as consultas filtram `status = 'aprovado'` (R12).

## Fluxo

```
lexicity bench            → eval/fase2_grafo_vs_vetor.md (R3, R4)           sem LLM
lexicity generate scenes  → lote de propostas por cena → validação → grafo   LLM
lexicity generate examples→ lote de frases A1-B1       → validação → grafo   LLM
lexicity stats2           → eval/fase2_validacao.md (R11)
```

Validação (`validate.py`), pura e testável sem LLM:

| Item | Checagem | Status |
|---|---|---|
| Palavra de cena `{lemma, pos, gloss}` | `lemmas()` acha o lema? O LLM escolhe o sentido numa lista vinda do grafo (prompt com os sentidos candidatos e suas definições), e o índice é conferido | `aprovado`, `fora_do_lexico`, `sentido_invalido`, `sem_nivel` |
| Frase `{text, pt}` | Contém o lema ou forma flexionada (tokens → `lemmas()`); até 20 palavras; fração de palavras acima do nível | `aprovado` ou `reprovado` com motivo |
| Tradução PT da palavra | Está nos lemas PT normalizados do synset? | `pt_divergente` (marcação, não reprova) |

O sentido é escolhido pelo LLM numa lista fechada do grafo (grounding), em vez de o LLM inventar um ID de sentido: a validação fica determinística.

## Benchmark grafo vs vetor

- **Âncoras:** semente 42, 50 por tipo, entre os sentidos com CEFR que têm resposta no grafo (≥ 3 hipônimos com CEFR até profundidade 2; ≥ 1 sinônimo com CEFR; ≥ 1 antônimo com CEFR).
- **Consulta vetorial:** "kinds of {lemma}: {definição}", "words that mean the same as {lemma}: {definição}" e "opposite of {lemma}: {definição}", top-k com k = tamanho do gabarito, excluindo o próprio sentido.
- **Gabarito:** as arestas do WordNet. O grafo acerta 100% por construção, e o relatório diz isso. O número que interessa é o quanto a busca vetorial perde em pergunta estrutural, que é a pergunta H1.

## Arquivos e orçamento (estimativa por escopo)

| Arquivo | Responsabilidade | Linhas |
|---|---|---|
| `lexicity/queries.py` | `clean_pt` (R1) aplicada em `word_info` e `hyponyms` | +20 |
| `lexicity/bench.py` | Âncoras, consulta por grafo e por vetor, métricas, relatório | 120 |
| `lexicity/validate.py` | Funções de validação de R5 a R8 | 100 |
| `scenes.toml` | 10 cenas com synset âncora | 40 |
| `lexicity/generate.py` | Prompts, lotes, structured outputs, gravação com proveniência | 160 |
| `lexicity/cli.py` | Subcomandos `bench`, `generate`, `stats2` | +30 |
| `tests/test_phase2.py` | R1, R2, R5 a R8 com itens de exemplo fixos; R12 | 120 |
| **Total** | | **~590** |

## Passos

1. **PT normalizado e benchmark** (sem LLM, ~170 linhas).
2. **Validador e cenas** (sem LLM, ~260 linhas), testado com itens escritos à mão, incluindo casos que devem reprovar.
3. **Geração** (LLM, ~190 linhas): prompts testados com `/prompt-engineering` em uma amostra pequena; depois o lote no modelo escolhido; relatório R11 com auditoria manual.

## Onde paramos (2026-12-14)

| Passo | Estado | Onde |
|---|---|---|
| 1. PT normalizado e benchmark | Entregue, CI verde | commit `3b20896`, `eval/fase2_grafo_vs_vetor.md` |
| 2. Validador e cenas | Entregue, CI verde | commit `88588c6`, `lexicity/validate.py`, `scenes.toml` |
| 3. Geração (R9 a R12) | **Parado**: falta escolher o modelo aberto e onde ele roda | nada escrito ainda |

**Decisão (Roberto, 2026-12-14): não usaremos API paga de LLM.** A geração roda em modelo aberto. O que já se sabe para escolher:

- Máquina local: sem GPU NVIDIA, cerca de 2 GB de RAM livres com o Neo4j no ar, sem Ollama instalado. Modelo local só pequeno e lento.
- GPU gratuita: Kaggle primeiro, Colab e Lightning AI como reserva (`docs/04_compute.md`; limites ainda não conferidos nas páginas oficiais). Exige a conta do Roberto.
- O validador não depende do modelo: o lote gerado volta como JSON e passa por `validate.py` localmente, contra o grafo.

Resultado já medido no passo 1: a busca vetorial perde nas perguntas de relação (hipônimos: R-precision 15,8%; antônimos: 30,0%) e quase empata em sinônimos (74,0%), número inflado porque sinônimos compartilham a mesma definição no corpus.

Para retomar: escolher modelo e ambiente; rodar `/basico-bem-feito` (modo `antes`) para o servidor com decodificação restrita; testar os prompts com `/prompt-engineering` numa amostra; então o lote. Antes de tudo, `pytest -m "not slow"` confirma que o grafo e o validador seguem de pé.

## Pilares de produção

| Pilar | Como |
|---|---|
| Identidade | Cada item gerado carrega modelo, versão do prompt (hash do texto do prompt), `run_id` e data |
| Observabilidade | `eval/fase2_validacao.md` por status e motivo; tokens e tempo de GPU do lote registrados no relatório |
| Rastreabilidade | Item ligado ao sentido do grafo que o validou; reprovado guarda o motivo; o prompt exato fica versionado no código |

## Fora desta fase

| Item | Entra quando |
|---|---|
| Notas de gramática e palavras funcionais (`a`/`an`, preposições) | Fase 2b, depois de R11 medido |
| Frases para B2 a C2 (6.612 sentidos) | Se a taxa de aprovação de A1-B1 for boa e a cota gratuita de GPU couber |
| Embeddings no Neo4j (índice vetorial nativo) | Se o tutor (Fase 4) precisar de busca semântica em produção |
