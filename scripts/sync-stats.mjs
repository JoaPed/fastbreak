// Catálogo de jogadores (ESPN): equipa atual e médias por jogo.
//   1) plantéis atuais das 30 equipas (trocas e rookies certos antes do 1.º jogo);
//   2) médias da época passada (uma vez por época, ou com --backfill AAAA-AA);
//   3) médias desta época (todos os dias), misturadas com as da época passada enquanto há poucos jogos;
//   4) ressaltos ofensivos e defensivos, que só vêm na ficha de cada jogador (uma vez por época e quando joga mais jogos);
//   5) forma: as estatísticas de cada jogo terminado (últimos 10 jogos de cada jogador);
//   6) jogos da época passada de cada jogador (uma vez por época, aos bocados): regularidade e jogos seguidos.
import { supa, must, fetchJson, addEspnSeason, addEspnCurrent, addEspnRoster, addEspnCore, parseEspnCoreStats, parseEspnBox, addBoxForm, addSplits, splitsOf, formOf, teamRows, espnTeam, blendedAverages, teamOf, getState, setState, pool, upsertChunks, etDate, addDays, parseEspnGamelog, histFromGames, mergeLog, dropStaleCur, noGamesYet } from './lib.mjs';

const ESPN_TEAMS = 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams';
const ESPN_ROSTER = id => 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/' + id + '/roster';
const ESPN_BOARD = d => 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=' + d.replace(/-/g, '');
const ESPN_SUMMARY = id => 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event=' + id;
const ESPN_CORE = (year, id) => 'https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/seasons/' + year + '/types/2/athletes/' + id + '/statistics';
const ESPN_GAMELOG = (year, id) => 'https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/' + id + '/gamelog?season=' + year;
const ESPN_SEASON = (year, page) => 'https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/statistics/byathlete?region=us&lang=en&contentorigin=espn&isqualified=false&limit=200&sort=offensive.avgPoints:desc&seasontype=2&season=' + year + '&page=' + page;

const sb = await supa();
let state = await getState(sb, 'stats', null);
// versão 4: médias com perdas de bola, lançamentos, lances livres e ressaltos ofensivos/defensivos (lê tudo de novo)
if (!state || state.version !== 4) state = { version: 4, players: {}, prevSeason: null, curSeason: null };
const today = etDate(Date.now());
// época atual: a partir de setembro conta a que começa nesse ano (a ESPN chama 2027 à época 2026-27)
const y = +today.slice(0, 4), m = +today.slice(5, 7);
const curYear = m >= 9 ? y + 1 : y;
const fmt = year => (year - 1) + '-' + String(year).slice(2);
// época nova: as médias "desta época" da anterior deixam de contar como atuais
if (state.curSeason && state.curSeason !== fmt(curYear)) { for (const p of Object.values(state.players)) { delete p.curAvg; delete p.cur; delete p.log; delete p.off; } delete state.boxDate; delete state.teams; delete state.splitSeen; delete state.splitBack; }
state.curSeason = fmt(curYear);

let seasonFull = false; // a última lista lida veio inteira (todas as páginas)
async function season(year, add) {
  let page = 1, pages = 1, n = 0; seasonFull = false;
  do {
    let json = null;
    try { ({ json } = await fetchJson(ESPN_SEASON(year, page))); } catch (e) { console.log('ESPN falhou na página', page, e.message); }
    if (!json) break;
    json.__day = today;
    n += add(state, json);
    pages = +((json.pagination || {}).pages || 1);
    if (page >= pages) seasonFull = true;
    page++;
  } while (page <= pages && page <= 20);
  return n;
}

// 1) plantéis atuais
try {
  const { json } = await fetchJson(ESPN_TEAMS);
  const league = ((((json || {}).sports || [])[0] || {}).leagues || [])[0] || {};
  const list = (league.teams || []).map(t => t.team).filter(Boolean);
  let n = 0;
  await pool(list, 5, async t => { const { json: r } = await fetchJson(ESPN_ROSTER(t.id)); if (r) n += addEspnRoster(state, espnTeam(t.abbreviation), r, today); });
  console.log('Plantéis ESPN:', list.length, 'equipas ·', n, 'jogadores');
} catch (e) { console.log('Plantéis ESPN indisponíveis:', e.message); }

