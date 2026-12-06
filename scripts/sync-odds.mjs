// Linhas de mais/menos de cada jogador, só para as estatísticas dos objetivos de cada dia.
// 1.º SportsGameOdds (SGO_API_KEY; grátis: 2.500 jogos/mês, 1 jogo = 1 objeto com todas as estatísticas e casas).
// 2.º The Odds API (ODDS_API_KEY; grátis: 500 créditos/mês, 1 crédito por jogo e por mercado), só nas datas em que a
//     SportsGameOdds não deu nada (ou sem a chave dela). ODDS_ONLY_SGO=1 não gasta créditos da The Odds API.
// Estatísticas sem mercado (pontos na área, ressaltos ofensivos, tentados) usam o mercado mais parecido.
// Uso: node scripts/sync-odds.mjs [AAAA-MM-DD ...]   (por defeito: hoje e amanhã, hora de Nova Iorque)
//      node scripts/sync-odds.mjs --pre   (de hora a hora à noite: só lê hoje, uma vez, quando faltam ≤ 2 h para o
//      1.º jogo; é a única leitura que avisa o grupo no Telegram)
import { supa, must, etDate, addDays, marketsForStat, consensusFromEvent, consensusFromSGO, booksFromEvent, booksFromSGO, sgoName, norm, espnTeam, fetchJson, parseEspnBox, MARKET_STAT, matchPlayers, getState, setState, oddsReadyText } from './lib.mjs';
import { sgoLegs, pickDouble, pickParlay, settleDouble, espnScores, mlAdjust } from './dobra.mjs';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const KEY = process.env.ODDS_API_KEY, SGO = (process.env.SGO_API_KEY || '').trim(), ONLY_SGO = process.env.ODDS_ONLY_SGO === '1';
if (!KEY && !SGO) { console.log('Sem SGO_API_KEY nem ODDS_API_KEY nos segredos do GitHub: nada a fazer.'); process.exit(0); }
const API = 'https://api.the-odds-api.com/v4/sports/basketball_nba', SGO_API = 'https://api.sportsgameodds.com/v2';

const sb = await supa();
const today = etDate(Date.now());
const dates = process.argv.slice(2).filter(a => /^\d{4}-\d{2}-\d{2}$/.test(a));
const PRE = process.argv.includes('--pre'), AUTO = process.argv.includes('--auto');
if (!dates.length) dates.push(today, ...(PRE ? [] : [addDays(today, 1)]));

// que estatísticas são precisas em cada data (objetivos das runs)
const need = {};
const real = new Set((await must(sb.from('runs').select('id').eq('fictitious', false))).map(r => r.id)); // runs de teste não gastam créditos
// hora do 1.º jogo de hoje (dos dias das runs)
const firstTip = async () => { const games = (await must(sb.from('run_days').select('run_id,games').eq('date', today))).filter(r => real.has(r.run_id)).flatMap(r => r.games || []);
  const tips = games.map(g => (Array.isArray(g) && g[2] ? Date.parse(g[2]) : NaN)).filter(x => isFinite(x)); return tips.length ? Math.min(...tips) : null; };
