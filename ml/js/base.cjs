// Base do teste de decisão (lido pelo ml/decisao.cjs): carrega dados.json.gz, calcula as médias de cada jogador como o
// site as via antes de cada data e monta o modelo do motor para um dia (dayModel). Não se corre sozinho.
const fs = require('fs'), zlib = require('zlib'), path = require('path');
let FB = null;
const D = JSON.parse(zlib.gunzipSync(fs.readFileSync(__dirname + '/dados.json.gz')));
const K = D.keys, ix = Object.fromEntries(K.map((k, i) => [k, i]));
const ST = ['min', 'pts', 'reb', 'ast', 'fg3', 'fg3a', 'fgm', 'fga', 'ftm', 'fta', 'stl', 'blk', 'tov'];
const BAD = new Set(['STARS', 'STRIPES', 'WORLD', '']);
const byP = new Map();
for (const g of D.games) { if (BAD.has(g[ix.team]) || BAD.has(g[ix.opp])) continue; const k = g[ix.p]; if (!byP.has(k)) byP.set(k, []); byP.get(k).push(g); }
for (const l of byP.values()) l.sort((a, b) => (a[ix.date] < b[ix.date] ? -1 : 1));
const EB = process.env.AVG === 'eb', CTX = process.env.CTX !== '0';
const KS = { pts: 5, reb: 9, ast: 6, fg3: 7, fg3a: 3, fgm: 5, fga: 3, ftm: 9, fta: 9, stl: 20, blk: 19, tov: 11, min: 3 };
const mean = (gs, s) => { const xs = gs.map(g => g[ix[s]]).filter(x => x != null); return xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null; };
const r2 = x => Math.round(x * 100) / 100;
// época passada: médias, regularidade (variância ÷ média)
const prev = new Map();
for (const [p, gs] of byP) {
  const g26 = gs.filter(g => g[ix.season] === 2026); if (g26.length < 5) continue;
  const avg = { gp: g26.length }, d = {};
  for (const s of ST) { const xs = g26.map(g => g[ix[s]]).filter(x => x != null); if (!xs.length) continue; const m = xs.reduce((a, b) => a + b, 0) / xs.length; avg[s] = m; if (xs.length >= 5 && m > 0.05) d[s] = r2(xs.reduce((a, x) => a + (x - m) * (x - m), 0) / (xs.length - 1) / m); }
  prev.set(p, { avg, hist: { n: g26.length, d } });
}
// catálogo como o site o via antes dos jogos de uma data (época 2026-27)
function avgAsOf(p, date) {
  const gs = (byP.get(p) || []).filter(g => g[ix.season] === 2027 && g[ix.date] < date), pv = prev.get(p);
  if (!gs.length && !pv) return null;
  const gp = gs.length, k0 = pv ? Math.max(0, 10 - gp) : 0, avg = {};
  for (const s of ST) { const k = !pv ? 0 : EB ? (KS[s] || 6) : k0; const c = gp ? mean(gs, s) : null, pa = pv ? pv.avg[s] : null; const wc = c != null ? gp : 0, wp = pa != null ? k : 0; if (wc + wp > 0) avg[s] = r2((wc * (c || 0) + wp * (pa || 0)) / (wc + wp)); else if (c != null) avg[s] = r2(c); else if (pa != null) avg[s] = r2(pa); }
  if (gs.length) { const l10 = gs.slice(-10), l5 = gs.slice(-5), mo = l => Object.fromEntries(ST.map(s => [s, mean(l, s)]).filter(x => x[1] != null).map(([s, v]) => [s, r2(v)])); avg.form = { n10: l10.length, n5: l5.length, l10: mo(l10), l5: mo(l5), last: gs[gs.length - 1][ix.date] }; }
  if (pv) avg.hist = pv.hist;
  avg.gp = gp;
  return avg;
}
const dates = [...new Set(D.games.filter(g => g[ix.season] === 2027).map(g => g[ix.date]))].sort();
const gamesOn = new Map();
for (const g of D.games) { if (g[ix.season] !== 2027 || BAD.has(g[ix.team])) continue; const dt = g[ix.date]; if (!gamesOn.has(dt)) gamesOn.set(dt, new Map()); const m = gamesOn.get(dt); if (!m.has(g[ix.eid])) m.set(g[ix.eid], g[ix.home] ? [g[ix.opp], g[ix.team]] : [g[ix.team], g[ix.opp]]); }
const prevDay = d => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() - 1); return x.toISOString().slice(0, 10); };
let seed = 12345; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const prob = (md, idx) => (FB.lineupProb ? FB.lineupProb(md, idx) : md.objs.reduce((P, o, k) => { let s = md.offset[k], v = 0; idx.forEach(i => { s += md.mu[i][k]; v += md.v[i][k]; }); return P * FB.probAtLeast(s, v, md.T[k]); }, 1));
// jogos de cada equipa nesta época: [{date, eid, opp, ps: Map(p → jogo)}]
const teamLog = new Map();
for (const [p, gs] of byP) for (const g of gs) { if (g[ix.season] !== 2027) continue; const t = g[ix.team]; if (!teamLog.has(t)) teamLog.set(t, new Map()); const m = teamLog.get(t); if (!m.has(g[ix.eid])) m.set(g[ix.eid], { date: g[ix.date], eid: g[ix.eid], opp: g[ix.opp], ps: new Map() }); m.get(g[ix.eid]).ps.set(p, g); }
for (const [t, m] of teamLog) teamLog.set(t, [...m.values()].sort((a, b) => (a.date < b.date ? -1 : 1)));
const tot = (e, s) => { let x = 0; for (const g of e.ps.values()) x += g[ix[s]] || 0; return x; };
const ctxCache = new Map();
function context(date) {
  if (ctxCache.has(date)) return ctxCache.get(date);
  const teams = {}, all = [];
  for (const [t, log] of teamLog) {
    const l10 = log.filter(e => e.date < date).slice(-10); if (!l10.length) continue;
    const scored = {}, allowed = {};
    for (const s of ST) { if (s === 'min') continue; scored[s] = r2(l10.reduce((a, e) => a + tot(e, s), 0) / l10.length); const opp = l10.map(e => (teamLog.get(e.opp) || []).find(x => x.eid === e.eid)).filter(Boolean); if (opp.length) allowed[s] = r2(opp.reduce((a, e) => a + tot(e, s), 0) / opp.length); }
    teams[t] = { n: l10.length, allowed, scored, last: l10[l10.length - 1].date }; all.push(allowed);
  }
  const lg = {}; for (const s of ST) { const xs = all.map(a => a[s]).filter(x => x != null); if (xs.length) lg[s] = r2(xs.reduce((a, b) => a + b, 0) / xs.length); }
  teams.NBA = { n: all.length, allowed: lg };
  const out = { teams }; ctxCache.set(date, out); return out;
}
function dayModel(date, objectives, withOdds) {
  const evs = gamesOn.get(date); if (!evs || evs.size < 2) return null;
  const roster = { players: {} }, actual = {};
  const C = context(date), mates = {}, injuries = {}, teamOf = new Map();
  // equipa de cada jogador = a do último jogo antes da data (ou a de hoje); habituais = ≥ 24 min
  if (CTX) {
    for (const [p, gs] of byP) {
      const before = gs.filter(g => g[ix.season] === 2027 && g[ix.date] < date), today = gs.find(g => g[ix.season] === 2027 && g[ix.date] === date);
      const t = today ? today[ix.team] : before.length ? before[before.length - 1][ix.team] : null; if (!t) continue;
      teamOf.set(p, t);
      const avg = avgAsOf(p, date); if (!avg || !(avg.min >= 24)) continue;
      // parado há mais de 25 dias e sem jogar hoje: já nem conta como habitual
      if (!today && before.length && (Date.parse(date) - Date.parse(before[before.length - 1][ix.date])) / 864e5 > 40) continue;
      const id = D.players[p][0];
      (mates[t] = mates[t] || []).push({ id, p, avg });
      if (!today && [...evs.values()].some(e => e.includes(t))) injuries[id] = { status: 'out', return_date: null, updated_at: date + 'T12:00:00Z' };
    }
  }
  const semOf = (p, t) => { const out = {}; const log = (teamLog.get(t) || []).filter(e => e.date < date && e.ps.has(p)); for (const A of mates[t] || []) { if (A.p === p) continue; const n = log.filter(e => !e.ps.has(A.p)).length; if (n >= 1) out[A.id] = [n]; } return out; };
  for (const [p, gs] of byP) {
    const g = gs.find(x => x[ix.season] === 2027 && x[ix.date] === date); if (!g) continue;
    const avg = avgAsOf(p, date); if (!avg || !(avg.min >= 14)) continue;
    const id = D.players[p][0];
    if (CTX) avg.sem = semOf(p, g[ix.team]);
    roster.players[id] = { name: D.players[p][1], team: g[ix.team], uses: 1, status: 'ok', avg };
    actual[id] = Object.fromEntries(ST.map(s => [s, g[ix[s]] || 0]));
  }
  const games = [...evs.values()].map(([a, h]) => [a, h, date + 'T23:30:00Z']);
  const run = { days: [{ date, objectives, games }], prizes: [] };
  const odds = withOdds && D.odds[date] ? { days: { [date]: { players: D.odds[date] } } } : { days: {} };
  const pd = prevDay(date), prevGames = gamesOn.has(pd) ? { [pd]: [...new Set([...gamesOn.get(pd).values()].flat())] } : {};
  const model = FB.buildModel(run, roster, odds, {}, Object.assign({ now: Date.parse(date + 'T15:00:00Z'), prevGames, teams: C.teams }, CTX ? { mates, injuries } : {}));
  return { model, md: model.days[0], actual };
}