// 2) época passada (uma vez)
const arg = process.argv.indexOf('--backfill');
const prevYear = arg > 0 ? +String(process.argv[arg + 1] || '').slice(0, 4) + 1 : curYear - 1;
if (arg > 0 || state.prevSeason !== fmt(prevYear)) {
  const n = await season(prevYear, addEspnSeason);
  if (n) state.prevSeason = fmt(prevYear);
  console.log('Médias da época', fmt(prevYear) + ':', n, 'jogadores');
}

// 3) esta época
const nCur = await season(curYear, addEspnCurrent);
console.log('Médias da época', fmt(curYear) + ':', nCur, 'jogadores', nCur ? '' : '(ainda sem jogos)');
// quem não veio na lista desta época (lida inteira) não tem jogos nesta época: as médias «desta época» eram velhas
if (nCur && seasonFull) { const nd = dropStaleCur(state, today); if (nd) console.log('Médias «desta época» velhas (sem jogos nesta época, eram da passada):', nd, 'jogadores limpos'); }

// só jogadores num plantel atual (ou com jogos esta época): tira agentes livres e retirados da pesquisa
const rostersLoaded = Object.values(state.players).some(p => p.rosterDate === today);
const inCatalog = p => p.name && !(rostersLoaded && p.rosterDate !== today && !(p.curAvg && p.curAvg.gp > 0));

// 4) ressaltos ofensivos e defensivos (ficha de cada jogador na ESPN)
const jobs = [];
for (const p of Object.values(state.players)) {
  if (!inCatalog(p) || !p.espnId) continue;
  if (p.prevAvg && p.prevAvg.gp >= 5 && p.prevAvg.coreGp !== p.prevAvg.gp) jobs.push([p, 'prevAvg', prevYear]);
  if (p.curAvg && p.curAvg.gp > 0 && p.curAvg.coreGp !== p.curAvg.gp) jobs.push([p, 'curAvg', curYear]);
}
if (jobs.length) {
  let ok = 0, miss = 0, stop = false;
  await pool(jobs, 8, async ([p, bucket, year]) => {
    if (stop) return;
    try {
      const { json } = await fetchJson(ESPN_CORE(year, p.espnId), {}, 2);
      if (addEspnCore(p, bucket, parseEspnCoreStats(json))) ok++; else miss++;
    } catch (e) { miss++; }
    if (!ok && miss >= 25) stop = true; // a ESPN não responde: tenta amanhã
  });
  console.log('Fichas ESPN (ressaltos ofensivos/defensivos):', ok, 'lidas de', jobs.length + (miss ? ' · ' + miss + ' sem dados' : '') + (stop ? ' · parei: a ESPN não está a responder' : ''));
}

// 5) forma: jogos terminados desde a última leitura (na primeira vez, as últimas 2 semanas)
{
  const yesterday = addDays(today, -1);
  let d = state.boxDate ? addDays(state.boxDate, 1) : addDays(today, -14);
  if (d < addDays(today, -21)) d = addDays(today, -21);
  let games = 0, lines = 0, stopped = null;
  for (; d <= yesterday; d = addDays(d, 1)) {
    let json = null;
    try { ({ json } = await fetchJson(ESPN_BOARD(d))); } catch (e) { /* sem resposta */ }
    if (!json) { stopped = d; break; }
    const done = (json.events || []).filter(ev => {
      const st = ev.status || ((ev.competitions || [])[0] || {}).status || {};
      return ev.season && [2, 3].includes(+ev.season.type) && st.type && st.type.completed; // época regular e playoffs
    });
    const got = await pool(done, 4, async ev => {
      try { const { json: sj } = await fetchJson(ESPN_SUMMARY(ev.id)); if (!sj) return -1; const bx = parseEspnBox(sj); addSplits(state, bx, d); return addBoxForm(state, bx, d); } catch (e) { return -1; }
    });
    if (got.some(x => x < 0)) { stopped = d; break; }
    games += done.length; lines += got.reduce((a, b) => a + b, 0);
    state.boxDate = d;
  }
  console.log('Forma: ' + games + ' jogos terminados lidos (' + lines + ' linhas de jogadores)' + (stopped ? ' · parei em ' + stopped + ', a ESPN não respondeu (continua amanhã)' : ''));
}

