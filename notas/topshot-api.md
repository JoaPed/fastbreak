# API do Top Shot usada pelo FB lugares (sondas de 25 out 2026)

Base: `https://api.production.atlas.dapperlabs.com/atlas.v1.<Serviço>/<Método>`, POST JSON, cabeçalhos `connect-protocol-version: 1` e o `authorization` da própria página (só usado dentro do Top Shot, nunca sai de lá).

## API pública, sem sessão (sonda da sessão, 2 nov 2026, `docs/sonda-sessao.html`)
- Com a Run 1 acabada, a página `nbatopshot.com/fastbreak?league=nba` já não põe `authorization` em nenhum pedido: lê tudo por `https://api.production.atlas.dapperlabs.com/public/atlas.v1.<Serviço>/<Método>` sem sessão. Vistos: GameEngineService/GetContestStandings, GetPlayerSlots, SearchContests, GetContest, GetGameBoxScores; LeaderboardService/GetLeaderboardPage; NFTService/GetNFTs.
- Na base privada, só com cookies, dá 401. Não há token no localStorage nem nos cookies visíveis (`/api/session` → `{}`).
- O leitor (sv 22, userscript v24) começa sozinho ~2,5 s depois de abrir e usa a base pública quando não tem sessão; com sessão usa a privada e, se esta der 401/403/404, tenta a pública. As trocas (`TransferNfts`) continuam a precisar da sessão (esperam por "Toca em Leaderboard").
- A run do site escolhe-se pelo 1.º dia (`job.runStart`, ±3 dias da data no id da run), mesmo com outra run ativa; sem a lista das ativas, vai por `run-nba-classic-<runStart>`.

## Runs e dias
- `GameEngineService/ListActiveRuns {product:'nba'}` → runs (id, name, mode `RUN_MODE_CLASSIC`, endsAt, reward.bands, reward.qualifier).
- Numa run nova a lista das ativas pode ainda trazer o Historic/Pro que acabou: o leitor (sv 29) fica com a mais nova pela data no id e procura uma ainda mais nova pelo id (`run-fb-historic-`/`run-nba-pro-` + AAAA-MM-DD).
- Quando a run acaba sai do `ListActiveRuns` e os prémios da run (`reward.bands`) deixam de vir em qualquer leitura. O site guarda-os (localStorage `fb-bands:<id>` e `share.rbands` no resumo) e, sem nenhuma guardada, usa `RUN_BANDS` (os da Classic Run 1: 1.º 2000 $, 2.º 1000, 3.º 500, 4.º 250, 5.º 125, 6–10 100, 11–30 50, 31–70 25, 71–120 10, 121–150 5, 151–250 2).
- `GameEngineService/SearchContests {product, runId}` → dias (`contest-run-nba-classic-2026-10-20-AAAA-MM-DD`): objectives (statKey, statAbbreviation, target), locksAt, status, reward.bands. Usado em "Run e prémios" (Admin) e nos lugares.
- `GameEngineService/GetContest {contestId}`, `GetGameBoxScores`, `GetPlayerIntelligence {playerId}` (médias e titular previsto, RotoBaller), `GetPlayerSlots` — vistos, ainda não usados.

## Lugares
- `LeaderboardService/GetSubjectRank {leaderboardId:'contest:<id>' ou 'run:<id>', subjectId:<endereço sem 0x>}` → entry {score, tiebreakerScore, rank, displayScore, user}. score ≥ 1 000 000 = ganhou o dia.
- `LeaderboardService/GetLeaderboardPage {leaderboardId, limit, offset}` (aceita offset).