// leituras com hora marcada (Supabase e, de reserva, GitHub): a mesma não se repete em 4 h (poupa a SportsGameOdds)
if (AUTO) {
  const st = await getState(sb, 'odds-auto', {});
  if (st.at && Date.now() - Date.parse(st.at) < 4 * 36e5) { console.log('Leitura marcada já feita às ' + st.at + ': não repito.'); process.exit(0); }
  await setState(sb, 'odds-auto', { at: new Date().toISOString() });
}
if (PRE) {
  const first = await firstTip(), st = await getState(sb, 'odds-pre', {}), left = first ? (first - Date.now()) / 36e5 : null;
  if (st.date === today) { console.log('Leitura antes do jogo já feita hoje.'); process.exit(0); }
  if (!first || left <= 0 || left > 2) { console.log('Antes do jogo: ainda não (1.º jogo ' + (first ? 'daqui a ' + left.toFixed(1) + ' h' : 'sem hora') + ').'); process.exit(0); }
  console.log('Antes do jogo: 1.º jogo daqui a ' + left.toFixed(1) + ' h — a ler.');
}
const rows = (await must(sb.from('run_days').select('run_id,date,objectives').in('date', dates))).filter(r => real.has(r.run_id));
for (const r of rows) for (const o of r.objectives || []) for (const m of marketsForStat(o.stat)) (need[r.date] = need[r.date] || new Set()).add(m);
// na SportsGameOdds também há linhas das próprias (ressaltos ofensivos, tentados…): guarda-se a estatística e as parecidas
const needStats = {};
for (const r of rows) for (const o of r.objectives || []) for (const x of String(o.stat || '').split(/[+-]/)) (needStats[r.date] = needStats[r.date] || new Set()).add(x);
if (!Object.keys(need).length) {
  // sem objetivos (run ainda por ler): só a SportsGameOdds de hoje, para a dobradinha e o x10 do dia (poucos jogos)
  if (!SGO || PRE) { console.log('Nenhum objetivo definido para', dates.join(', '), '— não gasto créditos.'); process.exit(0); }
  console.log('Nenhum objetivo definido para', dates.join(', '), '— só leio os jogos de hoje para a dobradinha e o x10.');
  need[today] = new Set();
}

const catalog = await must(sb.from('nba_players').select('id,name,team'));
const now = Date.now();
let used = null, remaining = null, todayPlayers = 0;
const done = {}; // datas com linhas da SportsGameOdds (a The Odds API já não é precisa)

// junta às odds já guardadas desse dia (uma leitura nova só acrescenta ou atualiza)
async function save(date, players, source) {
  const prev = await must(sb.from('odds_days').select('players').eq('date', date).maybeSingle());
  const merged = Object.assign({}, (prev && prev.players) || {});
  for (const [id, stats] of Object.entries(players)) merged[id] = Object.assign({}, merged[id] || {}, stats);
  await must(sb.from('odds_days').upsert(Object.assign({ date, players: merged, updated_at: new Date().toISOString() }, source ? { source } : {})));
  return Object.keys(merged).length;
}

// a linha de cada casa vai para odds_books (o site não a lê; serve para medir qual casa acerta mais). Se a tabela
// ainda não existir no Supabase, avisa uma vez e segue (as odds do site não dependem disto).
let booksOff = false;
async function saveBooks(date, byNameBk) {
  if (booksOff) return;
  try {
    const { players } = matchPlayers(byNameBk, catalog);
    if (!Object.keys(players).length) return;
    const prev = await must(sb.from('odds_books').select('players').eq('date', date).maybeSingle());
    const merged = Object.assign({}, (prev && prev.players) || {});
    for (const [id, stats] of Object.entries(players)) {
      const cur = merged[id] = Object.assign({}, merged[id] || {});
      for (const [st, bks] of Object.entries(stats)) cur[st] = Object.assign({}, cur[st] || {}, bks);
    }
    await must(sb.from('odds_books').upsert({ date, players: merged, updated_at: new Date().toISOString() }));
  } catch (e) { booksOff = true; console.log('::warning title=Odds por casa::não guardadas (' + String(e.message || e).slice(0, 160) + '). Corre o supabase/schema.sql no Supabase.'); }
}