// 5c) quem tem jogos nesta época mas menos na forma do que devia (jogou antes de a forma começar a ser lida, ou antes de
// entrar no catálogo): lê o gamelog desta época da ESPN e junta os jogos que faltam (até 200 jogadores por dia)
{
  const want = Object.values(state.players).filter(p => inCatalog(p) && p.espnId && p.curAvg && p.curAvg.gp > 0 && ((p.log || []).length < Math.min(10, p.curAvg.gp)) && p.logTry !== today);
  const batch = want.slice(0, +(process.env.LOGFILL_MAX || 200));
  let ok = 0, miss = 0, stop = false;
  await pool(batch, 8, async p => {
    if (stop) return;
    try {
      const { json } = await fetchJson(ESPN_GAMELOG(curYear, p.espnId), {}, 2);
      const before = (p.log || []).length, games = json ? parseEspnGamelog(json) : [];
      if (games.length) p.log = mergeLog(p.log, games);
      if ((p.log || []).length > before) ok++; else { p.logTry = today; miss++; }
    } catch (e) { p.logTry = today; miss++; }
    if (!ok && miss >= 25) stop = true;
  });
  if (want.length) console.log('Forma pelo gamelog (quem tinha menos jogos na forma do que na época):', ok, 'jogadores completados de', batch.length + (miss ? ' · ' + miss + ' sem jogos novos' : '') + (want.length > batch.length ? ' · faltam ' + (want.length - batch.length) + ' (amanhã)' : ''));
}

// 5b) baixas desde o início da época: os jogos antes da primeira leitura da forma, aos bocados (até 60 jogos por dia)
if (state.boxDate) {
  let d = state.splitBack || (curYear - 1) + '-10-15', games = 0, stopped = false;
  while (d <= state.boxDate && games < +(process.env.SPLIT_MAX || 60)) {
    let json = null;
    try { ({ json } = await fetchJson(ESPN_BOARD(d))); } catch (e) { /* sem resposta */ }
    if (!json) { stopped = true; break; }
    const done = (json.events || []).filter(ev => { const st = ev.status || ((ev.competitions || [])[0] || {}).status || {}; return ev.season && +ev.season.type === 2 && st.type && st.type.completed; });
    const got = await pool(done, 4, async ev => { try { const { json: sj } = await fetchJson(ESPN_SUMMARY(ev.id)); if (!sj) return -1; addSplits(state, parseEspnBox(sj), d); return 1; } catch (e) { return -1; } });
    if (got.some(x => x < 0)) { stopped = true; break; }
    games += done.length; d = addDays(d, 1); state.splitBack = d;
  }
  const nOff = Object.values(state.players).filter(p => p.off && p.off.n).length;
  console.log('Baixas (quem sobe quando um habitual falta): ' + games + ' jogos antigos lidos · ' + nOff + ' habituais com jogos falhados' + (state.splitBack <= state.boxDate ? ' · faltam jogos desde ' + state.splitBack + (stopped ? ' (a ESPN não respondeu)' : '') + ', continua amanhã' : ''));
}

