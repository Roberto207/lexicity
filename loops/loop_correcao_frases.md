# Loop: corrigir as frases com sentido errado

**Status:** em andamento (pausado pelo Roberto em 2026-12-23 à noite, para retomar no dia seguinte)
**Uso do plano:** início 57% da janela de 5 h | fim -
**Spec:** [CORRECAO_FRASES.md](../specs/CORRECAO_FRASES.md)

## Contrato (aprovado em 2026-12-23: "Pode prosseguir, concordo com as suas decisoes")

**Fora do escopo:** Fase 3; dar nível aos 2.829 verbos compostos.

**Critérios**

- [ ] C1 (essencial) QUANDO os dois notebooks do juiz terminarem ENTÃO cada juiz DEVE ter uma resposta para cada um dos 11.433 itens de `data/juiz_itens.jsonl`. | prova: contagem por juiz e de respostas sem JSON
- [ ] C2 (essencial) A regra de suspeita escolhida DEVE marcar ao menos 12 dos 16 erros sérios e no máximo 20% das frases boas de `eval/frases_lidas.tsv`. | prova: tabela com cada combinação. **Se nenhuma passar, paro e trago os números**
- [ ] C3 (essencial) QUANDO uma frase for suspeita ENTÃO ela DEVE ser regenerada e julgada de novo; se falhar outra vez, DEVE receber status `suspeito`. | prova: contagem por status
- [ ] C4 (essencial) Frase `suspeito` NÃO DEVE aparecer na linha de comando nem no app. | prova: teste automático
- [x] C5 (essencial) As frases com erro sério já lidas DEVEM estar corrigidas em `correcoes_frases.jsonl` e no grafo, e sobreviver a uma recarga. | prova: consulta e teste
- [x] C6 (essencial) O validador DEVE aceitar objeto no meio do verbo composto e troca de possessivo. | prova: teste com os dois casos
- [ ] C7 (essencial) Uma leitura de 100 frases novas, sorteadas entre as aprovadas (semente 11) e feita por um subagente que não escreveu nada, DEVE achar no máximo 3 erros sérios. | prova: arquivo com os 100 itens
- [ ] C8 (essencial) Suíte completa, CI verde e documentos atualizados com as taxas novas. | prova: saída do pytest, link do CI, busca nos arquivos

**Posso sozinho:** editar o projeto; gravar no Neo4j local; criar e rodar notebooks privados no Kaggle pelo Chrome e baixar os resultados para `data/` e `notebooks/`.
**Git:** commit sim | push sim | PR sim | merge sim, só com CI verde
**Proibido:** apagar dados do banco, gastar dinheiro, publicar fora do repositório.
**Preciso de você antes:** Docker ligado (`docker compose up -d`) e Chrome aberto com a extensão.
**Orçamento:** 25 voltas, 8 por critério, 6 subagentes. Sonnet confere e lê; Opus decide e escreve código.

## Estado

Voltas: 1/25 | Sem progresso: 0/3 | Só conferindo: 0/3 | Subagentes: 0/6

**Próximo passo:** baixar `lexicity-juiz-parte1` e `lexicity-juiz-parte2` do Kaggle (um `.jsonl` por juiz em cada) e fazer a calibração (C1, C2). `data/juiz_itens.jsonl` liga o número do item à frase: **não rodar `generate judge` de novo antes disso**, porque ele reescreve esse arquivo.

**Bloqueados:** nenhum

## Registro

1. C5, C6 e notebooks do juiz | direto | prova: 15 frases corrigidas no grafo, 36 testes rápidos passam | a calibração sai do próprio lote, sem rodada separada, porque o Roberto não ia esperar; a 16ª frase errada (`house`) já tinha saído certa no lote final
