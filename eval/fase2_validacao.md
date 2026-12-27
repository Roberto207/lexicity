# Fase 2: validação do conteúdo gerado

Gerado por `lexicity generate report`. 14090 frases (as reescritas contam junto com as originais), modelo `gemma-4-12b-q8`, revisão `fc034cfff751157913579611efad8462ac1be606`, prompt `e8b1da76fb8d`.

**No app:** 10628 de 11609 sentidos com frase têm uma aprovada, contando as escritas à mão.

**Quem revisou:** as cenas, as palavras novas e uma amostra de 100 frases de B2 a C2 foram revisadas pelo Claude, não por uma pessoa. A leitura humana (Roberto) foi a do piloto e a conferência de 100 itens de A1 a B1.

## Frases A1 a B1: 5005

| Frase | Itens | % |
|---|---|---|
| `aprovado` | 3648 | 72.9% |
| `suspeito` | 1308 | 26.1% |
| `reprovado` | 49 | 1.0% |

| Motivo da reprovação | Itens | % |
|---|---|---|
| `juiz` | 1308 | 26.1% |
| `sem_o_lema` | 49 | 1.0% |

| Tradução da palavra no grafo | Itens | % |
|---|---|---|
| `pt_ok` | 3089 | 61.7% |
| `pt_ausente_no_grafo` | 1007 | 20.1% |
| `pt_divergente` | 909 | 18.2% |

| Tradução da palavra fora da frase | Itens | % |
|---|---|---|
| `False` | 4576 | 91.4% |
| `True` | 429 | 8.6% |

Fração média de palavras acima do nível: 15.2%.

## Frases B2 a C2: 8209

| Frase | Itens | % |
|---|---|---|
| `aprovado` | 6067 | 73.9% |
| `suspeito` | 2072 | 25.2% |
| `reprovado` | 70 | 0.9% |

| Motivo da reprovação | Itens | % |
|---|---|---|
| `juiz` | 2072 | 25.2% |
| `sem_o_lema` | 70 | 0.9% |

| Tradução da palavra no grafo | Itens | % |
|---|---|---|
| `pt_ok` | 4205 | 51.2% |
| `pt_ausente_no_grafo` | 2101 | 25.6% |
| `pt_divergente` | 1903 | 23.2% |

| Tradução da palavra fora da frase | Itens | % |
|---|---|---|
| `False` | 7385 | 90.0% |
| `True` | 824 | 10.0% |

Fração média de palavras acima do nível: 1.6%.

## Frases sem nível (cenas e palavras novas): 876

| Frase | Itens | % |
|---|---|---|
| `aprovado` | 705 | 80.5% |
| `suspeito` | 165 | 18.8% |
| `reprovado` | 6 | 0.7% |

| Motivo da reprovação | Itens | % |
|---|---|---|
| `juiz` | 165 | 18.8% |
| `sem_o_lema` | 6 | 0.7% |

| Tradução da palavra no grafo | Itens | % |
|---|---|---|
| `pt_ok` | 421 | 48.1% |
| `pt_ausente_no_grafo` | 240 | 27.4% |
| `pt_divergente` | 215 | 24.5% |

| Tradução da palavra fora da frase | Itens | % |
|---|---|---|
| `False` | 801 | 91.4% |
| `True` | 75 | 8.6% |

## Como ler

- `pt_divergente` não é erro comprovado: o português do grafo é incompleto.
- `pt_fora_da_frase` verdadeiro quase sempre é sinônimo; serve para achar incoerências, não para reprovar.
- A fração acima do nível superestima: o nível de cada palavra é o menor entre os sentidos dela.
- O validador não confere se a frase usa o sentido certo; isso fica com os juízes e a leitura.
- `suspeito`: reprovada pelos juízes (`suspeitas.jsonl`); fica no grafo, mas não aparece na consulta nem no app.
- Frases repetidas: 544 textos servem a mais de um sentido (1164 itens).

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

## Leitura de 100 frases aprovadas depois da correção

Feita pelo **Claude (Sonnet 5.6), não por uma pessoa**, em 2026-12-26, por um agente que não escreveu as frases. Os 100 itens foram sorteados (semente 11) entre 10.196 frases visíveis, de todos os níveis, fora as já lidas e as escritas à mão: 81 originais e 19 reescritas. Mesmas definições de **sério** e **leve** da leitura anterior.

| Classificação | Itens |
|---|---|
| nenhum problema | 77 |
| leve | 20 |
| sério | 3 |