// ---------- 1.º SportsGameOdds ----------
const sgoDay = {}; // jogos por começar de cada data (para a dobradinha)
if (SGO) {
  let objs = 0; const seen = new Set();
  for (const date of Object.keys(need)) {
    const want = new Set([...need[date]].map(m => MARKET_STAT[m]).filter(Boolean).concat([...(needStats[date] || [])]));
    // dia NBA (Nova Iorque: das 04:00 UTC às 08:00 UTC do dia seguinte), só jogos por começar: cada jogo devolvido
    // gasta 1 dos 2.500 do mês, por isso a janela é justa (e filtra-se depois pela data de cada jogo)
    const from = new Date(Math.max(Date.parse(date + 'T04:00:00Z'), now)).toISOString();
    const qs = 'leagueID=NBA&oddsAvailable=true&limit=50&startsAfter=' + encodeURIComponent(from) + '&startsBefore=' + encodeURIComponent(addDays(date, 1) + 'T08:00:00Z');
    let cursor = null, evs = [];
    try {
      do {
        const r = await fetch(SGO_API + '/events?' + qs + (cursor ? '&cursor=' + encodeURIComponent(cursor) : ''), { headers: { 'x-api-key': SGO } });
        if (!r.ok) throw new Error('SportsGameOdds /events ' + r.status + ': ' + (await r.text()).slice(0, 200));
        const js = await r.json(); evs = evs.concat(js.data || []); cursor = js.nextCursor || null;
      } while (cursor && evs.length < 200);
    } catch (e) { console.log('::warning title=SportsGameOdds ' + date + '::' + String(e.message).slice(0, 200)); continue; }
    const todays = evs.filter(e => { const t = e.status && e.status.startsAt; return t && etDate(t) === date && Date.parse(t) > now; });
    sgoDay[date] = todays;
    objs += evs.length;
    const byName = {}, byBk = {};
    for (const ev of todays) {
      Object.values(ev.odds || {}).forEach(o => { if (o && o.betTypeID === 'ou' && !['home', 'away', 'all'].includes(o.statEntityID)) seen.add(o.statID); });
      const c = consensusFromSGO(ev);
      for (const [who, stats] of Object.entries(c)) for (const [k, v] of Object.entries(stats)) if (want.has(k)) (byName[who] = byName[who] || {})[k] = v;
      for (const [who, stats] of Object.entries(booksFromSGO(ev))) for (const [k, v] of Object.entries(stats)) if (want.has(k)) (byBk[who] = byBk[who] || {})[k] = v;
    }
    await saveBooks(date, byBk);
    const { players, unmatched } = matchPlayers(byName, catalog), n = Object.keys(players).length;
    if (unmatched.length) console.log('  sem correspondência no catálogo:', unmatched.slice(0, 20).join(', '), unmatched.length > 20 ? '…' : '');
    console.log(date, '· SportsGameOdds:', todays.length, 'jogos por começar ·', n, 'jogadores com linhas');
    if (!n) { console.log('::notice title=SportsGameOdds ' + date + '::' + todays.length + ' jogos por começar, ainda sem linhas dos jogadores'); continue; }
    const tot = await save(date, players, 'SportsGameOdds · ' + todays.length + ' jogos');
    done[date] = true; if (date === today) todayPlayers = n;
    console.log('::notice title=Odds ' + date + '::SportsGameOdds · ' + todays.length + ' jogos por começar · ' + n + ' jogadores com linhas agora · ' + tot + ' no total do dia');
  }
  console.log('SportsGameOdds: ' + objs + ' jogos lidos nesta execução · estatísticas de jogadores vistas: ' + ([...seen].join(', ') || 'nenhuma'));
  try {
    const u = await fetch(SGO_API + '/account/usage', { headers: { 'x-api-key': SGO } }).then(r => (r.ok ? r.json() : null));
    // só os limites (a resposta traz também o email da conta, que não pode ir para o registo público)
    const rl = u && (u.data || u).rateLimits;
    if (rl) console.log('::notice title=SportsGameOdds::uso ' + JSON.stringify(rl['per-month'] || rl).slice(0, 300));
  } catch (e) { /* o uso é só informativo */ }
}