## Lineups levados (decidido e feito a 25 out)
- `GameEngineService/GetEntry {contestId}` → só o próprio (ignora userFlowAddress/subjectId): slots com playerId (NBA), momentFlowId, playerName, score; objectiveProgress; rank; win.
- `GameEngineService/GetContestStandings {contestId, limit (até 100), cursor}` → rows {rank, score, won, username, flowAddress, lineup:[{slotIndex, playerId, momentFlowId, hidden}], lineupHidden}, nextCursor, hasMore, totalCount. **Não aceita offset nem startRank.** O cursor é base64 de `{"s":score,"t":tiebreaker,"a":timestamp,"u":endereço}` da última linha; com `{s: score, t: tiebreakerScore+1, a:0, u:''}` (valores do GetSubjectRank) a 1.ª linha é essa conta → 1 pedido por conta e dia.
- No site (commit de 25 out): o script (sv 12, userscript v12) junta `lu: [[idNBA, nomeNormalizado]]` a cada conta em cada dia lido (`d.luv = 1`); nomes pelo `PlayerService/GetAllPlayers`. O site liga os nomes aos jogadores (`tsIdOf`), usa-os em `lineupFor` e em `applyChainResults` (fecha dias e acerta usos, `played.ts`), e Grupo → Classificação → "Dia N ›" abre os lineups do dia.

## Historic (sonda de 29 out 2026, `docs/sonda-historic.html`)
- Run `run-fb-historic-2026-10-20` ("HISTORIC - RUN 1 - 2026-27 SEASON", league `simulation`), 11 dias: contests `run-fb-historic-2026-10-20-d1` … `-d11`, locksAt iguais aos do Classic (último jogo do dia). `SearchContests {product:'nba', runId}` lista-os.
- `GetContest {contestId}` → slots (5, sem elegibilidade), objective `lineup_points` (comparator RANK, sem alvo), `slateGames` (12–15 jogos {gameId `run_1_-_26-27_season-gNN`, homeTeamId/awayTeamId NBA, scheduledAt, status}), reward.bands por dia (1.º 4000 … 21–40 100, crédito), `totalEntries`, `callerEntry`.
  - `scoringRubric` (FastBreak Points): PTS 1, REB 1, AST 2, STL 3, BLK 3, TO −1, 3PM 0,5, double-double 5, triple-double 10.
  - `rosterBudget`: limite 350 Roster Points; desconto de colecionador Common/Fandom 5%, Rare 10%, Legendary 15%, Ultimate 20%. `ownershipOptional: true`.
- `GetPlayerSlots {contestId}` → players (~120 = 24 equipas × 5 titulares): playerId, playerName, teamId, rosterPoints (ex.: Hakeem 99, Robinson 95, Iverson 93), ownedMomentFlowIds (as minhas cartas desse jogador), ownershipPct (% de lineups com ele), statAverages/contestStatValues vazios; também slateGames.
- `GetGameBoxScores {contestId}` → games [{game {…, homePoints, awayPoints, status CLOSED}, lines [{playerId, playerName, teamId, minutes "36:00", stats {points, rebounds, assists, steals, blocks, turnovers, three_points_made, double_double, triple_double, fgm/fga, ftm/fta, oreb/dreb, pls_min…}}]}] — dá os resultados simulados de cada lenda nos dias fechados.
- `GetContestStandings {contestId, limit}` → como no Classic, com lineup (playerId + momentFlowId) e `tiebreakerTierSum` / `tiebreakerSerialSum` (as cartas usadas desempatam). Vencedor do d7: 282,5 pontos.
- `SubmitEntry {contestId, slots:[{slotIndex, playerId, momentFlowId?}]}` grava o lineup (parcial também); `DeleteEntry {contestId}` apaga.
- `GetPlayerIntelligence` → `{enabled:true}` só.

