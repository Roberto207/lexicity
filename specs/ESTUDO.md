# Aba Estudo, sincronização e definições em português

**Estado:** em entrega (2026-12-27). Branch `estudo`, PR 6.

## Problema
O app servia como dicionário: a revisão era um embaralhamento sem agenda, o progresso ficava só no aparelho,
os reportes não chegavam a ninguém e as definições só existiam em inglês.

## O que foi feito
| Parte | Como |
|---|---|
| Revisão espaçada | Caixas de Leitner (1, 2, 4, 8, 16, 32 dias); erro volta à primeira; 10 palavras novas por dia |
| Lacuna | O export grava onde a palavra está na frase (`ex.gap`); a dica esconde a resposta |
| Baralho | Lugares e níveis escolhidos na própria aba |
| Sincronização | `web/api/sync.js` + Upstash Redis; código de 128 bits, sem login; o servidor guarda só o hash |
| Reportes | O app envia; `lexicity reports` baixa, a pessoa revisa, `--mark` esconde |
| Definições em PT | Gemma 4 12B no Kaggle; `lexicity definitions export/load` |

## Proteções (qualquer visitante chama a função)
30 pedidos de progresso e 10 reportes por minuto por IP, 5 códigos novos por IP por dia, 300 KB por progresso,
lista de reportes com teto de 1.000 (cheia, recusa o novo), progresso expira em 1 ano sem uso.