// ---------- dobradinha do dia (fica em odds_days.players._dobra de cada data) ----------
try { await dobradinha(); } catch (e) { console.log('::warning title=Dobradinha::' + String(e.message || e).slice(0, 200)); }
async function dobradinha() {
  // 1) as dos dias anteriores que ainda não têm resultado: placar e fichas da ESPN
  const past = await must(sb.from('odds_days').select('date,players').gte('date', addDays(today, -4)).lte('date', today));
  for (const row of past) {
   for (const key of ['_dobra', '_x10']) {
    const d = row.players && row.players[key]; if (!d || d.res) continue;
    if (d.legs.some(l => Date.parse(l.tip) > Date.now() - 3 * 36e5)) continue; // ainda a jogar
    const { json } = await fetchJson('https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=' + row.date.replace(/-/g, ''));
    const scores = espnScores(json), box = {};
    for (const ev of (json && json.events) || []) {
      const ts = ((ev.competitions || [])[0] || {}).competitors || [], ab = ts.map(c => espnTeam((c.team || {}).abbreviation)); // só os jogos das linhas de jogadores
      if (!d.legs.some(l => l.k === 'pr' && (ab.includes(l.home) || ab.includes(l.away)))) continue;
      try { const r = await fetchJson('https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event=' + ev.id); Object.assign(box, parseEspnBox(r.json)); } catch (e) {}
    }
    const res = settleDouble(d, scores, box), nome = key === '_x10' ? 'x10' : 'Dobradinha';
    if (!res) { console.log(nome + ' ' + row.date + ': ainda sem resultado'); continue; }
    d.res = res; d.settled = new Date().toISOString();
    await save(row.date, { [key]: d }, null);
    console.log('::notice title=' + nome + ' ' + row.date + '::' + (res === 'win' ? 'bateu ✓' : 'falhou ✗'));
   }
  }
  // 2) a de hoje: a 1.ª data com jogos por começar e sem dobradinha (escolhe-se uma vez e fica)
  const date = Object.keys(sgoDay).sort().find(x => sgoDay[x].length); if (!date) return;
  const prev = await must(sb.from('odds_days').select('players').eq('date', date).maybeSingle());
  // ODDS_DOBRA_REDO=1 escolhe outra vez (só à mão, antes dos jogos)
  const redo = process.env.ODDS_DOBRA_REDO === '1', has = k => !!(prev && prev.players && prev.players[k]);
  if (has('_dobra') && has('_x10') && !redo) { console.log('Dobradinha e x10 de ' + date + ' já escolhidos.'); return; }
  const inj = new Set((await must(sb.from('injuries').select('id,status'))).filter(x => ['out', 'ofs', 'doubtful', 'questionable', 'dtd'].includes(x.status)).map(x => x.id));
  const byNorm = new Map(catalog.map(p => [norm(p.name), p.id]));
  const legs = sgoDay[date].flatMap(ev => sgoLegs(ev, sgoName)), teamOf = new Map(catalog.map(p => [p.id, p.team]));
  // linhas de jogadores: o id e a equipa dele pelo catálogo (a SportsGameOdds às vezes põe o jogador no jogo errado)
  legs.forEach(l => { if (l.k !== 'pr') return; l.id = byNorm.get(norm(l.who)); const t = l.id && teamOf.get(l.id); if (t && !l.tm.includes(t)) l.tm.push(t); });
  // (6 dez, pedido do João) o modelo (ML) como segunda opinião nas linhas de jogadores, a partir de 7 dez: tira as pernas
  // em que vê pelo menos 5% menos hipótese do que as casas e puxa as outras para baixo quando vê menos. O que se mostra
  // continua a ser a hipótese das casas. Médias do modelo em docs/data/ml-medias.json (tarefa do ML, de manhã).
  let restore = () => {};
  if (date >= '2026-12-07') {
    try {
      const M = JSON.parse(readFileSync(new URL('../docs/data/ml-medias.json', import.meta.url))), D = (M.dias || {})[date];
      if (D) {
        const FBc = createRequire(import.meta.url)('../docs/core.js'), si = s => (M.stats || []).indexOf(s);
        // jogos (quem ganha / handicap): pelo modelo dos jogos, chave «FORA@CASA»
        const J = (M.jogos || {})[date] || {};
        restore = mlAdjust(legs, l => { const v = l.id && D[l.id]; const i = si(l.stat); return v && i >= 0 && v[i] != null ? v[i] : null; }, s => (FBc.STATS[s] || {}).k || 1, { gameOf: l => J[l.away + '@' + l.home] || null });
        const n = legs.filter(l => l.pm != null).length, out = legs.filter(l => l.mlOut).length, nj = legs.filter(l => l.pm != null && l.k !== 'pr').length;
        console.log('Modelo (ML) em ' + date + ': ' + n + ' apostas vistas (' + nj + ' de jogos), ' + out + ' postas de parte por terem menos valor');
      } else console.log('Modelo (ML): sem médias para ' + date);
    } catch (e) { console.log('Modelo (ML): não li as médias (' + String(e.message || e).slice(0, 120) + ')'); }
  }
  // o que se grava é a hipótese das casas (pb), com a do modelo ao lado (pm)
  const bookify = b => { if (!b) return b; b.legs = b.legs.map(l => { const c = Object.assign({}, l); if (c.pb != null) c.p = c.pb; delete c.pb; delete c.mlOut; return c; });
    b.p = Math.round(b.legs.reduce((t, l) => t * l.p, 1) * 1000) / 1000; b.ev = Math.round((b.p * b.o - 1) * 1000) / 1000; return b; };
  void restore;
  const soon = Date.now() + 30 * 6e4;
  const skip = l => Date.parse(l.tip) < soon || l.mlOut || (l.k === 'pr' && (inj.has(norm(l.who)) || !byNorm.has(norm(l.who))));
  const desc = b => 'odd ' + b.o + ' · ' + Math.round(b.p * 100) + '% · ' + b.legs.map(l => (l.k === 'pr' ? l.who + ' ' + l.side + ' ' + l.line + ' ' + l.stat : l.t + ' ' + l.k + (l.line != null ? ' ' + l.line : '')) + ' [' + l.tm.join('·') + ' @' + l.o + ']').join(' + ');
  if (!has('_dobra') || redo) {
    const best = bookify(pickDouble(legs, { skip }));
    if (!best) console.log('Dobradinha de ' + date + ': nenhum par perto de 2 (' + legs.length + ' apostas)');
    else { best.at = new Date().toISOString(); best.n = legs.length; await save(date, { _dobra: best }, null); console.log('::notice title=Dobradinha ' + date + '::' + desc(best)); }
  }
  // x10 do dia: 3 a 6 apostas de jogos diferentes com odd junta perto de 10 (pedido do grupo, 30 nov)
  if (!has('_x10') || redo) {
    // só overs de jogadores de hoje (pedido do grupo, 30 nov: mais giro e mais ligado ao dia), de preferência nas
    // estatísticas dos objetivos de hoje; sem combinações que cheguem, os overs de qualquer estatística
    const overs = legs.filter(l => l.k === 'pr' && l.side === 'over'), want = needStats[date] || new Set();
    const ofDay = overs.filter(l => String(l.stat).split('+').every(s => want.has(s)));
    const x = bookify((ofDay.length >= 6 && pickParlay(ofDay, { skip })) || pickParlay(overs, { skip }));
    if (!x) console.log('x10 de ' + date + ': nenhuma combinação perto de 10 (' + legs.length + ' apostas)');
    else { x.at = new Date().toISOString(); x.n = legs.length; await save(date, { _x10: x }, null); console.log('::notice title=x10 ' + date + '::' + desc(x)); }
  }
}

