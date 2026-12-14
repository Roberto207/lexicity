# DEFINE: Lexicity, Fase 1 (grafo léxico)

**Status:** aprovado em 2026-12-13
**Data:** 2026-12-13
**Base:** `BRAINSTORM.md`. Os números citados foram medidos em 2026-12-13 com `wn` 1.1.1.

## Objetivo da Fase 1

Carregar no Neo4j o WordNet inglês (`omw-en:1.4`), os níveis CEFR por sentido (Zenodo 17395388) e as traduções PT (`omw-pt:1.4`). Depois, responder pelo terminal e por uma página Streamlit a duas perguntas: o que se sabe de uma palavra, e quais palavras estão abaixo de um conceito até certo nível CEFR.

Critério de pronto: os requisitos R1 a R12 passam no CI, e `eval/fase1_cobertura.md` está gerado.

## Requisitos (EARS)

### Ingestão

- **R1.** O sistema DEVE carregar no Neo4j todos os synsets, sentidos e palavras de `omw-en:1.4`, e todos os sentidos e palavras de `omw-pt:1.4` cujo synset tem ILI igual ao de um synset de `omw-en:1.4`.
  - Contagens esperadas (medidas no `wn`): EN com 117.659 synsets, 206.978 sentidos e 156.584 palavras; PT com 74.012 sentidos e 54.932 palavras (os 43.895 synsets PT casam por ILI).
- **R2.** QUANDO a ingestão terminar ENTÃO o sistema DEVE ter gravado, em cada sentido inglês cuja sense key está no TSV do Zenodo, todos os níveis CEFR que o TSV lista para essa chave (esperado: 10.642 chaves, que correspondem a 10.644 sentidos, porque `Earth`/`earth` e `Sun`/`sun` são sentidos distintos com a mesma chave minúscula do WordNet 3.0; corrigido em 2026-12-13 após a primeira ingestão).
- **R3.** SE uma sense key do TSV não existir em `omw-en:1.4` ENTÃO o sistema NÃO DEVE criar sentido para ela, e DEVE listá-la no relatório da ingestão (esperado: 2 chaves).
- **R4.** QUANDO a ingestão rodar uma segunda vez sobre o mesmo banco ENTÃO o sistema DEVE terminar com o mesmo número de nós e de arestas, por rótulo e por tipo, que a primeira.
- **R5.** SE o MD5 do arquivo do Zenodo for diferente de `e92707225747f54dc15f943e2d9a9685` ENTÃO o sistema NÃO DEVE ingerir nada e DEVE encerrar com código de saída diferente de zero.
- **R6.** QUANDO a ingestão terminar ENTÃO o sistema DEVE gravar no banco um registro da execução com data, versões das fontes (`omw-en:1.4`, `omw-pt:1.4`, Zenodo 17395388 com MD5) e contagens por rótulo.

### Consulta

- **R7.** QUANDO o usuário consultar um lema inglês ENTÃO o sistema DEVE retornar, para cada sentido desse lema: classe gramatical, definição, níveis CEFR, sinônimos ingleses (os outros lemas do mesmo synset, sem o lema consultado), antônimos, hiperônimos diretos e lemas PT.
  - Exemplo de aceite: `hot` (adjetivo, sense key `hot%3:00:01::`) retorna nível `A1` e antônimo `cold`; `kitchen` (sense key `kitchen%1:06:00::`) retorna `A1`, hiperônimo `room` e tradução `cozinha`.
- **R8.** SE um sentido não tiver nível CEFR no TSV ENTÃO o sistema NÃO DEVE exibir nível para ele, e DEVE marcá-lo como "sem nível".
- **R9.** QUANDO o usuário pedir os hipônimos de um synset até a profundidade N, com nível CEFR máximo L ENTÃO o sistema DEVE retornar cada sentido inglês encontrado que tenha pelo menos um nível menor ou igual a L, com o lema, os níveis, a menor profundidade em que aparece e os lemas PT do seu synset.
  - Exemplo de aceite: synset `omw-en-04105893-n` (*room*), N = 2, L = B1 retorna exatamente 13 pares (lema, synset), entre eles `kitchen A1`, `bathroom A1`, `bedroom A1`, `classroom A1`, `restroom A2` e `cabin B1`.
- **R10.** O sistema DEVE expor R7 e R9 tanto por comando de terminal quanto pela página Streamlit.

### Medição e entrega

- **R11.** QUANDO o comando de estatísticas rodar ENTÃO o sistema DEVE escrever `eval/fase1_cobertura.md` com: sentidos com CEFR por nível, sentidos com CEFR que têm tradução PT, com antônimo e com hiperônimo.
- **R12.** QUANDO houver um push para o repositório no GitHub ENTÃO o CI DEVE subir um Neo4j, rodar a ingestão completa e a suíte de `tests/`, e falhar se qualquer teste falhar.

## DEVE / NÃO DEVE

DEVE:
- rodar localmente sem GPU, com `docker compose up` e uma senha definida em `.env`;
- ter etapas de terminal separadas: baixar fontes, ingerir, consultar, gerar estatísticas;
- fazer o terminal e o Streamlit chamarem as mesmas funções de consulta (`~/dev/estudos/projetos_estudo/AGENTS.md`);
- manter no repositório as atribuições de licença (CC BY 4.0 do CEFR, licença do WordNet 3.0, CC BY-SA do OpenWN-PT).

NÃO DEVE:
- chamar LLM em nenhuma etapa da Fase 1;
- versionar no git dados baixados ou dumps do banco;
- inferir ou preencher nível CEFR que não esteja no TSV;
- corrigir ou filtrar lemas PT ruidosos (isso fica para a validação da Fase 2);
- incluir frequência de palavras, cenas, tutor ou interface da cidade.
