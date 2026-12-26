# Correção das frases com sentido errado

**Status:** entregue em 2026-12-26 | **Loop:** [loop_correcao_frases.md](../loops/loop_correcao_frases.md)

## Problema

Na leitura de 100 frases de B2 a C2, 8 tinham erro sério (sentido, tradução da palavra ou inglês), e o validador aprovou as 8: ele só confere se a palavra aparece. A marca `pt_fora_da_frase` aponta 3 das 8.

## Solução

1. **Juiz** (`lexicity generate judge`, `lexicity/judge.py`): dois LLMs abertos, Qwen 3.5 9B e Gemma 4 12B, leem cada frase e escolhem que sentido ela usa, numa lista embaralhada de até 12 sentidos da palavra. O pedido não diz qual era o pretendido. Eles também respondem se a tradução da palavra, a da frase e o inglês estão certos.
2. **Calibração:** `eval/frases_lidas.tsv` tem 306 frases já lidas, 16 com erro sério. Elas estão no lote, então os juízes são medidos no mesmo resultado. Nenhum exemplo do prompt vem dessas frases.
3. **Regeneração** só das suspeitas, com os outros sentidos da palavra no pedido como "não use estes", e novo julgamento. A que falhar de novo recebe status `suspeito` e some da consulta e do app, sem ser apagada.
4. **Correções à mão** em `correcoes_frases.jsonl`, reaplicadas a cada carga.
5. **Validador:** aceita objeto no meio do verbo composto (`put his mistake down to`), outro possessivo (`off the top of my head`) e lema com número (`F1 score`).

## Regra de suspeita

**Nenhuma regra passou** na calibração de 2026-12-24 (meta: ao menos 12 de 16 sérios e no máximo 20% das boas). Sinais medidos: o sentido pretendido não está em `fits`, ou `word_pt_ok`, `pt_ok` ou `english_ok` é falso. `best` é a versão mais rígida: o sentido pretendido não foi o escolhido como melhor.

| Regra | Sérios (16) | Boas marcadas (280) | Lote marcado (11.433) |
|---|---|---|---|
| `fits` ou avisos, Qwen | 7 | 6,8% | 10,8% |
| `fits` ou avisos, Gemma | 5 | 2,9% | 6,5% |
| `fits` ou avisos, qualquer um | 7 | 8,6% | 13,4% |
| `best` ou avisos, Qwen | 9 | 16,4% | 25,6% |
| `best` ou avisos, Gemma | 8 | 15,7% | 23,6% |
| `best` ou avisos, qualquer um | 9 | 20,4% | 30,5% |
| `best` ou avisos, ambos | 8 | 11,8% | 18,7% |

"Avisos" são `word_pt_ok`, `pt_ok` ou `english_ok` falsos. Sete erros não recebem nenhum sinal dos dois juízes: `appreciate`, `monitor`, `bathe`, `concierge`, `embrace`, `provided that` e `when pigs fly`.

**Único que atingiu a meta: Sonnet 5.6**, em subagente, vendo o sentido pretendido e conferindo sentido, classe, tradução da palavra, tradução da frase e inglês. Leu as mesmas 306 frases sem ver os rótulos:

| Regra | Sérios (16) | Boas marcadas (280) |
|---|---|---|
| só `serio` | 10 | 4,6% |
| `serio` ou `leve` | 15 | 14,3% |

O único que escapou foi `monitor`. Parte das 13 boas que ele chamou de `serio` parece erro real que a primeira leitura deixou passar (`contact lenses`, `underneath`, `inconsiderado`), então a taxa de 8% pode estar subestimada.

**Modelos maiores no Kaggle** (para não gastar o plano), com pedido parecido com o do Sonnet, em 305 frases distintas (279 boas), marcando qualquer aviso:

| Juiz | Sérios (16) | Boas marcadas | Tempo no teste |
|---|---|---|---|
| Qwen 3.6 35B | 9 | 15,8% | 317 s |
| Gemma 4 26B | 8 | 9,7% | cerca de 1,7 s por frase |
| qualquer um dos dois (**adotada**) | 10 | 19,0% | - |

Juntar também os juízes da rodada 1 chega no máximo a 11, já acima de 20% das boas.

## Resultado (2026-12-26)

Segunda rodada, com regra mais tolerante: some a frase com algum aviso além de `sense_ok`, ou com `sense_ok` falso nos dois juízes.

| Frases reescritas | Itens |
|---|---|
| aprovadas | 1.717 |
| suspeitas de novo | 931 |
| reprovadas pelo validador | 41 |

Na leitura final de 100 frases visíveis, 3 tinham erro sério ([fase2_leitura_final.md](../eval/fase2_leitura_final.md)).

## Limites

- São 16 erros conhecidos: pegar 12 de 16 deixa a taxa real de detecção entre cerca de 48% e 93% (intervalo de 95%). A leitura final de 100 frases é a medida que vale.
- O Gemma julga frases que ele mesmo escreveu e pode repetir o próprio engano; por isso o segundo juiz.
- Os rótulos são de leitura do Claude, não de uma pessoa.
