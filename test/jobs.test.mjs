// Tarefas automáticas: leitura do calendário, box scores, odds e respostas da blockchain (com exemplos no formato real).
import { booksFromEvent, booksFromSGO, parseSchedule, finalGameIds, addBoxscore, addEspnSeason, addEspnCurrent, addEspnRoster, parseEspnScoreboard, parseEspnBox, addSplits, splitsOf, teamOf, playerKey, espnTeam, blendedAverages, consensusFromEvent, consensusFromSGO, matchPlayers, decodeCadence, mapStat, objectivesFromStats, etDate, minutes, norm, parseEspnCoreStats, addEspnCore, marketsForStat, addBoxForm, formOf, teamRows, GAME_KEYS, parseEspnInjuries, injuryStatus, buildAlerts, alertText, parseEspnGamelog, histFromGames, mergeLog, dropStaleCur, noGamesYet } from '../scripts/lib.mjs';
let fails = 0;
const ok = (label, cond, info) => { if (!cond) fails++; console.log((cond ? 'ok   ' : 'FALHA') + ' ' + label + (cond ? '' : ' → ' + JSON.stringify(info))); };

// calendário
const schedule = { leagueSchedule: { seasonYear: '2026-27', gameDates: [
  { gameDate: '10/16/2026 00:00:00', games: [{ gameId: '0012600071', gameStatus: 3, gameDateEst: '2026-10-16T00:00:00Z', gameDateTimeUTC: '2026-10-16T23:00:00Z', homeTeam: { teamTricode: 'NYK' }, awayTeam: { teamTricode: 'PHI' } }] },
  { gameDate: '10/20/2026 00:00:00', games: [
    { gameId: '0022600003', gameStatus: 1, gameDateEst: '2026-10-20T00:00:00Z', gameDateTimeUTC: '2026-10-21T01:30:00Z', homeTeam: { teamTricode: 'SAS' }, awayTeam: { teamTricode: 'OKC' } },
    { gameId: '0022600001', gameStatus: 1, gameDateEst: '2026-10-20T00:00:00Z', gameDateTimeUTC: '2026-10-20T19:00:00Z', homeTeam: { teamTricode: 'DET' }, awayTeam: { teamTricode: 'BOS' } },
  ] },
] } };
const byDate = parseSchedule(schedule);
ok('calendário ignora a pré-época', !byDate['2026-10-16'], byDate);
ok('calendário ordena por hora e guarda o id', JSON.stringify(byDate['2026-10-20'][0]) === JSON.stringify(['BOS', 'DET', '2026-10-20T19:00:00Z', '0022600001']), byDate['2026-10-20']);
ok('jogos terminados por prefixo', finalGameIds(schedule, ['00126']).length === 1 && finalGameIds(schedule, ['00226']).length === 0);
ok('data NBA de um jogo à 01:30 UTC é a véspera', etDate('2026-10-21T01:30:00Z') === '2026-10-20');
ok('minutos do box score', Math.abs(minutes('PT34M12.00S') - 34.2) < 1e-9 && minutes('') === 0);

// médias: ESPN (época passada e plantéis) + box scores da NBA (esta época)
const espnSeason = {
  categories: [
    { name: 'general', names: ['gamesPlayed', 'avgMinutes', 'avgFouls', 'avgRebounds'] },
    { name: 'offensive', names: ['avgPoints', 'avgFieldGoalsMade', 'avgThreePointFieldGoalsMade', 'avgAssists'] },
    { name: 'defensive', names: ['avgSteals', 'avgBlocks'] },
  ],
  athletes: [
    { athlete: { id: '1966', displayName: 'LeBron James', teamShortName: 'LAL' }, categories: [
      { name: 'general', totals: ['70', '34.9', '1.2', '7.8'] }, { name: 'offensive', totals: ['24.4', '9.1', '2.1', '8.2'] }, { name: 'defensive', totals: ['1.0', '0.6'] } ] },
    { athlete: { id: '3', displayName: 'Stephen Curry', teamShortName: 'GS' }, categories: [
      { name: 'general', totals: ['66', '32.0', '1.5', '4.4'] }, { name: 'offensive', totals: ['26.0', '8.5', '4.4', '6.0'] }, { name: 'defensive', totals: ['1.1', '0.4'] } ] },
  ],
};
const state = { players: {} };
ok('ESPN: médias da época passada', addEspnSeason(state, espnSeason) === 2 && state.players['lebron-james'].prevAvg.pts === 24.4 && state.players['lebron-james'].prevAvg.reb === 7.8 && state.players['stephen-curry'].prevAvg.fg3 === 4.4, state.players);
ok('ESPN: abreviaturas de equipa convertidas', state.players['stephen-curry'].prevTeam === 'GSW' && espnTeam('UTAH') === 'UTA' && espnTeam('WSH') === 'WAS');
addEspnRoster(state, 'PHI', { athletes: [{ displayName: 'LeBron James' }, { displayName: 'VJ Edgecombe' }] }, '2026-10-15');
ok('ESPN: plantel atual dá a equipa nova antes do 1.º jogo', teamOf(state.players['lebron-james']) === 'PHI', state.players['lebron-james']);
ok('ESPN: rookie entra no catálogo', !!state.players['vj-edgecombe'] && teamOf(state.players['vj-edgecombe']) === 'PHI');
const box = (team, opp, pid, name, pts, reb, min) => ({ game: {
  homeTeam: { teamTricode: team, players: [{ personId: pid, name, played: '1', statistics: { minutes: min, points: pts, reboundsTotal: reb, assists: 5, threePointersMade: 2, steals: 1, blocks: 0 } }] },
  awayTeam: { teamTricode: opp, players: [{ personId: 1, name: 'Banco Teste', played: '0', statistics: { minutes: '' } }] },
} });
addBoxscore(state, box('PHI', 'NYK', 2544, 'LeBron James', 0, 0, 'PT20M00.00S'), 'team', '2026-10-10');
addBoxscore(state, box('PHI', 'NYK', 2544, 'LeBron James', 35, 9, 'PT36M00.00S'), 'cur', '2026-10-20');
const lj = state.players['lebron-james'];
ok('mesmo jogador junta NBA e ESPN pelo nome', lj.nbaId === '2544' && lj.prevAvg && lj.cur, lj);
ok('jogo de pré-época não conta para a média', lj.cur.gp === 1, lj.cur);
ok('quem não jogou não conta', !state.players['banco-teste'].cur, state.players['banco-teste']);
const b = blendedAverages(lj);
ok('média puxada para a época passada no início', b.avg.pts > 24.4 && b.avg.pts < 26, b);
const cur = JSON.parse(JSON.stringify(espnSeason)); cur.athletes = [cur.athletes[0]]; cur.athletes[0].athlete.teamShortName = 'PHI';
cur.athletes[0].categories[0].totals = ['3', '33.0', '1.0', '9.0']; cur.athletes[0].categories[1].totals = ['30.0', '11', '2.0', '7.0'];
addEspnCurrent(state, cur);
const b2 = blendedAverages(state.players['lebron-james']);
ok('ESPN: médias desta época (3 jogos) puxadas para a época passada', b2.gp === 3 && b2.avg.pts > 24.4 && b2.avg.pts < 30, b2);
// lista completa da ESPN (nomes reais das colunas) e ficha de cada jogador
const full = { categories: [
  { name: 'general', names: ['gamesPlayed', 'avgMinutes', 'avgRebounds'] },
  { name: 'offensive', names: ['avgPoints', 'avgFieldGoalsMade', 'avgFieldGoalsAttempted', 'avgThreePointFieldGoalsMade', 'avgThreePointFieldGoalsAttempted', 'avgFreeThrowsMade', 'avgFreeThrowsAttempted', 'avgAssists', 'avgTurnovers'] },
  { name: 'defensive', names: ['avgSteals', 'avgBlocks'] } ],
  athletes: [{ athlete: { id: '3945274', displayName: 'Luka Dončić', teamShortName: 'LAL' }, categories: [
    { name: 'general', values: [64, 35.8, 7.73] }, { name: 'offensive', values: [33.5, 10.83, 22.77, 3.97, 10.84, 7.86, 10.08, 8.28, 3.98] }, { name: 'defensive', values: [1.64, 0.53] } ] }] };
const st2 = { players: {} };
addEspnSeason(st2, full);
const luka = st2.players['luka-doncic'];
ok('ESPN: médias de lançamentos, triplos tentados e perdas de bola', luka.espnId === '3945274' && luka.prevAvg.fga === 22.77 && luka.prevAvg.fg3a === 10.84 && luka.prevAvg.tov === 3.98 && luka.prevAvg.ftm === 7.86 && luka.prevAvg.oreb == null, luka.prevAvg);
const core = parseEspnCoreStats({ splits: { categories: [
  { name: 'defensive', stats: [{ name: 'defensiveRebounds', value: 454 }, { name: 'avgDefensiveRebounds', value: 7.09375 }] },
  { name: 'general', stats: [{ name: 'gamesPlayed', value: 64 }] },
  { name: 'offensive', stats: [{ name: 'avgOffensiveRebounds', value: 0.640625 }, { name: 'pointsInPaint', value: 0 }] } ] } });
