# Lexicity: primeira versão do mapa, publicada na Vercel

**Status:** em construção (aprovada em 2026-12-26) | **Loop:** [loop_mapa.md](../loops/loop_mapa.md)

## Context
O objetivo é usar o Lexicity no celular já, para testar a interface e pensar em recursos, enquanto a correção de frases espera a fila de GPU do Kaggle. É a parte de UI da Fase 5 (`docs/01_plan.md`), adiantada e sem agente nem modelo treinado. Ideia boa: não depende das Fases 3 e 4, e as frases corrigidas entram depois com um novo export e deploy.

Spec curta única: este plano vira `specs/MAPA.md`; o loop vira `loops/loop_mapa.md`.

## Solução
Site **estático, sem servidor e sem framework** (HTML, CSS e JS puros, sem `npm install` nem build). O Neo4j local só é usado para exportar JSON; o celular lê os arquivos.

```
Neo4j local --lexicity export--> web/data/*.json --vercel deploy web/--> celular (PWA, offline)
```

Medido hoje: 21 lugares, 1.643 itens; dicionário de 11.413 sentidos (8.703 com frase visível), 3,1 MB, 1 MB comprimido.

Já pronto e reaproveitado: `queries.scene`, `queries.clean_pt` (`lexicity/queries.py`), `scenes.SCENES`, `grammar.toml`, `NOTICE`; do navegador, `speechSynthesis` (voz), service worker e manifest (offline), `localStorage` (marcas); Vercel serve a pasta sem build. Nenhuma biblioteca de mapa: é um SVG.

### Telas (v1)
- **Mapa**: cidade 2D em SVG, desenho original, 21 lugares clicáveis, pensada para tela vertical.
- **Lugar**: palavras com classe, nível, tradução, frase; filtro de nível; ouvir.
- **Revisar**: cartões das palavras não marcadas como "já sei".
- **Busca**: inglês ou português, sem exigir acento, em todo o dicionário exportado.
- **Gramática**: botão fixo que abre um livro (índice e uma nota por página).
- **Reportar**: marca frase ruim; baixa a lista em JSONL (`sense_id`, `text`, `motivo`), mesmo formato de `suspeitas.jsonl`.
- **Créditos**: fontes e licenças do `NOTICE`.

### Arquivos (orçamento: ~8 arquivos, ~900 linhas fora o SVG)
- `lexicity/export.py` (novo, ~60 linhas) e subcomando `export` em `lexicity/cli.py`
- `web/index.html`, `web/app.js`, `web/estilo.css`, `web/sw.js`, `web/manifest.webmanifest`, `web/icone.svg`
- `tests/test_export.py`; `README.md` e `NOTICE` atualizados

`web/data/` fica fora do git (o `.gitignore` já ignora `data/`), como o `NOTICE` promete. O deploy sai da máquina local; conferir na documentação da Vercel que a CLI envia essa pasta (ajustar com `.vercelignore`).

## Critérios (EARS)
- [x] M1 (essencial) QUANDO `lexicity export` rodar ENTÃO DEVE gravar três arquivos: os 21 lugares com os mesmos itens de `queries.scene`; um dicionário com todo sentido que tenha algum nó de frase (qualquer status) ou esteja em cena; as 14 notas. | prova: `pytest tests/test_export.py`
- [x] M2 (essencial) O export NÃO DEVE conter frase com status diferente de `aprovado` (o sentido entra, sem a frase). | prova: mesmo teste
- [x] M3 (essencial) QUANDO um lugar for tocado ENTÃO DEVE listar as palavras com classe, nível, tradução e, se houver, frase e tradução. | prova: captura no Chrome
- [x] M4 QUANDO o botão "ouvir" (um na palavra, outro na frase) for tocado ENTÃO DEVE falar o texto em inglês. | prova: console
- [x] M5 ENQUANTO o navegador não informar voz em inglês (reavaliado em `voiceschanged`) os botões "ouvir" DEVEM ficar ocultos. | prova: simular lista vazia no console
- [x] M6 QUANDO um sentido (`sense_id`) for marcado ou desmarcado como "já sei" ENTÃO a marca DEVE valer em todos os lugares e persistir após recarregar. | prova: marcar, recarregar, conferir
- [x] M7 QUANDO a revisão de um lugar for aberta ENTÃO DEVE mostrar só os sentidos não marcados; SE não sobrar nenhum ENTÃO DEVE avisar. | prova: os dois casos no Chrome
- [x] M8 QUANDO uma frase for reportada ENTÃO DEVE persistir `sense_id`, a frase em inglês e um motivo opcional. | prova: recarregar e conferir
- [x] M9 QUANDO "baixar reportes" for tocado ENTÃO DEVE gerar um JSONL com `sense_id`, `text`, `motivo`. | prova: conteúdo no console
- [x] M10 (essencial) QUANDO um termo de 2+ letras for buscado em inglês ou português ENTÃO DEVE listar os sentidos cujo lema ou tradução contenha o termo (sem diferenciar caixa nem acento), os que começam por ele primeiro, até 50; SE nada casar ENTÃO DEVE avisar. Forma flexionada não é buscada. | prova: "kitchen", "cozinha", "fogao", "zzzz"
- [x] M11 (essencial) QUANDO o botão de gramática for tocado ENTÃO DEVE mostrar as 14 notas com índice e uma por página. | prova: captura
- [x] M12 ENQUANTO sem rede, depois que o app mostrar "pronto para usar offline", DEVE abrir mapa, lugares, busca, revisão, gramática e créditos. | prova: servidor local parado e recarga
- [x] M13 (essencial) ENQUANTO a largura for de 360 px CSS ou mais, nenhuma tela DEVE ter rolagem horizontal e cada lugar do mapa DEVE ter área de toque de ao menos 44 × 44 px CSS. | prova: medida por JS em 360 px
- [x] M14 (essencial) O site DEVE responder numa URL pública da Vercel. | prova: `curl -sI`
- [x] M15 (essencial) O site DEVE ter página de créditos com as fontes e licenças do `NOTICE`. | prova: captura

**Fora do escopo:** agente, modelo treinado, cenas internas desenhadas, login, sincronizar marcas entre aparelhos, aplicar no grafo os reportes.
