# BRAINSTORM: Lexicity

**Status:** aprovado em 2026-12-13
**Data:** 2026-12-13
**Escopo deste documento:** o projeto inteiro (visão). A Fase 1 foi entregue: ver `SHIPPED.md` (spec completa na tag `fase-1`).

Substitui a visão e a Fase 1 de `docs/01_plan.md`, que agora guarda só os detalhes das Fases 2 a 5. A seção de caveats continua em `docs/03_caveats.md`.

## Problema percebido

Apps de vocabulário tratam palavras como itens soltos de uma lista. A relação entre elas (sinônimo, antônimo, "é um tipo de", tradução, nível de proficiência) fica escondida ou some. O Lexicity parte do contrário: o conteúdo é um **grafo léxico**, e a interface (uma cidade 2D com lugares clicáveis) é só uma forma de navegar nele.

Para Roberto, o projeto também precisa servir de peça de portfólio que una três coisas: NLP com grafos (Bloco 3 do roadmap), um modelo de ML treinado por ele e um agente que de fato decide algo.

## Hipóteses

| # | Hipótese | Como seria derrubada |
|---|---|---|
| H1 | Um grafo é o modelo de dados natural para um léxico, e consultas multi-hop em Cypher respondem perguntas que a busca vetorial não responde de forma confiável | O benchmark grafo vs vetor da Fase 2 mostrar empate nas perguntas multi-hop |
| H2 | Dados abertos já cobrem o núcleo do conteúdo sem LLM: sentidos, relações, nível CEFR por sentido e tradução PT | A cobertura medida na Fase 1 ficar baixa demais para montar cenas (ver números abaixo) |
| H3 | Conteúdo gerado por LLM (frases, notas de gramática) pode ser validado contra o grafo, com taxa de alucinação medida | A maioria dos campos gerados não ter contra o que ser checada no grafo |
| H4 | Um transformer pequeno de caracteres aprende flexão verbal do inglês melhor que regras simples | Perder para o baseline de regras. Ainda é resultado publicável |
| H5 | Um tutor com modelo do aprendiz escolhe o próximo conteúdo melhor que uma ordem fixa por nível | Nenhuma diferença mensurável na prática de Roberto |

## Evidência levantada em 2026-12-13 (Fase 1 do `/sdd`)

Rodado localmente com o pacote `wn` 1.1.1 e o arquivo do Zenodo (MD5 conferido):

- **CEFR por sentido:** o CEFR-Annotated WordNet (Kikuchi et al., LREC 2026, Zenodo 17395388, CC BY 4.0) é um TSV `sense_key<TAB>nível` com 10.995 linhas e 10.644 sense keys, todos do **WordNet 3.0**.
- **Qual WordNet carregar:** `omw-en:1.4` (WordNet 3.0) casa **10.642 de 10.644** sense keys. O `oewn:2024` casa **0** sem conversão de IDs. Decisão: `omw-en:1.4`.
- **Tradução PT:** `omw-pt:1.4` (OpenWN-PT, CC BY-SA), ligado pelo ILI (Interlingual Index, o identificador de conceito comum entre wordnets), cobre **8.279 de 10.642** sentidos com CEFR (77,8%).
- **Relações nos sentidos com CEFR:** 7.371 têm hiperônimo (69%), 6.872 têm sinônimo (65%) e só **1.456 têm antônimo (13,7%)**. Antônimo no WordNet é quase só de adjetivo e advérbio.
- **Ruído no PT:** há lemas como `quartodebanho` e `Classe escolar`, e `bedroom` traduz também para `câmara` e `habitação`. A tradução aberta serve de base, mas não é garantia de qualidade.

## Espaço de soluções (ainda divergente)

| Fase | Opções em aberto | Inclinação atual |
|---|---|---|
| 1. Grafo léxico | WordNet inteiro vs só o subconjunto com CEFR; frequência de palavras agora ou depois | WordNet inteiro (os hiperônimos passam por synsets sem CEFR); frequência depois |
| 2. Conteúdo por LLM | Claude API vs modelo local no Kaggle; cenas definidas à mão vs geradas | Decidir na spec da Fase 2, com `/prompt-engineering` para os prompts de geração e de validação |
| 3. Modelo de ML | (a) transformer de flexão, (b) classificador de nível CEFR, (c) GNN de link prediction | (a), com (b) de reserva. O TSV do Zenodo vira dado de treino natural para (b) |
| 4. Tutor | LangGraph com ferramentas vs loop simples escrito à mão | Decidir na spec da Fase 4 |
| 5. Interface | React + SVG vs Streamlit com imagem clicável | 2D primeiro, 3D só no fim |

## Riscos

- **Escopo:** a cidade 3D é o maior risco; ela fica para o final.
- **Licença em cascata:** o PT é CC BY-SA. Publicar um dump do grafo com PT obriga a liberar o dump também em CC BY-SA. O repositório não versiona dados, só o código que os baixa.
- **Nível CEFR estimado por LLM:** os autores avisam que o nível é estimativa de modelo (GPT-4o comparando glosas). Não serve como verdade absoluta para decisão de ensino.
- **Inglês só no WordNet 3.0:** fixar em `omw-en:1.4` congela o vocabulário em 2006. Migrar para OEWN depois exige converter sense keys.
- **`jurisprudente` indefinido:** se voltar, os dois projetos disputam tempo (ver `docs/03_caveats.md`).

## Perguntas em aberto

1. Frequência de palavras (EFLLex ou `wordfreq`) entra em que fase? EFLLex só declara "livre para pesquisa e ensino", sem licença explícita.
2. A cena "cozinha" é definida por relações do WordNet (hipônimos e merônimos de *kitchen*) ou escrita à mão e depois ligada ao grafo? **Respondida em 2026-12-14:** relações não servem (0 palavras com CEFR na vizinhança de *kitchen* e de *park*); o LLM propõe e o grafo valida (`DEFINE.md`, R5).
3. Grafias ruidosas do PT são limpas na ingestão (Fase 1) ou na validação (Fase 2)? **Respondida em 2026-12-14:** na exibição, sem alterar o grafo (`DEFINE.md`, R1 e R2).