ok('ESPN: ficha do jogador dá ressaltos ofensivos e defensivos', core.gp === 64 && core.oreb === 0.64 && core.dreb === 7.09, core);
ok('ficha junta-se às médias', addEspnCore(luka, 'prevAvg', core) && luka.prevAvg.oreb === 0.64 && luka.prevAvg.coreGp === 64);
addEspnSeason(st2, full);
ok('ressaltos ofensivos ficam enquanto o número de jogos não muda', luka.prevAvg.oreb === 0.64, luka.prevAvg);
const bl = blendedAverages(luka).avg;
ok('médias novas passam para o catálogo', bl.oreb === 0.64 && bl.fga === 22.77 && bl.tov === 3.98 && bl.pts === 33.5, bl);
const half = blendedAverages({ prevAvg: { gp: 60, pts: 20, oreb: 2 }, curAvg: { gp: 4, pts: 30 } }).avg;
ok('estatística que só a época passada tem não é puxada para zero', half.oreb === 2 && half.pts > 20 && half.pts < 30, half);
{
  // a meio da época a época passada ainda conta: pouco nos pontos (5 jogos), muito nos roubos de bola (20 jogos)
  const mid = blendedAverages({ prevAvg: { gp: 70, pts: 20, stl: 1 }, curAvg: { gp: 30, pts: 30, stl: 2 } }).avg;
  ok('época passada: a meio da época pesa pouco nos pontos e muito nos roubos de bola', Math.abs(mid.pts - (30 * 30 + 5 * 20) / 35) < 0.01 && Math.abs(mid.stl - (30 * 2 + 20 * 1) / 50) < 0.01, mid);
  const short = blendedAverages({ prevAvg: { gp: 10, pts: 20, stl: 1 }, curAvg: { gp: 30, pts: 30, stl: 2 } }).avg;
  ok('época passada com poucos jogos pesa metade', Math.abs(short.stl - (30 * 2 + 10 * 1) / 40) < 0.01, short);
}
ok('ficha sem jogos é ignorada', parseEspnCoreStats({ splits: { categories: [] } }) === null);
const sbd = { events: [
  { id: '401909090', date: '2026-10-21T01:30Z', season: { type: 2 }, competitions: [{ competitors: [{ homeAway: 'home', team: { abbreviation: 'SA' } }, { homeAway: 'away', team: { abbreviation: 'OKC' } }] }] },
  { id: '401909088', date: '2026-10-20T19:00Z', season: { type: 2 }, competitions: [{ competitors: [{ homeAway: 'home', team: { abbreviation: 'DET' } }, { homeAway: 'away', team: { abbreviation: 'BOS' } }] }] },
  { id: '1', date: '2026-10-10T19:00Z', season: { type: 1 }, competitions: [{ competitors: [{ homeAway: 'home', team: { abbreviation: 'NY' } }, { homeAway: 'away', team: { abbreviation: 'PHI' } }] }] },
] };
const games = parseEspnScoreboard(sbd);
ok('ESPN: calendário do dia, por hora, sem pré-época, com equipas NBA', games.length === 2 && JSON.stringify(games[0]) === JSON.stringify(['BOS', 'DET', '2026-10-20T19:00Z', 'espn:401909088']) && games[1][1] === 'SAS', games);
ok('hora da ESPN lê-se como data', !isNaN(Date.parse('2026-10-20T19:00Z')));
const summary = { boxscore: { players: [{ team: { abbreviation: 'SAC' }, statistics: [{
  keys: ['minutes', 'points', 'fieldGoalsMade-fieldGoalsAttempted', 'threePointFieldGoalsMade-threePointFieldGoalsAttempted', 'freeThrowsMade-freeThrowsAttempted', 'rebounds', 'assists', 'turnovers', 'steals', 'blocks', 'offensiveRebounds', 'defensiveRebounds', 'fouls', 'plusMinus'],
  labels: ['MIN', 'PTS', 'FG', '3PT', 'FT', 'REB', 'AST', 'TO', 'STL', 'BLK', 'OREB', 'DREB', 'PF', '+/-'],
  athletes: [
    { athlete: { displayName: 'Domantas Sabonis' }, didNotPlay: false, stats: ['25', '12', '6-7', '0-0', '0-1', '7', '8', '2', '2', '0', '3', '4', '2', '-11'] },
    { athlete: { displayName: 'Doug McDermott' }, didNotPlay: true, stats: [] },
  ] }] }] } };
const bx = parseEspnBox(summary);
ok('ESPN: estatísticas de um jogo por jogador', bx['domantas sabonis'].pts === 12 && bx['domantas sabonis'].reb === 7 && bx['domantas sabonis'].ast === 8 && bx['domantas sabonis'].fg3 === 0 && bx['domantas sabonis'].stl === 2 && !bx['doug mcdermott'], bx);
const ds = bx['domantas sabonis'];
ok('ESPN: lançamentos, tentados, perdas de bola e ressaltos ofensivos', ds.fgm === 6 && ds.fga === 7 && ds.fg3a === 0 && ds.ftm === 0 && ds.fta === 1 && ds.tov === 2 && ds.oreb === 3 && ds.dreb === 4, ds);
// forma: últimos 10 jogos a partir das estatísticas de cada jogo
const fst = { players: { 'domantas-sabonis': { name: 'Domantas Sabonis' } } };
for (let k = 1; k <= 12; k++) {
  const day = '2026-11-' + String(k).padStart(2, '0');
  const sm = JSON.parse(JSON.stringify(summary)); sm.boxscore.players[0].statistics[0].athletes[0].stats[1] = String(10 + k); // pontos 11..22
  addBoxForm(fst, parseEspnBox(sm), day);
}
addBoxForm(fst, parseEspnBox(summary), '2026-11-12'); // o mesmo jogo lido duas vezes não conta a dobrar
const fm = formOf(fst.players['domantas-sabonis']);
ok('forma: últimos 10 e últimos 5 jogos', fm.n10 === 10 && fm.n5 === 5 && fm.l5.pts === (18 + 19 + 20 + 21 + 12) / 5 && fm.l10.reb === 7 && fm.last === '2026-11-12', fm);
ok('forma: quem não jogou não entra e jogador desconhecido é ignorado', addBoxForm(fst, { 'ninguem conhecido': { min: 30, pts: 10 }, 'domantas sabonis': { min: 0, pts: 0 } }, '2026-11-13') === 0 && formOf({}) === null);
// baixas: o Sabonis (habitual) falha 2 jogos; o Achiuwa faz mais ressaltos nesses; quem não é habitual não conta
{
  const st = { players: { 'domantas-sabonis': { name: 'Domantas Sabonis', rosterTeam: 'SAC', curAvg: { gp: 10, min: 34 } }, 'precious-achiuwa': { name: 'Precious Achiuwa', rosterTeam: 'SAC', curAvg: { gp: 10, min: 22 } }, 'zeca-banco': { name: 'Zeca', rosterTeam: 'SAC', curAvg: { gp: 2, min: 5 } } } };
  addSplits(st, { 'precious achiuwa': { team: 'SAC', min: 30, reb: 11, pts: 10 } }, '2026-11-01');
  addSplits(st, { 'precious achiuwa': { team: 'SAC', min: 32, reb: 13, pts: 12 } }, '2026-11-03');
  addSplits(st, { 'precious achiuwa': { team: 'SAC', min: 32, reb: 13, pts: 12 } }, '2026-11-03'); // o mesmo jogo duas vezes não conta a dobrar
  addSplits(st, { 'precious achiuwa': { team: 'SAC', min: 20, reb: 6 }, 'domantas sabonis': { team: 'SAC', min: 35, reb: 12 } }, '2026-11-05');
  const sp = splitsOf(st), e = (sp['precious-achiuwa'] || {})['domantas-sabonis'];
  ok('baixas: sem o Sabonis (2 jogos) o Achiuwa faz 12 ressaltos', e && e[0] === 2 && e[1 + 2] === 12 && e[1 + 1] === 11 && st.players['domantas-sabonis'].off.n === 2 && !st.players['zeca-banco'].off, sp);
}
// jogos e equipas: com as duas equipas no box score
const two = JSON.parse(JSON.stringify(summary));
two.boxscore.players.push({ team: { abbreviation: 'GS' }, statistics: [{ keys: summary.boxscore.players[0].statistics[0].keys, labels: summary.boxscore.players[0].statistics[0].labels, athletes: [{ athlete: { displayName: 'Stephen Curry' }, stats: ['33', '30', '10-20', '6-12', '4-4', '5', '6', '3', '1', '0', '0', '5', '2', '+9'] }] }] });
const tb = parseEspnBox(two);
ok('jogo: equipa de cada jogador', tb['domantas sabonis'].team === 'SAC' && tb['stephen curry'].team === 'GSW', tb);
const gst = { players: { 'domantas-sabonis': { name: 'Domantas Sabonis' }, 'stephen-curry': { name: 'Stephen Curry' } } };
addBoxForm(gst, tb, '2026-11-02');
const sf = formOf(gst.players['domantas-sabonis']);
ok('últimos jogos: data, adversário e estatísticas', sf.games.length === 1 && sf.games[0][0] === '2026-11-02' && sf.games[0][1] === 'GSW' && sf.games[0][2 + GAME_KEYS.indexOf('pts')] === 12 && sf.games[0][2 + GAME_KEYS.indexOf('fga')] === 7, sf.games);
const trs = teamRows(gst);
const sac = trs.find(x => x.id === 'SAC'), nba = trs.find(x => x.id === 'NBA');
ok('equipas: o que concedem (o adversário marcou) e média da liga', sac.stats.allowed.pts === 30 && sac.stats.scored.pts === 12 && nba.stats.allowed.pts === 21, trs);
ok('chave pelo nome com acentos', playerKey('Nikola Jokić') === 'nikola-jokic' && playerKey("De'Aaron Fox Jr.") === 'deaaron-fox');

