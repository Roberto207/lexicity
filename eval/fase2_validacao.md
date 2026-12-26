# Fase 2: validação do conteúdo gerado

Gerado por `lexicity generate report`. 11401 frases, modelo `gemma-4-12b-q8`, revisão `fc034cfff751157913579611efad8462ac1be606`, prompt `e8b1da76fb8d`.

**Quem revisou:** as cenas, as palavras novas e uma amostra de 100 frases de B2 a C2 foram revisadas pelo Claude, não por uma pessoa. A leitura humana (Roberto) foi a do piloto e a conferência de 100 itens de A1 a B1.

## Frases A1 a B1: 4032

| Frase | Itens | % |
|---|---|---|
| `aprovado` | 3055 | 75.8% |
| `suspeito` | 946 | 23.5% |
| `reprovado` | 31 | 0.8% |

| Motivo da reprovação | Itens | % |
|---|---|---|
| `juiz` | 946 | 23.5% |
| `sem_o_lema` | 31 | 0.8% |

| Tradução da palavra no grafo | Itens | % |
|---|---|---|
| `pt_ok` | 2604 | 64.6% |
| `pt_ausente_no_grafo` | 741 | 18.4% |
| `pt_divergente` | 687 | 17.0% |

| Tradução da palavra fora da frase | Itens | % |
|---|---|---|
| `False` | 3725 | 92.4% |
| `True` | 307 | 7.6% |

Fração média de palavras acima do nível: 14.5%.

## Frases B2 a C2: 6612

| Frase | Itens | % |
|---|---|---|
| `aprovado` | 5010 | 75.8% |
| `suspeito` | 1553 | 23.5% |
| `reprovado` | 49 | 0.7% |

| Motivo da reprovação | Itens | % |
|---|---|---|
| `juiz` | 1553 | 23.5% |
| `sem_o_lema` | 49 | 0.7% |

| Tradução da palavra no grafo | Itens | % |
|---|---|---|
| `pt_ok` | 3537 | 53.5% |
| `pt_ausente_no_grafo` | 1622 | 24.5% |
| `pt_divergente` | 1453 | 22.0% |

| Tradução da palavra fora da frase | Itens | % |
|---|---|---|
| `False` | 5994 | 90.7% |
| `True` | 618 | 9.3% |

Fração média de palavras acima do nível: 1.5%.

## Frases sem nível (cenas e palavras novas): 757

| Frase | Itens | % |
|---|---|---|
| `aprovado` | 638 | 84.3% |
| `suspeito` | 115 | 15.2% |
| `reprovado` | 4 | 0.5% |

| Motivo da reprovação | Itens | % |
|---|---|---|
| `juiz` | 115 | 15.2% |
| `sem_o_lema` | 4 | 0.5% |

| Tradução da palavra no grafo | Itens | % |
|---|---|---|
| `pt_ok` | 385 | 50.9% |
| `pt_ausente_no_grafo` | 194 | 25.6% |
| `pt_divergente` | 178 | 23.5% |

| Tradução da palavra fora da frase | Itens | % |
|---|---|---|
| `False` | 700 | 92.5% |
| `True` | 57 | 7.5% |

## Como ler

- `pt_divergente` não é erro comprovado: o português do grafo é incompleto.
- `pt_fora_da_frase` verdadeiro quase sempre é sinônimo; serve para achar incoerências, não para reprovar.
- A fração acima do nível superestima: o nível de cada palavra é o menor entre os sentidos dela.
- O validador não confere se a frase usa o sentido certo; isso fica com os juízes e a leitura.
- `suspeito`: reprovada pelos juízes (`suspeitas.jsonl`); fica no grafo, mas não aparece na consulta nem no app.
- Frases repetidas: 310 textos servem a mais de um sentido (655 itens).

## Cenas: 21, com 1685 itens

| Status | Itens |
|---|---|
| `aprovado` | 909 |
| `sem_nivel` | 734 |
| `fora_da_cena` | 29 |
| `sem_sentido_na_cena` | 8 |
| `fora_do_lexico` | 5 |

## Palavras e sentidos novos: 214