// ---------- 2.º The Odds API: só nas datas que ficaram sem linhas ----------
const rest = Object.keys(need).filter(d => !done[d] && need[d].size); // sem mercados (só dobradinha): nada a pedir
if (rest.length && (!KEY || ONLY_SGO)) console.log('The Odds API não usada' + (ONLY_SGO ? ' (só SportsGameOdds nesta leitura)' : ' (sem chave)') + ': ficam sem linhas', rest.join(', '));
const events = rest.length && KEY && !ONLY_SGO ? await (async () => {
  const evRes = await fetch(API + '/events?apiKey=' + KEY);
  if (!evRes.ok) throw new Error('The Odds API /events ' + evRes.status + ': ' + (await evRes.text()).slice(0, 200));
  return evRes.json();
})() : [];

for (const date of events.length ? rest : []) {
  const markets = [...need[date]].join(',');
  const todays = events.filter(e => etDate(e.commence_time) === date && Date.parse(e.commence_time) > now);
  console.log(date, '·', todays.length, 'jogos por começar · mercados', markets);
  if (!todays.length) { console.log('::notice title=Odds ' + date + '::nenhum jogo por começar'); continue; }
  const byName = {}, byBk = {}; let books = new Set();
  for (const ev of todays) {
    const res = await fetch(API + '/events/' + ev.id + '/odds?apiKey=' + KEY + '&regions=us&oddsFormat=american&markets=' + markets);
    used = res.headers.get('x-requests-used') || used; remaining = res.headers.get('x-requests-remaining') || remaining;
    if (!res.ok) { console.log('  ', ev.away_team, '@', ev.home_team, '→ erro', res.status); continue; }
    const js = await res.json();
    (js.bookmakers || []).forEach(b => books.add(b.key));
    const c = consensusFromEvent(js);
    for (const [who, stats] of Object.entries(c)) byName[who] = Object.assign(byName[who] || {}, stats);
    for (const [who, stats] of Object.entries(booksFromEvent(js))) byBk[who] = Object.assign(byBk[who] || {}, stats);
    console.log('  ', ev.away_team, '@', ev.home_team, '→', Object.keys(c).length, 'jogadores');
  }
  const { players, unmatched } = matchPlayers(byName, catalog);
  if (unmatched.length) console.log('  sem correspondência no catálogo:', unmatched.slice(0, 20).join(', '), unmatched.length > 20 ? '…' : '');
  await saveBooks(date, byBk);
  const tot = await save(date, players, 'The Odds API · ' + books.size + ' casas');
  console.log('  guardado:', Object.keys(players).length, 'jogadores');
  if (date === today) todayPlayers = Object.keys(players).length;
  // resumo visível na página da execução (anotação): dá para ver sem abrir o registo
  console.log('::notice title=Odds ' + date + '::' + todays.length + ' jogos por começar · ' + Object.keys(players).length + ' jogadores com linhas agora · ' + tot + ' no total do dia · ' + books.size + ' casas · mercados ' + markets);
}
if (used != null) {
  console.log('Créditos usados este mês:', used, '· restantes:', remaining);
  console.log('::notice title=Créditos The Odds API::usados ' + used + ' · restantes ' + remaining);
}