// 6) jogos da época passada (até 300 jogadores por dia; os que faltam ficam para o dia seguinte)
{
  const want = Object.values(state.players).filter(p => inCatalog(p) && p.espnId && (!p.hist || p.hist.season !== fmt(prevYear)) && p.histTry !== today);
  const batch = want.slice(0, +(process.env.GAMELOG_MAX || 300));
  let ok = 0, miss = 0, stop = false;
  await pool(batch, 8, async p => {
    if (stop) return;
    try {
      const { json } = await fetchJson(ESPN_GAMELOG(prevYear, p.espnId), {}, 2);
      if (!json) { p.histTry = today; miss++; return; }
      p.hist = Object.assign(histFromGames(parseEspnGamelog(json)), { season: fmt(prevYear) }); delete p.histTry; ok++;
    } catch (e) { p.histTry = today; miss++; }
    if (!ok && miss >= 25) stop = true;
  });
  if (want.length) console.log('Jogos da época ' + fmt(prevYear) + ' (regularidade e jogos seguidos):', ok, 'jogadores lidos de', batch.length + (want.length > batch.length ? ' · faltam ' + (want.length - batch.length) + ' (amanhã)' : '') + (miss ? ' · ' + miss + ' sem resposta' : ''));
}

// catálogo
const rows = [], sem = splitsOf(state);
for (const [id, p] of Object.entries(state.players)) {
  if (!inCatalog(p)) continue;
  const idle = noGamesYet(p, today, curYear), b = idle ? null : blendedAverages(p), f = idle ? null : formOf(p);
  const avg = b ? Object.assign({}, b.avg) : (f ? {} : null);
  if (avg) avg.gp = b ? b.gp : 0; // jogos desta época (o motor precisa para saber em quantos faltou cada colega)
  if (avg && f) avg.form = f; // últimos 5 e 10 jogos
  if (avg && p.hist && p.hist.n >= 5) avg.hist = { n: p.hist.n, d: p.hist.d, b2b: p.hist.b2b }; // época passada: regularidade e jogos seguidos
  if (avg && sem[id]) avg.sem = sem[id]; // sem cada colega habitual: [jogos, ...médias de SPLIT_KEYS]
  if (avg && p.espnId) avg.espn = p.espnId; // foto do jogador no site (a.espncdn.com/i/headshots/nba/players/full/<id>.png)
  rows.push({ id, name: p.name, team: teamOf(p), avg, gp: b ? b.gp : 0, updated_at: new Date().toISOString() });
}
if (!rows.length) throw new Error('A ESPN não devolveu jogadores. Tenta outra vez mais tarde.');
await upsertChunks(sb, 'nba_players', rows, 'id');
const keep = new Set(rows.map(r => r.id));
const old = (await must(sb.from('nba_players').select('id'))).map(r => r.id).filter(id => /^\d+$/.test(id) || (rostersLoaded && !keep.has(id)));
for (let i = 0; i < old.length; i += 200) await must(sb.from('nba_players').delete().in('id', old.slice(i, i + 200)));
// o que cada equipa concede (últimos 10 jogos), para comparar adversários
const tRows = teamRows(state);
if (tRows.length) {
  try { await upsertChunks(sb, 'nba_teams', tRows.map(r => Object.assign({ updated_at: new Date().toISOString() }, r)), 'id'); console.log('Equipas (defesa nos últimos jogos):', tRows.length - 1); }
  catch (e) { console.log('Aviso: corre o supabase/schema.sql novo para guardar os dados das equipas (' + e.message + ').'); }
}
await setState(sb, 'stats', state);
console.log('Sem jogos nesta época (não se projetam):', rows.filter(r => !r.avg).length);
console.log('Jogadores no catálogo:', rows.length, '· com equipa:', rows.filter(r => r.team).length, '· com médias:', rows.filter(r => r.avg).length,
  '· com ressaltos ofensivos:', rows.filter(r => r.avg && r.avg.oreb != null).length, '· com perdas de bola:', rows.filter(r => r.avg && r.avg.tov != null).length,
  '· com forma (últimos jogos):', rows.filter(r => r.avg && r.avg.form).length, '· com jogos da época passada:', rows.filter(r => r.avg && r.avg.hist).length);