## Trocas entre contas (sonda das trocas, 1 nov 2026, `docs/sonda-trocas.html`)
- Oferecer um Moment no Top Shot (testado pelo João): `ProfileService/SearchUserProfiles` (procura a conta de destino pelo nome → dapperId, username, flowAddress) e depois `NFTService/TransferNfts` → `{dapperInvocationId, status}`. **Não abre a carteira Dapper nem pede código/PIN**: só a confirmação na própria página ("tens a certeza?"). Um script dentro do Top Shot pode fazer o mesmo pedido.
- Campos (pelas descrições protobuf no código do Top Shot): `TransferNftsRequest {nft_ids (lista de ids dos Moments = flow id), product (atlas.v1.Product), recipient_flow_address, entity (atlas.v1.Entity)}`; em JSON `nftIds`, `product`, `recipientFlowAddress`, `entity`. `TransferNftsResponse {dapper_invocation_id, status}`. Valores de Product/Entity: a pedir à sonda v3.
- O Top Shot manda o JSON como bytes (Uint8Array) no fetch; as respostas vêm em JSON.
- Outros do NFTService: GetNFT {nftId, product} (para confirmar o dono depois), GetNFTs, SearchNftsByOwner, GetNftOwnershipHistory, BurnNfts, SearchNftsByEdition. No código aparecem `pollTransferStatus`, `useTransferNftsMutation`, `GiftMomentDialog`.
- Regras do Top Shot (2 nov 2026): o Código de Conduta proíbe contas secundárias e bots; as regras do Fast Break excluem entradas feitas por bots. O João decidiu fazer trocas e lineups à mão por agora.

## Emblemas (sonda dos emblemas, 6 nov 2026, `docs/sonda-emblemas.html`)
- Alguns dias do Pro pedem um emblema em vez de um set (`requirement.badges [{slug, name}]`, `matchAllBadges`): nesta run "Rookie Year" (6, 11 e 15 nov) e "Top Shot Debut" (12 nov). A carteira (blockchain) não traz emblemas.
- Cada edição de `EditionService/SearchEditions` traz `badges: [{slug, slugV2, title, description, visible, metadata}]`, ex.: `rookie-mint`, `rookie-of-the-year`, `rookie-premiere`, `rookie-year`, `top-shot-debut`, `championship-year`, `mvp-year`, `challenge-reward`, `leaderboard-reward`.
- O filtro do mercado e da coleção é `badgeSlug: ["rookie-of-the-year"]` (lista) no mesmo SearchEditions. `playerId` é lista de **textos** (`["1641705"]`; um número dá 400).
- `editionTemplate.metadata` traz também `DraftYear`, `NbaSeason`, `TotalYearsExperience`, `DateOfMoment`.
- O leitor (v31) guarda os emblemas de cada edição na leitura das Cartas (ASP): coluna 10 das linhas de `ed.p` (lista, vazia se não tem). `cardEd` devolve `bd`; `proRule().ok(set, tier, e)` conta a carta se a edição tem o emblema do dia.

## Blockchain
- O contrato FastBreakV1 não tem nenhuma run NBA 2026-27 (a última é WNBA de junho 2026): a tarefa da blockchain não traz runs nem lineups desta época. A run nova lê-se no Admin → "Run e prémios".

## Moments trancados (13 nov 2026)
- Contrato `TopShotLocking` na mesma conta do TopShot (`0x0b2a3299cc857e29`; confirmado com uma sonda: ~5,85 milhões de
  Moments trancados). `TopShotLocking.getExpiry(tokenID:)` dá o fim do lock (segundos) ou nil se não está trancado.
- Um Moment trancado não sai da carteira (`withdraw` falha com "Moment is locked"): não se manda, não se vende, não se
  põe à venda. Continua trancado depois do fim até o dono o destrancar. Pode jogar em Challenges (exceto Crafting).
- O site lê isto ao ler as carteiras (`CAD_LOCKED`, lotes de 500) e guarda `lk` em cada carta da coleção. Usos por conta
  (`reachUses`): só as cartas da própria conta e as livres das outras. O motor recebe `pin` e nunca o põe numa
  transferência; o "A fazer", o Vender e a troca rápida do Pro saltam as trancadas.


## Pedidos do site na hora (17 nov 2026)
- O cron de 5 em 5 min do `pedidos.yml` não é cumprido pelo GitHub (corria de ~8 em 8 horas). Agora `request_job` chama `wake_requests()`, que usa o pg_net do Supabase para fazer `workflow_dispatch` do `pedidos.yml`, com uma chave do GitHub (fine-grained, só este repositório, Actions: read and write) guardada no Vault do Supabase com o nome `github_dispatch`. Sem chave fica como antes.

