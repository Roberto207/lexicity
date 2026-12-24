# DEFINE: Lexicity, Fase 2 (conteúdo gerado por LLM, validado pelo grafo)

**Status:** R1 a R8 entregues; R9 a R12 parados até a escolha do modelo aberto (ver `DESIGN.md`, "Onde paramos")
**Data:** 2026-12-14
**Base:** `BRAINSTORM.md` e `SHIPPED.md` (Fase 1). Números medidos em 2026-12-14 no grafo da Fase 1.

## Objetivo

Produzir o conteúdo que o WordNet não tem (vocabulário de cenas e frases de exemplo), gerado por LLM, e publicar quanto dele o grafo aprova. A Fase 2 também mede a hipótese central (H1): a busca vetorial responde perguntas estruturais do léxico tão bem quanto o grafo?

Evidência que define o desenho:
- **Relações do WordNet não montam cenas:** a vizinhança de *kitchen* (hipônimos e merônimos) tem 0 palavras com CEFR; *park*, 0; *bathroom*, só `bathtub` e `toilet`. O vocabulário da cena precisa ser proposto pelo LLM e validado pelo grafo.
- **O PT do grafo tem ruído:** 7.103 lemas PT (13%) com maiúscula indevida, mais grafias grudadas e inglês não traduzido. Discordância entre o LLM e o PT do grafo **não prova alucinação**.

## Requisitos (EARS)

### PT normalizado (sem LLM)

- **R1.** QUANDO o sistema exibir lemas PT de um synset ENTÃO ele DEVE remover duplicatas que diferem só em maiúsculas e minúsculas e DEVE pôr em minúscula a inicial dos lemas capitalizados (inicial maiúscula seguida de minúscula, o que preserva siglas como `DNA`) cujo synset não tem nenhum lema inglês com maiúscula.
- **R2.** O sistema NÃO DEVE alterar os lemas PT gravados no grafo; a normalização vale só na exibição.

### Grafo vs vetor (sem LLM)

- **R3.** QUANDO o comando de benchmark rodar ENTÃO o sistema DEVE responder, por grafo e por busca vetorial sobre "lema: definição" dos sentidos com CEFR, três tipos de pergunta (hipônimos até profundidade 2, sinônimos e antônimos), com âncoras sorteadas por semente fixa.
- **R4.** QUANDO o benchmark terminar ENTÃO o sistema DEVE gravar `eval/fase2_grafo_vs_vetor.md` com revocação e precisão por tipo, declarando que o gabarito vem do próprio WordNet.

### Validação de conteúdo gerado (sem LLM)

- **R5.** QUANDO um item de cena proposto for validado ENTÃO o sistema DEVE classificá-lo como `aprovado`, `fora_do_lexico` (lema inexistente mesmo após lematização), `sentido_invalido` (sentido escolhido não pertence ao lema) `sem_nivel` (sentido sem CEFR), `sem_sentido_na_cena` (o LLM respondeu que nenhum sentido do grafo serve) ou `fora_da_cena` (retirado na revisão). `sem_nivel` é exibido: o arquivo de CEFR omite palavras básicas como `computer` e `animal`.
- **R6.** QUANDO uma frase de exemplo for validada ENTÃO o sistema DEVE reprová-la SE ela não contiver o lema do sentido nem uma forma flexionada dele, ou SE tiver mais de 20 palavras.
- **R7.** QUANDO uma frase de exemplo for validada ENTÃO o sistema DEVE registrar a fração das palavras de conteúdo da frase com nível CEFR acima do nível do sentido, sem reprovar por isso.
- **R8.** SE a tradução PT proposta para um sentido não estiver entre os lemas PT normalizados do synset ENTÃO o sistema DEVE marcá-la `pt_divergente`, e NÃO DEVE contá-la como alucinação sem auditoria manual. SE o synset não tiver nenhum lema PT ENTÃO o sistema DEVE marcá-la `pt_ausente_no_grafo` (22% dos sentidos com CEFR), separada da divergência.

### Geração (depende do LLM)

- **R9.** QUANDO a geração rodar ENTÃO o sistema DEVE propor vocabulário para cada cena de `scenes.toml` (ao menos 30 substantivos e 30 verbos), uma frase de exemplo para cada sentido das cenas que não tiver, e uma frase de exemplo com tradução PT para cada sentido A1 a B1 (4.032 sentidos).
- **R10.** O sistema DEVE gravar todo item gerado no grafo com modelo, versão do prompt, `run_id`, data e status de validação.
- **R11.** QUANDO a geração terminar ENTÃO o sistema DEVE gravar `eval/fase2_validacao.md` com a taxa de cada status de R5 a R8, e a taxa de `pt_divergente` corrigida por uma auditoria de 50 itens sorteados. Por decisão de Roberto (2026-12-23), as auditorias passam a ser feitas pelo Claude; todo relatório DEVE dizer quem auditou e não chamar isso de avaliação humana.
- **R12.** SE um item gerado for reprovado ENTÃO o sistema NÃO DEVE exibi-lo nas consultas nem no Streamlit.

## DEVE / NÃO DEVE

DEVE:
- rodar R1 a R8 sem credencial nem rede além das fontes da Fase 1;
- usar saída estruturada (JSON schema) em toda chamada ao LLM, e testar os prompts com `/prompt-engineering` antes da geração em lote;
- manter os testes da Fase 1 passando.

NÃO DEVE:
- chamar o LLM ao vivo nas consultas (todo conteúdo é pré-gerado e guardado);
- usar API paga de LLM (decisão de Roberto em 2026-12-14): a geração roda em modelo aberto, em GPU gratuita ou localmente;
- incluir notas de gramática nem palavras funcionais (ficam para a Fase 2b, depois que R9 a R12 estiverem medidos).