Sentidos com `source = llm` (`lexico_extra.jsonl`), com nível estimado. 155 são de palavras que o WordNet não tem; os outros 59 são sentidos novos de palavras que ele já tinha.

## Resultado da auditoria

Feita em 2026-12-23. O Claude leu os 100 itens sorteados (`fase2_auditoria.md`) e marcou 7 (`fase2_auditoria_claude.md`). Roberto anotou os primeiros da seção A, conferiu os 7 marcados e concluiu que **nenhum é erro grave**. É um desvio do R11, que pede auditoria manual de 50 itens: os demais não foram conferidos um a um por uma pessoa.

| Medida | Resultado |
|---|---|
| `pt_divergente` com a tradução realmente errada | 0 de 50; taxa corrigida próxima de 0% |
| Frases marcadas pelo Claude como sentido diferente da definição | 5 de 100 (A17, A41, B11, B19, B48), nenhuma grave para Roberto |

Com 0 erros em 50, a taxa real de tradução errada entre os divergentes pode ser de até cerca de 6% (intervalo de 95%), o que seria cerca de 1% do total. A divergência vem quase toda do PT do grafo, curto ou estranho (`unpack` só tem `sacar`; `confused`, `perplexo`).

## Leitura de 100 frases de B2 a C2 e das cenas

Feita pelo **Claude, não por uma pessoa**, em 2026-12-23. Os 100 itens foram sorteados (semente 7) entre os 7.263 das partes 3 e 4. **Sério**: sentido, classe ou tradução da palavra errados, ou inglês incorreto. **Leve**: correto, mas artificial ou impreciso.

| Classificação | Itens |
|---|---|
| nenhum problema | 82 |
| leve | 10 |
| sério | 8 |

Com 8 em 100, a taxa real de erro sério fica entre cerca de 4% e 15% (intervalo de 95%): algo entre 250 e 1.100 das 7.263 frases. Um verificador independente (outro agente do Claude) releu 25 itens sem problema e concordou com todos, e apontou 3 dos 8 sérios, antes marcados como leves. O validador aprovou os 8, porque ele confere a presença da palavra, não o sentido.

