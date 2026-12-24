# Correção das frases com sentido errado

**Status:** em construção | **Loop:** [loop_correcao_frases.md](../loops/loop_correcao_frases.md)

## Problema

Na leitura de 100 frases de B2 a C2, 8 tinham erro sério (sentido, tradução da palavra ou inglês), e o validador aprovou as 8: ele só confere se a palavra aparece. A marca `pt_fora_da_frase` aponta 3 das 8.

## Solução

1. **Juiz** (`lexicity generate judge`, `lexicity/judge.py`): dois LLMs abertos, Qwen 3.5 9B e Gemma 4 12B, leem cada frase e escolhem que sentido ela usa, numa lista embaralhada de até 12 sentidos da palavra. O pedido não diz qual era o pretendido. Eles também respondem se a tradução da palavra, a da frase e o inglês estão certos.
2. **Calibração:** `eval/frases_lidas.tsv` tem 306 frases já lidas, 16 com erro sério. Elas estão no lote, então os juízes são medidos no mesmo resultado. Nenhum exemplo do prompt vem dessas frases.
3. **Regeneração** só das suspeitas, com os outros sentidos da palavra no pedido como "não use estes", e novo julgamento. A que falhar de novo recebe status `suspeito` e some da consulta e do app, sem ser apagada.
4. **Correções à mão** em `correcoes_frases.jsonl`, reaplicadas a cada carga.
5. **Validador:** aceita objeto no meio do verbo composto (`put his mistake down to`), outro possessivo (`off the top of my head`) e lema com número (`F1 score`).

## Regra de suspeita

A definir com a calibração. Ponto de partida: o sentido pretendido não está em `fits`, ou `word_pt_ok`, `pt_ok` ou `english_ok` é falso. Combinações a comparar: cada juiz sozinho, os dois (qualquer um marca) e os dois (ambos marcam).

## Limites

- São 16 erros conhecidos: pegar 12 de 16 deixa a taxa real de detecção entre cerca de 48% e 93% (intervalo de 95%). A leitura final de 100 frases é a medida que vale.
- O Gemma julga frases que ele mesmo escreveu e pode repetir o próprio engano; por isso o segundo juiz.
- Os rótulos são de leitura do Claude, não de uma pessoa.
