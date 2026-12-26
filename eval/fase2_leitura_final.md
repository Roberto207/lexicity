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
