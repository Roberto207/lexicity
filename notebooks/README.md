# Notebooks rodados no Kaggle

Cópias baixadas do Kaggle, com a saída de cada execução. São registro: o código de GPU que vale é `pilot/kaggle_body.py`, e o arquivo importado no Kaggle é montado por `lexicity generate export` ou `lexicity scenes`.

| Arquivo | O que fez |
|---|---|
| `1_piloto_qwen_vs_gemma.ipynb` | 100 frases por modelo, para escolher entre Qwen e Gemma |
| `2_teste_paralelismo.ipynb` | tempo com 4, 8, 16 e 32 pedidos simultâneos |
| `3_frases_parte1.ipynb`, `4_frases_parte2.ipynb` | as 4.032 frases A1 a B1 |
| `5_cenas_palavras.ipynb` | palavras das 21 cenas (versão 2, com o prompt corrigido) |
| `6_cenas_sentidos.ipynb` | sentido de cada palavra das cenas, escolhido numa lista do grafo |
| `7_frases_b2c2_teste.ipynb` | teste do prompt de frases em 100 sentidos B2 a C2 |
| `8_frases_parte3.ipynb`, `9_frases_parte4.ipynb` | as 7.263 frases de B2 a C2 e dos sentidos das cenas |
| `10_frases_parte5.ipynb` | frases das 106 palavras novas da Fase 2b |
