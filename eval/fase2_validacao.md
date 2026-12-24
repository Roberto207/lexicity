# Fase 2: validação do conteúdo gerado

Gerado por `lexicity generate report`. 4032 frases, modelo `gemma-4-12b-q8`, revisão `fc034cfff751157913579611efad8462ac1be606`, prompt `e8b1da76fb8d`.

**Quem revisou:** as cenas, as palavras novas e as frases de B2 a C2 foram revisadas pelo Claude, não por uma pessoa. A leitura humana (Roberto) foi a do piloto e a conferência de 100 itens de A1 a B1.

## Frases A1 a B1: 4032

| Frase | Itens | % |
|---|---|---|
| `aprovado` | 4001 | 99.2% |
| `reprovado` | 31 | 0.8% |

| Motivo da reprovação | Itens | % |
|---|---|---|
| `sem_o_lema` | 31 | 0.8% |

| Tradução da palavra no grafo | Itens | % |
|---|---|---|
| `pt_ok` | 2604 | 64.6% |
| `pt_ausente_no_grafo` | 741 | 18.4% |
| `pt_divergente` | 687 | 17.0% |

| Tradução da palavra fora da frase | Itens | % |
|---|---|---|

Fração média de palavras acima do nível: 14.5%.

## Como ler

- `pt_divergente` não é erro comprovado: o português do grafo é incompleto.
- `pt_fora_da_frase` verdadeiro quase sempre é sinônimo; serve para achar incoerências, não para reprovar.
- A fração acima do nível superestima: o nível de cada palavra é o menor entre os sentidos dela.
- O validador não confere se a frase usa o sentido certo; isso só a leitura mostra.
- Frases repetidas: 170 textos servem a mais de um sentido (368 itens).

## Cenas: 21, com 1685 itens

| Status | Itens |
|---|---|
| `aprovado` | 909 |
| `sem_nivel` | 734 |
| `fora_da_cena` | 29 |
| `sem_sentido_na_cena` | 8 |
| `fora_do_lexico` | 5 |

## Palavras novas: 108

Sentidos com `source = llm`, que o WordNet não tem (`lexico_extra.jsonl`). O nível é estimado.

## Resultado da auditoria

Feita em 2026-12-23. O Claude leu os 100 itens sorteados (`fase2_auditoria.md`) e marcou 7 (`fase2_auditoria_claude.md`). Roberto anotou os primeiros da seção A, conferiu os 7 marcados e concluiu que **nenhum é erro grave**. É um desvio do R11, que pede auditoria manual de 50 itens: os demais não foram conferidos um a um por uma pessoa.

| Medida | Resultado |
|---|---|
| `pt_divergente` com a tradução realmente errada | 0 de 50; taxa corrigida próxima de 0% |
| Frases marcadas pelo Claude como sentido diferente da definição | 5 de 100 (A17, A41, B11, B19, B48), nenhuma grave para Roberto |

Com 0 erros em 50, a taxa real de tradução errada entre os divergentes pode ser de até cerca de 6% (intervalo de 95%), o que seria cerca de 1% do total. A divergência vem quase toda do PT do grafo, curto ou estranho (`unpack` só tem `sacar`; `confused`, `perplexo`).