// grupo do Telegram (em inglês): as odds de hoje chegaram, ir ver o lineup e fixá-lo. Uma vez por dia, só em dia
// de run, com jogadores nas odds de hoje e antes do 1.º jogo
const TG = (process.env.TELEGRAM_BOT_TOKEN || '').trim();
if (PRE && todayPlayers > 0) await setState(sb, 'odds-pre', { date: today }); // sem linhas, tenta outra vez na hora seguinte
if (TG && PRE && todayPlayers > 0) { // só a leitura de antes do jogo avisa
  try {
    const st = await getState(sb, 'odds-tg', {});
    const first = await firstTip();
    let chat = (process.env.TELEGRAM_CHAT_ID || '').trim() || ((await getState(sb, 'telegram', {})) || {}).chat || null;
    if (st.date === today) console.log('::notice title=Telegram::aviso das odds já enviado hoje');
    else if (first && Date.now() >= first) console.log('::notice title=Telegram::os jogos já começaram: sem aviso das odds');
    else if (!chat) console.log('::notice title=Telegram::ainda não sei o grupo (corre a tarefa das lesões)');
    else {
      const r = await fetch('https://api.telegram.org/bot' + TG + '/sendMessage', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: chat, text: oddsReadyText(first, { tz: 'Europe/Lisbon' }), parse_mode: 'HTML', disable_web_page_preview: true }) }).then(x => x.json()).catch(e => ({ ok: false, description: e.message }));
      if (r.ok) await setState(sb, 'odds-tg', { date: today });
      console.log('::notice title=Telegram::aviso das odds ' + (r.ok ? 'enviado' : 'falhou: ' + String(r.description || '').slice(0, 120)));
    }
  } catch (e) { console.log('::notice title=Telegram::aviso das odds falhou: ' + String(e.message).slice(0, 120)); }
}
