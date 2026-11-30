// Teste de decisão: nos dias reais das runs (objetivos reais), planteis ao acaso de 15; cada variante escolhe o
// melhor lineup de 5 pela sua probabilidade e conta-se se cumpriu mesmo. Compara o motor atual (só médias) com o
// modelo novo (ml/treinar.py), que troca a média de cada jogador pela do modelo (mesma proporção ml ÷ motor).
// Uso: node ml/decisao.cjs   (precisa de ml/dados.json.gz e ml/previsoes-teste.json; ENV: NR, MODE=synth|real)
const fs = require('fs'), path = require('path');
let src = fs.readFileSync(__dirname + '/js/base.cjs', 'utf8');
src = src.slice(0, src.indexOf('const neutral = new Map()'));
src = src.replace("const D = JSON.parse(zlib.gunzipSync(fs.readFileSync(__dirname + '/dados.json.gz')));", "const D = JSON.parse(zlib.gunzipSync(fs.readFileSync(__dirname + '/dados.json.gz')));");
// época passada com regularidade e jogos seguidos (como o site: histFromGames)
src = src.replace("prev.set(p, { avg, hist: { n: g26.length, d } });", `
  const dayN = x => Date.parse(x + 'T12:00:00Z') / 864e5, gsP = g26;
  const b2 = gsP.map((g, i) => i > 0 && Math.round(dayN(g[ix.date]) - dayN(gsP[i - 1][ix.date])) === 1), rr = {};
  for (const s of ST) { const on = gsP.filter((g, i) => b2[i] && g[ix[s]] != null).map(g => g[ix[s]]), off = gsP.filter((g, i) => !b2[i] && g[ix[s]] != null).map(g => g[ix[s]]); if (on.length && off.length) { const mo = off.reduce((a, b) => a + b, 0) / off.length; if (mo > 0.05) rr[s] = r2(on.reduce((a, b) => a + b, 0) / on.length / mo); } }
  const nb = b2.filter(Boolean).length;
  prev.set(p, { avg, hist: Object.assign({ n: g26.length, d }, nb ? { b2b: { n: nb, r: rr } } : {}) });`);