// odds
const ev = { bookmakers: [
  { key: 'fanduel', markets: [{ key: 'player_points', outcomes: [
    { name: 'Over', description: 'Nikola Jokic', price: -115, point: 28.5 }, { name: 'Under', description: 'Nikola Jokic', price: -105, point: 28.5 },
    { name: 'Over', description: 'Shai Gilgeous-Alexander', price: -110, point: 31.5 }, { name: 'Under', description: 'Shai Gilgeous-Alexander', price: -110, point: 31.5 } ] }] },
  { key: 'draftkings', markets: [{ key: 'player_points', outcomes: [
    { name: 'Over', description: 'Nikola Jokic', price: -120, point: 28.5 }, { name: 'Under', description: 'Nikola Jokic', price: 100, point: 28.5 } ] }] },
  { key: 'betmgm', markets: [{ key: 'player_points', outcomes: [
    { name: 'Over', description: 'Nikola Jokic', price: 105, point: 29.5 }, { name: 'Under', description: 'Nikola Jokic', price: -125, point: 29.5 } ] }] },
] };
const c = consensusFromEvent(ev);
ok('linha de consenso = a mais comum', c['nikola jokic'].pts.line === 28.5 && c['nikola jokic'].pts.books === 2, c['nikola jokic']);
ok('preço de consenso favorece o mais', c['nikola jokic'].pts.over < c['nikola jokic'].pts.under, c['nikola jokic']);
const m = matchPlayers(c, [{ id: 'nikola-jokic', name: 'Nikola Jokić' }, { id: 'shai-gilgeous-alexander', name: 'Shai Gilgeous-Alexander' }]);
const bk = booksFromEvent(ev);
ok('odds por casa: cada casa com a sua linha e o mais sem margem', bk['nikola jokic'].pts.fanduel[0] === 28.5 && bk['nikola jokic'].pts.betmgm[0] === 29.5 && Math.abs(bk['nikola jokic'].pts.draftkings[1] - 0.522) < 0.002 && Object.keys(bk['nikola jokic'].pts).length === 3, bk['nikola jokic']);
ok('nomes com e sem acentos ligam ao catálogo', m.players['nikola-jokic'] && m.players['shai-gilgeous-alexander'] && !m.unmatched.length, m);
{ // SportsGameOdds: over com fairOdds (sem margem); só jogo inteiro, só mais/menos, só jogadores
  const sg = { players: { NIKOLA_JOKIC_1_NBA: { name: 'Nikola Jokić' } }, odds: {
    'points-NIKOLA_JOKIC_1_NBA-game-ou-over': { oddID: 'points-NIKOLA_JOKIC_1_NBA-game-ou-over', statID: 'points', statEntityID: 'NIKOLA_JOKIC_1_NBA', periodID: 'game', betTypeID: 'ou', sideID: 'over', fairOdds: '-150', bookOverUnder: '28.5', byBookmaker: { draftkings: { odds: '-160', available: true }, fanduel: { odds: '-150', available: true } } },
    'points-NIKOLA_JOKIC_1_NBA-game-ou-under': { oddID: 'points-NIKOLA_JOKIC_1_NBA-game-ou-under', statID: 'points', statEntityID: 'NIKOLA_JOKIC_1_NBA', periodID: 'game', betTypeID: 'ou', sideID: 'under', fairOdds: '+150', bookOverUnder: '28.5' },
    'rebounds-SHAI_GILGEOUS_ALEXANDER_1_NBA-game-ou-over': { oddID: 'rebounds-SHAI_GILGEOUS_ALEXANDER_1_NBA-game-ou-over', statID: 'rebounds', statEntityID: 'SHAI_GILGEOUS_ALEXANDER_1_NBA', periodID: 'game', betTypeID: 'ou', sideID: 'over', bookOdds: '-110', bookOverUnder: '5.5' },
    'rebounds-SHAI_GILGEOUS_ALEXANDER_1_NBA-game-ou-under': { oddID: 'rebounds-SHAI_GILGEOUS_ALEXANDER_1_NBA-game-ou-under', statID: 'rebounds', statEntityID: 'SHAI_GILGEOUS_ALEXANDER_1_NBA', periodID: 'game', betTypeID: 'ou', sideID: 'under', bookOdds: '-110', bookOverUnder: '5.5' },
    'points-NIKOLA_JOKIC_1_NBA-1q-ou-over': { statID: 'points', statEntityID: 'NIKOLA_JOKIC_1_NBA', periodID: '1q', betTypeID: 'ou', sideID: 'over', fairOdds: '+100', bookOverUnder: '7.5' },
    'points-all-game-ou-over': { statID: 'points', statEntityID: 'all', periodID: 'game', betTypeID: 'ou', sideID: 'over', fairOdds: '-110', bookOverUnder: '228.5' } } };
  const g = consensusFromSGO(sg);
  const gb = booksFromSGO({ players: sg.players, odds: {
    'points-NIKOLA_JOKIC_1_NBA-game-ou-over': { oddID: 'points-NIKOLA_JOKIC_1_NBA-game-ou-over', statID: 'points', statEntityID: 'NIKOLA_JOKIC_1_NBA', periodID: 'game', betTypeID: 'ou', sideID: 'over', bookOverUnder: '28.5', byBookmaker: { fanduel: { odds: '-120', overUnder: '28.5', available: true }, draftkings: { odds: '-110', overUnder: '29.5', available: true }, bet365: { odds: '-110', available: false } } },
    'points-NIKOLA_JOKIC_1_NBA-game-ou-under': { oddID: 'points-NIKOLA_JOKIC_1_NBA-game-ou-under', statID: 'points', statEntityID: 'NIKOLA_JOKIC_1_NBA', periodID: 'game', betTypeID: 'ou', sideID: 'under', bookOverUnder: '28.5', byBookmaker: { fanduel: { odds: '+100', overUnder: '28.5', available: true }, draftkings: { odds: '-110', overUnder: '29.5', available: true } } } } });
  ok('SportsGameOdds: odds por casa (o par mais/menos de cada casa; as indisponíveis ficam de fora)', gb['nikola jokic'] && gb['nikola jokic'].pts.fanduel[0] === 28.5 && Math.abs(gb['nikola jokic'].pts.fanduel[1] - 0.522) < 0.002 && gb['nikola jokic'].pts.draftkings[0] === 29.5 && gb['nikola jokic'].pts.draftkings[1] === 0.5 && !gb['nikola jokic'].pts.bet365, gb);
  ok('odds por casa: guarda também os preços de mais e menos', gb['nikola jokic'].pts.fanduel[2] === -120 && gb['nikola jokic'].pts.fanduel[3] === 100 && bk['nikola jokic'].pts.fanduel.length === 4, [gb['nikola jokic'].pts.fanduel, bk['nikola jokic'].pts.fanduel]);
  ok('SportsGameOdds: linha e preço do jogador (jogo inteiro)', g['nikola jokic'] && g['nikola jokic'].pts.line === 28.5 && g['nikola jokic'].pts.over === -150 && g['nikola jokic'].pts.books === 2, g);
  ok('SportsGameOdds: sem fairOdds usa o par das casas; nome tirado do id', g['shai gilgeous alexander'] && g['shai gilgeous alexander'].reb.line === 5.5 && Math.abs(g['shai gilgeous alexander'].reb.over) === 100, g);
  ok('SportsGameOdds: ignora períodos e totais do jogo', Object.keys(g).length === 2 && !g.all, g);
  ok('SportsGameOdds: liga ao catálogo', !matchPlayers(g, [{ id: 'nj', name: 'Nikola Jokić' }, { id: 'sga', name: 'Shai Gilgeous-Alexander' }]).unmatched.length);
}
{ // dobradinha: pernas da SportsGameOdds, o par de jogos diferentes perto de 2, o resultado e a escada
  const { sgoLegs, pickDouble, pickParlay, settleDouble, ladder, sgoTeam } = await import('../scripts/dobra.mjs');
  const ev = (h, a, odds) => ({ teams: { home: { names: { long: h } }, away: { names: { long: a } } }, status: { startsAt: '2026-11-20T00:30:00Z' }, players: { NIKOLA_JOKIC_1_NBA: { name: 'Nikola Jokić' } }, odds });
  const o = (id, x) => [id, Object.assign({ oddID: id, periodID: 'game', available: true, byBookmaker: { a: { odds: x.bookOdds, available: true }, b: { odds: x.bookOdds, available: true } } }, x)];
  const e1 = ev('Memphis Grizzlies', 'Oklahoma City Thunder', Object.fromEntries([
    o('points-away-game-ml-away', { statID: 'points', statEntityID: 'away', betTypeID: 'ml', sideID: 'away', bookOdds: '-260', fairOdds: '-245' }),
    o('points-home-game-ml-home', { statID: 'points', statEntityID: 'home', betTypeID: 'ml', sideID: 'home', bookOdds: '+210', fairOdds: '+245' }),
    o('points-away-game-sp-away', { statID: 'points', statEntityID: 'away', betTypeID: 'sp', sideID: 'away', bookOdds: '-110', fairOdds: '+100', bookSpread: '-7' })]));
  const e2 = ev('Phoenix Suns', 'Denver Nuggets', Object.fromEntries([
    o('rebounds-NIKOLA_JOKIC_1_NBA-game-ou-over', { statID: 'rebounds', statEntityID: 'NIKOLA_JOKIC_1_NBA', betTypeID: 'ou', sideID: 'over', bookOdds: '-200', fairOdds: '-185', bookOverUnder: '11.5' }),
    o('rebounds-NIKOLA_JOKIC_1_NBA-game-ou-under', { statID: 'rebounds', statEntityID: 'NIKOLA_JOKIC_1_NBA', betTypeID: 'ou', sideID: 'under', bookOdds: '+160', fairOdds: '+185', bookOverUnder: '11.5' })]));
  const nameOf = (e, pid) => (e.players[pid] || {}).name;
  const L1 = sgoLegs(e1, nameOf), L2 = sgoLegs(e2, nameOf);
  ok('dobradinha: equipas pelas alcunhas', sgoTeam({ names: { long: 'Portland Trail Blazers' } }) === 'POR' && L1[0].g === 'MEM-OKC', L1);
  ok('dobradinha: handicap com número inteiro fica de fora (pode dar empate)', !L1.some(l => l.k === 'sp'), L1);
  const best = pickDouble(L1.concat(L2));
  ok('dobradinha: duas pernas de jogos diferentes, odd perto de 2', best && best.legs[0].g !== best.legs[1].g && best.o >= 1.9 && best.o <= 2.2 && best.legs.some(l => l.k === 'ml' && l.t === 'OKC') && best.legs.some(l => l.k === 'pr' && l.side === 'over'), best);
  ok('dobradinha: nunca do mesmo jogo', pickDouble(L1) === null);
  const fav = { g: 'BOS-NYK', tm: ['BOS', 'NYK'], k: 'ml', o: 1.15, p: 0.84 }, alt = { g: 'DEN-LAL', tm: ['DEN', 'LAL'], k: 'pr', o: 1.8, p: 0.57 };
  ok('dobradinha: nunca uma perna abaixo de 1,2', pickDouble([fav, alt], { lo: 1, hi: 3 }) === null && pickDouble([Object.assign({}, fav, { o: 1.2 }), alt], { lo: 1, hi: 3 }) !== null);
  const grant = { g: 'MIN-NYK', tm: ['MIN', 'NYK', 'POR'], k: 'pr', o: 1.5, p: 0.7, tip: '2026-11-20T00:00:00Z' }, por = { g: 'MIL-POR', tm: ['MIL', 'POR'], k: 'ml', o: 1.4, p: 0.72, tip: '2026-11-20T00:00:00Z' };
  ok('dobradinha: nem a mesma equipa (jogador posto noutro jogo)', pickDouble([grant, por]) === null);
  // (6 dez) a hipótese vem das casas (mediana sem margem), não da «fair» da SportsGameOdds quando as duas não batem
  const evS = { teams: { home: { names: { long: 'Oklahoma City Thunder' } }, away: { names: { long: 'Los Angeles Lakers' } } }, status: { startsAt: '2026-12-07T00:00:00Z' }, players: { BS: { name: 'Bennett Stirtz' } }, odds: {
    'rebounds-BS-game-ou-over': { oddID: 'rebounds-BS-game-ou-over', statID: 'rebounds', statEntityID: 'BS', periodID: 'game', betTypeID: 'ou', sideID: 'over', fairOdds: '-155', bookOverUnder: '2.5', bookOdds: '+139', byBookmaker: { a: { odds: '+140', overUnder: '2.5' }, b: { odds: '+139', overUnder: '2.5' }, c: { odds: '+158', overUnder: '2.5' } } },
    'rebounds-BS-game-ou-under': { oddID: 'rebounds-BS-game-ou-under', statID: 'rebounds', statEntityID: 'BS', periodID: 'game', betTypeID: 'ou', sideID: 'under', fairOdds: '+155', bookOverUnder: '2.5', bookOdds: '-185', byBookmaker: { a: { odds: '-185', overUnder: '2.5' }, b: { odds: '-185', overUnder: '2.5' }, c: { odds: '-200', overUnder: '2.5' } } } } };
  const lS = sgoLegs(evS, (e, pid) => e.players[pid].name).find(l => l.k === 'pr');
  ok('dobradinha: hipótese das casas (~39%), não a «fair» errada (60%)', lS && lS.p > 0.36 && lS.p < 0.42, lS);
  // (6 dez) o modelo (ML) como segunda opinião nas linhas de jogadores
  const { mlOver, mlAdjust } = await import('../scripts/dobra.mjs');
  ok('ML: Poisson (k=1) com média 1 passa 0,5 em 63%', Math.abs(mlOver(1, 1, 0.5) - (1 - Math.exp(-1))) < 1e-9);
  const pNb = mlOver(20, 3, 19.5);
  ok('ML: binomial negativa com média 20 passa 19,5 em ~45%', pNb > 0.4 && pNb < 0.5, pNb);
  const la = { k: 'pr', stat: 'pts', line: 24.5, p: 0.6, id: 'a' }, lb = { k: 'pr', stat: 'reb', line: 8.5, p: 0.55, id: 'b' }, lc = { k: 'ml', p: 0.7 }, ld = { k: 'pr', stat: 'ast', line: 5.5, p: 0.5, id: 'd' };
  const mus = { a: 20, b: 11, d: null };
  const rest = mlAdjust([la, lb, lc, ld], l => mus[l.id], () => 1.3);
  ok('ML: o modelo vê muito menos → fica de fora; vê mais → a hipótese das casas fica', la.mlOut && la.p < 0.6 && !lb.mlOut && lb.p === 0.55 && lb.pm > 0.55 && lc.pm == null && ld.pm == null, [la, lb]);
  rest();
  ok('ML: depois de escolher volta a hipótese das casas', la.p === 0.6 && lb.p === 0.55 && la.pb == null);
  const { mlTeam } = await import('../scripts/dobra.mjs');
  const gm = { casa: 'CLE', m: 4, s: 12 }, pCle = mlTeam({ k: 'ml', t: 'CLE' }, gm), pOrl = mlTeam({ k: 'ml', t: 'ORL' }, gm), pSp = mlTeam({ k: 'sp', t: 'CLE', line: -4.5 }, gm);
  ok('ML jogos: margem +4 (σ 12) → a casa ganha ~63%, fora ~37%, handicap −4,5 ~48%', Math.abs(pCle - 0.6306) < 0.01 && Math.abs(pCle + pOrl - 1) < 1e-6 && Math.abs(pSp - 0.4834) < 0.01, [pCle, pOrl, pSp]);
  const lt = { k: 'ml', t: 'ORL', home: 'CLE', away: 'ORL', p: 0.45 };
  mlAdjust([lt], () => null, () => 1, { gameOf: l => (l.away + '@' + l.home === 'ORL@CLE' ? gm : null) });
  ok('ML jogos: o modelo vê o Orlando bem menos provável → fica de fora', lt.mlOut && Math.abs(lt.pm - 0.369) < 0.01, lt);
  { // x10 do dia: 3 a 6 pernas de jogos (e equipas) diferentes, odd junta entre 9 e 11,5, maior valor esperado
    const T = ['ATL', 'BOS', 'CHI', 'DAL', 'DEN', 'GSW', 'HOU', 'LAL', 'MIA', 'NYK', 'PHX', 'SAS'];
    const legsX = T.flatMap((t, i) => i % 2 ? [] : [{ g: t + '-' + T[i + 1], tm: [t, T[i + 1]], k: 'ml', t, o: 1.5 + i * 0.05, p: 0.66 - i * 0.01 }, { g: t + '-' + T[i + 1], tm: [t, T[i + 1]], k: 'pr', o: 1.9, p: 0.55 }]);
    const x = pickParlay(legsX);
    const games = x && new Set(x.legs.map(l => l.g));
    ok('x10: odd entre 9 e 11,5, de 3 a 6 pernas, todas de jogos diferentes', x && x.o >= 9 && x.o <= 11.5 && x.legs.length >= 3 && x.legs.length <= 6 && games.size === x.legs.length && Math.abs(x.p - x.legs.reduce((a, l) => a * l.p, 1)) < 1e-3, x);
    ok('x10: sem jogos que cheguem, nada', pickParlay(legsX.slice(0, 4)) === null);
    ok('x10: resultado como a dobradinha (falha uma, falha tudo)', settleDouble({ legs: [{ k: 'ml', t: 'OKC', home: 'MEM', away: 'OKC' }, { k: 'ml', t: 'DEN', home: 'DEN', away: 'PHX' }, { k: 'ml', t: 'BOS', home: 'BOS', away: 'NYK' }] }, { OKC: 110, MEM: 100, DEN: 120, PHX: 100, BOS: 90, NYK: 100 }, {}) === 'loss');
  }
  const okc = best.legs.find(l => l.k === 'ml'), jok = best.legs.find(l => l.k === 'pr');
  ok('dobradinha: bate, falha, ou espera', settleDouble(best, { OKC: 118, MEM: 101 }, { 'nikola jokic': { reb: 13 } }) === 'win' && settleDouble(best, { OKC: 118, MEM: 101 }, { 'nikola jokic': { reb: 9 } }) === 'loss' && settleDouble(best, { OKC: 99, MEM: 101 }, { 'nikola jokic': { reb: 13 } }) === 'loss' && settleDouble(best, {}, {}) === null, [okc, jok]);
  const one = sgoLegs(ev('Memphis Grizzlies', 'Oklahoma City Thunder', { 'points-away-game-ml-away': { oddID: 'points-away-game-ml-away', periodID: 'game', statID: 'points', statEntityID: 'away', betTypeID: 'ml', sideID: 'away', bookOdds: '-110', fairOdds: '-105', byBookmaker: { a: { odds: '-110' } } } }), nameOf);
  const med = sgoLegs(ev('Memphis Grizzlies', 'Oklahoma City Thunder', { 'points-away-game-ml-away': { oddID: 'points-away-game-ml-away', periodID: 'game', statID: 'points', statEntityID: 'away', betTypeID: 'ml', sideID: 'away', bookOdds: '+150', fairOdds: '-105', byBookmaker: { a: { odds: '-110' }, b: { odds: '-130' }, c: { odds: '+120' } } } }), nameOf);
  ok('dobradinha: odd = a mais baixa das casas (e com menos de 2 casas fica de fora)', !one.length && med.length === 1 && Math.abs(med[0].o - 1.77) < 0.01, [one, med]);
  ok('dobradinha: sem «menos de» nas linhas de jogadores', !L2.some(l => l.side === 'under'), L2);
  const { dobraText } = await import('../scripts/dobra.mjs');
  ok('dobradinha: texto do Telegram', /Daily double<\/b> \(step 3 of 8\): <b>OKC<\/b> win \+ <b>Nikola Jokić<\/b> \+11\.5 rebounds · odds \d\.\d\d/.test(dobraText(best, 3)), dobraText(best, 3));
  const lad = ladder([{ res: 'win' }, { res: 'win' }, { res: 'loss' }, { res: 'win' }, {}]);
  ok('dobradinha: escada (sobe ao bater, volta ao 1 ao falhar)', lad.list.map(x => x.step).join() === '1,2,3,1,2' && lad.step === 2 && lad.best === 2 && lad.restarts === 1, lad);
}
ok('normalização de nomes', norm("De'Aaron Fox Jr.") === 'deaaron fox' && norm('Luka Dončić') === 'luka doncic');
{ const m2 = matchPlayers({ 'herb jones': { pts: {} }, 'tre jones': { pts: {} } }, [{ id: 'hj', name: 'Herbert Jones' }, { id: 'tj', name: 'Tre Jones' }, { id: 'cj', name: 'Colby Jones' }]);
  ok('diminutivo liga ao nome completo (Herb = Herbert)', m2.players.hj && m2.players.tj && !m2.unmatched.length, m2); }