| # | Palavra | Nível | Validador | Leitura | Frase | Observação |
|---|---|---|---|---|---|---|
| 1 | formulate (formular) | C2 | aprovado | nenhum | The researchers need to formulate a clear hypothesis before starting the experiment. |  |
| 2 | concentration (concentração) | C2 | aprovado | leve | The chemical reaction caused a rapid concentration of particles in the solution. | "rapid concentration of particles" soa forçado |
| 3 | incredibly (incrivelmente) | B2 | aprovado | nenhum | The exam was incredibly difficult, but I managed to pass with a good grade. |  |
| 4 | reversal (reversão) | C2 | aprovado | leve | The sudden reversal of the tide caught the swimmers by surprise. | "reviravolta da maré" não é natural em português |
| 5 | appreciate (apreciar) | C2 | aprovado | **sério** | Only after many years did he truly appreciate the sacrifices his parents made. | `appreciate` aqui é perceber plenamente; a frase traduz certo (compreendeu), mas a palavra veio como `apreciar` |
| 6 | basement (porão) | B2 | aprovado | nenhum | We keep our old camping gear and extra boxes in the basement. |  |
| 7 | treatment (tratamento) | B2 | aprovado | nenhum | The doctor is deciding on the best treatment for her back pain. |  |
| 8 | output (produção) | C2 | aprovado | nenhum | The factory's daily output of smartphones has increased significantly this year. |  |
| 9 | breakthrough (avanço) | B2 | aprovado | nenhum | The scientists made a major breakthrough in finding a cure for the disease. |  |
| 10 | hibernate (hibernar) | - | aprovado | nenhum | Bears hibernate in caves during the cold winter months. |  |
| 11 | primitive (primitivo) | C1 | aprovado | leve | The researchers studied the social structures of primitive tribes in the Amazon rainforest. | "primitive tribes" é uso datado, sem aviso ao aluno |
| 12 | atom (átomo) | B2 | aprovado | leve | An atom is the smallest unit of matter that retains the properties of a chemical element. | a frase só repete a definição |
| 13 | negatively (negativamente) | B2 | aprovado | **sério** | The chemicals were released negatively into the local river system. | "released negatively" não é inglês natural; `negatively` não qualifica assim um despejo |
| 14 | depressing (deprimente) | B2 | aprovado | nenhum | The grey, rainy weather was quite depressing for everyone staying inside all day. |  |
| 15 | alteration (alteração) | C1 | aprovado | leve | The sudden alteration in the weather caused the outdoor concert to be cancelled. | "alteration in the weather": o natural seria change |
| 16 | bloody (ensanguentado) | B2 | aprovado | nenhum | The knight had a bloody sword after the long battle. |  |
| 17 | just (justo) | C1 | aprovado | nenhum | The judge promised to remain just and impartial throughout the entire trial. |  |
| 18 | interim (interino) | C2 | aprovado | nenhum | The interim government was established to manage the country until the next elections. |  |
| 19 | bare (nu) | C1 | aprovado | leve | The children were running around the garden completely bare. | "completely bare": o natural seria naked |
| 20 | distribute (distribuir) | B2 | aprovado | nenhum | The teacher will distribute the exam papers to all the students in the classroom. |  |
| 21 | bounce (rejeitar) | C2 | aprovado | **sério** | The loan application was rejected, so I had to bounce to another bank. | `bounce` é o cheque ou e-mail que volta; a frase usa "ir para outro banco" e a palavra veio como `rejeitar` |
| 22 | peace (paz) | B2 | aprovado | nenhum | The two countries finally signed a treaty to ensure lasting peace in the region. |  |
| 23 | investment (investimento) | B2 | aprovado | nenhum | She decided to put all her savings into a long-term stock investment. |  |
| 24 | attain (alcançar) | C1 | aprovado | nenhum | She worked hard for years to attain her goal of becoming a surgeon. |  |
| 25 | try (julgar) | C2 | aprovado | nenhum | The high court will try the defendant for the crimes committed last summer. |  |
| 26 | politeness (polidez) | B2 | aprovado | nenhum | He was surprised by the lack of politeness shown by the new neighbors. |  |
| 27 | chronic (crônico) | C2 | aprovado | nenhum | He suffered from chronic back pain for many years after his accident. |  |
| 28 | difficulty (dificuldade) | B2 | aprovado | nenhum | The main difficulty in starting a new business is finding enough initial funding. |  |
| 29 | relevant (relevante) | B2 | aprovado | nenhum | Please include all relevant documents in your application for the new job. |  |
| 30 | reject (rejeitar) | B2 | aprovado | nenhum | The committee decided to reject his proposal because it was too expensive. |  |
| 31 | primitive (primitivo) | C1 | aprovado | nenhum | The early software was very primitive and lacked the advanced features we see today. |  |
| 32 | automatically (automaticamente) | B2 | aprovado | nenhum | She automatically reached for her phone when it started ringing. |  |
| 33 | presence (presença) | B2 | aprovado | nenhum | The teacher noted the students' presence before starting the lesson. |  |
| 34 | proceed (prosseguir) | C1 | aprovado | nenhum | Please proceed with your explanation so we can understand the final results. |  |
| 35 | indifference (indiferença) | C2 | aprovado | nenhum | His indifference toward the suffering of others was deeply disturbing to everyone present. |  |
| 36 | approve (aprovar) | B2 | aprovado | nenhum | My parents don't approve of my decision to quit my job without a new plan. |  |
| 37 | devil (diabo) | B2 | aprovado | nenhum | In many stories, the devil is portrayed as a powerful and evil being. |  |
| 38 | appearance (aparição) | B2 | aprovado | nenhum | The actor's sudden appearance at the restaurant surprised everyone. |  |
| 39 | photograph (fotografar) | B2 | aprovado | nenhum | She wanted to photograph the sunset to capture the beautiful colors of the sky. |  |
| 40 | violate (violar) | C2 | aprovado | nenhum | The company was fined because they chose to violate the safety regulations. |  |
| 41 | clumsy (desajeitado) | B2 | aprovado | nenhum | He is so clumsy that he often drops his coffee cup on the floor. |  |
| 42 | export (exportar) | B2 | aprovado | nenhum | The company plans to export its organic coffee to several European countries next year. |  |
| 43 | interpretation (interpretação) | C2 | aprovado | leve | The actor's subtle interpretation of the tragic hero moved the audience to tears. | "interpretação sutil do ator do herói trágico" é confuso |
| 44 | comparison (comparação) | B2 | aprovado | nenhum | The report provides a clear comparison between the two different marketing strategies. |  |
| 45 | package (pacote) | B2 | aprovado | nenhum | The courier delivered a heavy package to my front door this morning. |  |
| 46 | charge (acusação) | C1 | aprovado | nenhum | The prosecutor will present a formal charge of theft against the suspect. |  |
| 47 | pound (bater) | B2 | aprovado | nenhum | The heavy rain started to pound against the windows all night. |  |
| 48 | filthy (obsceno) | C1 | aprovado | nenhum | The comedian was criticized for using filthy language during his stand-up routine. |  |
| 49 | plan (planta) | B2 | aprovado | nenhum | The architect showed us the floor plan of the new office building. |  |
| 50 | train (treinar) | B2 | aprovado | leve | Parents should train their children to be polite and patient in public places. | "treinar seus filhos": o natural seria educar |
| 51 | seize (apreender) | B2 | aprovado | **sério** | The police were able to seize the stolen goods before they could be sold. | a definição é agarrar; a frase usa apreender (confiscar), outro sentido |
| 52 | court (tribunal) | B2 | aprovado | nenhum | The lawyer asked the judge to postpone the hearing in court. |  |
| 53 | calf (panturrilha) | C2 | aprovado | nenhum | The sprinter flexed his calf muscles during the final lap of the race. |  |
| 54 | price (preço) | C1 | aprovado | nenhum | The price of success is often years of hard work and many sacrifices. |  |
| 55 | pour (jorrar) | - | aprovado | nenhum | The water began to pour out of the broken pipe. |  |
| 56 | representative (representante) | B2 | aprovado | nenhum | The representative spoke to the committee about the new environmental laws. |  |
| 57 | crucial (crucial) | B2 | aprovado | nenhum | It is crucial that we find a solution to this problem before the deadline. |  |
| 58 | horrified (horrorizado) | C2 | aprovado | nenhum | She was horrified by the news of the tragic accident. |  |
| 59 | bubble (borbulhar) | C2 | aprovado | nenhum | The boiling water began to bubble as it heated up on the stove. |  |
| 60 | pastry (massa) | C1 | aprovado | nenhum | The baker prepared a buttery pastry to make the crust for the apple pie. |  |
| 61 | sketch (esboço) | C2 | aprovado | nenhum | The author provided a brief sketch of the historical events leading up to the revolution. |  |
| 62 | award (conceder) | B2 | aprovado | nenhum | The committee will award a scholarship to the student with the highest grades. |  |
| 63 | poison (envenenar) | B2 | aprovado | **sério** | The villain planned to poison the king's wine during the royal banquet. | a definição é dar veneno a alguém; a frase envenena o vinho |
| 64 | attendance (frequência) | C1 | aprovado | nenhum | The school monitors student attendance to ensure everyone is learning regularly. |  |
| 65 | recreation (recreação) | B2 | aprovado | nenhum | Playing sports is a popular form of recreation for people living in cities. |  |
| 66 | deep (profundo) | C2 | aprovado | nenhum | The philosopher explored the deep nuances of existential dread in his latest treatise. |  |
| 67 | moral (moral) | B2 | aprovado | nenhum | She made a moral decision to tell the truth even though it was difficult. |  |
| 68 | secure (seguro) | C2 | aprovado | nenhum | The engineers checked the building's foundation to ensure it was structurally secure. |  |
| 69 | organized (organizado) | B2 | aprovado | nenhum | She is very organized and always keeps her workspace tidy and efficient. |  |
| 70 | isolation (isolamento) | C1 | aprovado | nenhum | The social isolation of elderly people in big cities is a growing concern. |  |
| 71 | suspect (suspeitar) | C2 | aprovado | nenhum | The neighbors began to suspect him after he started lurking around the house at night. |  |
| 72 | flatten (achatar) | C2 | aprovado | leve | You should use a heavy book to flatten the pages of the newspaper. | "achatar as páginas": o natural seria alisar |
| 73 | lure (atrativo) | C2 | aprovado | nenhum | The lure of fame often blinds people to the sacrifices required for success. |  |
| 74 | life (vida) | B2 | aprovado | nenhum | The young actors brought so much life to the stage during the final scene. |  |
| 75 | headboard (cabeceira) | - | aprovado | nenhum | I want to buy a wooden headboard for my new bedroom. |  |
| 76 | fascinate (fascinar) | C1 | aprovado | nenhum | The intricate patterns of the ancient architecture fascinated the group of tourists. |  |
| 77 | draft (redigir) | C1 | aprovado | nenhum | The legal team needs to draft a new contract before the meeting on Friday. |  |
| 78 | tense (tenso) | B2 | aprovado | nenhum | She could feel the tense atmosphere in the room before the big announcement. |  |
| 79 | county (condado) | B2 | aprovado | nenhum | The local sheriff is responsible for maintaining law and order throughout the county. |  |
| 80 | shield (escudo) | C2 | aprovado | nenhum | The knight raised his shield to block the heavy blow from the opponent's sword. |  |
| 81 | swallow (engolir) | C2 | aprovado | nenhum | She had to swallow her pride and apologize for the mistake she made. |  |
| 82 | domestic (doméstico) | B2 | aprovado | leve | The government is focusing on domestic issues like education and healthcare. | "questões domésticas": o natural seria internas |
| 83 | birth (nascimento) | C1 | aprovado | nenhum | The birth of the new company changed the local economy forever. |  |
| 84 | precise (preciso) | B2 | aprovado | nenhum | The scientist gave a precise description of the chemical reaction during the lecture. |  |
| 85 | fascination (fascinação) | C1 | aprovado | nenhum | Her fascination with deep-sea creatures led her to become a marine biologist. |  |
| 86 | omit (omitir) | C1 | aprovado | nenhum | The editor decided to omit the last chapter because it didn't fit the theme. |  |
| 87 | monitor (monitor) | - | aprovado | **sério** | I need to buy a new computer monitor for my home office. | a definição é a imagem exibida; a frase fala do aparelho |
| 88 | will (vontade) | B2 | aprovado | nenhum | The human will is tested when we must choose between comfort and our long-term goals. |  |
| 89 | glance (olhada) | B2 | aprovado | nenhum | She took a quick glance at her watch to see if she was late. |  |
| 90 | speculation (especulação) | C1 | aprovado | nenhum | The news about the company's merger is just pure speculation at this point. |  |
| 91 | legally (legalmente) | B2 | aprovado | nenhum | The company must legally protect its intellectual property from being stolen. |  |
| 92 | experimental (experimental) | C2 | aprovado | nenhum | The scientists conducted an experimental study to test the new drug's effects on patients. |  |
| 93 | ratio (proporção) | C1 | aprovado | nenhum | The ratio of students to teachers in this school is very high. |  |
| 94 | bathe (tomar banho) | - | aprovado | **sério** | I like to bathe in the ocean during my summer vacation. | a definição é lavar o corpo; a frase fala de banho de mar |
| 95 | charismatic (carismático) | C2 | aprovado | nenhum | The charismatic leader captivated the audience with his powerful and inspiring speech. |  |
| 96 | nonexistent (inexistente) | C1 | aprovado | nenhum | The ghost was a nonexistent entity that only lived in the children's imagination. |  |
| 97 | consumption (consumo) | C1 | aprovado | nenhum | The government is trying to reduce the consumption of fossil fuels to fight climate change. |  |
| 98 | strive (esforçar-se) | C2 | aprovado | nenhum | We must strive to create a more inclusive environment for everyone in the company. |  |
| 99 | get (entender) | B2 | aprovado | nenhum | I couldn't get what he was saying because the music was too loud. |  |
| 100 | concierge (porteiro) | - | aprovado | **sério** | The concierge greeted the guests and took their heavy suitcases to the room. | a definição é o zelador francês de um prédio; a frase mostra um funcionário de hotel |
