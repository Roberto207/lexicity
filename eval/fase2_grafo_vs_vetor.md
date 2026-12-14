# Fase 2: grafo vs busca vetorial em perguntas estruturais

Gerado por `lexicity bench`. Corpus vetorial: 10644 sentidos com CEFR, texto "lema: definição", embeddings `sentence-transformers/all-MiniLM-L6-v2` (CPU). Âncoras sorteadas com semente 42.

O gabarito são as arestas do WordNet, então a consulta ao grafo acerta 100% por construção. O que a tabela mede é quanto a busca vetorial recupera dessas relações sem conhecer as arestas.

| Pergunta | Âncoras (de candidatas) | Grafo | Vetor: R-precision | Vetor: recall@20 |
|---|---|---|---|---|
| hipônimos | 50 (de 892) | 100% | 15.8% | 37.2% |
| sinônimos | 50 (de 2186) | 100% | 74.0% | 100.0% |
| antônimos | 50 (de 745) | 100% | 30.0% | 76.0% |

R-precision: das k respostas certas, quantas aparecem entre os k primeiros resultados do vetor (k = tamanho do gabarito daquela âncora).
