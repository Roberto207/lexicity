# Loop: primeira versão do mapa publicada e usável no celular

**Status:** concluído em 2026-12-26 (PR #2)
**Uso do plano:** início - | fim -
**Spec:** [MAPA.md](../specs/MAPA.md)

## Contrato (aprovado em 2026-12-26, no plano)

**Fora do escopo e critérios:** M1 a M15, em [MAPA.md](../specs/MAPA.md).

- **Posso sozinho:** editar o projeto; subir o Neo4j local só para exportar e testar; usar o Chrome; criar o projeto `lexicity` na Vercel (conta já logada, plano atual, sem gasto) e publicar **público**.
- **Git:** branch `mapa` a partir de `correcao-frases`; commit sim | push sim | PR sim (base `correcao-frases`) | merge não.
- **Proibido:** gastar dinheiro, apagar dados do banco, comprar domínio.
- **Orçamento:** 25 voltas, 8 por critério, 2 subagentes (sonnet, um por vez).
- **RAM** (7,4 GB, 2,5 GB livres hoje): sem `node_modules` nem servidor de desenvolvimento (`python3 -m http.server`); `docker compose stop` depois de exportar (Neo4j usa ~530 MB); uma aba no Chrome; nada em paralelo.
- **Correção de frases:** o loop dela continua como está; quando cada lote do Kaggle chegar, tratá-lo primeiro, depois `lexicity export` e novo deploy.

## Estado

Voltas: 4/25 | Sem progresso: 0/3 | Só conferindo: 0/3 | Subagentes: 0/2
**Próximo passo:** testar no celular (instalação e voz) e ouvir o que mudar. Depois de cada lote de frases: `lexicity export` e `vercel deploy --prod`.
**Bloqueados:** nenhum.

## Registro
1. M1, M2 | export e teste | direto | prova: 41 testes passam; 21 lugares, 11.401 verbetes, 14 notas
2. M3 a M13 | app em `web/` | direto | prova: no Chrome em 360 px, sem rolagem horizontal, área mínima 96 × 89 px; buscas, voz, "já sei", revisão, reportes e gramática conferidos por script; telas abrem com o servidor desligado
3. M14, M15 | publicado em https://lexicity.vercel.app | direto | prova: 200 em todos os arquivos, página de créditos na URL pública
4. docs e PR | direto
