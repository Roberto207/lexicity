# Loop: cidade, cenários do piloto, gramática e docs

**Status:** concluído em 2026-12-26, PRs #2 e #3
**Uso do plano:** início 16% da janela de 5 h | fim -
**Spec:** [MAPA_V2.md](../specs/MAPA_V2.md) (critérios V1 a V10)

## Contrato (aprovado em 2026-12-26, no plano)

- **Posso sozinho:** editar o projeto; Neo4j ligado só para exportar e testar; Chrome (uma aba); baixar do repositório do Fluent Emoji os arquivos usados (cerca de 50 SVGs de poucos KB); consultar páginas públicas; publicar em lexicity.vercel.app; atualizar descrição e tópicos do repositório.
- **Git:** commit, push e PR sim, no branch `mapa`. **Merge sim, só com CI verde**: `mapa` → `correcao-frases` → `main`, porque é o `main` que aparece no portfólio. A correção de frases segue depois num branch novo.
- **Apagar:** só as notas de gramática substituídas e os docs listados na parte 4.
- **Proibido:** gastar dinheiro, copiar arte de jogo.
- **Orçamento:** 30 voltas, 8 por critério, 2 subagentes. **RAM:** sem `node_modules`, Neo4j parado depois de usar, nada em paralelo.
- **Kaggle:** conferir `lexicity-regen` no início; se terminou, tratar as frases antes do export.

## Estado

Voltas: 6/30 | Sem progresso: 0/3 | Só conferindo: 0/3 | Subagentes: 0/2
**Próximo passo:** o Roberto avalia o estilo; os outros 18 lugares pedem um contrato novo.
**Bloqueados:** nenhum.

## Registro
1. V6, V7 | 29 notas em 7 temas, formato com usos e termos destacados | direto | prova: 16 testes passam; no Chrome, 29 de 29 notas com destaque, sem crase sobrando nem rolagem lateral
2. V1, V2 | cidade em SVG com 21 lugares, `web/cidade.js` no lugar dos cartões | direto | prova: no Chrome a 360 px, 21 lugares, menor toque 132 × 60 px, cidade rola 300 px e a página 0
3. V3, V4, V5, V8 | 9 cenários em `web/cenarios.json`, tela em `web/cenarios.js`, arte própria e Fluent Emoji em `web/arte/`; "Ações e ideias" virou "Mais palavras", porque a lista também tem substantivos | direto | prova: no Chrome, 94 de 94 objetos abrem o cartão certo, 9 a 12 por cenário, menor toque 45 px; export falha com palavra ou arte inexistente (2 testes); com o servidor desligado, cidade, 9 cenários e gramática abrem
4. V9 | README em inglês e português com capturas, `roadmap.md` e `limitations.md` no lugar de quatro docs, descrição e tópicos no GitHub | direto | prova: 44 testes rápidos passam, 5 comandos do README rodam, 0 links quebrados, 0 citações a projetos ou estudos pessoais
5. V10 | CI falhou em 2 testes do export: o grafo do CI não tem o vocabulário dos lugares | direto | prova: log do run 52004064274 | o teste passa a pular a checagem dos cenários só quando o grafo não tem vocabulário nenhum; a checagem no export não mudou
6. V10 | merges `mapa` → `correcao-frases` → `main` com CI verde | direto | prova: PRs #2 e #3 mesclados; 10 arquivos da URL pública iguais aos do repositório