Com 3 em 100, a taxa real de erro sério fica entre cerca de 1% e 8,5% (intervalo de 95%). A leitura anterior achou 8 em 100, mas só em B2 a C2 e com outro leitor, então a queda não está provada. A lista foi entregue sem as definições, por falha do sorteio; o leitor as buscou no WordNet pelo id do sentido, menos em 2 itens de IA (`recall` e `bias`), julgados pelo sentido usual. As 3 sérias foram reescritas em `correcoes_frases.jsonl` depois da leitura.

| # | Palavra | Leitura | Frase | Observação |
|---|---|---|---|---|
| 1 | restrain (conter) | leve | The guards tried to restrain the crowd from entering the building. | "conter a multidão de entrar" é regência estranha em português; o natural é "impedir a multidão de entrar" ou "conter a multidão para que não entrasse". |
| 2 | thick (denso) | leve | The forest has a thick growth of bushes that makes it hard to walk through. | "crescimento denso de arbustos" é decalque de "thick growth"; o natural é "vegetação densa de arbustos". |
| 3 | runner (corredor) | nenhum | The runner finished the marathon in under four hours. |  |
| 4 | restart (recomeçar) | nenhum | After the failure of his first business, he decided to restart his career in a different field. |  |
| 5 | solve (resolver) | nenhum | We need to solve this math problem before the class ends. |  |
| 6 | unit (unidade) | leve | Each individual cell is the basic unit of the human body. | "Each individual cell is the basic unit" soa redundante e artificial; o natural é "The cell is the basic unit of the human body". |
| 7 | endurance (resistência) | nenhum | The marathon runners showed incredible endurance during the final miles of the race. |  |
| 8 | electrical (elétrico) | nenhum | The technician is checking the electrical wiring in the old building. |  |
| 9 | specialist (especialista) | nenhum | The company hired a specialist to improve their cybersecurity systems. |  |
| 10 | seat (assento) | nenhum | Please take a seat in the front row of the classroom. |  |
| 11 | winding (sinuoso) | nenhum | The car followed the winding road up the mountain. |  |
| 12 | embarrassed (envergonhado) | nenhum | I felt embarrassed when I forgot his name during the meeting. |  |
| 13 | classification (classificação) | nenhum | The brain uses classification to organize complex information into manageable categories. |  |
| 14 | replacement (substituto) | nenhum | The company is looking for a suitable replacement for the manager who resigned last week. |  |
| 15 | kangaroo (canguru) | nenhum | The kangaroo hopped across the dry grass in the Australian outback. |  |
| 16 | deadly (mortal) | leve | The chemical leak posed a deadly threat to the local environment and wildlife. | pt troca "deadly" por "extremamente prejudicial", que não corresponde a word_pt "mortal"; "ameaça mortal" seria mais fiel à frase. |
| 17 | childhood (infância) | nenhum | I have very happy memories of my childhood in the countryside. |  |
| 18 | suitability (adequação) | nenhum | The committee is currently evaluating the suitability of the candidate for the managerial position. |  |
| 19 | backup (backup) | leve | You should create a regular backup of your important files on an external hard drive. | "create a regular backup" é pouco natural; o usual é "make regular backups" ou "back up your files regularly". |
| 20 | validation (validação) | nenhum | The company needs validation of the new data before we can start. |  |
| 21 | pity (pena) | nenhum | I felt a great sense of pity for the homeless man in the rain. |  |
| 22 | resume (retomar) | nenhum | After the short break, the committee will resume the meeting to discuss the budget. |  |
| 23 | withdraw (retirar-se) | nenhum | The senator decided to withdraw from the debate after the heated exchange. |  |
| 24 | dice (dado) | leve | He rolled the dice to decide who would start the board game first. | "start the board game first" é redundante; bastaria "who would go first". |
| 25 | adjust (ajustar-se) | nenhum | It took me a few weeks to adjust to the new office environment. |  |
| 26 | straight (reto) | **sério** | Please try to keep your back straight while you sit in the chair. | Classe errada: em "keep your back straight", "straight" é adjetivo (predicativo), não o advérbio "sem desvio" pedido pelo sense_id. |
| 27 | bow (laço) | nenhum | I need to tie a double bow on my new sneakers. |  |
| 28 | board (quadro) | nenhum | The teacher wrote the homework on the board. |  |
| 29 | assign (atribuir) | nenhum | The manager decided to assign the new project to the most experienced team member. |  |
| 30 | energy (energia) | nenhum | Solar panels convert sunlight into clean energy for our homes. |  |
| 31 | gift (dom) | nenhum | She has a remarkable gift for making people feel comfortable in any situation. |  |
| 32 | violence (violência) | nenhum | The police were accused of using excessive violence during the protest. |  |
| 33 | application (candidatura) | nenhum | I sent my job application to the company yesterday morning. |  |
| 34 | rudely (grosseiramente) | nenhum | He slammed the door rudely and walked away without saying a single word. |  |
| 35 | lose (perder) | nenhum | I think I lost my keys somewhere in the park. |  |
| 36 | rehearse (ensaiar) | nenhum | The actors need to rehearse the final scene several times before the curtain rises. |  |
| 37 | unwanted (indesejado) | nenhum | The company decided to dispose of all unwanted items in the warehouse. |  |
| 38 | establish (estabelecer) | nenhum | The researchers conducted several trials to establish the validity of their new hypothesis. |  |
| 39 | stage (etapa) | nenhum | The project is currently in the final stage of development. |  |
| 40 | frustration (frustração) | nenhum | He felt a lot of frustration when he couldn't finish the project on time. |  |
| 41 | intolerable (insuportável) | nenhum | The heat in the small room became intolerable after an hour without any air conditioning. |  |
| 42 | skiing (esqui) | nenhum | My brother loves skiing in the mountains during the winter. |  |
| 43 | recall (recall) | leve | The model has a high recall, meaning it finds most of the positive cases. | O usual é "has high recall", sem artigo. |
| 44 | change (trocar de roupa) | nenhum | I need to change my clothes before we go to the party. |  |
| 45 | ride (andar) | leve | I usually ride the bus to go to work every morning. | "ride the bus to go to work" é menos natural que "take the bus to work"; word_pt "andar" isolado é vago e pt usa "vou de ônibus". |
| 46 | improvement (melhoria) | leve | The company is working hard on the improvement of its customer service. | "working hard on the improvement of" é nominalização artificial; o natural é "working hard to improve". |
| 47 | practitioner (profissional) | leve | The experienced practitioner gave us advice on how to manage the complex project. | "practitioner" sem área profissional definida soa vago e artificial no contexto de um projeto. |
| 48 | take (aceitar) | nenhum | She decided to take his advice and start the project immediately. |  |
| 49 | central (central) | nenhum | The hotel is located in the central part of the city. |  |
| 50 | habit (hábito) | nenhum | Checking your phone first thing in the morning has become a daily habit. |  |
| 51 | legacy (legado) | leve | She left a substantial legacy to the local museum in her final will. | "final will" é pouco usual (o comum é "in her will" ou "last will"); "testamento final" é decalque. |
| 52 | foul (falta) | nenhum | The referee blew his whistle and awarded a free kick after the player committed a foul. |  |
| 53 | speed (velocidade) | leve | The speed of the construction project surprised everyone because it finished so early. | Frase artificial e confusa: a "velocidade do projeto" surpreende porque "terminou" cedo. |
| 54 | inspect (inspecionar) | nenhum | The customs officer will inspect your luggage to ensure everything is legal. |  |
| 55 | applaud (aplaudir) | leve | The committee will applaud the new policy for its positive impact on the environment. | "The committee will applaud" como previsão é artificial; o natural seria passado ou presente. |
| 56 | bump (calombo) | nenhum | The old wall had a small bump where a pipe had been removed. |  |
| 57 | tick (tiquetaquear) | nenhum | I could hear the wall clock tick steadily throughout the quiet night. |  |
| 58 | completely (completamente) | nenhum | I completely forgot about the meeting because I was so busy. |  |
| 59 | point (ponto) | leve | The compass needle moved slightly to the north-west point. | Frase artificial: agulha de bússola que "se move para o ponto noroeste" não é uso natural; melhor "pointed to the north-west point". |
| 60 | complete (completo) | nenhum | The hotel offered a complete experience with luxury rooms and a beautiful spa. |  |
| 61 | integration (integração) | nenhum | The integration of new technology into the classroom helped students learn more effectively. |  |
| 62 | password (senha) | nenhum | Please enter your password to access your private account. |  |
| 63 | bride (noiva) | nenhum | The bride wore a beautiful white dress for her wedding ceremony. |  |
| 64 | advertise (anunciar) | nenhum | The company will advertise their new smartphone on social media next week. |  |
| 65 | bias (viés) | leve | The researcher adjusted the bias to help the neural network learn faster. | Tecnicamente impreciso: o viés é um parâmetro aprendido no treino; o pesquisador não costuma ajustá-lo à mão para a rede aprender mais rápido. |
| 66 | feeble (fraco) | nenhum | The old man's feeble voice was barely audible above the sound of the wind. |  |
| 67 | famous (famoso) | nenhum | He is a famous actor who lives in Hollywood. |  |
| 68 | benefit (beneficiar-se) | nenhum | Many students benefit from the extra tutoring sessions before the final exams. |  |
| 69 | save (economizar) | nenhum | I want to save enough money to buy a new car next year. |  |
| 70 | organize (organizar) | nenhum | We need to organize a meeting to discuss the new project next week. |  |
| 71 | platform (plataforma) | leve | The passengers waited on the platform for the train to arrive. | "esperaram na plataforma para o trem chegar" é decalque; o natural é "esperaram o trem na plataforma". |
| 72 | protest (protesto) | nenhum | Thousands of people joined the protest in the city center to demand better wages. |  |
| 73 | buzz (zumbido) | nenhum | I could hear the steady buzz of the refrigerator in the quiet kitchen. |  |
| 74 | toast (torrada) | nenhum | I usually have two pieces of toast with butter for breakfast. |  |
| 75 | exchange (trocar) | nenhum | They decided to exchange phone numbers before saying goodbye. |  |
| 76 | humble (humilde) | **sério** | The king lived a life of humble origins before ascending to the throne. | Inglês incorreto: "lived a life of humble origins" não faz sentido (tem-se origens humildes, ou vive-se uma vida humilde); pt repete o erro. |
| 77 | mean (média) | **sério** | The mean score of the class was eighty percent. | Classe errada: em "mean score", "mean" é modificador adjetivo (médio), não o substantivo "média" do sense_id. |
| 78 | charge (taxa) | leve | The delivery charge for the pizza is five dollars. | "A taxa de entrega é cinco dólares" soa estranho; o natural é "é de cinco dólares". |
| 79 | launch (lançar) | nenhum | The company plans to launch its new marketing campaign with a huge gala event. |  |
| 80 | map (mapa) | nenhum | I need a map to find the nearest train station. |  |
| 81 | adjustment (ajuste) | nenhum | The tailor made a small adjustment to the waist of my dress. |  |
| 82 | preservation (preservação) | nenhum | The preservation of the rainforest is essential for protecting global biodiversity. |  |
| 83 | contact (contato) | leve | The faulty contact in the wire is causing the machine to lose power. | "faulty contact in the wire" é impreciso; o natural é "a faulty contact in the wiring" ou "a bad connection". |
| 84 | crush (esmagar) | leve | The heavy machinery will crush the metal scrap into a compact block. | A ordem natural é "scrap metal", não "metal scrap". |
| 85 | grab (pegar) | nenhum | You should grab your keys before we leave the house. |  |
| 86 | collaboration (colaboração) | leve | The success of the project depends on close collaboration between the two departments. | "colaboração próxima" é decalque; o natural é "colaboração estreita". |
| 87 | accountant (contador) | nenhum | The company's accountant is checking all the expenses for the month. |  |
| 88 | boat (barco) | nenhum | We took a small boat to cross the lake during our vacation. |  |
| 89 | rumor (boato) | nenhum | There is a rumor that the company will close its office next month. |  |
| 90 | shape (moldar) | nenhum | Early experiences often shape a child's personality and future outlook. |  |
| 91 | driver (motorista) | nenhum | The bus driver told the passengers to stay in their seats. |  |
| 92 | therapeutic (terapêutico) | nenhum | The doctor suggested that gardening could have a therapeutic effect on her anxiety. |  |
| 93 | employment (emprego) | nenhum | The company provides health insurance and other benefits as part of your employment. |  |
| 94 | reproach (repreender) | nenhum | She didn't mean to reproach him for his mistakes, but she was very disappointed. |  |
| 95 | sorrow (pesar) | nenhum | She felt a deep sense of sorrow after the passing of her grandfather. |  |
| 96 | enjoy (gostar) | nenhum | I enjoy listening to music in the morning. |  |
| 97 | craving (desejo) | nenhum | After a long week, I had an intense craving for some spicy Thai food. |  |
| 98 | prosperity (prosperidade) | nenhum | The family's prosperity was evident in their beautiful home and many possessions. |  |
| 99 | parrot (papagaio) | nenhum | The colorful parrot can mimic the sounds of people talking in the house. |  |
| 100 | consideration (consideração) | nenhum | She showed great consideration for her neighbors by keeping the noise down late at night. |  |