// blockchain (JSON-Cadence)
const jc = { type: 'Array', value: [{ type: 'Dictionary', value: [
  { key: { type: 'String', value: 'gameId' }, value: { type: 'String', value: 'abc-123' } },
  { key: { type: 'String', value: 'deadline' }, value: { type: 'UInt64', value: '1792537200' } },
  { key: { type: 'String', value: 'win' }, value: { type: 'Bool', value: true } },
  { key: { type: 'String', value: 'names' }, value: { type: 'Array', value: [{ type: 'String', value: 'Nikola Jokić' }] } },
  { key: { type: 'String', value: 'stats' }, value: { type: 'Array', value: [{ type: 'Dictionary', value: [
    { key: { type: 'String', value: 'name' }, value: { type: 'String', value: 'POINTS' } },
    { key: { type: 'String', value: 'type' }, value: { type: 'UInt8', value: '1' } },
    { key: { type: 'String', value: 'valueNeeded' }, value: { type: 'UInt64', value: '140' } } ] }] } },
  { key: { type: 'String', value: 'opt' }, value: { type: 'Optional', value: null } },
] }] };
const dec = decodeCadence(jc);
ok('JSON-Cadence → objeto', dec[0].gameId === 'abc-123' && dec[0].deadline === 1792537200 && dec[0].win === true && dec[0].names[0] === 'Nikola Jokić' && dec[0].opt === null, dec);
const ev2 = decodeCadence({ type: 'Event', value: { id: 'A.0b2a3299cc857e29.FastBreakV1.FastBreakGameStatAdded', fields: [{ name: 'fastBreakGameID', value: { type: 'String', value: 'g1' } }, { name: 'valueNeeded', value: { type: 'UInt64', value: '45' } }] } });
ok('evento da blockchain', ev2.fastBreakGameID === 'g1' && ev2.valueNeeded === 45, ev2);
ok('nomes de estatísticas', mapStat('POINTS') === 'pts' && mapStat('Total Rebounds') === 'reb' && mapStat('THREE_POINTERS_MADE') === 'fg3' && mapStat('3PM') === 'fg3' && mapStat('STEALS') === 'stl' && mapStat('BLOCKS') === 'blk' && mapStat('ASSISTS') === 'ast' && mapStat('POINTS_REBOUNDS') === 'pts+reb' && mapStat('XYZ') === null,
  ['POINTS', 'Total Rebounds', 'THREE_POINTERS_MADE', '3PM', 'POINTS_REBOUNDS'].map(mapStat));
