## Resultado da auditoria

Feita em 2026-12-23. O Claude leu os 100 itens sorteados (`fase2_auditoria.md`) e marcou 7 (`fase2_auditoria_claude.md`). Roberto anotou os primeiros da seção A, conferiu os 7 marcados e concluiu que **nenhum é erro grave**. É um desvio do R11, que pede auditoria manual de 50 itens: os demais não foram conferidos um a um por uma pessoa.

| Medida | Resultado |
|---|---|
| `pt_divergente` com a tradução realmente errada | 0 de 50; taxa corrigida próxima de 0% |
| Frases marcadas pelo Claude como sentido diferente da definição | 5 de 100 (A17, A41, B11, B19, B48), nenhuma grave para Roberto |

Com 0 erros em 50, a taxa real de tradução errada entre os divergentes pode ser de até cerca de 6% (intervalo de 95%), o que seria cerca de 1% do total. A divergência vem quase toda do PT do grafo, curto ou estranho (`unpack` só tem `sacar`; `confused`, `perplexo`).