// peso da época passada como o site (PRIOR_K, pelo menos 10 − jogos)
src = src.replace("const k = !pv ? 0 : EB ? (KS[s] || 6) : k0;", "const k = !pv ? 0 : Math.max(k0, KS[s] || 6);");
// variante sem a subida pelos colegas que faltam (o site faz isto quando o modelo já sabe das lesões)
src = src.replace("CTX ? { mates, injuries } : {}", "CTX ? (globalThis.__NOCTX ? { injuries } : { mates, injuries }) : {}");
eval(src + `
module.exports = { D, ix, ST, byP, dates, dayModel, prob, ctxCache, setFB: f => { FB = f; }, mean, rnd: () => rnd(), seedSet: x => { seed = x; } };`);
const H = module.exports;
const os = require('os');
const coreSrc = fs.readFileSync(path.join(__dirname, '..', 'docs', 'core.js'), 'utf8').replace("if (hasLine(o)) { ({ mu, line, pOver } = oddsMean(st, o, kp * K_ODDS)); src = 'odds'; }", "if (hasLine(o)) { ({ mu, line, pOver } = oddsMean(st, o, kp * K_ODDS)); src = 'odds'; const OB = root.__OB == null ? 1 : root.__OB; if (OB < 1) { const a0 = avgOf(player, s); if (a0) mu = OB * mu + (1 - OB) * a0.v * (mf ? mf(s) : 1); } }");
const tmpCore = path.join(os.tmpdir(), 'fb-core-ob.js'); fs.writeFileSync(tmpCore, coreSrc);
const FB0 = require(tmpCore);
H.setFB(FB0);
const realDays = new Map(H.D.days.map(d => [d.date, d]));
const runDates = [...realDays.keys()].filter(d => !realDays.get(d).objectives.some(o => /oreb|dreb|pip/.test(o.stat))).sort();
// variantes: [nome, forma, b2b, peso das odds (0 = só médias, sem odds)]
const V = process.env.VARS ? JSON.parse(process.env.VARS) : [
  // [nome, forma, jogos seguidos, peso das odds (0 = só médias), antecedência do modelo novo (0 = sem ele)]
  ['motor atual (só médias)', 1, true, 0, 0], ['modelo novo, 1 dia antes', 1, true, 0, 1], ['modelo novo, 7 dias antes', 1, true, 0, 7], ['modelo novo, 13 dias antes', 1, true, 0, 13],
];
process.env.FROMD = process.env.FROMD || '2026-11-08'; process.env.ONLYLINE = process.env.ONLYLINE || '0';
const ML = JSON.parse(fs.readFileSync(__dirname + '/previsoes-teste.json', 'utf8'));
// ML2=ficheiro: outras previsões do modelo para comparar (ex.: antes de uma coluna nova); variantes com v[5] = 2 usam-nas
const ML2 = process.env.ML2 ? JSON.parse(fs.readFileSync(process.env.ML2, 'utf8')) : null;
const NR = +(process.env.NR || 60), HARD = +(process.env.HARD || 0.97), MODE = process.env.MODE || 'synth';
function model(v, date, objs) {
  FB0.setForm(v[1]); globalThis.__OB = v[3]; globalThis.__NOCTX = !!v[6]; H.ctxCache.clear();
  const withOdds = v[3] > 0;
  // b2b desligado: sem equipas da véspera
  const m = H.dayModel(date, objs, withOdds);
  if (!m) return null;
  if (!v[2]) { const m2 = rebuildNoB2b(date, objs, withOdds); return m2; }
  if (v[4]) applyML(m, date, v[4], v[5] === 2 ? ML2 : ML, v[7]);
  return m;
}
// sem b2b: o mesmo modelo com opts.b2b = false (o dayModel não deixa passar opções, por isso troca-se buildModel)
function rebuildNoB2b(date, objs, withOdds) {
  const orig = FB0.buildModel;
  FB0.buildModel = (run, roster, odds, plan, opts) => orig(run, roster, odds, plan, Object.assign({}, opts, { b2b: false }));
  try { return H.dayModel(date, objs, withOdds); } finally { FB0.buildModel = orig; }
}
// troca a média de cada jogador pela do modelo novo (mesma proporção: ml ÷ motor), na antecedência h
let mlHit = 0, mlMiss = 0;
// skip: estatísticas em que o modelo fica desligado (fica a média do motor)
function applyML(m, date, h, ML, skip) {
  const md = m.md;
  m.model.players.forEach((p, pi) => md.objs.forEach((o, k) => {
    const terms = String(o.stat).split('+'); let a = 0, b = 0, ok = true;
    if (skip && terms.some(s => skip.includes(s))) return;
    terms.forEach(s => { const x = ML[date + '|' + p.id + '|' + s + '|' + h]; if (!x) ok = false; else { a += x[0]; b += x[1]; } });
    if (!ok || !(a > 0)) { mlMiss++; return; }
    mlHit++; const r = Math.min(2, Math.max(0.5, b / a)); md.mu[pi][k] *= r; md.v[pi][k] *= r;
  }));
}
function best(md, cand) {
  let bp = -1, bl = null; const n = cand.length, c = [0, 1, 2, 3, 4];
  const aux = idx => idx.reduce((t, i) => t + md.objs.reduce((u, _, k) => u + md.mu[i][k] / md.T[k], 0), 0) * 1e-6;
  while (true) {
    const idx = c.map(j => cand[j]), p = FB0.lineupProb(md, idx) + aux(idx);
    if (p > bp) { bp = p; bl = idx; }
    let i = 4; while (i >= 0 && c[i] === n - 5 + i) i--; if (i < 0) break; c[i]++; for (let j = i + 1; j < 5; j++) c[j] = c[j - 1] + 1;
  }
  return { idx: bl, p: bp };
}
const sv = (a, stat, avg) => FB0.statValue(a, stat, avg) || 0;
const res = V.map(() => ({ win: 0, p: 0, n: 0, br: 0, brN: 0, byDay: {} }));
let used = 0;
for (const date of runDates) {
  if (process.env.FROMD && date < process.env.FROMD) continue;
  const day = realDays.get(date), objs = day.objectives.map(o => ({ stat: o.stat, target: +o.target }));
  const ms = V.map(v => model(v, date, objs));
  if (ms.some(m => !m)) continue;
  // o mesmo grupo de jogadores para todos: os que entram em todos os modelos e (para ser justo) têm linha nas odds
  const m0 = ms[0], ids0 = m0.model.players.map(p => p.id);
  let poolIds = m0.md.elig.map(i => ids0[i]).filter(id => ms.every(m => m.model.pIndex.has(id) && m.md.elig.includes(m.model.pIndex.get(id))));
  const oddsDay = H.D.odds[date] || {};
  const withLine = poolIds.filter(id => oddsDay[id] && Object.values(oddsDay[id]).some(x => x && x.line != null));
  if (process.env.ONLYLINE !== '0') poolIds = withLine;
  // os 60 melhores pelas médias simples (para os planteis parecerem os nossos)
  const act = m0.actual;
  const nzOf = id => { const m = ms[0], i = m.model.pIndex.get(id); return objs.reduce((t, o, k) => t + (m.md.mu[i][k] || 0) / Math.max(1e-9, m.md.T[k]), 0); };
  poolIds.sort((a, b) => nzOf(b) - nzOf(a)); poolIds = poolIds.slice(0, 60);
  if (poolIds.length < 25) continue;
  used++;
  H.seedSet(1000 + used * 7919);
  for (let r = 0; r < NR; r++) {
    const R = new Set(); while (R.size < 15) R.add(poolIds[Math.floor(H.rnd() * poolIds.length)]);
    const roster = [...R];
    // alvos: os reais do dia (MODE=real) ou HARD × a soma dos 5 melhores do plantel pelas médias do motor atual
    const T = MODE === 'real' ? objs.map(o => o.target) : objs.map((o, k) => { const m = ms[0]; return Math.max(1, Math.round(HARD * roster.map(id => m.md.mu[m.model.pIndex.get(id)][k]).sort((a, b) => b - a).slice(0, 5).reduce((a, b) => a + b, 0))); });
    ms.forEach((m, vi) => {
      m.md.T = T.slice();
      const cand = roster.map(id => m.model.pIndex.get(id)), b = best(m.md, cand);
      const ids = b.idx.map(i => m.model.players[i].id);
      const win = objs.every((o, k) => ids.reduce((s, id) => s + sv(m.actual[id], o.stat, m.model.players[m.model.pIndex.get(id)].avg), 0) >= T[k]) ? 1 : 0;
      const a = res[vi]; a.win += win; a.p += b.p; a.n++;
      const bd = (a.byDay[date] = a.byDay[date] || [0, 0]); bd[0] += win; bd[1]++;
      // Brier num lineup ao acaso deste plantel (o mesmo para todas as variantes)
    });
    // lineup ao acaso do plantel: probabilidade de cada variante contra o que aconteceu
    const L = []; const rr = roster.slice(); for (let j = 0; j < 5; j++) L.push(rr.splice(Math.floor(H.rnd() * rr.length), 1)[0]);
    ms.forEach((m, vi) => {
      const idx = L.map(id => m.model.pIndex.get(id)), p = Math.min(1 - 1e-6, Math.max(1e-6, FB0.lineupProb(m.md, idx)));
      const y = objs.every((o, k) => L.reduce((s, id) => s + sv(m.actual[id], o.stat, m.model.players[m.model.pIndex.get(id)].avg), 0) >= T[k]) ? 1 : 0;
      res[vi].br += (p - y) ** 2; res[vi].brN++;
    });
  }
}
console.log('ML: jogadores com previsão', mlHit, 'sem', mlMiss);
console.log('dias da run usados:', used, 'de', runDates.length, '· planteis por dia:', NR, '· alvos:', MODE === 'real' ? 'reais' : HARD + ' × top 5');
const base = res[0];
const days = Object.keys(base.byDay);
res.forEach((a, vi) => {
  const d = days.map(k => a.byDay[k][0] / a.byDay[k][1] - base.byDay[k][0] / base.byDay[k][1]);
  const mu = d.reduce((x, y) => x + y, 0) / d.length, sd = Math.sqrt(d.reduce((x, y) => x + (y - mu) ** 2, 0) / Math.max(1, d.length - 1)) / Math.sqrt(d.length);
  console.log(V[vi][0].padEnd(28) + ' ganhou ' + (a.win / a.n * 100).toFixed(2).padStart(6) + '%' + (vi ? '  (' + (mu >= 0 ? '+' : '') + (mu * 100).toFixed(2) + '% ± ' + (sd * 100).toFixed(2) + ')' : '                 ') + ' · dizia ' + (a.p / a.n * 100).toFixed(1) + '% · Brier ' + (a.br / a.brN).toFixed(4));
});
if (process.env.TAG) fs.writeFileSync(__dirname + '/res_' + process.env.TAG + '.json', JSON.stringify({ V, res: res.map(a => ({ win: a.win / a.n, p: a.p / a.n, brier: a.br / a.brN, n: a.n })) }));
