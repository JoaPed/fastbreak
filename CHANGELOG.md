# Alterações

O que muda no site, do mais recente para o mais antigo. Cada mudança que entra no `main` acrescenta aqui uma linha
(regras no `CLAUDE.md`): **quem** — o quê, em palavras de quem usa o site (e o n.º do Pull Request, se houver).

## 2026-12-31
- **João** — Estatísticas do jogo: ordenar por uma coluna da direita já não faz a tabela voltar ao início; o nome do teu lineup deixa de ficar por cima dos números ao deslizar (#58)

## 2026-12-30
- **João** — Historic: as equipas mais variadas (troca de 4 lendas) só começam na próxima run; a run atual fica como estava (#57)
- **João** — Historic: as equipas do grupo variam mais (cada uma troca pelo menos 4 lendas face às outras, antes 2); nas runs anteriores dava prémio em mais dias (#56)

- **João** — Estatísticas do jogo: a negrito (com fundo) só o teu lineup do dia escolhido; os outros Moments que tens ficam com uma bolinha ao lado do nome (#55)

## 2026-12-29

- **João** — Estatísticas do jogo: a coluna por que se ordena fica azul também nas linhas dos teus jogadores (#54)
- **João** — Estatísticas do jogo: botões para ver uma equipa ou as duas juntas e ordenar por qualquer coluna (toca no cabeçalho), como no Sofascore; quem não jogou mostra o motivo (#52)
- **João** — Estatísticas do jogo: nova coluna FG (lançamentos feitos-tentados), ao lado dos triplos (#51)

## 2026-12-28

- **João** — A fazer (várias contas): manda-se da conta que tem mais Moments do jogador (ficam espalhados, menos trocas depois) e, entre um Common e um Rare, o Rare; uma troca marcada já não volta a aparecer por o site achar que passou a carta errada, e as marcadas ficam à vista (feitas) para se desmarcar (#50)
- **João** — Dias com dois objetivos (ex.: 72 REB + 20 AST): o plano já não enche o lineup de quem passa o objetivo fácil; na Tabela, a % de cada jogador pesa cada objetivo pela dificuldade (#49)
- **João** — Classificação de uma run terminada: os dias cujo concurso do Top Shot vinha com a data de outro dia (ex.: o 13.º da Run 5) já não desaparecem quando a run deixa de ser a atual (#48)

## 2026-12-26

- **João** — Jornada ao vivo: a dobradinha, o x10 e o pick do dia continuam a aparecer (no fim, depois dos jogos) (#46, #47)

## 2026-12-25

- **Marquês** — Várias contas: o plano já não põe numa conta um jogador cujos Moments estão trancados (lock) noutra; antes punha-o sem transferência, como se o Moment já lá estivesse. Se alguma vez não houver Moment que lá possa chegar, aparece um aviso na Jornada em vez de ficar calado (#45)

## 2026-12-22

- **João** — Jogadores → Tabela: no PC usa a largura toda (nomes e dias mais largos); mais espaço entre os usos e o 1.º dia quando os dias passados estão escondidos (#44)

## 2026-12-21

- **João** — Quem não jogou nenhum jogo nesta época (com a época já a meio) deixa de ser projetado e sugerido nas compras (ex.: Dariq Whitehead); os titulares da época passada lesionados continuam, para quando voltarem (#43)
- **João** — Médias: quem ainda não jogou nesta época (ex.: Dariq Whitehead, Jared McCain) já não aparece com «N jogos esta época» nem é projetado como se tivesse jogado; os números eram da época passada e faziam-no surgir nas compras (#42)
- **João** — «Últimos jogos» também para quem jogou antes de o site começar a ler os jogos (ou antes de entrar no catálogo, ex.: Dariq Whitehead): a tarefa das médias vai buscar os jogos que faltam ao histórico da ESPN; conta também para a forma (#41)
- **João** — Jornada → Porquê: os «Fora:» já não mostram trocas impossíveis — quem joga nessa noite noutra conta tua (smurf) ou cujo jogo já começou aparece como tal, sem %; antes dizia «rende menos» e uma % que o plano nunca podia usar (#40)
- **João** — Nova página `sonda-lineups.html`: vê se o Top Shot mostra os lineups dos outros antes de o dia fechar (#39)

## 2026-12-20

- **João** — Empréstimos → «Quem tem…»: sai o «×N» (quantos Moments do jogador cada um tem), que não importava (#38)
- **João** — Empréstimos: os usos de um Moment de um amigo já não se dividem pelo n.º de Moments que ele tem (o Giannis de 2 usos aparecia como 1 e não saía no filtro 2+) (#37)
- **João** — Empréstimos com outro aspeto: cada jogador num bloco, cada dono com a raridade e uma faixa dos dias que faltam (livre, ele usa, sem jogo; nas sugestões também os dias em que pedes); filtro também de 3+ usos; só ficam de fora os Commons à venda por menos de $5. Testes do GitHub de novo a passar (#36)
- **João** — Grupo → Empréstimos: «Quem tem…» procura um jogador nos plantéis dos amigos, com os usos do Moment e os dias em que está livre (filtro 2+ / 4+ usos); as sugestões já não incluem Moments que não entram no plano, que quase não ajudam ou que se compram por $2 ou menos (#35)
- **João** — iPhone: a barra de baixo já não fica a meio do ecrã depois de escrever (o teclado deixava o ecrã mais curto) (#34)

## 2026-12-19
- **João** — Ao vivo: o botão de atualizar lê também o placar dos jogos em baixo.
## 2026-12-18
- **João** — iPhone: a barra de baixo deixa de ser «fixa» e passa a ir colada ao fim do ecrã (voltava a ficar a meio ao fazer scroll).
- **João** — Corrigido: o Grupo ficava preso no telemóvel depois de ler a % do Top Shot (a leitura guardada voltava estragada).
- **João** — A % dos lineups do Top Shot sai da cara na Jornada e passa para a ficha do jogador (Resumo); no Grupo fica como estava. Forma sem «últimos 5:». Se um separador falhar a desenhar, aparece o erro em vez de ficar preso em «A carregar…».
- **João** — Leitura mais rápida (leitor v60): os dias do Historic fechados e os do Pro acabados que o site já tem não se leem outra vez.
- **João** — Admin → Ler no Top Shot: botão «Mais usados», só a % dos lineups (uns segundos). Leitor v59.
- **João** — Grupo → Lineups: à direita a % (e quantos) dos lineups do Top Shot que levam o jogador, ordenado por ela; entram também os que ninguém de nós leva; sai o número de quantos de nós o levam.
## 2026-12-17
- **João** — Mais usados do Top Shot: a % dos lineups do dia que levam cada jogador aparece num selo na cara do jogador, na Jornada e em Grupo → Lineups (com a hora da leitura). Lê-se ao ler a classificação (leitor v58; é preciso atualizar o userscript). Grupo → Lineups: nome inteiro, quem o leva por baixo, sem o Topxota.
- **João** — Jornada: ao lado de cada jogador do lineup, a % dos lineups do dia que o levam no Top Shot («Most Used Players»). Leitor v58: lê-a ao atualizar os lugares; é preciso atualizar o userscript.
- **João** — Sonda nova (`sonda-usados.html`) para descobrir de onde vem a lista «Most Used Players» do Top Shot.
- **João** — Ficha do jogador → Porquê: as odds dizem há quanto tempo foram lidas (como o relatório de lesões).
- **João** — Ficha do jogador → Últimos jogos: tocar num jogo abre a ficha desse jogo (as duas equipas, com faltas e +/-).
- **João** — Historic: sai o cartão «Quem seguiu a sugestão» (as sugestões continuam guardadas).
- **João** — Historic: o Topxota (já não usa a app) sai da rotação das equipas do grupo; continua nas classificações.
- **João** — Site em inglês: «days» aparecia como «dias» em várias frases (ex.: «Quem seguiu a sugestão»).
- **João** — Historic: a hipótese mostrada é a de ficar nos prémios (top 20 desde a Run 3), não top 40. Leitor v57: lê o lineup de cada conta mesmo com muitos empates (antes ficava «lineup por ler»); é preciso atualizar o userscript.
## 2026-12-16
- **João** — Cartas entre contas: só manda hoje o que é preciso hoje; os envios ficam para a véspera do dia em que a carta é precisa.
## 2026-12-15
- **João** — Tabela: com os dias passados escondidos, o número de cada dia fica certo; as cores dos dias (ganho/perdido/hipótese) só aparecem com «Resultados»; mais espaço entre os usos e a tabela.
- **João** — Forma: «Quem conta no dia» mostra todos os teus que contam nesse dia (no plano ou com peso), do mais quente ao mais frio, com o que o modelo prevê; mudar de dia no menu passou a funcionar sempre.
- **João** — Cartas entre contas: o plano de envios olha para a run toda e escolhe o caminho com menos envios (ex.: o Rare vai de vez para quem o precisa em vez de mandar uma Common que depois tem de voltar).
- **João** — Site em inglês: o botão «Table» deixava de funcionar depois de ligar «Results» (o valor interno tinha sido traduzido). Corrigido.
- **João** — Plantel: «Resultados» só aparece com uma conta (não em «Todas»); ao ligá-lo, os dias que passaram voltam a aparecer; se a tabela com resultados falhar, volta à tabela simples e diz porquê.
- **João** — Plantel: escolhes a conta (ou «Todas») em botões com a cor de cada conta, Lista/Tabela e um interruptor «Resultados» que mostra na tabela o que cada jogador fez nos dias que passaram (em âmbar), com o dia ganho a verde e perdido a vermelho; a seta ao lado de «Jogador» esconde os dias que passaram; os usos aparecem só com o número.
- **João** — Forma: escolhes qualquer dia da run num menu; as listas só mostram quem conta nesse dia (no plano ou com peso); e há uma procura para ver a forma de um jogador e se nos últimos 5 está acima ou abaixo do que o modelo prevê.

- **João** — Plantel: filtro «Valem a pena na run»: quem está no plano e quem tem usos e algum dia pela frente em que faz 10% ou mais do alvo.
- **João** — As cores das contas ficam, por agora, só no Plantel → «Todas» (lista e tabela).
- **João** — Plantel → «Todas»: uma lista e uma tabela só com os jogadores de todas as contas; a cor da conta que o joga aparece à volta do quadrado (anel dividido quando são duas ou três).
- **João** — Ajustes → Perfil → «As tuas contas»: cor e alcunha de cada conta (só para ti); a cor aparece também nos seletores de conta, em «Mandar de …» e nas trocas do «A fazer» (a experimentar).

## 2026-12-14

- **João** — Historic: o desconto do colecionador é arredondado como no Top Shot (o Rondo, 66 com −5%, custa 63 e não 62; o Alonzo, 70, continua 66).

## 2026-12-12

- **João** — Ao vivo: começa em cada conta que joga hoje, mesmo que a conta que estás a ver tenha o dia marcado sem jogar.

## 2026-12-11

- **João** — Classificação do Historic: as runs que acabaram aparecem só com o nome (Run 3), como no Classic.
- **João** — Classificação do Historic: o menu tem todas as runs do Historic com o nome (Run 1, 2, 3…); numa run que acabou sem lugares guardados, o admin tem «Ler a Run N no Top Shot» e o leitor (versão 56) vai buscar o lugar de cada conta em cada dia dela.
- **João** — Classificação do Historic: o menu escolhe a run do Historic (a atual e as que acabaram), em vez da run do Classic; a run do Historic que acaba fica guardada para não se perderem os lugares dela.
- **João** — Lineups com smurfs: a conta que não joga nesse dia já não prende jogadores («joga na …») com o lineup que a app seguia para ela.

## 2026-12-10

- **João** — Coleção: as lendas do Historic com carta aparecem na lista (no fim de «Todos», no filtro «Lendas» e ao procurar pelo nome), com a carta de cada conta e o desconto que dão.
- **João** — Historic (só o admin): nos dias que acabaram, «Quem seguiu a sugestão» mostra cada conta do grupo, se jogou as 5 lendas que a app lhe sugeriu e em quantos dias desta run o fez (as sugestões passam a ficar guardadas no grupo).

## 2026-12-09

- **João** — Vender → Repetidas: para quem só tem uma conta, a Common ao lado de um Rare do mesmo jogador (que o plano não usa) já conta como carta a mais (encontrado pelo Diogo).
- **João** — Coleção: menus «Ordenar» e «Mostrar» (como no resto da app), com «Duplicados» e «À venda»; os Moments à venda mostram o preço pedido (depois de ler a carteira outra vez).
- **João** — Classificação: prémios do dia que não são créditos (ex.: um pack) passam a aparecer na casa do dia, com o nome do prémio.

## 2026-12-07

- **João** — Menos dados gastos na Supabase (avisou que o grupo passou dos 5 GB/mês): a app só descarrega as odds e os resumos do grupo que mudaram; a tarefa do modelo guarda as odds de uma corrida para a outra; a das lesões só lê as médias de quem joga nesse dia. Nada muda no que se vê.
- **João** — Historic: o desconto do colecionador arredonda para baixo, como no Top Shot (o Alonzo Mourning custa 70, com −5% fica 66; a app dizia 69).

## 2026-12-06

- **João** — A conta principal passa a aparecer com o nome do Top Shot (em vez de «Main»/«Principal»); no A fazer, cada grupo de envios tem um botão para copiar o nome da conta que recebe.
- **João** — Dobradinha (a partir de 7 dez): o modelo passa a prever também quem ganha e por quanto (moneyline e handicap) e tira as apostas de jogos em que vê menos hipótese do que as casas.
- **João** — Dobradinha e x10: a hipótese de cada aposta passa a ser a das casas (sem margem); a da SportsGameOdds às vezes vinha errada (o Stirtz de hoje aparecia com 60% quando as casas davam ~39%).
- **João** — Dobradinha e x10 (a partir de 7 dez): o modelo (ML) dá uma segunda opinião nas apostas de jogadores; as que ele acha que valem menos do que as casas dizem ficam de fora. O aspeto não muda.
- **João** — iPhone: as folhas (ex.: Mudar o lineup) deixam de ficar cortadas a meio com a página por baixo ao fazer scroll; só encolhem quando o teclado está aberto.
- **João** — iPhone: a barra de baixo (Jornada, Jogadores…) deixa de ficar a meio do ecrã ao fazer scroll.

## 2026-12-05

- **João** — Compras: o filtro do escalão ganha «Common · Starter (2 usos)» (Commons com 2 usos pelo ASP) e «Rare» passa a ser só Rares; com 3 usos pelo ASP aparece «All-Star».
- **João** — Classificação do Historic: numa run do Classic que acabou mostra o Historic que se jogou nessas datas (faltava a Run 3).
- **João** — Caixas de procura: ao tocar numa, sobe para o cimo do ecrã, para os resultados não ficarem escondidos pelo teclado.
- **João** — Compras: uma Common que tem 2 usos pelo ASP aparece «Common · Starter» (e 3 usos «Common · All-Star»), em vez de «Rare».

## 2026-12-03

- **João** — Packs: o «Tipo» passa a lista com caixas (ex.: NBA + Lendas ao mesmo tempo); a ordem ganha «Chance de Rare», «Chance de Legendary», «Rares por abrir» e «Legendaries por abrir».
- **João** — Os menus de filtros (Plantel, Packs, Vender) deixam de mostrar quantos há em cada opção.
- **João** — Packs: sai o menu «Mostrar» (loja/mercado/vale a pena); entra o «Tipo» (Todos, NBA, Rookies, WNBA, Lendas) e a ordem ganha «Mais lucro» ($ a mais do que custa) e «Mais à venda».
- **João** — Ao vivo: sem lineup fixo nessa conta, segue o da última previsão antes do 1.º jogo (e o suplente escolhido), em vez de um lineup refeito já com os jogos a decorrer, que punha quem nunca esteve na equipa.
- **João** — Plantel: botão «Todas» nas contas, para ver o plantel de todas as contas ao mesmo tempo (uma por baixo da outra, com o mesmo dia e filtro).
- **João** — Com a app fechada durante os jogos, o dia passa a fechar com o suplente escolhido no lugar de quem não jogou (antes ficava o titular a 0 e contava derrota).

## 2026-12-02
- **João** — Plantel: menu do dia e «Com peso no dia» por defeito (só quem conta nesse dia), «no lineup» em quem o plano põe a jogar, volta a seta da forma; saem os filtros e ordens que não serviam; o dia escolhido deixa de ter contorno laranja (confundia-se com «outra conta»).
- **Pedro** — Plantel: volta a «Tabela» (botão ao lado de «Lista»): todos os nomes e a % do alvo que o plano prevê para cada um em cada dia; contorno = no plano; as categorias de cada dia vão uma por linha. Procurar um nome mostra-o sempre, mesmo sem peso no dia. A escolha fica guardada no aparelho.
- **João** — Coleção: sai a lista comprida do custo de cada lenda ao ler a carteira; no resumo aparece «Lendas Historic N» ao lado dos escalões.
- **João** — Ao vivo: segue sempre o lineup que estava fixo antes do 1.º jogo, mesmo abrindo a app só a meio dos jogos (antes podia mostrar outra equipa, a que o plano calculava nessa altura).

## 2026-12-01
- **João** — Comprar e «Comprar para hoje»: deixam de sugerir jogadores que ainda não jogaram na NBA esta época (p. ex. na G League).
- **João** — Mudar, «Comprar para hoje»: aparecem logo os 5 jogadores que não tens com a melhor previsão para o objetivo do dia e o preço; a % de quanto sobe o prémio da run chega uns segundos depois.
- **João** — A fazer: bolinha em cima à direita para marcar todas de uma vez. Mudar: «Comprar para hoje» já não desaparece quando o plano se refaz (fica o anterior à vista até chegar o novo).
- **João** — Comprar: sai o menu «Para que dia» (não filtrava bem).
- **João** — Comprar: menu «Para que dia» (run toda, hoje ou um dia que vem): só jogadores com jogo nesse dia, com o ganho da run toda. Mudar: quando «Comprar para hoje» não tem nada, diz porquê (preços antigos, nada sobe 1%…).
- **João** — Abrir mais depressa: a biblioteca do Supabase passa a vir do próprio site num só ficheiro (antes vários pedidos encadeados a outro servidor) e os dias e o teu plano da run são pedidos logo ao início.
- **João** — Admin → Tarefas mostra os pedidos mais lentos ao abrir (para saber o que demora com a rede fraca).
- **João** — Com várias contas, quando muda alguma coisa aparece logo uma pré-visualização do plano (feita a partir do que se via, ~20× mais rápida) e uns segundos depois o plano a sério, igual ao de sempre, que a substitui.
- **João** — Abrir mais depressa: a lista dos jogadores (com as médias) fica guardada no aparelho e, ao abrir, só vêm os que mudaram.
- **João** — Mudar: «Comprar para hoje» (e «para o dia N» nos dias que vêm): até 3 jogadores que não tens, que jogam nesse dia e ainda não começaram, com o escalão mais barato à venda, a previsão para o objetivo e quanto sobe o prémio da run (só se sobe 1% ou mais).
- **João** — Abrir mais depressa: a app e a biblioteca do Supabase descarregam ao mesmo tempo que o motor, e as odds e o grupo são pedidos juntos. Quando o plano está a ser refeito aparece «A atualizar o plano…» no topo. Admin mostra também quanto demoram os dados.
- **João** — App mais rápida: quando chegam odds, lesões ou mudanças, o plano é refeito noutro fio (o ecrã já não congela, vê-se o plano anterior até chegar o novo); ao abrir a app sem nada de novo, o plano aparece logo (fica guardado no aparelho).
- **João** — Comprar mais rápido: as runs de ensaio de cada compra (e do carrinho) correm ao mesmo tempo em vários fios do motor, com o mesmo resultado. Admin → Tarefas mostra quanto demora abrir, o plano e as compras neste aparelho.
- **João** — Comprar mais arrumado: três menus pequenos numa linha (o quê, escalão, ordem) e «Máx. por Moment» / «Total a gastar» do mesmo tamanho. Especialistas com menus (estatística e quem mostrar). Packs: o preço máximo escreve-se (vazio = sem limite).
- **João** — Comprar e Vender: os filtros passam a menus numa linha, como no Plantel. Em Vender: a lista, Ordenar (sugeridos, mais valor, nome) e o preço (low ask ou vender já); as opções das trocas só aparecem no Poupar.
- **João** — Historic: uma lenda que acabaste de comprar (ainda sem ler a carteira) já não fica mais barata nas outras contas (ex.: Cousins a 77 em vez de 81).
- **João** — Classificação: o lugar de cada dia volta a aparecer quando o Top Shot manda o dia sem data (ficava só ✓/✕); o leitor manda a hora de fecho de cada dia (leitor v55).
- **João** — Admin: sai a caixa laranja do diagnóstico da leitura dos packs.
- **João** — Historic volta a ser como antes: joga-se com todas as lendas (pelos RP, com o desconto das tuas cartas) e com equipas para cada conta; saem as sugestões «só o que tens / barata / equilibrada / a melhor».
- **João** — Leitura dos packs volta à velocidade de antes (3 packs de cada vez, um pedido de cada vez), por cautela com a conta (leitor v54).
- **João** — Leitura dos packs mais rápida: os pedidos de cada pack vão ao mesmo tempo e lêem-se 4 packs de cada vez (leitor v53).
- **João** — Ficha do pack: volta a hipótese de Legendary, e mostra 0% quando já não falta sair nenhum (antes dizia «<1%»).
- **João** — Ficha do pack mais limpa: sem a % de Legendary nem o texto de baixo; os melhores jogadores são só os que ainda podem sair (antes apareciam os já esgotados). Leitor v52.

## 2026-11-30
- **João** — Admin: o diagnóstico da leitura dos packs já não alarga a página (as listas partem a linha).
- **João** — Tu com várias contas: uma linha por conta com vitórias, esperadas e a % de cada prémio. Jogadores: os números voltam a cada dia (quanto do alvo do dia o jogador faz, em %).
- **João** — O botão do perfil abre a página **Tu**: a run em resumo (toca para os prémios) e uma grelha com Dias, Análise, Runs anteriores, Preferências, Perfil, Admin e Dados, tudo à vista; cada uma abre com «‹ Tu» para voltar.
- **João** — Packs: o valor passa a vir das ofertas de cada Moment (ou do preço médio de venda), nunca de low asks absurdos; tocar num pack abre a ficha numa folha; em cima fica só «N packs valem muito a pena · Ver» e o diagnóstico da leitura vai para o Admin. Leitor v51 (é preciso ler os packs outra vez).
- **João** — Jornada: um jogador em dúvida mostra o que faz **se jogar** (antes aparecia a média já cortada pela hipótese de faltar: o Wemby a 50% com 6 ressaltos em vez de 12); o plano continua a contar com a dúvida.
- **João** — Lesões: a tarefa passa a ser lançada também pelo Supabase (o GitHub saltou os arranques um dia inteiro e o Murray questionável não apareceu). Correr o `schema.sql`.
- **João** — Packs mais bonitos: preços em pastilhas, «vale em média» contra «custa», barra do que falta abrir e, ao abrir um pack, quanto falta de cada raridade (como no Top Shot). Os melhores jogadores numa linha cada, com uma barra do que falta sair. Sai a sonda e a leitura de teste do Admin (leitor v50).
- **João** — Packs: os filtros de loja, mercado e preço já funcionam sem o valor; aparece o low ask do pack; leitura de teste (12 packs) no Admin com o diagnóstico de cada pedido. Leitor v49: os detalhes dos packs vão pelo próprio site do Top Shot (como a página); tenta várias formas dos pedidos dos detalhes e tem uma sonda (Admin) que apanha os pedidos que a página do Top Shot faz aos packs.
- **João** — Packs: lê-se no Admin (uma leitura para o grupo todo, guardada à parte e só carregada ao abrir Mercado → Packs); a lista mostra 50 de cada vez («Ver mais»). Correr o `schema.sql` (tabela `packs_reads`).
- **João** — Leitor v42: lê todos os packs com algum à venda (sem limite) e manda o resultado comprimido quando é grande.
- **João** — NBA Cup: o quadro mais limpo, com os logos das equipas e só o dia da run. Packs: para o grupo vai só um resumo (os 80 com mais valor), para o site não ficar pesado.
- **João** — Run lida no Top Shot: um dia sem data ou com a data de outro já não se perde (fica no dia a seguir, pela ordem de fecho) e a leitura avisa quando isso acontece.
- **João** — NBA Cup com cenários: o cartão mostra o quadro todo (quartos, meias e final, com dia e hora) e a hipótese de cada equipa; o plano conta com os cenários mais prováveis e guarda para as meias e a final os Moments que servem em mais (cada um gasta 1 uso), com o lineup de cada cenário. Toca numa equipa se tens a certeza que passa.
- **João** — Nova aba **Mercado** com Comprar, Vender e **Packs** (saíram de Jogadores). Os Packs: o leitor lê todos (loja e mercado) e mostra quanto vale em média o que sai contra o preço, a hipótese de sair um Rare ou um Legendary, quantos faltam abrir e os melhores jogadores (low ask, ASP, quantos faltam); filtros que se juntam (o que mostra, preço máximo) e ordem (valor, preço, menos por abrir, mais Rare/Legendary). Aviso na Jornada quando algum vale +30% e $5 ou mais. Leitor v41.
- **João** — A aba Run sai da barra de baixo: o botão do perfil abre a run em resumo (vitórias, prémios) e leva aos dias, à análise, às runs anteriores e aos Ajustes.
- **João** — Jogadores (Plantel, Forma, Lesões, Coleção): lista mais simples (sem os números de usos no topo nem as médias em cada jogador); ordenar e filtrar em dois menus; as bolinhas do plano mostram pela cor quanto o jogador pesa nesse dia.
- **João** — Plano: com dois colegas de fora, a subida de um jogador já não se multiplica (o caso dos 4 dos Bulls); fica a maior.
- **João** — NBA Cup: nos dias com "TBD" escolhes quem achas que passa (cartão na Jornada; por defeito a favorita) e o plano conta com essas equipas a jogar, com as médias normais (já não aparecem médias cortadas a meio).
- **João** — x10 do dia: só overs de jogadores dos jogos de hoje, de preferência nas estatísticas dos objetivos do dia.
- **João** — Historic: joga-se só com as lendas de que a conta principal tem carta (pela carteira) e só para a principal. Em «Comprar», sugestões como no Pro: só o que tens, barata, equilibrada e a melhor, com o preço das cartas que faltam.
- **João** — Plano: nos dias da NBA Cup ainda com "TBD" (meias a 8 dez e final a 11 dez), os jogadores das equipas dos quartos entram com a hipótese de a equipa lá chegar (odds dos quartos ou diferença de pontos), para o plano não gastar nem guardar usos às cegas.
- **João** — Pro: a leitura da run e dos preços aparece em todos os aparelhos do grupo, mesmo quando foi feita com o site ainda na run anterior.
- **João** — Dobradinha: o degrau da escada continua do dia anterior, mesmo quando começa uma run nova.
- **João** — Novo **x10 do dia** (3 a 6 apostas de jogos diferentes com odd total perto de 10), por baixo da dobradinha. A dobradinha passa a ser escolhida mesmo antes de a run nova estar lida.
- **João** — Modelo (ML): passa a saber quem falta a cada jogo (relatório de lesões da ESPN) e atualiza-se 3 vezes por dia (manhã, fim de tarde e antes dos jogos). Nos dias das runs ganhou mais dias: +1,6% contra +0,9% do modelo anterior.
- **João** — Modelo (ML): a tarefa das previsões passa de ~1 h para ~15 min por dia (só junta os jogos novos ao treino).
- **João** — Plano: nos dias que ainda não têm odds, as médias de cada jogador passam a ser corrigidas pelo modelo de machine learning (treinado com 5 épocas; descanso, viagens, adversário, colegas em falta, forma), que nos dias das nossas runs escolheu lineups que ganharam mais vezes. Atualiza-se todas as manhãs. Com odds, mandam as odds. Para voltar ao de antes: Ajustes → Preferências → Previsão dos dias sem odds → Só médias.

## 2026-11-29
- **João** — Jogos de hoje: o placar volta a atualizar durante os jogos (a ESPN devolvia o placar guardado de há minutos; e um pedido pendurado deixava-o parado).
- **João** — Experiência de machine learning na pasta `ml/` (não muda o site): um modelo que prevê as estatísticas dos jogadores para os dias ainda sem odds, comparado com o motor atual (ver `ml/README.md` e `ml/RESULTADOS.md`).
- **João** — Historic: o desconto das lendas sai só da carteira de cada conta (Coleção → Ler carteira) — quem não tem a carta paga o preço cheio; já não se marcam cartas à mão. Ao ler a carteira, as lendas que ainda estão na lista da NBA (ex.: quem jogou na época passada) também contam. Ao ler a carteira aparece logo o custo de cada lenda do Historic em cada conta.
- **João** — Odds: a tarefa das odds passa a guardar também a linha de cada casa de apostas (numa tabela à parte, sem gastar créditos), para daqui a umas semanas medirmos qual casa acerta mais. É preciso correr o `supabase/schema.sql` no Supabase.
- **João** — Leitor do Top Shot: os lugares, os dias e os lineups (Classic e Pro) leem-se 3 de cada vez, em vez de um a um, por isso a leitura demora muito menos. Atualiza o userscript (versão 40).
- **João** — Partilhar ao vivo: a imagem já não mostra o banco nem os cadeados.
- **João** — Ao vivo: o placar mostra o lineup que está no Top Shot (com quem entrou do banco); quando alguém fica de fora, um cartão compara o banco com as melhores trocas de quem ainda não jogou (pontos previstos, usos e dias da run que se perdem). Tocar num jogador que ainda pode sair abre as trocas; «Troquei» passa a seguir o lineup novo.
- **João** — Ao vivo: o botão de partilhar faz a imagem de como estamos (feito, barra, vitória agora, quem já jogou e quem entrou do banco).

## 2026-11-28
- **João** — Ao vivo: se um titular fica de fora, o plano conta com o suplente do banco no lugar dele (como o Top Shot faz) e só sugere trocar o titular de fora por alguém que ainda não jogou se valer mais do que o suplente (que assim deixa de entrar).
- **João** — Grupo → Nomes no Top Shot: o nome copiado é o que o Top Shot dá à carteira (✓ confirmado); se o perfil disser outro, aparece ⚠.
- **João** — Prime Video: os quartos de final da NBA Cup (76ers–Hawks e Spurs–Mavericks a 4 dez, Celtics–Pistons e Grizzlies–Trail Blazers a 5 dez) já aparecem com a etiqueta Prime.
- **João** — Grupo: novo cartão "Nomes no Top Shot" com o utilizador de cada conta do grupo (e smurfs); toca para copiar, para as trocas. A ficha de cada conta também tem "Copiar".
- **João** — Lesões: os especialistas do dia aparecem sempre entre o dia e o plantel (também os em dúvida; se ninguém faltar, diz que estão todos a jogar).
- **João** — A fazer: depois do 1.º jogo do dia (lineup fechado no Top Shot) deixa de mostrar o que mandar entre contas e os avisos de lesão desse dia.
- **João** — Canais: o Prime Video passa a vir também do placar da ESPN (apanha os jogos que só se sabem tarde, como a fase a eliminar da NBA Cup), 10 dias para a frente; e os canais leem-se de meia em meia hora à noite, além das leituras da manhã.
- **João** — Jogos de hoje: também diz quando o jogo dá no Prime Video (os ~60 jogos do Prime da época, da lista da NBA), além da Sport TV.
- **João** — Lesões: em Hoje deixam de aparecer os que estão fora; logo a seguir os especialistas do dia e depois o teu plantel na run.

## 2026-11-27
- **João** — Jogadores → Lesões: novo separador com Hoje (os teus do relatório, com a % e «no lineup»), o teu plantel no resto da run (faixa dia a dia: ✕ / % / ✓), «Fora da run toda» numa linha, os especialistas do objetivo do dia que não jogam, e a procura para o resto da NBA.
- **João** — Lesões: deixa de aparecer «Dia a dia» (Day-to-day): mostra-se como «Dúvida» / Questionable, o mesmo 50%; e passar de um para o outro já não manda aviso.
- **João** — Lesões: a ficha do jogador diz de onde vem o estado («relatório da NBA» ou ESPN) e as etiquetas no lineup mostram a probabilidade de jogar (ex.: «⚠ Questionable 50%»).
- **João** — Avisos de lesões no Telegram: mostram a probabilidade de jogar (ex.: «Questionable · 50% to play»), sem travessões; de Day-to-day para Questionable (a mesma coisa) diz só «now Questionable».
- **João** — Lineup: quem está «Pouco provável» (Doubtful no relatório da NBA, ~25%) aparece com ⚠ a vermelho; a «Dúvida» continua a amarelo.
- **João** — Lesões: além da ESPN, o site lê o relatório oficial da NBA (de 15 em 15 min). Passa a distinguir Provável (90%), Dúvida (50%) e Pouco provável (25%) em vez de pôr quase todos a 50%, e sabe mais cedo quem fica de fora ou é liberado.
- **João** — Historic: o desconto das cartas era contado duas vezes (o Top Shot já dá ao leitor os RP com desconto: Mourning 70 → 66, e o site punha 63). Agora usa os RP sem desconto e as equipas voltam a caber nos 350.

## 2026-11-25
- **João** — Historic: o separador «Lendas» abria com o cartão fechado (minimizado de antes) e parecia não fazer nada; agora mostra sempre a lista.
- **João** — Historic: as equipas das tuas contas passam a mudar pelo menos 3 lendas entre si (eram 2); as do resto do grupo continuam com 2.
- **João** — Historic → Comprar: as cartas que já tens (lidas da carteira) deixam logo de ser sugeridas; há uma caixa «Até $» para escreveres o preço máximo; e as sugestões são por conta (a dos botões das contas), com «Main tem Common» quando outra conta já tem essa lenda.
- **João** — Historic: volta o separador «Lendas» (todas as lendas do dia, com o desconto das tuas cartas, «−X%», lidas da carteira). Tocar nele já não fica parado no iPhone.
- **João** — Lineup: com suplente, os titulares em dúvida já não dizem «se não jogar: suplente …».
- **João** — Lineup: o suplente também fica sombreado ao passar o rato por cima, como os titulares.
- **João** — Partilhar no telemóvel: vai só a imagem, sem texto (copiar o texto fazia a partilha falhar no Android e aparecia o «Descarregar ficheiro?»). No computador continua a descarregar.
- **João** — Suplente: a linha do banco já não diz por quem entra (entra por qualquer titular que não jogue). E só sugere quem ainda tem usos nesse dia, contando os lineups do plano nos dias antes (no último dia sugeria quem até lá já os gastava).
- **João** — Comprar → avaliar um jogador (com «Qualquer» escalão): testa cada escalão que serve (mais um igual, All-Star 3 usos, Legendary 4 usos) e mostra-os do melhor para o pior, em vez de só o Rare.
- **João** — Partilhar no Android: abre o menu de partilha (WhatsApp) com a imagem e o texto em vez de pedir para descarregar a imagem.

## 2026-11-24
- **João** — Historic: sai o separador «Lendas» (no iPhone não abria). Fica Equipa e Comprar; para tirar uma lenda do dia ou marcar a tua carta, toca nela na equipa.
- **João** — Suplente com smurfs: um Moment só pode ser suplente numa conta, também a que o tem (o único Sarr era sugerido na JPolas e na Main). Nas outras contas aparece no fim da lista com «⚠ suplente na …».
- **João** — Lineup: o suplente aparece por baixo de um separador «BANCO» tracejado (como na imagem de partilha), menos apagado e com «entra por …».
- **João** — Suplente: tocar num jogador da lista abre a ficha dele (com ← para voltar); para o escolher, usa o «+» à direita (✓ = o escolhido).

## 2026-11-23
- **João** — Partilhar o lineup: o suplente passa para baixo de um separador «BANCO» (tracejado dourado), numa linha mais pequena.
- **João** — Partilhar o lineup: o suplente aparece na imagem (no fim, mais apagado, com «SUPLENTE») e no texto; sai a linha «previsto pelo plano do grupo».
- **João** — Suplente: aparecem todos os que podem ir (antes só os 8 primeiros), com procura por nome ou equipa e «Ver todos»; quem tem a carta a jogar noutra conta nessa noite também aparece, no fim, com «⚠ joga na …» (o plano não o escolhe sozinho).
- **João** — Pôr no lineup: linha curta em cada jogador — usos · dias em que já jogou · dias em que o plano o usa · ⚠ joga na JPolas / sem usos nesta conta.

## 2026-11-22
- **João** — Comprar: os preços pelos usos que o leitor lê passam mesmo para o site (ficavam de fora), por isso aparece o escalão «All-Star · 3 usos» depois de leres os preços.
- **João** — Historic → Comprar: só as 8 cartas de lendas que mais rendem por dólar (uma por lenda), com filtro de preço (até $25/$50/$100/$250). O botão «Lendas» (e os outros) já mudam mesmo com o teclado aberto no iPhone.
- **João** — O canal da Sport TV sai do plantel (lineup) e fica só nos «Jogos de hoje».
- **João** — Partilhar o lineup: imagem nova no estilo do cartão (objetivo e total previsto, anel da vitória com a bola, letra do site) e o texto passa a dizer o previsto, a vitória e os 5.
- **João** — Jogos de hoje: o canal da Sport TV aparece em todos os jogos que dão lá (antes só aparecia no jogador do lineup).
- **João** — Ao vivo: quando o lineup já bateu o objetivo do dia (ex.: 49/48 REB) a vitória mostra 100% em vez de 99% (o que já se fez não volta para trás).
- **João** — Ao vivo: se um titular não joga (o jogo acaba e ele não está na ficha), passam a contar os números do suplente, como no Top Shot; a linha diz «não jogou · conta o Drummond (suplente)». O dia fechado pelas estatísticas também conta o suplente. O suplente fica guardado quando começa o 1.º jogo.

## 2026-11-21
- **João** — Jornada: etiqueta amarela com o canal (ex.: «▶ SPORT TV 2») no jogador cujo jogo dá na Sport TV, antes e durante o jogo. Vem do guia da Sport TV, lido com a tarefa do calendário (3 vezes por dia).
- **João** — Ao vivo: cada leitura pede a ficha nova à ESPN (antes a cache podia devolver a de há uns minutos) e o jogador mostra o relógio do jogo (ex.: «Q2 5:12»), para se ver até onde vão as estatísticas.
- **João** — Ao vivo: botão pequeno ↻ ao lado de «Ao vivo» para ler já as estatísticas (sem esperar pelos 2 minutos).
- **João** — Suplentes com smurfs: uma carta só é suplente numa conta (o Drummond, que só está na Main, aparecia na Terose e na JPolas) e o «Para fazer» mostra o envio do suplente de todas as contas.

## 2026-11-20
- **João** — Para fazer: um Moment que marcaste como mandado e que a carteira, lida depois, ainda mostra na outra conta volta a aparecer por fazer (o suplente dizia «Mandar de …» e não aparecia na lista).
- **João** — Dobradinha: nenhuma das apostas abaixo de 1,2 (a partir de amanhã; a de hoje fica).
- **João** — Historic: a sugestão passa a ser a equipa com mais pontos esperados (escolher pela «hipótese de prémio» das simulações era pior: nos 28 dias do arquivo ia aos prémios 2 vezes, assim 5); os pontos e a hipótese de prémio mostrados são os que se esperam mesmo (antes prometiam ~30% e saía ~18%); e cada conta do grupo joga uma equipa diferente (troca pelo menos 2 lendas, a ordem roda todos os dias), para a sorte calhar a alguém do grupo: no arquivo, com 5 equipas alguém ia aos prémios em 11 dias de 28, contra 5 todos com a mesma.

## 2026-11-19
- **João** — Jornada: por baixo do plantel vem primeiro o «Para fazer», depois a dobradinha e o pick do dia.
- **João** — **Dobradinha do dia** na Jornada, acima do Pick do dia: duas apostas de jogos diferentes (quem ganha, handicap ou linha de um jogador) com odd perto de 2, escolhidas às 7h com as odds da SportsGameOdds; no dia seguinte vê-se se bateu e a escada sobe (até 8 degraus) ou recomeça. Guarda o acerto real contra o previsto em cada run. A odd é a mediana das casas (o consenso saía alto demais).
- **João** — Suplente com várias contas: se já o jogaste e nessa conta só há um Common, diz «Mandar o Rare de …» (a 2.ª jogada precisa dele), e o suplente que tem de vir de outra conta aparece no «Para fazer».
- **João** — Comprar: «NOVO» em azul (já não se confunde com o preço) e o n.º do Moment como «2.º Rare»; num jogador que tens noutro escalão, «1.º Rare · +1 uso».
- **João** — Comprar: «Novo» nos jogadores que ainda não tens; o n.º do Moment que compras contado no mesmo escalão («Rare n.º 2» quando tens 1 Rare e 2 Commons) em vez de «2.º Moment»/«+1 Moment»; o detalhe de uma compra mostra as cartas que já tens dele e em que conta; novo escalão **All-Star · 3 usos** (Moments de ASP de 50 a 300 $; precisa do leitor v39 e de ler os preços outra vez), e o preço de cada escalão passa a ser o mais barato com esses usos (p. ex. um Common de ASP > 10 $ conta como 2 usos).
- **João** — Comprar: o «?» explica cada filtro numa lista (Todos, Reforçar os teus, escalão, ordem, máximo por Moment, para gastar, os botões).

## 2026-11-18
- **João** — Sonda dos packs (`sonda-packs.js`, só leitura de dados públicos do Top Shot) para descobrir onde estão os packs, o low ask e a circulação.
- **João** — Suplente com várias contas: diz de que conta mandar o Moment dele («Mandar de Terose»), de preferência de uma conta que não o joga nessa noite; se todas as que o têm o jogam, avisa («Já joga em …»). Também na escolha do suplente.
- **João** — Os últimos jogos e as médias deixam de ficar um dia atrasados: as tarefas com hora marcada (estatísticas às 6h, 9h e 12h; odds às 7h, 16h e antes do 1.º jogo) passam a ser acordadas pelo Supabase à hora certa, porque o GitHub as atrasava até 9 horas.
- **João** — Odds dos jogadores vêm agora da SportsGameOdds (grátis, muito mais leituras): às 7h e às 16h (hoje e amanhã) e outra vez até 2 h antes do 1.º jogo, que é quando chega o aviso no Telegram; o botão «Ler odds» também a usa. A The Odds API fica de reserva.
- **João** — Pro → Quem entra?: preço bem à vista ao lado do nome (verde se compras, azul se tens), as stats que se esperam de cada um nos objetivos do dia e quanto a vitória sobe.
- **João** — Pro: sem ensaios. As regras de cada dia vêm só da leitura do Top Shot; sem leitura desta run, o separador diz que falta ler (em Ajustes → Admin → Run nova) em vez de inventar regras.
- **João** — Modo Natal desligado para todos (volta melhorado mais perto do Natal); quem quiser liga em Ajustes → Preferências → Modo Natal → Ligado.
- **João** — Comprar com várias contas: conta com as raridades de cada carta. Com 1 Rare e 2 Commons do mesmo jogador em 3 contas, um 2.º Rare já aparece (deixa duas contas fazerem a 2.ª jogada na mesma noite).
- **João** — Comprar → Avaliar um jogador: quando já o tens em todas as contas, diz quantos Moments tens dele e porque mais um do mesmo escalão não muda nada (e responde logo, sem refazer a run).
- **João** — Comprar → Melhorar os teus: com 3 ou mais contas, sugere também mais um Moment de quem já tens em 2 contas (p. ex. um 2.º Luka Rare), para a outra conta o jogar na mesma noite; antes só sugeria quando tinhas 1.
- **João** — Modo Natal: o lineup volta a ver-se todo no telemóvel (o campo com a árvore fica por trás do título, sem ocupar espaço); com várias contas, a linha "Lineup · Porquê · Comparar" fica colada às contas.

## 2026-11-17
- **João** — Modo Natal ligado para todos já (de 15 de novembro a 6 de janeiro; quem não quiser desliga em Ajustes → Preferências); neve nos dias da run e bengala no dia escolhido; a linha "Lineup · Porquê" ocupa menos e vê-se mais do campo; carregar muito tempo na barra de baixo já não seleciona o texto.
- **João** — Modo Natal: o lineup volta ao sítio de sempre; o campo com a árvore de Natal fica de fundo no cartão do dia, por baixo do texto; a página já não desce no topo e o Pai Natal passa por trás, de 8 em 8 segundos.
- **João** — Modo Natal: o cartão do dia mostra o campo de basquetebol com neve e a árvore de Natal (sai a grinalda e as luzes); mais neve, o Pai Natal passa de 12 em 12 segundos, a lua já não fica cortada; no fim da página volta a árvore com a cabana.
- **João** — Modo Natal: a página já não desliza para o lado no iPhone (o trenó saía pela direita); o gorro fica em cima da foto, sem tapar a cara; neve em 4 camadas, macia e sem flocos cortados; no fim da página, um campo de basquetebol com neve (noite e dia).
- **João** — Modo Natal (Ajustes → Preferências: Em dezembro, Ligado ou Desligado): neve a cair, grinalda no topo, Pai Natal com as renas, luzes de cor no cartão do dia, gorros nos jogadores, bola com gorro na vitória e paisagem de Natal no fim da página. Em dezembro liga sozinho até 6 de janeiro.
- **João** — Leituras do Top Shot (Admin) em três botões: Dia a dia (todas as manhãs), Preços (jogadores, cartas, Pro e lendas do Historic, de 3 em 3 dias) e Run nova. Corrigido o $NaN nos preços das cartas das lendas (Historic → Comprar). Leitor v38.
- **João** — Ler as odds no Admin passa a correr na hora (o Supabase acorda a tarefa no GitHub); falta o João guardar a chave do GitHub no Vault do Supabase e correr o `schema.sql`.
- **João** — Suplente: cada opção mostra o jogo dele e os usos: "2 usos a mais (plano: dia 5)" quando sobram, "uso do dia N" quando tira um uso a outro dia.
- **João** — Suplente mais curto: um 6.º jogador esbatido por baixo dos 5 ("Suplente · entra por …", com o que deve fazer se entrar); tocar abre a lista das alternativas, com o substituto direto primeiro ("Direto": o colega de equipa que mais sobe sem quem está em dúvida) e um ✓ no escolhido. Quando falta um titular, os colegas de equipa dele contam pelo que fizeram nos jogos sem ele (ex.: Precious Achiuwa sem o Sabonis), também no resto do plano.
- **João** — Suplente: na Jornada, por baixo dos 5, o plano sugere o suplente do dia (entra pelo 1.º titular que não jogar e só gasta um uso se entrar), de preferência um que não tire usos ao resto da run; tocar mostra os outros e deixa escolher.

## 2026-11-16
- **João** — "Run e prémios" (Admin) lê também o Historic e o Pro; o leitor apanha sempre a run mais nova de cada um (antes podia ficar na que acabou). Leitor v36.
- **João** — Classificação no telemóvel: só a coluna das contas fica fixa e leva o lugar na run (73.º · 10 ✓ · $10); a coluna da run só aparece em ecrãs largos.
- **João** — Run nova: a Classificação deixa de mostrar os lugares da run anterior, e a prioridade Automática vai para a conta principal até haver lugares desta run.
- **João** — Classificação: ao deslizar, já não se vê nada dos dias por trás das colunas da conta e da run (nem nos cantos entre linhas).
- **João** — Classificação: os prémios da run aparecem sempre (também na Run 2), sem pôr nada à mão: quando nenhuma leitura os guardou, valem os da Classic (1.º $2000 … 71.º–120.º $10, 121.º–150.º $5, 151.º–250.º $2).
- **João** — Classificação: o Historic volta ao normal; ao deslizar o Classic já não se vê o verde dos dias por trás da coluna da run.
- **João** — Prémios da run: a leitura "Run e prémios" guarda-os para depois de a run acabar (e partilha-os com o grupo); se faltarem, o admin pode pô-los à mão ("Pôr à mão", ex.: 73 10, 107 10, 189 2).
- **João** — Classificação: ao deslizar para a direita, a coluna da run fica fixa ao lado da coluna das contas.
- **João** — Classificação: cada leitura nova guarda os prémios da run que já se conheciam, para não se perderem quando a run acaba (o Top Shot deixa de os dar).
- **João** — Classificação: quando a run acaba, os prémios da run (e a zona verde) deixam de desaparecer. O Top Shot deixa de os mostrar e a leitura nova vinha sem eles; agora ficam os da última leitura que os tinha.

## 2026-11-14
- **João** — Compras: deixa de contar o "custo real" (revenda à oferta mais alta), porque o grupo não revende depois da run. A ordem "Mais por dólar" volta a usar o preço; a oferta mais alta só aparece na ficha da compra, como informação.
- **João** — Compras: as que não mudam nada na run ("esperadas 19,7 → 19,7") deixam de aparecer na lista e nas Melhores compras. Em inglês os preços passam a usar ponto decimal ($2.40).

## 2026-11-13
- **João** — Jornada: "Não vou jogar este dia" (por baixo do lineup, antes dos jogos). O plano deixa de contar com esse dia e guarda os usos para os outros; o dia fica com "não" na faixa e um aviso com "afinal jogo" para voltar atrás.
- **Pedro** — Ler carteira: o resultado diz logo quantos Moments estão trancados e de que jogadores (por conta), ou avisa se não deu para ver os trancados.
- **João** — Moments trancados (lock de 1 ano no Top Shot): ao ler as carteiras, o site vê quais estão trancados. Esses nunca entram nas transferências nem no "A fazer", não aparecem no Vender e cada conta só os joga se os tiver; a ficha do jogador marca-os como "trancado". Quem tem Moments trancados (ex.: o Pedro) tem de ler a carteira outra vez (Jogadores → Coleção → Ler carteira).
- **João** — Comprar pelo **custo real**: o leitor (v35) lê também a oferta mais alta de cada Moment à venda, e "Mais por dólar" passa a contar o que perdes — o preço menos o que recebes ao revender à oferta (com os 5% de comissão). Um Rare de 20 $ com oferta a 17 $ custa cerca de 4 $. Cada linha mostra o preço e o custo real; "Tenho para gastar" continua a contar o preço que pagas. Precisa de atualizar o leitor e ler os preços outra vez.
- **João** — Corrigido: com um lineup de hoje incompleto (poucos usos, o plano guarda jogadores para outros dias), o site podia ficar a trocar sozinho entre dois lineups sem parar, a gravar o plano de cada vez. Agora troca uma vez e fica; o histórico do dia perde as voltas repetidas.
- **João** — Plano com poucos usos: a pesquisa passa a **mudar um jogador de dia** (sai de um dia onde pesa pouco e fecha o lineup de outro). Antes espalhava usos por dias perdidos; em rosters curtos (smurfs) o plano junta-os em lineups completos e ganha mais dias. Com usos de sobra fica igual.
- **João** — Comprar por valor: com os preços lidos no Top Shot, a lista escolhe para cada jogador o **escalão que mais rende por dólar** (Common, Rare ou Legendary), mostra o preço e o que a run sobe por dólar, e ordena por aí (ou só pelo ganho). Novo campo **Tenho para gastar**: a app monta o conjunto de compras que cabe nesse valor e refaz a run com todas juntas.
- **João** — Estimativas afinadas com 30 mil jogos reais: objetivos ligados (FGM + FGA, 3PM + 3PA) contam como um só, a forma pesa conforme a estatística, sem quebra nos jogos seguidos, e os colegas de quem falta sobem (suplentes mais do que titulares); quem volta de paragem conta menos no 1.º jogo. "Em que se baseia" explica cada passo.
- **João** — Aspeto: linhas de compra mais curtas (escalão, preço e ganho por dólar), uma só linha entre jogadores no cartão do lineup, botão "Sugestões" numa linha, listas do Plantel e da Forma sem quebras a meio; percentagens em % onde ainda dizia "pp".

## 2026-11-12
- **João** — Nova tarefa manual "Dados para medir o motor": junta jogos reais, odds já lidas e os dias das runs para testar as estimativas do site contra o que aconteceu (não muda nada no site nem gasta créditos).

## 2026-11-10
- **João** — "Se não jogar: …" e as dicas de baixas já não sugerem quem a carta põe a jogar noutra conta nessa noite (ex.: o Booker, que joga na JPolas).
- **João** — Lesões e forma: nova secção **Sobem com as baixas** — quem faz bem mais do que o costume nos jogos em que falta um colega habitual que hoje está fora (ex.: sem o Sabonis, os ressaltos do Achiuwa), com os usos que tens; a dica aparece também na lista do "Mudar lineup". A tarefa das estatísticas passa a juntar estes números desde o início da época. "Fora deste dia" tem um botão **Repor todos** no fim.

## 2026-11-09
- **João** — Lineup: quando um jogador já não tem usos nesta conta, o aviso diz quantas vezes já jogou e em que dias o plano o usa (antes falava da outra conta, o que confundia).
- **João** — As estatísticas e médias da NBA passam a atualizar três vezes por manhã (07:13, 09:17 e 12:13 UTC): o GitHub andava a atrasar a tarefa das 09:17 até à tarde, e os jogos da noite só entravam ao fim do dia.

## 2026-11-08
- **João** — Histórico do lineup: só mostra as trocas da conta em que estás.
- **João** — Lineup com várias contas: já dá para pôr quem a carta põe a jogar noutra conta nessa noite (ex.: o Gobert na principal quando estava na Terose); a outra conta larga-o, o plano dá-lhe outro e o aviso lembra de mudar lá no Top Shot. Quem ainda não jogou esta época, não está nas lesões e não tem odds (ex.: Westbrook, retirado mas ainda num plantel da ESPN) fica fora do plano.

## 2026-11-07
- **João** — Historic → Comprar: quando nenhuma carta muda o prémio, uma nota diz porquê (em quantos dias já estavas no top 40 e quanto faltou no dia mais perto de entrar, contra o que o desconto dava).
- **João** — Historic: separadores Equipa / Lendas / Comprar. Em **Comprar** ("Vale a pena comprar?"), para a conta principal: que carta de cada lenda (Common −5%, Rare −10%, Legendary −15%, Ultimate −20%) te dava mais pontos, quantos dias no top 40 e o prémio a mais, com o preço da carta; conta os dias desta run e os das runs anteriores. Quem tem uma só conta não vê "outras equipas" com mais pontos que a sugerida. Cada lista tem um botão para minimizar. Leitor v34: lê os preços das cartas das lendas.
- **João** — Mudar o lineup: o × solta logo o cadeado ("manter" volta a pô-lo); se fechares sem escolher quem entra, quem saiu fica fora do dia e o plano põe o melhor a seguir; a contagem de fixados só conta quem está no lineup e joga nesse dia.
- **João** — Histórico do lineup: as mudanças feitas por ti e as trocas de quem fica de fora mostram o efeito na run (run +X% / −X% nas vitórias esperadas), como as trocas que o site propõe.
- **João** — Pro: o site usa a leitura mais recente das regras da Pro que bata com a run; uma leitura de outra run (de qualquer pessoa do grupo) já não faz voltar ao ensaio. As Sugestões avisam quando não há preços para o dia.

## 2026-11-06
- **João** — Mudar o lineup: o cadeado de quem não joga nesse dia (lesionado, sem jogo) já não conta para os 5 fixados nem bloqueia as trocas, e sai quando mexes nos cadeados.
- **João** — Pro: "O que já tens para o dia N" mostra só as tuas cartas que contam nesse dia, com o low ask, a conta, a projeção e se servem (na sugestão, útil, pouco útil, sem jogo).
- **João** — Pro: o placar do dia segue o teu lineup (quanto custa à esquerda e a vitória no anel). Botão "Sugestões" com três lineups (Barata, Equilibrada e A melhor), com a vitória e o custo total, e "Usar a …".
- **João** — Classificação: separador Pro (só as contas principais), com o lugar na run e em cada dia e os créditos ganhos. O leitor (v33) lê-a com os lugares.
- **João** — Vender: filtro "Vendas rápidas" (conta com a oferta mais alta em vez do low ask, mostra quanto recebes e, ao carregar, quanto perdes face a esperar pelo low ask).
- **João** — Pro: "Mudar o lineup" como no Classic (no placar e no cartão Equipa). A folha tem × para tirar, "Adicionar jogador" com "manter" e "Voltar à sugestão". O «Quem entra?» mostra logo o low ask de cada jogador. A faixa tem a run toda: os dias passados mostram a equipa que escolheste.
- **João** — Pro: cartão Equipa no dia, como o lineup do Classic. Mostra as tuas cartas que contam e as que podes comprar (com o preço desse dia), o total a gastar e as cartas que estão noutra conta e têm de ir para a principal (só a principal joga o Pro). Tocar num jogador mostra a carta (low ask) e "Trocar" abre o «Quem entra?», com a vitória da equipa com cada um. Também há a troca rápida: vender a tua da mesma raridade pela oferta mais alta e comprar a do dia.
- **João** — Vender: a oferta mais alta (vendes já) em todas as listas e na folha de cada troca.
- **João** — Leitor v32: preços do Pro por dia (a carta mais barata que conta pela regra de cada dia, set e escalão ou emblema) e a oferta mais alta de cada edição nas Cartas (ASP).
- **João** — Vender → Repetidas: por raridade (dois Commons, dois Rares…) e só as cartas que o plano não usa; as mais raras primeiro. Um Rare e um Common do mesmo jogador já não são repetidas.
- **João** — Pro: os dias com emblema (Rookie Year, Top Shot Debut…) contam as cartas que têm esse emblema. O leitor (v31) lê os emblemas de cada carta com as Cartas (ASP) no Admin.
- **João** — Vender → Poupar e Rara a mais: as cartas à venda contam outra vez os usos pela raridade (Rare 2, Legendary 4); antes só contavam pelo ASP e quase não apareciam trocas.
- **João** — Vender: "preços há …" conta com a leitura de preços de quem a fez no grupo (dizia "por ler" a quem não leu).
- **João** — Jornada: a ficha de cada jogador tem "Cartas" (as tuas cartas dele, em que noites cada conta o usa, "Ver se compensa um 2.º Moment" e o mercado).
- **João** — Vender → Poupar com Filtros (botão por cima da lista): aceitar raridade mais baixa (desligado), contar usos pelo ASP com folga (ligado) e mostrar subidas de raridade sem pagar mais (desligado).
- **João** — Vender → trocas mais seguras: a carta comprada tem de dar os usos pelo escalão, ou pelo ASP com folga (o dobro do mínimo da faixa); só aparecem poupanças de pelo menos $3 e 25% do preço.
- **João** — Leitor v30: a leitura de todos os dias traz os packs da run (5, 9, 12 vitórias) e o site acerta sozinho os patamares (prémios, sugestões, compras, gráfico).

## 2026-11-04
- **João** — "Run e prémios" acerta os patamares de vitórias de uma run que já está no site para os packs do Top Shot (5, 9, 12), em vez dos da run anterior.
- **João** — Ajustes → Preferências → Jogar para: cada conta escolhe entre os prémios da run (como até agora, por defeito), a classificação (o máximo de vitórias) ou um patamar (5V, 9V, 12V) com o menor risco. Jornada sem "Enviar no Top Shot" (as trocas mandam-se na Coleção). "Muda noutros dias" com um dia por linha, caras de quem sai e entra e a vitória desse dia.

## 2026-11-03
- **João** — Link joaped.github.io/fastbreak/#ler: abre o site e começa sozinho a leitura de todos os dias no Top Shot (admins), para uma automatização dos Atalhos do iPhone às 7:00.

## 2026-11-02
- **João** — Pro a sério (leitor v29): o "Run e prémios" e os "Preços do Pro" leem os dias do Pro com os objetivos e as cartas que contam (sets e escalões, ou emblemas); a Jornada → Pro deixa de ser ensaio. Saiu o aviso "Run lida no Top Shot" do Admin.
- **João** — Leitor v28: tenta outra vez quando um pedido ao Top Shot falha por rede (um dia podia ficar sem objetivos).
- **João** — Sonda dos objetivos, versão 2: pede o pormenor de cada dia da run nova (Classic e Pro) e mostra os objetivos de cada um.
- **João** — Leitor v27 e "Run e prémios": a run nova traz os patamares de vitórias do Top Shot (packs aos 5, 9 e 12 vitórias) em vez dos da run anterior.
- **João** — Sonda dos objetivos (docs/sonda-objetivos.html): favorito que só lê, para ver onde o Top Shot dá os objetivos dos dias da run nova.
- **João** — Leitor v26: lê os objetivos de cada dia da run nova e acha a run nova do Historic, mesmo pela parte pública do Top Shot.
- **João** — O plantel é o mesmo em todas as runs: a run nova traz-o sozinha (sem aviso), com os usos todos de volta; só muda quando alguém lê a carteira.
- **João** — Classificação por runs: em Grupo → Classificação escolhe-se a run numa lista (Classic e Historic); a Run 1 mostra-se com os lugares, os dias e o dinheiro ganho. O site abre sempre na run atual e "Atualizar com o Top Shot" lê sempre a run atual. Leitor (v25) acha a run nova mesmo sem a lista das runs ativas.
- **João** — Pasta `notas/` com o que o Claude foi aprendendo (API do Top Shot, regras de usos, picks, preços, história do site), para qualquer Claude que trabalhe no site.
- **João** — FB lugares: a página mostra a versão atual do leitor e a caixa laranja no Top Shot também (v24), para saberes se tens o script certo.
- **João** — Atualizar com o Top Shot já não fica parado em “Toca em Leaderboard”: lê pela parte pública do Top Shot, sem precisar da sessão (só as trocas precisam). Script automático na versão 24.
- **João** — Sonda da sessão (docs/sonda-sessao.html): favorito que só lê, para ver porque o leitor fica parado em “Toca em Leaderboard” e se ainda se lê a Run 1.
- **João** — Atualizar com o Top Shot lê a run do site (pelo 1.º dia), mesmo com a Run 2 já a decorrer: dá para ler os resultados da Run 1 que acabou. Script automático na versão 23.
- **João** — Sonda das runs, versão 2: anota todos os pedidos da página desde o início (também GraphQL do Fast Break antigo).
- **João** — Sonda das runs (docs/sonda-runs.html): favorito que só lê, para ver como o Top Shot mostra uma run que já acabou (runs ativas e pedidos da página ao abrir a Run 1 e a classificação).
- **João** — Ler no Top Shot abre a página do Fast Break da NBA (nbatopshot.com/fastbreak?league=nba; a /fastbreak sozinha ia para o /play, vazio sem run a decorrer). O leitor (v22) lê os lugares de uma run que já acabou (e do Historic) pela run que o site já conhece.
- **João** — Plantel → ficha do jogador → As tuas cartas: "Mandar…" em cada carta, para a mandar para outra conta pelo script do Top Shot (só manda depois de "Enviar"). Run acabada: a Jornada abre no último dia e continua a dar para andar por todos os dias, com o resumo por cima.

## 2026-11-01
- **João** — Trocas entre contas pelo script do Top Shot: no A fazer, "Enviar no Top Shot" em cada conta de onde saem Moments; o leitor (FB lugares, userscript v21) mostra a lista, só manda depois de "Enviar" (NFTService/TransferNfts, como quando ofereces à mão), confirma que cada Moment estava na conta e chegou à outra, e volta ao site com as trocas marcadas como feitas.
- **João** — Sonda das trocas, versão 2: vê também os campos do pedido que manda o Moment (o Top Shot manda-o com NFTService/TransferNfts, sem abrir a carteira).
- **João** — Sonda das trocas (docs/sonda-trocas.html): favorito que só lê, para ver como o Top Shot manda um Moment para outra conta (pedidos no código e os que a página faz quando se oferece um à mão, sem valores nem autorização).
- **João** — A fazer → trocas entre contas: cada Moment com a foto, o nome completo e a hora limite por cima; sem os textos por baixo ("No Top Shot: …" e "Depois: …").

## 2026-10-31
- **João** — Tarefa "Arquivo do Historic": diz também, por conta, quantas lendas do Historic têm carta na carteira lida no site (para confirmar os descontos sem pedir a ninguém).
- **João** — Comprar: as sugestões contam com o dia de hoje (antes dos jogos, o lineup de hoje guardado já não prende quem se compra agora; antes só apareciam dias seguintes). Os prémios de cada conta com os patamares dela, sem os alvos que o plano inventa quando já não há prémio ao alcance (a smurf com 1 vitória a 2 dias do fim já não aparece com "6 vitórias"); o mesmo nos aros de Run → Contas. O texto de progresso não desaparece se a página se redesenhar a meio.
- **João** — Vender → Poupar: só sugere trocar por uma carta que dê pelo menos os mesmos usos, de qualquer raridade (uma Fandom que dá 3 usos pelo ASP já não aparece para trocar por uma que dá menos); quando a que compras é de outra raridade, diz qual ("compras uma Rare por $7").
- **João** — Plantel → As tuas cartas: o preço de cada carta numa linha própria (ASP e a mais barata à venda), sem ficar cortado. Pro: o valor da tua carta vem da edição certa (série, set e tiragem), não do nome do set (um Base Set de 60 000 deixava de valer como um de 2019). Historic: entre os pontos e as lendas fica só uma linha (top 10, 1.º e quanto faz o 40.º).
- **João** — Historic com descontos de colecionador por conta: a carteira lida no site passa a guardar as cartas de lendas, e cada conta tem o desconto da melhor carta que tem de cada lenda (Common/Fandom −5%, Rare −10%, Legendary −15%, Ultimate −20%); a equipa sugerida de cada conta cabe nos 350 RP com os descontos dela. Para isso é preciso ler a carteira outra vez (Jogadores → Coleção).
- **João** — Cabeçalho: nas abas que não são a Jornada mostra sempre a conta com melhor registo. Classificação do Historic sem a coluna "Dias" e com o texto curto ("Run 1 · lugares há …").
- **João** — Grupo → Classificação com Classic / Historic: no Historic, o lugar de cada conta do grupo em cada dia, o prémio desse dia, quantos dias ficou nos prémios e o total ganho (a coluna das contas já não deixa ver números por trás ao deslizar, também no Classic).
- **João** — Dias já jogados de uma conta sem previsão guardada (ex.: smurf que jogou num dia sem lineup no plano): o lineup mostra o que cada jogador fez, em vez de só os nomes.
- **João** — Jornada: cartão "Os melhores do dia" (ao vivo e nos dias jogados) com o total do teu lineup, o do melhor lineup possível com os teus jogadores e o do melhor na NBA; toca num para ver os 5.
- **João** — Jornada ao vivo redesenhada: o que já se fez em grande com a barra até ao alvo; cada jogador com a sua pista (feito, previsto até ao fim, traço do esperado), ordenados por a jogar / terminados / por começar; dias com duas estatísticas com um número e uma pista por estatística.
- **João** — Ao vivo com smurfs: todas as contas entram ao vivo e são atualizadas juntas de 2 em 2 minutos (antes só a que estava aberta, e as outras ficavam paradas); a atualização periódica já não para se outra coisa falhar.
- **João** — Durante os jogos o lineup levado não muda sozinho (quem ainda não jogou fica; só sai quem não puder jogar). Trocas melhores só nas Sugestões para hoje. Ao vivo: estatísticas da ESPN procuradas pela equipa e uma linha com o que veio ("3 de 5 com estatísticas · Atualizar").
- **João** — Jornada com smurfs: contas lado a lado numa linha (desliza de lado se não couberem) e Lineup · Porquê · Comparar por baixo.
- **João** — iPhone: o cabeçalho começa abaixo da barra de estado (o título deixava de ficar esbatido por baixo dela).
- **João** — A fazer: um grupo por par de contas ("Da Main para a Terose"), sem listas com vírgulas quando há 3 contas.

## 2026-10-30
- **João** — Jornada: o título diz só o modo (Classic / Historic / Pro), sem "Run 1".
- **João** — A fazer, Moments a mandar mais curtos: por conta e uma linha por hora limite ("até 02:00 Reaves · Doncic R · Curry R"); o visto marca a linha toda.
- **João** — A fazer: Moments a mandar agrupados pela conta de onde saem (entra-se numa conta de cada vez), por ordem da hora limite.
- **João** — Cabeçalho com smurfs: por defeito o registo da conta com mais vitórias; ao escolher outra conta na Jornada, passa a mostrar o dessa.
- **João** — Procurar jogadores sem acentos também com letras especiais (ı, ł, ø, đ, ß, æ, œ): "Sengun", "Jokic", "Porzingis".
- **João** — Pro: tocar numa carta a comprar abre o que custa a que conta, quanto vale a tua (ASP) e a diferença; "tens" passa a ser só das tuas cartas (antes apanhava as do grupo); ASP das cartas que já tens.
- **João** — Historic: o leitor (v20) guarda também o lineup de quem lê (vem com o dia) e o erro, se o lugar das contas não vier; o arquivo mostra o que cada leitura trouxe.
- **João** — Admin → Ler no Top Shot: "Classificação, picks, lineups e Historic" num só botão, e "Preços dos jogadores e das cartas (ASP)" noutro.
- **João** — Historic: os dias que acabaram abrem-se na faixa: lugar e lineup de cada conta, a sugestão da app (e onde teria ficado), a melhor equipa possível e as lendas que mais fizeram. Leitor do Top Shot v19 (lê os lineups do Historic).
- **João** — Pro em ensaio na Run 1: cada dia com uma regra inventada (MGLE, Holo Icon, estreias); lineup só com o que tens e as cartas a comprar para ficar competitivo, com preço e a diferença para a carta que já tens. Admin → Ler no Top Shot → **Preços do Pro**.

## 2026-10-29
- **João** — Discord: só lê o que chega dos canais seguidos do Top Shot (a conversa do servidor fica de fora) e só manda para o Telegram o que passa o filtro (`scripts/discord-filter.json`: canais e palavras).
- **João** — Discord → Telegram: as mensagens novas do servidor do grupo no Discord (canais de anúncios do Top Shot seguidos lá) vão para o grupo do Telegram (precisa do segredo `DISCORD_BOT_TOKEN`).
- **João** — Dias sem lineup no Top Shot ficam a 0 (as estatísticas deixavam de lhes pôr o total do lineup sugerido).
- **João** — Historic aprende com todas as runs: a tarefa "Arquivo do Historic" guarda no site os dias jogados (docs/data/historic) e o modelo usa-os; o Historic diz de quantos dias aprende.
- **João** — Jornada → Modo **Pro** (primeira versão): o que é, o que vai mostrar na Run 2 e as cartas que o grupo já tem de Metallic Gold LE, Holo Icon e estreias. Sonda do Pro (`docs/sonda-pro.html`) para ler as regras de cada noite no Top Shot.
- **João** — Dias em que uma conta não levou lineup no Top Shot (não está na classificação do dia): o dia fica sem jogadores, os usos voltam, e na Classificação aparece "—". Leitor do Top Shot v18.
- **João** — Historic com smurfs: uma equipa diferente por conta (juntas, mais hipóteses de pelo menos uma chegar aos prémios). Dias do Historic nos mesmos quadrados da run, com a hipótese de top 40 de cada dia.
- **João** — Jornada: o modo (Classic / Historic) escolhe-se no título, em vez de uma caixa por cima do lineup.
- **João** — Botões "Ler no Top Shot": abrem o site do Top Shot no browser em vez da app deles.
- **João** — Jornada → **Modo: Classic / Historic**. No Historic: a equipa sugerida para cada dia aberto (pontos esperados, hipótese de top 40/top 10/1.º), outras equipas, todas as lendas com fixar/tirar/procurar, a tua carta de cada lenda (desconto), fotos e um 🕊️ RIP para as lendas que já partiram. Admin → Ler no Top Shot → **Historic** traz os dados para o grupo.
- **João** — Dados do Historic (`docs/historic-dados.html`): lê no Top Shot as lendas de hoje e os resultados dos dias que passaram, para sugerir o lineup do Historic.

## 2026-10-28
- **João** — Sonda do Historic (`docs/sonda-historic.html`): grava o que o Top Shot mostra no modo Historic, para preparar o planeador.

## 2026-10-27
- **João** — Mudar o lineup: o × em "Pôr no lineup" tira o jogador desse dia e o plano põe logo o melhor a seguir; "Fora deste dia" com Repor. Diferenças nesta folha em % (não pp).
- **João** — `CLAUDE.md` (regras para trabalhar no repositório com o Claude) e este ficheiro.

## 2026-10-26
- **João** — Prioridade entre contas (Ajustes → Preferências): Automática (a mais bem classificada na Geral), uma conta, ou Iguais.
- **João** — Mudar o lineup: "já joga na …" sem conta passa a dizer que a conta já não tem usos da carta.
- **João** — Durante os jogos: Mudar o lineup levado, mesmo com quem já começou; a app segue esses jogadores.
- **João** — Odds: nos dias de lançamentos e lances livres pede também as linhas de pontos (as casas não têm FGM).
- **João** — Admin → Tarefas: botão "Ler as odds agora" (precisa do `supabase/schema.sql` novo).
- **João** — Lineup de hoje mantido: só troca sozinho se alguém não puder jogar ou se a run ganhar ≥ 2%; Histórico do lineup na Jornada, com Reverter / Fazer esta troca.
- **João** — Dias acertados pelo lineup lido no Top Shot: o total é refeito com as estatísticas desse lineup.

## 2026-10-25
- **João** — Lesões: procura por jogador ou equipa, resto da NBA por equipa, sem o número no separador.
- **João** — Jogadores → Vender: Não usadas (na run toda e quantas runs sem uso), Repetidas, Rara a mais e Poupar; low ask e ASP de cada carta.
- **João** — Forma da run (quentes, frios, minutos, jogos desequilibrados); forma no Plantel e no lineup da Jornada.
- **João** — Plantel sem o botão Adicionar; jogador retirado da NBA fica fora do plano.
- **João** — Telegram: avisos de lesões mais claros; lembrete "Lineups done?"; aviso quando chegam as odds.
- **João** — Jogo seguido só conta se ele jogou na véspera.
- **João** — A fazer: Moment marcado como mandado já conta na outra conta.
- **João** — Leitor do Top Shot: lineups que cada conta levou (dias e usos acertados por eles), run e prémios; Admin com "Classificação e picks" e "Lineups" em separado.
- **João** — Mudar o lineup: Fixar todos / Soltar todos; dia passado com Guardar logo a seguir ao lineup.

## 2026-10-24
- **João** — Dia passado: procura no Mudar; usar um jogador num dia passado tira os cadeados sem usos.
- **João** — Mudar o lineup: procura acima do teclado, voltar ao mesmo sítio, repor quem saiu.
- **João** — Mudar o lineup e Sugestões: hoje e o resto da run em separado; usos e dias de quem pode entrar.
- **João** — Faixa dos dias com ✓/✕; cabeçalho com o registo da conta com mais vitórias.
