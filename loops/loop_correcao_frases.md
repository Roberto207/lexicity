# Loop: corrigir as frases com sentido errado

**Status:** concluído em 2026-12-26, PR #5
**Uso do plano:** início 57% da janela de 5 h | fim -
**Spec:** [CORRECAO_FRASES.md](../specs/CORRECAO_FRASES.md)

## Contrato (aprovado em 2026-12-23: "Pode prosseguir, concordo com as suas decisoes")

**Fora do escopo:** Fase 3; dar nível aos 2.829 verbos compostos.

**Critérios**

- [x] C1 (essencial) QUANDO os dois notebooks do juiz terminarem ENTÃO cada juiz DEVE ter uma resposta para cada um dos 11.433 itens de `data/juiz_itens.jsonl`. | prova: contagem por juiz e de respostas sem JSON
- [x] C2 (essencial) A regra de suspeita escolhida DEVE marcar ao menos 10 dos 16 erros sérios (eram 12; o Roberto baixou em 2026-12-24) e no máximo 20% das frases boas de `eval/frases_lidas.tsv`. | prova: tabela com cada combinação. **Se nenhuma passar, paro e trago os números**
- [x] C3 (essencial) QUANDO uma frase for suspeita ENTÃO ela DEVE ser regenerada e julgada de novo; se falhar outra vez, DEVE receber status `suspeito`. | prova: contagem por status
- [x] C4 (essencial) Frase `suspeito` NÃO DEVE aparecer na linha de comando nem no app. | prova: teste automático
- [x] C5 (essencial) As frases com erro sério já lidas DEVEM estar corrigidas em `correcoes_frases.jsonl` e no grafo, e sobreviver a uma recarga. | prova: consulta e teste
- [x] C6 (essencial) O validador DEVE aceitar objeto no meio do verbo composto e troca de possessivo. | prova: teste com os dois casos
- [x] C7 (essencial) Uma leitura de 100 frases novas, sorteadas entre as aprovadas (semente 11) e feita por um subagente que não escreveu nada, DEVE achar no máximo 3 erros sérios. | prova: arquivo com os 100 itens
- [x] C8 (essencial) Suíte completa, CI verde e documentos atualizados com as taxas novas. | prova: saída do pytest, link do CI, busca nos arquivos

**Posso sozinho:** editar o projeto; gravar no Neo4j local; criar e rodar notebooks privados no Kaggle pelo Chrome e baixar os resultados para `data/` e `notebooks/`.
**Git:** commit sim | push sim | PR sim | merge sim, só com CI verde
**Proibido:** apagar dados do banco, gastar dinheiro, publicar fora do repositório.
**Preciso de você antes:** Docker ligado (`docker compose up -d`) e Chrome aberto com a extensão.
**Orçamento:** 25 voltas, 8 por critério, 6 subagentes. Sonnet confere e lê; Opus decide e escreve código.

## Estado

Voltas: 12/25 | Sem progresso: 0/3 | Só conferindo: 0/3 | Subagentes: 2/6

**Decisão do Roberto (2026-12-26):** para regenerar, vale a regra atual (2.694 frases). Para marcar `suspeito` depois da segunda rodada: algum aviso além de `sense_ok`, ou `sense_ok` falso nos dois juízes. Na primeira rodada essa regra pega 9 de 16 sérios (abaixo da meta de 10, aceito) e 9,3% das boas.

**Bloqueados:** nenhum.

## Registro

1. C5, C6 e notebooks do juiz | direto | prova: 15 frases corrigidas no grafo, 36 testes rápidos passam | a calibração sai do próprio lote, sem rodada separada, porque o Roberto não ia esperar; a 16ª frase errada (`house`) já tinha saído certa no lote final
2. C1 | baixou os quatro arquivos do Kaggle para `data/juiz/` | direto | prova: 11.433 itens por juiz, 0 repetidos, 0 sem JSON
3. C2 | mediu 20 regras nas 306 frases lidas | direto | prova: nenhuma chega a 12 de 16; a melhor pega 9 | trava do contrato: parar e trazer os números
4. C2 | Sonnet leu as 306 frases sem ver os rótulos | sonnet, esforço médio | prova: marcando `leve` e `serio`, 15 de 16 sérios e 14,3% das boas (40 de 280) | teste autorizado pelo Roberto em 2026-12-24
5. C2 | o Roberto pediu Kaggle no lugar do Sonnet, para não gastar o plano: novo pedido do juiz (mostra o sentido pretendido e confere a classe) e modelos maiores (Gemma 4 26B, Qwen 3.6 35B), só nas 305 frases lidas distintas | direto | prova: 38 testes passam, notebook enviado | o teste do Sonnet tinha mudado modelo e pedido juntos, então falta saber qual dos dois ajudou
6. C2 | mediu Qwen 3.6 35B e Gemma 4 26B no Kaggle; o Gemma só coube com 16 vagas | direto | prova: 9 e 8 de 16; os dois juntos, 10 de 16 com 19,0% das boas | C2 só é cumprido pelo Sonnet; não baixei a meta
7. C1, C2 | meta do juiz baixada pelo Roberto para 10 de 16; lote montado com Qwen 3.6 35B e Gemma 4 26B | direto | prova: 10 de 16 e 19,0% das boas na calibração | regra adotada: suspeita se qualquer juiz apontar algo
8. C1, C3 | lote de 11.443 itens recebido e marcado; 2.689 suspeitas reescritas no Kaggle (Gemma 4 12B) | direto | prova: 11.443 respostas por juiz, 0 faltando; 2.689 frases, 0 sem JSON | regra tolerante na segunda rodada, decidida pelo Roberto
9. C3 | segundo julgamento e marcação | direto | prova: 2.689 respostas por juiz; 1.717 aprovadas, 931 suspeitas, 41 reprovadas
10. C4 | teste com uma frase `suspeito`, na consulta e no export | direto | prova: `tests/test_export.py`, 5 passam
11. C7 | leitura de 100 frases, semente 11 | sonnet, esforço médio | prova: `eval/fase2_leitura_final.md`, 3 sérios | a lista foi sem as definições, e o leitor as buscou no WordNet; as 3 foram corrigidas depois
12. C8 | suíte, documentos, PR e site publicado | direto | prova: 46 testes passam; CI verde no PR #5; arquivos públicos iguais aos locais
