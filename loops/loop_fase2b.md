# Loop: fechar a Fase 2 e entregar a 2b do Lexicity

**Status:** concluído em 2026-12-23, [PR #1](https://github.com/Roberto207/lexicity/pull/1)
**Uso do plano:** início 41% | fim 57% da janela de 5 h; cerca de 11 dos 16 p.p. são deste loop (estimativa: outra sessão rodava junto)
**Spec:** [FASE_2B.md](../specs/FASE_2B.md)

## Contrato (aprovado em 2026-12-23; no mesmo dia Roberto estendeu até a 2b)

**Fora do escopo:** Fase 3 (Roberto: "não faça a 3") e tudo que vem depois dela.

**Critérios**

- [x] C1 (essencial) QUANDO os resultados das partes 3 e 4 forem baixados do Kaggle ENTÃO `data/parte3.jsonl` DEVE ter 3.632 itens e `data/parte4.jsonl` 3.631, em JSON válido e sem `sense_id` repetido. | prova: script que conta linhas e ids únicos
- [x] C2 (essencial) QUANDO as partes 3 e 4 tiverem sido carregadas no Neo4j ENTÃO nenhum sentido com nível ou de cena DEVE estar sem frase gerada (reprovada também conta como gerada). | prova: `lexicity generate export --missing` informa 0
- [x] C3 (essencial) QUANDO nenhuma palavra da tradução da frase tiver o mesmo radical da tradução da palavra ENTÃO o validador DEVE marcar o item como `pt_fora_da_frase`. | prova: teste com os casos `compromise` (meio-termo / compromisso, marca) e `loyalty` (lealdade, não marca), mais a contagem no lote
- [x] C4 (essencial) QUANDO as partes 3 e 4 estiverem no Neo4j ENTÃO `eval/fase2_leitura_b2c2.md` DEVE trazer 100 itens sorteados do conjunto das duas partes (semente 7), cada um lido e classificado, com a taxa de cada classe. Sério: sentido, classe ou tradução errados, ou inglês incorreto. Leve: correto, mas artificial. | prova: o arquivo e a contagem por classe
- [x] C5 (essencial) `eval/fase2_validacao.md` DEVE trazer as taxas de status de A1-B1 e de B2-C2 em tabelas separadas, o total de itens das 21 cenas por status, o número de palavras com `source = llm` e a frase de que a revisão foi feita pelo Claude, não por uma pessoa. | prova: números do relatório iguais aos de uma consulta direta ao banco
- [x] C6 (essencial) `notebooks/` DEVE conter os notebooks do teste B2-C2, da parte 3 e da parte 4, com uma linha cada em `notebooks/README.md`, e nenhum notebook da pasta DEVE conter e-mail ou credencial. | prova: `ls` e busca por e-mail e por chaves de acesso
- [x] C7 (essencial) `README.md`, `docs/05_guia_estudo.md` e `specs/DESIGN.md` DEVEM informar o total de frases, as 21 cenas, as 108 palavras novas e que a Fase 2 terminou; `docs/04_compute.md` NÃO DEVE propor API paga de LLM. | prova: busca por esses fatos em cada arquivo
- [x] C8 (essencial) A suíte completa DEVE passar nesta máquina, com o teste marcado `slow` e sem testes pulados. | prova: `.venv/bin/pytest -q`

Fase 2b (gramática e palavras funcionais; inclui a segunda leva de palavras):

- [x] C9 (essencial) ANTES do código da 2b, `specs/` DEVE ter uma spec leve com fonte confiável e licença de cada regra gramatical, conferida por um subagente que não a escreveu. | prova: o arquivo e o parecer
- [x] C10 (essencial) O grafo DEVE ter notas de gramática para, no mínimo, `a`/`an`, `the`, preposições de lugar e de tempo, cada nota com regra, exemplo certo, exemplo errado e fonte. | prova: consulta que lista as notas e conta campos vazios (0)
- [x] C11 (essencial) QUANDO o usuário consultar uma palavra funcional pela linha de comando ENTÃO o sistema DEVE mostrar as notas ligadas a ela. | prova: saída do comando para `an` e `in`, e teste automático
- [x] C12 (essencial) QUANDO a escolha entre `a` e `an` for pedida para uma palavra ENTÃO o sistema DEVE decidir pelo som, não pela letra. | prova: teste com `hour`, `university`, `apple`, `car`, `MRI`
- [x] C13 (opcional) O grafo DEVE receber conectivos, phrasal verbs e expressões que faltam (lista de referência com fonte), com definição, tradução e nível estimado, `source = llm`. | prova: contagem por classe e leitura de todos os itens
- [x] C14 (essencial) QUANDO a 2b terminar ENTÃO `pytest -q` completo, o CI do GitHub e os documentos de C7 DEVEM refletir a 2b. | prova: saída do pytest, link do CI verde e busca nos arquivos

**Se a taxa de erro sério em C4 passar de 10%:** paro e trago a decisão, porque refazer o lote gasta cota do Kaggle.

**Posso sozinho:** editar arquivos deste projeto; gravar no Neo4j local; usar seu Chrome no Kaggle para ver os três notebooks, criar e rodar notebooks privados que a 2b exigir; baixar deles os resultados (`results.zip`, alguns MB) e os `.ipynb` para `data/` e `notebooks/`; atualizar minha memória do projeto.

**Git:** commit sim | push sim | PR sim | merge sim, só com CI verde (Roberto, 2026-12-23: "tem todas as permissoes de git" no Lexicity)

**Proibido:** apagar dados do banco fora do que o `load` já faz, gastar dinheiro, publicar qualquer coisa fora do repositório do projeto.

**Preciso de você antes:** Docker ligado (`sudo systemctl start docker` e `docker compose up -d`) e Chrome aberto com a extensão conectada.

**Orçamento:** 40 voltas, 8 por critério, 6 subagentes

**Quem faz o quê** (skill `economia-agentes`; pedido do Roberto em 2026-12-23): código, decisões e Chrome ficam na sessão (Opus). Escrever itens em lote: `haiku`. Conferir spec, notas e provas: `sonnet`. Comando ou edição curta: direto, porque abrir subagente custa mais.

## Estado

Voltas: 9/40 | Sem progresso: 0/3 | Só conferindo: 0/3 | Subagentes: 4/6 (verificador final, sonnet; crítica dos critérios; conferência da spec 2b, sonnet; palavras novas, haiku)

**Próximo passo:** nenhum. As frases com erro de sentido seguem em `loop_correcao_frases.md`.

**Bloqueados:** nenhum

## Registro
1. C3 | `validate.pt_outside` e marca `pt_fora_da_frase` gravada pelo load | prova: teste passa; marca 9 de 100 no teste B2-C2, ~8% em A1-B1 | a maioria é sinônimo: serve de filtro, não reprova. Feitos também o notebook 7 e o 04_compute sem API paga
2. C9 | spec `FASE_2B.md` e `grammar.toml` | direto; conferência por sonnet | prova: parecer achou 1 erro sério e 12 lacunas, todas corrigidas | pacote `cmudict` recusado (GPL): uso o arquivo original (BSD)
3. C10, C11, C12 | `lexicity grammar`, `article`, notas em `word` e no app | direto | prova: 14 notas, 0 campos vazios; 12 testes passam | rótulo FunctionWord para não mudar a validação
4. C5 (parcial) | relatório por faixa de nível | direto | falta gerar depois da carga
5. C13 | 106 palavras e expressões | haiku escreveu; Claude leu e corrigiu 12 | prova: 0 incompletas, todas com página no Wiktionary
6. C1, C2 | partes 3, 4 e 5 baixadas e carregadas | direto | prova: 3.632 + 3.631 + 106; `export --missing` = 0; 11.401 frases
7. C4, C5, C6, C7 | leitura de 100, relatório, notebooks, documentos | direto | prova: números iguais aos do banco
8. Verificação final | sonnet | achou guia contraditório e 3 itens lidos com brandura; corrigido (8 sérios em 100, abaixo da trava de 10%)
9. C8, C14 | suíte completa e PR #1 | direto | prova: 37 passam, 0 pulados; CI verde e merge feito
