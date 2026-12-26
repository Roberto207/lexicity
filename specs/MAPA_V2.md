# Lexicity v2: cidade de verdade, cenários com objetos, gramática reorganizada e docs de portfólio

**Status:** em construção (aprovada em 2026-12-26) | **Loop:** [loop_mapa_v2.md](../loops/loop_mapa_v2.md) | **Antes:** [MAPA.md](MAPA.md)

## Context
A v1 está em https://lexicity.vercel.app. O primeiro teste aprovou a busca e os cartões de palavra e pediu:
1. o mapa deixar de ser cartõezinhos e virar uma cidade de jogo; cada lugar com cenários e objetos clicáveis (urso na floresta → cartão `bear`), trocando de cenário em vez de amontoar tudo;
2. docs atualizados e profissionais;
3. gramática legível: títulos "Quando usar…", sem links azuis sublinhados, termos destacados, notas agrupadas e tópicos novos.

Escolhas: cenários meus + Fluent Emoji; andar de lado, inspirado nas referências; cidade + 3 lugares primeiro; README em inglês com versão em português.

## 1. Cidade (`web/cidade.js`, substitui `mapa()` e `predio()` de `web/app.js`)
- Vista 3/4 das duas referências: ruas e gramado de cima, fachada de frente com telhado visível. Mapa mais largo que a tela, com a altura ajustada ao celular; arrasta-se para os lados (rolagem nativa).
- **Arte original.** Do mapa de Pokémon vem só o nível de detalhe (mata densa, telhados variados, lago, caminhos, sombras); nada de copiar prédio, sprite, traçado ou nome do jogo. Desenho vetorial, não pixel art, para combinar com os objetos.
- 21 lugares, cada um com fachada própria: os 4 cômodos ficam numa casa grande aberta ao meio; hospital, estádio, cinema, aeroporto com pista, estação com trilho, praia com mar numa ponta, floresta e montanha na outra. Placa com o nome em português.
- Decoração reutilizada por `<symbol>`/`<use>`: árvores, postes, carros, flores, faixas.

## 2. Cenários (`web/cenarios.json` + `web/cenarios.js`)
- Cada lugar tem 2 a 4 cenários; setas e arrasto trocam de cenário. Tocar num objeto abre o `cartao()` atual num painel de baixo.
- `cenarios.json`: por cenário, nome, fundo e objetos `{palavra, arte, x, y, tamanho}`. O fundo é SVG meu; a arte é um arquivo em `web/arte/`.
- Piloto (~90 objetos): **floresta** (trilha, rio e lago, montanha), **cozinha** (bancada, fogão e pia, armário), **escritório** (entrevista, reunião, mesa de trabalho). O escritório testa palavras difíceis de desenhar.
- Verbos e ideias abstratas: botão "Ações e ideias" no cenário. "Ver lista" mantém a tela atual, com filtro e revisão. Lugar sem cenário abre direto na lista.
- `lexicity export` passa a conferir `cenarios.json` e falha se um objeto citar palavra que não é do lugar ou arte que não existe.
- `sw.js` guarda também os arquivos de arte.

**Arte de terceiros:** só os arquivos usados do Fluent Emoji (`github.com/microsoft/fluentui-emoji`, licença MIT), copiados para `web/arte/` com a licença junto e crédito no app e no `NOTICE`. O que não existir lá eu desenho.

## 3. Gramática (`grammar.toml`, `lexicity/grammar.py`, tela no `app.js`)
- Cada nota passa a ter `tema`, `title` ("Quando usar a ou an"), `rule` (resumo de uma frase), `usos` (lista de quando / exemplo / tradução), `right`, `wrong`, `why`, `sources`. Os campos que o CLI e o Streamlit já leem continuam.
- Termo entre crases no TOML (`` `an` ``) vira destaque no app (negrito com fundo), criado como elemento, sem HTML cru.
- Índice agrupado por tema, em linhas com nível, sem sublinhado nem azul. Na nota, cada uso em bloco próprio.
- As 14 notas viram cerca de 6 e entram cerca de 20 novas:

| Tema | Notas |
|---|---|
| Artigos | `a`/`an`; `the` e quando não usar artigo |
| Verbo to be e auxiliares | `am`/`is`/`are`; `was`/`were`; `do`/`does`; `have`/`has`; `there is`/`there are` |
| Verbos no presente e passado | verbo com **s** no final (shares, goes, studies); -ing; passado e `did`; present perfect × passado; `used to` |
| Lugar e tempo | lugar: `at`/`on`/`in`/`to`; tempo: `at`/`on`/`in`; duração e prazo: `for`/`since`/`during`/`by`/`until` |
| Quantidade e nomes | plural; `some`/`any`; `much`/`many`; `this`/`that`/`these`/`those`; possessivos e `'s` |
| Futuro e modais | `will` × `going to`; `can`/`could`; `must`/`have to`/`should` |
| Frases | perguntas com `wh-`; comparativos e superlativos; `if`; `who`/`which`/`that`; `make` × `do`; -ing × `to` depois do verbo |

- Regras reescritas a partir de página consultada (Wikipédia/Wiktionary, CC BY-SA), com link em cada nota. O nível é estimativa, como hoje.
- `grammar.load` apaga do grafo as notas que saíram do arquivo (o TOML é a fonte única).

## 4. Docs de portfólio
- `README.md` em inglês e `README.pt-BR.md`, com capturas, arquitetura, resultados medidos, limites e como rodar.
- As notas de planejamento viram `docs/roadmap.md` e `docs/limitations.md`.

## 5. Referências
Imagens de terceiros em `referencias/`, fora do git.

## Critérios (prova)
- [ ] V1 (essencial) A cidade DEVE mostrar os 21 lugares com fachada própria e rótulo, sem cartões; cada um com toque de ao menos 44 × 44 px em 360 px de largura. | medida por JS e captura
- [ ] V2 (essencial) QUANDO se arrastar a cidade ENTÃO só ela DEVE rolar de lado; as outras telas NÃO DEVEM ter rolagem horizontal. | JS
- [ ] V3 (essencial) QUANDO um objeto de cenário for tocado ENTÃO DEVE abrir o cartão da palavra dele. | todos os objetos do piloto, por script
- [ ] V4 (essencial) Floresta, cozinha e escritório DEVEM ter ao menos 3 cenários com 8 a 12 objetos cada, todos com toque de ao menos 44 px. | script e captura
- [ ] V5 (essencial) SE `cenarios.json` citar palavra ou arte inexistente ENTÃO o export DEVE falhar. | pytest
- [x] V6 (essencial) As notas DEVEM cobrir todas as linhas da tabela, com ao menos 2 usos e uma fonte cada. | pytest
- [x] V7 (essencial) QUANDO uma nota for aberta ENTÃO os termos entre crases DEVEM aparecer destacados e nenhuma crase DEVE sobrar no texto. | JS e captura
- [ ] V8 Sem rede, cidade, cenários do piloto e gramática DEVEM abrir. | servidor desligado
- [ ] V9 (essencial) README nas duas línguas com captura e comandos que rodam; nenhum doc público DEVE ter notas pessoais de planejamento. | busca nos arquivos
- [ ] V10 (essencial) Suíte e CI verdes; versão nova na URL pública. | pytest, `gh pr checks`, `curl`