const real = { POINTS_IN_PAINT: 'pip', OFFENSIVE_REBOUNDS: 'oreb', THREE_POINTS_MADE: 'fg3', THREE_POINTS_ATT: 'fg3a', POINTS: 'pts', ASSISTS: 'ast', REBOUNDS: 'reb', ASSISTS_MINUS_TURNOVERS: 'ast-tov', FIELD_GOALS_MADE: 'fgm', FIELD_GOALS_ATT: 'fga', STEALS: 'stl', BLOCKS: 'blk' };
const wrong = Object.entries(real).filter(([n, k]) => mapStat(n) !== k).map(([n]) => n + '→' + mapStat(n));
ok('nomes reais do Fast Break (lidos da blockchain)', !wrong.length, wrong);
ok('nomes desconhecidos não são lidos à sorte', mapStat('FAST_BREAK_POINTS') === null && mapStat('MINUS') === null && mapStat('POINTS_OFF_TURNOVERS') === null, ['FAST_BREAK_POINTS', 'MINUS', 'POINTS_OFF_TURNOVERS'].map(mapStat));
ok('outros nomes prováveis', mapStat('DEFENSIVE_REBOUNDS') === 'dreb' && mapStat('TURNOVERS') === 'tov' && mapStat('FREE_THROWS_MADE') === 'ftm' && mapStat('STEALS_PLUS_BLOCKS') === 'stl+blk' && mapStat('POINTS_REBOUNDS_ASSISTS') === 'pts+reb+ast' && mapStat('THREE_POINT_FIELD_GOALS_ATTEMPTED') === 'fg3a');
ok('mercados de odds para cada estatística', JSON.stringify(marketsForStat('ast-tov')) === JSON.stringify(['player_assists', 'player_turnovers']) && marketsForStat('pip')[0] === 'player_points' && marketsForStat('oreb')[0] === 'player_rebounds' && marketsForStat('fga')[0] === 'player_field_goals' && JSON.stringify(marketsForStat('fgm+fga')) === JSON.stringify(['player_field_goals', 'player_points']) && JSON.stringify(marketsForStat('fta')) === JSON.stringify(['player_frees_attempts', 'player_points']) && marketsForStat('fg3a')[0] === 'player_threes' && marketsForStat('xyz').length === 0);
const ind = objectivesFromStats([{ name: 'ASSISTS_MINUS_TURNOVERS', type: 1, valueNeeded: 25 }, { name: 'POINTS', type: 0, valueNeeded: 20 }]);
ok('objetivo combinado e objetivo por jogador', ind.objs[0].stat === 'ast-tov' && ind.objs[0].target === 25 && !ind.objs[0].each && ind.objs[1].each === true, ind);
const ob = objectivesFromStats(dec[0].stats);
ok('objetivo do dia a partir da blockchain', ob.objs[0].stat === 'pts' && ob.objs[0].target === 140 && !ob.objs[0].each, ob);