## Packs (sonda de 18 nov 2026, página /search/packs, pedidos com a sessão)
Um pack é uma **distribution** (`DistributionService`). Tudo com `product:'nba'`.
- `SearchDistributions {hasPackListings:true, sortByOption:'START_TIME', sortByDirection:'DESC', limit:'24', offset:'0'}` e
  `GetDistributions {isEnabled:true, byStartDateBefore, byEndDateAfter, byHasBuyback:false, limit:'200', includeFeaturedEditions:true}`
  → `distributions[]`: id, title, description, price (US$ na loja), startTime/endTime, tier, `numberOfPackSlots` (Moments por
  pack), totalSupply, forSaleSupply, availableSupply, totalPackCount, packType, `packLowAskCents`, `packAverageSalePriceCents`,
  `packLastPurchasePriceCents`, `packNumListed`, gated, childDistributions, featuredEditions.
- `GetDistribution {distributionId}` → o mesmo para um pack.
- `GetDistributionContentSummary {distributionId}` → `unopenedCount`, `totalPackCount`, `ownedCount`, `unavailableCount`,
  `remainingByTier` e `originalCountsByTier` (common, uncommon, rare, legendary, ultimate, autograph, fandom): **o que falta sair**.
- `GetDistributionPackOdds {distributionId}` → `slots[]` (por posição no pack): `editions[]` {editionId, playerName, setName,
  tier, parallel, count, packCount, `oneInX`, `remainingCount`} e agrupados `byPlayer/bySet/byTier/byParallel/bySetParallel`
  {label, totalCount, packCount, oneInX, remainingCount, minCirculation, lowAskCents, highOfferCents}; mais `combined[]`,
  `packCount`, `remainingPackCount`.
- `GetDistributionEditions {distributionId, hideOpened:true}` → `editions[]` {editionId, serialNumStart/End, originalCount,
  `remainingCount`, lowAsk, averageSalePrice, jerseyNumber, serialOne, lastMint, edition{…}}.
- `GetDistributionListingDistribution {distributionId}` → `prices[]` {priceCents, count, isOffer}: a escada do mercado do pack
  (low ask = o mais baixo com isOffer false).
- `PackService/GetPacksByOwner {status:'SEALED', distributionId, isListed, limit, offset}` → os packs da própria conta.
- Filtros da página: `tier=standard,rare`, `packType=pack`, `priceMax`, `packSource=marketplace`, `packDetail=<id>`.
- Circulação de cada edição (`SearchEditions`/`GetEdition`): `maxMintSize`, `numMinted`, `numOwned`, `numBurned`, `numLocked`,
  `numHiddenInPacks`, `effectiveSupply` (e da própria conta: userOwnedCount, userLockedCount, userListedCount).
- A API pública com estes nomes ainda não foi testada (a página usou a privada).
- Sonda de 30 nov (leitor v48): a página dos packs chama tudo pelo próprio domínio, `https://nbatopshot.com/api/atlas/atlas.v1.<Serviço>/<Método>`
  (com os cookies da sessão), e respondem 200: GetDistributionPackOdds [slots, combined, depth, packCount, remainingPackCount, byPlayer,
  bySet, byTier, byParallel, bySetParallel], GetDistributionContentSummary [distributionId, unopenedCount, remainingByTier,
  originalCountsByTier, totalPackCount, ownedCount, unavailableCount], GetDistributionEditions [editions, totalCount],
  GetDistributionListingDistribution [prices]. Pela api.production…/atlas.v1. davam 400.
- Leitor v41 (30 nov): lê até 480 packs à venda no mercado + os da loja, e os detalhes de até 300 (3 pedidos cada). Valor
  esperado = Σ por posição do low ask médio do que falta sair; hipótese de ≥ 1 Rare/Legendary = 1 − Π(1 − p da posição).

- 29 nov (sv 32, userscript v40): o leitor dos lugares (Classic e Pro) faz os `GetSubjectRank` / `GetContestStandings` 3 de cada vez (antes um a um: contas × dias × 2 pedidos seguidos era o que o tornava lento). O `call` já repete com espera se o Top Shot responder 429/503.
