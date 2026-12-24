# Fase 2b: gramática e palavras que faltam

**Status:** entregue em 2026-12-23 | **Critérios:** C9 a C14 de [loop_fase2b.md](../loops/loop_fase2b.md)

## Problema

O WordNet só tem substantivo, verbo, adjetivo e advérbio. Medido no grafo em 2026-12-23:

- `an`, `the`, `of`, `to`, `for`, `from`, `with`, `since`, `until`, `because`, `although` e `whereas` não existem; `a`, `in`, `on` e `at` só existem em outros sentidos (letra do alfabeto, "em funcionamento").
- Os 2.829 verbos compostos existem, mas nenhum tem nível CEFR, então não recebem frase.
- De 175 conectivos, phrasal verbs, expressões e palavras recentes que listei, 92 não existem.

## O que muda

1. **Notas de gramática** em `grammar.toml`, carregadas por `lexicity grammar`: `(:GrammarNote {id, title, level_est, rule, right, wrong, why, sources})-[:ABOUT]->(:FunctionWord {lemma})`. Rótulo próprio, e não `Word`, para não mudar a busca de lemas que valida as frases.
2. **`lexicity word in`** e a página do app mostram também as notas ligadas à palavra.
3. **`lexicity article hour`** escolhe `a` ou `an` pelo primeiro fonema no CMUdict. Palavra com duas pronúncias (`herb`) devolve as duas formas. Palavra fora do dicionário é declarada desconhecida, sem adivinhar pela letra.
4. **Palavras novas** em `lexico_extra.jsonl`, com três classes a mais: conjunção (`c`), preposição (`p`) e advérbio (`r`). Cada entrada tem definição, até 3 traduções e nível estimado (`cefr_est`); expressões entram na classe em que funcionam na frase (`bite the bullet` é verbo). O hiperônimo continua obrigatório só para substantivo e verbo, porque as outras classes não têm hierarquia no WordNet. Artigos e preposições simples (`the`, `of`, `to`) ficam só nas notas: não viram `Word`.
5. **Frases** para as palavras novas: `generate export --missing` passa a incluir `source = 'llm'`. Sem frase, a palavra apareceria no app só com definição.
6. **Fora:** dar nível e frase aos 2.829 verbos compostos que já existem. Precisa de uma lista de frequência; fica como sugestão.

## Fontes

| Conteúdo | Fonte | Licença | Uso |
|---|---|---|---|
| `a`/`an`, `the`, sem artigo | Wikipédia, [English articles](https://en.wikipedia.org/w/index.php?title=English_articles&oldid=1392598557), revisão 1392598557 | CC BY-SA 4.0 | Regra reescrita em português; exemplos próprios |
| Preposições | Wiktionary, a entrada de cada palavra (links com a revisão fixada em cada nota) | CC BY-SA 4.0 | Idem |
| Pronúncia | [CMUdict](https://github.com/cmusphinx/cmudict), commit `0f8072f8` com MD5 conferido | BSD de 2 cláusulas | Baixado por `lexicity download`, não versionado |
| Lista de palavras novas | Entradas do Wiktionary (existência); definições escritas por LLM e lidas pelo Claude | - | Só a existência vem da fonte |

O pacote Python `cmudict` não entra: a licença dele é GPL-3.0.

## Limites

- As notas são o uso geral para A1 a B1, não uma gramática completa. Só entram as exceções mais comuns, e só as que a fonte sustenta.
- O nível de cada nota é estimativa (`level_est`), como o das palavras novas (`cefr_est`).
- Não há correção automática de texto: `article` só escolhe a forma, não diz se a frase precisa de artigo.

## Verificação

`pytest -q`, a consulta de campos vazios (0) e a leitura de todos os itens novos, o CI verde e a 2b descrita no README, no guia e no `DESIGN.md`.

**Conferência independente (2026-12-23):** um subagente que não escreveu a spec achou um erro sério (sigla lida como palavra: `a NATO member`), sete notas com fonte incompleta ou regra larga demais e cinco lacunas na spec. Todas foram corrigidas nesta versão.

## Resultado (2026-12-23)

- 14 notas no grafo, nenhuma com campo vazio.
- 106 palavras novas (50 verbos, 20 substantivos, 18 conjunções, 11 preposições, 7 expressões adverbiais), escritas pelo Haiku e lidas uma a uma pelo Claude, que corrigiu 12. O erro mais grave era `even though` traduzido como "mesmo que". O campo `ref` de cada entrada é o título da página do Wiktionary.
- 106 frases, também lidas pelo Claude: 2 com erro sério (`provided that` diz "emprestar meu carro" onde o certo é "pegar meu carro emprestado"; `when pigs fly` foi usada fora de lugar e traduzida ao pé da letra) e cerca de 5 com defeito leve.
- O validador reprovou 2 frases corretas (`put his mistake down to`, `off the top of my head`), porque não aceita palavra no meio da expressão nem troca do possessivo.