// lesões (formato real do relatório da ESPN) e avisos
const espnInj = { timestamp: '2026-10-15T15:00:00Z', status: 'success', injuries: [
  { id: '1', displayName: 'Atlanta Hawks', injuries: [
    { id: '534140', status: 'Day-To-Day', date: '2026-10-15T14:00Z', shortComment: 'Gilbert is questionable for Thursday.', athlete: { displayName: 'Keshon Gilbert', team: { id: '1', abbreviation: 'ATL', displayName: 'Atlanta Hawks' } }, type: { name: 'INJURY_STATUS_DAYTODAY', abbreviation: 'DD' }, details: { fantasyStatus: { description: 'GTD' }, type: 'Knee', location: 'Leg', detail: 'Tendinitis', side: 'Left', returnDate: '2026-10-16' } },
    { id: '534150', status: 'Out', date: '2026-10-14T20:00Z', shortComment: 'Veesaar is expected to miss the 2026-27 season.', athlete: { displayName: 'Henri Veesaar', team: { abbreviation: 'ATL' } }, type: { name: 'INJURY_STATUS_OUT' }, details: { fantasyStatus: { description: 'OUT' }, type: 'Knee', detail: 'ACL', returnDate: '2027-10-01' } },
  ] },
  { id: '9', displayName: 'Golden State Warriors', injuries: [
    { id: '1', status: 'Out', date: '2026-10-15T12:00Z', shortComment: 'Curry will miss the season opener.', athlete: { displayName: 'Stephen Curry', team: { abbreviation: 'GS' } }, type: { name: 'INJURY_STATUS_OUT' }, details: { type: 'Ankle', side: 'Not Specified', returnDate: '2026-10-24' } },
    { id: '2', status: 'Questionable', athlete: { displayName: 'Jonathan Kuminga' }, details: {} },
  ] },
] };
const inj = parseEspnInjuries(espnInj);
const by = Object.fromEntries(inj.map(x => [x.id, x]));
ok('lesões: um por jogador, com a chave do catálogo', inj.length === 4 && by['keshon-gilbert'] && by['stephen-curry'], inj.map(x => x.id));
ok('lesões: dia a dia, regresso e detalhe', by['keshon-gilbert'].status === 'dtd' && by['keshon-gilbert'].return_date === '2026-10-16' && by['keshon-gilbert'].detail === 'Knee · Tendinitis (left)' && by['keshon-gilbert'].team === 'ATL', by['keshon-gilbert']);
ok('lesões: fora da época pelo comentário', by['henri-veesaar'].status === 'ofs', by['henri-veesaar']);
ok('lesões: "falha o jogo de abertura" não é fora da época', by['stephen-curry'].status === 'out' && by['stephen-curry'].team === 'GSW' && by['stephen-curry'].detail === 'Ankle', by['stephen-curry']);
ok('lesões: equipa pelo nome quando falta a abreviatura', by['jonathan-kuminga'].team === 'GSW' && by['jonathan-kuminga'].status === 'questionable', by['jonathan-kuminga']);
ok('lesões: outros estados', injuryStatus({ status: 'Doubtful' }) === 'doubtful' && injuryStatus({ status: 'Probable' }) === 'probable' && injuryStatus({ status: 'Suspension' }) === 'out' && injuryStatus({}) === 'dtd');
const T0 = Date.parse('2026-10-15T20:00:00Z'), tip = Date.parse('2026-10-15T23:30:00Z');
const lu = [{ uid: 'u1', acc: 'main', accLabel: 'Principal', date: '2026-10-15', source: 'chain', players: [{ id: 'stephen-curry', name: 'Stephen Curry', team: 'GSW', tip }, { id: 'keshon-gilbert', name: 'Keshon Gilbert', team: 'ATL', tip }, { id: 'nikola-jokic', name: 'Nikola Jokic', team: 'DEN', tip }] }];
const im = new Map(inj.map(x => [x.id, x]));
let a1 = buildAlerts({ now: T0, lineups: lu, injuries: im, state: {} });
ok('avisos: avisa os dois do lineup que estão no relatório', a1.items.length === 2 && a1.items.every(i => i.kind === 'new'), a1.items.map(i => [i.name, i.kind]));
let a2 = buildAlerts({ now: T0 + 1800e3, lineups: lu, injuries: im, state: a1.state });
ok('avisos: não repete o mesmo aviso', a2.items.length === 0, a2.items);
const im2 = new Map(im); im2.set('keshon-gilbert', Object.assign({}, by['keshon-gilbert'], { status: 'out' })); im2.delete('stephen-curry');
let a3 = buildAlerts({ now: T0 + 3600e3, lineups: lu, injuries: im2, state: a2.state });
ok('avisos: mudança de estado e jogador liberado', a3.items.length === 2 && a3.items.find(i => i.id === 'keshon-gilbert').kind === 'change' && a3.items.find(i => i.id === 'stephen-curry').kind === 'clear', a3.items.map(i => [i.name, i.kind]));
const im3 = new Map(im2); im3.set('keshon-gilbert', Object.assign({}, by['keshon-gilbert']));
let a4 = buildAlerts({ now: T0 + 1.5 * 3600e3, lineups: lu, injuries: im3, state: a3.state });
let a5 = buildAlerts({ now: tip - 50 * 60e3, lineups: lu, injuries: im3, state: a4.state, lastCallMin: 30 });
let a6 = buildAlerts({ now: tip - 20 * 60e3, lineups: lu, injuries: im3, state: a5.state, lastCallMin: 30 });
let a7 = buildAlerts({ now: tip - 10 * 60e3, lineups: lu, injuries: im3, state: a6.state, lastCallMin: 30 });
const a8 = buildAlerts({ now: tip - 20 * 60e3, lineups: lu, injuries: im3, state: a5.state });
ok('avisos: sem última chamada por defeito', !a8.items.some(i => i.kind === 'last'), a8.items);
ok('avisos: última chamada perto do jogo (≤ 30 min, se pedida), só uma vez', !a5.items.some(i => i.kind === 'last') && a6.items.length === 1 && a6.items[0].kind === 'last' && a7.items.length === 0, [a4.items.map(i => i.kind), a5.items.map(i => i.kind), a6.items.map(i => i.kind), a7.items.length]);
ok('avisos: jogo já começado não avisa', buildAlerts({ now: tip + 60e3, lineups: lu, injuries: im, state: {} }).items.length === 0);
const tx = alertText(a1.items, { tz: 'Europe/Lisbon' });
ok('avisos: texto com estado, lesão, hora de Lisboa e de onde vem o lineup', /Stephen Curry \(GSW\): Fora · Ankle/.test(tx.body) && /00:30/.test(tx.body) && /submetido no Top Shot/.test(tx.body) && tx.urgent && /2 avisos/.test(tx.title), tx);
ok('avisos: estado antigo é esquecido ao fim de 3 dias', Object.keys(buildAlerts({ now: T0 + 4 * 86400e3, lineups: [], injuries: im, state: a1.state }).state).length === 0);

// jogos da época passada (gamelog da ESPN): regularidade e jogos seguidos
const glNames = ['minutes', 'fieldGoalsMade-fieldGoalsAttempted', 'fieldGoalPct', 'threePointFieldGoalsMade-threePointFieldGoalsAttempted', 'threePointPct', 'freeThrowsMade-freeThrowsAttempted', 'freeThrowPct', 'totalRebounds', 'assists', 'blocks', 'steals', 'fouls', 'turnovers', 'points'];
const glEv = {}, glStats = [], glPre = [];
const glDates = ['2025-10-22', '2025-10-23', '2025-10-25', '2025-10-27', '2025-10-28', '2025-10-30', '2025-11-01', '2025-11-02', '2025-11-04', '2025-11-06'];
glDates.forEach((d, i) => { const id = '4018' + i; glEv[id] = { id, gameDate: d + 'T23:30:00.000+00:00', opponent: { abbreviation: 'BOS' } };
  const b2b = i > 0 && (Date.parse(d) - Date.parse(glDates[i - 1])) === 86400e3, pts = b2b ? 18 : 26 + (i % 3) * 4;
  glStats.push({ eventId: id, stats: ['34', '9-18', '50.0', (b2b ? 1 : 3) + '-8', '37.5', '5-6', '83.3', '7', '6', '1', '1', '2', '3', String(pts)] }); });
glEv.pre1 = { id: 'pre1', gameDate: '2025-10-08T23:00:00.000+00:00' };
glPre.push({ eventId: 'pre1', stats: ['20', '3-9', '', '1-4', '', '0-0', '', '2', '1', '0', '0', '1', '1', '7'] });
const glJson = { names: glNames, events: glEv, seasonTypes: [{ displayName: '2025-26 Regular Season', categories: [{ type: 'event', events: glStats.slice(0, 5) }, { type: 'event', events: glStats.slice(5) }] }, { displayName: '2025-26 Preseason', categories: [{ events: glPre }] }] };
const gl = parseEspnGamelog(glJson);
ok('jogos da época passada: só a época regular, com lançamentos separados', gl.length === 10 && gl[0].date === '2025-10-22' && gl[0].fgm === 9 && gl[0].fga === 18 && gl[0].fg3a === 8 && gl[0].pts === 26 && gl[0].min === 34, gl[0]);
const hs = histFromGames(gl);
ok('regularidade: dispersão dos pontos e jogos seguidos detetados', hs.n === 10 && hs.d.pts > 0 && hs.b2b && hs.b2b.n === 3 && hs.b2b.r.pts < 0.75 && hs.b2b.r.fg3 < 0.5, hs);
ok('regularidade: poucos jogos não contam', histFromGames(gl.slice(0, 3)).d === undefined);
// (21 dez) forma completada pelo gamelog: junta os jogos que faltam, o boxscore ganha no mesmo dia, ficam os últimos 10
{ const box = [{ date: '2025-11-04', pts: 40, min: 30, opp: 'MIA' }];
  const lg = mergeLog(box, gl), d4 = lg.find(g => g.date === '2025-11-04');
  ok('forma pelo gamelog: últimos 10, sem repetir o dia, boxscore manda e com adversário', lg.length === 10 && new Set(lg.map(g => g.date)).size === 10 && d4.pts === 40 && lg[lg.length - 1].date === '2025-11-06' && lg[0].opp === 'BOS' && formOf({ log: lg }).games[0][1] === 'BOS', lg.slice(0, 2));
  ok('forma pelo gamelog: sem jogos fica como estava', mergeLog(box, []).length === 1); }
// (21 dez) sem jogos nesta época a meio da época: não se projeta (salvo titular da época passada, quase sempre lesionado)
ok('sem jogos nesta época: Whitehead (6 jogos na passada) fica de fora; titular lesionado e quem já jogou ficam; no início ainda conta',
  noGamesYet({ prevAvg: { gp: 6, min: 28 } }, '2026-12-21', 2027) && !noGamesYet({ prevAvg: { gp: 70, min: 32 } }, '2026-12-21', 2027) &&
  !noGamesYet({ curAvg: { gp: 3 } }, '2026-12-21', 2027) && !noGamesYet({ log: [{ date: '2026-12-19' }] }, '2026-12-21', 2027) && !noGamesYet({ prevAvg: { gp: 6 } }, '2026-11-01', 2027));
// (21 dez) quem não vem na lista desta época perde as médias «desta época» (eram da passada)
{ const st = { players: { a: { curAvg: { gp: 20, pts: 10, seen: '2026-12-21' } }, b: { curAvg: { gp: 6, pts: 16 }, cur: { gp: 6 }, prevAvg: { gp: 6, pts: 16 } } } };
  ok('médias velhas desta época: limpa só quem não veio hoje', dropStaleCur(st, '2026-12-21') === 1 && st.players.a.curAvg && !st.players.b.curAvg && !st.players.b.cur && st.players.b.prevAvg.gp === 6); }
// arquivo do Historic: só dias acabados, junta sem repetir, refaz colunas se o leitor mudar a ordem
{
  const { mergeRun, archive } = await import('../scripts/hist-archive.mjs');
  const fs = await import('node:fs'), os = await import('node:os');
  const h1 = { at: '2026-10-28T10:00:00Z', run: { id: 'run-fb-historic-x', name: 'HISTORIC - RUN 1' }, keys: ['points', 'assists'], rubric: [{ statKey: 'points', weight: 1 }],
    days: [{ id: 'run-fb-historic-x-d1', locks: '2026-10-21T01:00:00Z', lines: [['1', 'A', 't', 30, 5]], top: [200] }, { id: 'run-fb-historic-x-d2', locks: '2026-10-22T01:00:00Z', players: [['1', 'A', 't', 90, 0, 50]] }] };
  const r1 = mergeRun(null, h1);
  ok('Historic: arquivo só com dias acabados', r1.added === 1 && r1.doc.days.length === 1 && !r1.doc.days[0].players, r1);
  const h2 = { at: '2026-10-29T10:00:00Z', run: h1.run, keys: ['assists', 'points'], days: [h1.days[0], { id: 'run-fb-historic-x-d2', locks: '2026-10-22T01:00:00Z', lines: [['1', 'A', 't', 7, 25]] }] };
  h2.days[0] = Object.assign({}, h1.days[0], { lines: [['1', 'A', 't', 5, 30]] });
  const r2 = mergeRun(r1.doc, h2);
  ok('Historic: junta o dia novo com as colunas do arquivo', r2.added === 1 && r2.changed === 0 && JSON.stringify(r2.doc.days[1].lines[0]) === JSON.stringify(['1', 'A', 't', 25, 7]), r2.doc.days);
  const dir = fs.mkdtempSync(os.tmpdir() + '/hist-');
  const n1 = archive([h1, h2], dir), n2 = archive([h1, h2], dir), idx = JSON.parse(fs.readFileSync(dir + '/index.json', 'utf8'));
  ok('Historic: arquivo e índice, sem mudar à segunda', n1 === 2 && n2 === 0 && idx.runs.length === 1 && idx.runs[0].days === 2, { n1, n2, idx });
}
// Discord → Telegram: texto com os embeds dos canais seguidos, HTML escapado, ids grandes
{
  const { msgText, tgText, newer } = await import('../scripts/discord.mjs');
  const m = { id: '1300000000000000002', content: 'Run 2 <Pro> & more', author: { global_name: 'NBA Top Shot' }, embeds: [{ title: 'Fast Break', description: 'Pro is back', fields: [{ name: 'Prize', value: '$10,000' }] }] };
  ok('Discord: texto com embeds', msgText(m) === 'Run 2 <Pro> & more\nFast Break\nPro is back\nPrize: $10,000', msgText(m));
  ok('Discord: mensagem do Telegram escapada', tgText(m, 'announcements').startsWith('📣 <b>Discord</b>\n\n') && tgText(m, 'x').includes('Run 2 &lt;Pro&gt; &amp; more'), tgText(m, 'x'));
  const { isFollowed } = await import('../scripts/discord.mjs');
  ok('Discord: só mensagens dos canais seguidos', isFollowed({ flags: 2 }) && isFollowed({ flags: 6 }) && !isFollowed({ flags: 0 }) && !isFollowed({}));
  const { passes } = await import('../scripts/discord.mjs'), ch = { id: '55', name: 'fast-break' };
  ok('Discord: filtro por palavras e canais', passes(m, ch, { palavras: ['pro is'] }) && !passes(m, ch, { palavras: ['historic'] }) && passes(m, ch, { canais: ['#Fast-Break'] }) && !passes(m, ch, { canais: ['99'] }) && passes(m, ch, { canais: ['55'], palavras: [] }));
  ok('Discord: canal de origem que passa sempre', passes({ content: 'x', author: { username: 'NBA Top Shot #🔧-site-status-and-updates' } }, ch, { sempre: ['site-status-and-updates'], palavras: ['nada'] }) && !passes({ content: 'x', author: { username: 'NBA Top Shot #⚡-challenges' } }, ch, { sempre: ['site-status-and-updates'], palavras: ['nada'] }));
  ok('Discord: ids grandes comparados como números', newer('1300000000000000010', '1300000000000000009') && !newer('999999999999999999', '1300000000000000000'));
}
// cartas de lendas (desconto do Historic): contagem por conta, só das lendas que estão no Historic
{
  const { legendCount, normName } = await import('../scripts/hist-archive.mjs');
  const L = new Set([normName('Clyde Drexler'), normName('Alperen Şengün')]);
  const c = legendCount({ collection: { lg: { 'clyde drexler': { n: 'Clyde Drexler', c: { main: ['A', 'B'], s1: ['C'] } }, 'gary payton': { n: 'Gary Payton', c: { main: ['X'] } } } } }, L);
  ok('historic: cartas de lendas por conta (só as do Historic)', c.main.lendas === 1 && c.main.sets === 2 && c.s1.lendas === 1 && legendCount({ collection: {} }, L) === null && normName('Şengün Jr.') === 'sengun', c);
}
{ // guia da Sport TV (payload Nuxt «devalue»): jogos da NBA, o canal e a ligação aos jogos da ESPN
  const { unflatten, guideNba, matchTv, stvChannel } = await import('../scripts/tv.mjs');
  // como no guia real: o programa aponta para posições do array; o canal é {nome}; data em ms; e um magazine «NBA ACTION»
  const flat = [{ guia: 1 }, ['Reactive', 2], [3, 9, 15],
    { canal: 4, data: 5, titulo: 6, modalidade: 7, tipoEmissao: 8 }, { id: 2079, nome: 'SPORT.TV2', premium: true }, Date.parse('2026-11-22T00:29:24Z'), 'NEW YORK KNICKS X PORTLAND TRAIL BLAZERS', { nome: 'BASQUETEBOL' }, { nome: 'Direto' },
    { canal: 10, data: 11, titulo: 12 }, { nome: 'SPORT.TV3' }, Date.parse('2026-11-22T05:00:00Z'), 'NEW YORK KNICKS X PORTLAND TRAIL BLAZERS',
    0, 0, { canal: 16, data: 17, titulo: 18 }, { nome: 'SPORT.TV1' }, Date.parse('2026-11-21T14:59:00Z'), 'NBA ACTION'];
  const items = guideNba(unflatten(flat));
  ok('sport tv: lê os jogos da NBA do guia (e não os magazines)', items.length === 2 && items[0].a === 'NYK' && items[0].b === 'POR' && items[0].ch === 'SPORT TV 2', items);
  const tv = matchTv(items, { '2026-11-21': [['POR', 'NYK', '2026-11-22T00:30:00Z', 'espn:1'], ['SAC', 'MIN', '2026-11-22T01:00:00Z', 'espn:2']] });
  ok('sport tv: liga ao jogo certo pelo início (a repetição das 05:00 fica de fora)', JSON.stringify(tv) === JSON.stringify({ '2026-11-21': { 'POR@NYK': 'SPORT TV 2' } }), tv);
  const { espnPrime } = await import('../scripts/tv.mjs');
  const sbd = { events: [
    { competitions: [{ broadcasts: [{ market: 'national', names: ['Prime Video'] }], competitors: [{ homeAway: 'home', team: { abbreviation: 'NY' } }, { homeAway: 'away', team: { abbreviation: 'MIA' } }] }] },
    { competitions: [{ geoBroadcasts: [{ media: { shortName: 'Prime Video' } }], competitors: [{ homeAway: 'home', team: { abbreviation: 'SA' } }, { homeAway: 'away', team: { abbreviation: 'LAL' } }] }] },
    { competitions: [{ broadcasts: [{ market: 'home', names: ['FanDuel SN'] }], competitors: [{ homeAway: 'home', team: { abbreviation: 'DET' } }, { homeAway: 'away', team: { abbreviation: 'MIL' } }] }] }] };
  const pv = espnPrime(sbd, espnTeam);
  ok('prime video: tirado das transmissões do placar da ESPN', JSON.stringify(pv) === JSON.stringify(['MIA@NYK', 'LAL@SAS']), pv);
  ok('sport tv: nome do canal', stvChannel('SPORTTV1') === 'SPORT TV 1' && stvChannel({ nome: 'Sport TV 2' }) === 'SPORT TV 2' && stvChannel('SPORT TV+') === null);
}
// relatório oficial de lesões da NBA (PDF de exemplo no formato do da liga: test/fixtures/nba-injury.pdf)
{
  const NB = await import('../scripts/nba-injury.mjs'), fsx = await import('node:fs');
  const u = NB.nbaReportUrls(Date.parse('2026-11-27T22:13:00Z'), 2);
  ok('lesões NBA: nome do relatório na hora de Nova Iorque, de 15 em 15 min', u[0].endsWith('Injury-Report_2026-11-27_05_00PM.pdf') && u[1].endsWith('_04_45PM.pdf'), u);
  const u2 = NB.nbaReportUrls(Date.parse('2026-11-28T05:10:00Z'), 1);
  ok('lesões NBA: depois da meia-noite em Nova Iorque', u2[0].endsWith('Injury-Report_2026-11-28_12_00AM.pdf'), u2);
  const rows = NB.parseNbaReport(await NB.pdfItems(fsx.readFileSync(new URL('./fixtures/nba-injury.pdf', import.meta.url))));
  const by = Object.fromEntries(rows.map(r => [r.name, r]));
  ok('lesões NBA: lê o PDF (nome «Apelido, Nome», equipa que passa às linhas seguintes, sem «NOT YET SUBMITTED»)', rows.length === 8 && by['Jarrett Allen'].team === 'CLE' && by['Jarrett Allen'].status === 'out' && by['Jaime Jackson Jr.'].status === 'probable' && by['Luka Dončić'].team === 'LAL' && by['Karl-Anthony Towns'].status === 'available' && by['Joel Embiid'].date === '2026-11-27', rows);
  // o PDF às vezes junta células vizinhas num só texto
  const L = (y, a) => a.map(([str, x]) => ({ str, x, y, page: 1 }));
  const items = [].concat(L(500, [['Game Date', 0], ['Game Time', 70], ['Matchup', 130], ['Team', 200], ['Player Name', 320], ['Current Status', 430], ['Reason', 510]]),
    L(480, [['11/27/2026 07:00', 0], ['(ET)', 70], ['CLE@NYK Cleveland Cavaliers', 130], ['Mitchell, Donovan', 320], ['Questionable Injury/Illness - Left Ankle; Sprain', 430]]),
    L(460, [['Allen, Jarrett Out', 320], ['Knee', 510]]));
  const r2 = NB.parseNbaReport(items);
  ok('lesões NBA: separa células juntas', r2.length === 2 && r2[0].team === 'CLE' && r2[0].status === 'questionable' && r2[1].status === 'out' && r2[1].name === 'Jarrett Allen' && r2[0].date === '2026-11-27', r2);
  const espn = [{ id: playerKey('Donovan Mitchell'), name: 'Donovan Mitchell', team: 'CLE', status: 'dtd', label: 'Day-To-Day', detail: 'Ankle', return_date: '2026-11-28', reported_at: 'x' },
    { id: playerKey('Karl-Anthony Towns'), name: 'Karl-Anthony Towns', team: 'NYK', status: 'dtd', label: 'Day-To-Day' },
    { id: playerKey('Joel Embiid'), name: 'Joel Embiid', team: 'PHI', status: 'ofs', label: 'Out' },
    { id: playerKey('Outro Jogador'), name: 'Outro Jogador', team: 'BOS', status: 'out', label: 'Out' }];
  const m = NB.mergeNbaInjuries(espn, rows.concat([{ name: 'Velho Jogo', team: 'BOS', status: 'out', date: '2026-11-26' }]), { today: '2026-11-27', at: 'agora' }), mb = Object.fromEntries(m.map(r => [r.name, r]));
  ok('lesões NBA: o estado da NBA substitui o da ESPN (fica a data de regresso)', mb['Donovan Mitchell'].status === 'questionable' && mb['Donovan Mitchell'].return_date === '2026-11-28' && /NBA/.test(mb['Donovan Mitchell'].label), mb['Donovan Mitchell']);
  ok('lesões NBA: Available tira-o do relatório; Fora da época fica; quem só está na NBA entra; jogos passados não contam', !mb['Karl-Anthony Towns'] && mb['Joel Embiid'].status === 'ofs' && mb['Jarrett Allen'].status === 'out' && mb['Jarrett Allen'].team === 'CLE' && mb['Outro Jogador'] && !mb['Velho Jogo'], m.map(r => r.name + ':' + r.status));
}
console.log(fails ? fails + ' falha(s)' : 'tarefas: tudo certo');
process.exit(fails ? 1 : 0);
