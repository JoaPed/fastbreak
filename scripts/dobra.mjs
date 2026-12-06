// Dobradinha do dia: duas apostas de jogos DIFERENTES (quem ganha, handicap ou linha de um jogador) cuja odd junta
// fica perto de 2, com a maior hipótese de as duas baterem. Escada: cada dobradinha que bate sobe um degrau (até 8);
// quando falha volta ao 1. Recomeça em cada run. Tudo puro (sem rede) para se testar.
import { norm, espnTeam, SGO_STAT } from './lib.mjs';

// alcunhas → sigla (a SportsGameOdds dá os nomes das equipas; a sigla liga aos jogos da ESPN)
const NICK = { hawks: 'ATL', celtics: 'BOS', nets: 'BKN', hornets: 'CHA', bulls: 'CHI', cavaliers: 'CLE', mavericks: 'DAL', nuggets: 'DEN', pistons: 'DET', warriors: 'GSW', rockets: 'HOU', pacers: 'IND', clippers: 'LAC', lakers: 'LAL', grizzlies: 'MEM', heat: 'MIA', bucks: 'MIL', timberwolves: 'MIN', pelicans: 'NOP', knicks: 'NYK', thunder: 'OKC', magic: 'ORL', '76ers': 'PHI', sixers: 'PHI', suns: 'PHX', 'trail blazers': 'POR', blazers: 'POR', kings: 'SAC', spurs: 'SAS', raptors: 'TOR', jazz: 'UTA', wizards: 'WAS' };
// nome de equipa por extenso → sigla («NEW YORK KNICKS» → NYK); null se não é da NBA
export function nbaTeamByName(txt) {
  txt = String(txt || '').toLowerCase().trim();
  for (const [k, v] of Object.entries(NICK)) if (txt.endsWith(k) || txt.includes(' ' + k + ' ') || txt === k) return v;
  return null;
}
export function sgoTeam(t) {
  if (!t) return null;
  const n = t.names || {}, s = String(n.short || n.abbreviation || '').toUpperCase();
  if (/^[A-Z]{2,4}$/.test(s)) { const e = espnTeam(s); if (Object.values(NICK).includes(e)) return e; }
  const txt = String(n.long || n.medium || n.full || t.teamID || '').toLowerCase().replace(/_nba$/, '').replace(/_/g, ' ');
  for (const [k, v] of Object.entries(NICK)) if (txt.endsWith(k) || txt.includes(' ' + k)) return v;
  return null;
}
export const toDec = a => { a = +a; if (!isFinite(a) || a === 0) return null; return a > 0 ? 1 + a / 100 : 1 + 100 / -a; };
const pOf = a => { const d = toDec(a); return d ? 1 / d : null; };
const half = x => Math.abs(x * 2 % 2) === 1; // linha .5: não há empate

// todas as apostas possíveis de um jogo da SportsGameOdds
export function sgoLegs(ev, nameOf) {
  const out = [], odds = (ev && ev.odds) || {}, T = (ev && ev.teams) || {};
  const home = sgoTeam(T.home), away = sgoTeam(T.away), tip = ev && ev.status && ev.status.startsAt;
  if (!home || !away) return out;
  const g = [away, home].sort().join('-'), tm = [home, away]; // tm: equipas desta aposta (duas apostas nunca partilham uma)
  const pair = o => odds[String(o.oddID || '').replace(/-(home|away|over|under)$/, m => ({ '-home': '-away', '-away': '-home', '-over': '-under', '-under': '-over' })[m])];
  for (const o of Object.values(odds)) {
    if (!o || o.periodID !== 'game' || o.available === false) continue;
    // odd que se paga: a MAIS BAIXA das casas com a mesma linha (o consenso e até a mediana saem altos demais: na casa
    // do grupo, a 19 nov, Portland estava a 1,21 contra 1,47 de mediana); com menos de 2 casas fica de fora
    const lineOf = x => (x == null ? null : +x), main = lineOf(o.bookOverUnder ?? o.bookSpread);
    const ds = Object.values(o.byBookmaker || {}).filter(b => b && b.available !== false && (main == null || lineOf(b.overUnder ?? b.spread) == null || lineOf(b.overUnder ?? b.spread) === main)).map(b => toDec(b.odds)).filter(Boolean).sort((a, b) => a - b);
    if (ds.length < 2) continue;
    const d = ds[0];
    // hipótese sem margem: a mediana das casas (cada uma com o seu par mais/menos na mesma linha); a «fair» da
    // SportsGameOdds só sem isso (6 dez: o Stirtz +2,5 ressaltos veio com 60% «fair» quando as casas davam ~39%)
    const u = pair(o), fair = [];
    for (const [bk, b] of Object.entries(o.byBookmaker || {})) {
      const c = u && u.byBookmaker && u.byBookmaker[bk]; if (!b || !c || b.available === false || c.available === false) continue;
      if (main != null && (lineOf(b.overUnder ?? b.spread) ?? main) !== main) continue;
      const pa = pOf(b.odds), pb = pOf(c.odds); if (pa != null && pb != null) fair.push(pa / (pa + pb));
    }
    fair.sort((x, y) => x - y);
    let p = fair.length >= 2 ? (fair.length % 2 ? fair[fair.length >> 1] : (fair[fair.length / 2 - 1] + fair[fair.length / 2]) / 2) : pOf(o.fairOdds);
    if (p == null) { const a = pOf(o.bookOdds), b = u && pOf(u.bookOdds); p = a != null && b != null ? a / (a + b) : null; }
    if (p == null) continue;
    const base = { g, tm: tm.slice(), home, away, tip, o: Math.round(d * 100) / 100, p: Math.round(p * 1000) / 1000, nb: ds.length, lo: Math.round(ds[0] * 100) / 100 };
    if (o.betTypeID === 'ml' && o.statID === 'points' && (o.sideID === 'home' || o.sideID === 'away')) out.push(Object.assign(base, { k: 'ml', t: o.sideID === 'home' ? home : away }));
    else if (o.betTypeID === 'sp' && o.statID === 'points' && (o.sideID === 'home' || o.sideID === 'away')) {
      const line = +(o.bookSpread ?? o.fairSpread); if (!isFinite(line) || !half(line)) continue;
      out.push(Object.assign(base, { k: 'sp', t: o.sideID === 'home' ? home : away, line }));
    // linhas de jogadores: só os «mais de» (na casa do grupo dá para escolher a linha do over; a do under não se mexe)
    } else if (o.betTypeID === 'ou' && o.sideID === 'over' && SGO_STAT[o.statID] && !['home', 'away', 'all'].includes(o.statEntityID)) {
      const line = +(o.bookOverUnder ?? o.fairOverUnder); if (!isFinite(line) || !half(line)) continue;
      out.push(Object.assign(base, { k: 'pr', who: nameOf(ev, o.statEntityID), stat: SGO_STAT[o.statID], side: o.sideID, line }));
    }
  }
  return out;
}

// a melhor dobradinha: jogos diferentes, odd junta entre lo e hi, cada perna com pelo menos minP de hipótese;
// escolhe a de maior valor esperado (hipótese × odd − 1: a que menos perde para a margem das casas) e, em empate, a
// mais provável. skip(leg) tira pernas (jogadores em dúvida, jogos a começar…)
export function pickDouble(legs, { lo = 1.9, hi = 2.2, minP = 0.5, minO = 1.2, skip = () => false } = {}) {
  // cada perna paga pelo menos minO (abaixo de 1,2 não vale a pena: pedido do grupo, 20 nov)
  const L = legs.filter(x => x.p >= minP && x.o >= minO - 1e-9 && !skip(x)).sort((a, b) => b.p - a.p).slice(0, 400);
  let best = null;
  for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) {
    const a = L[i], b = L[j]; if (a.g === b.g || (a.tm || []).some(t => (b.tm || []).includes(t))) continue; // sempre de jogos diferentes (nem a mesma equipa)
    const o = a.o * b.o; if (o < lo || o > hi) continue;
    const p = a.p * b.p, ev = p * o - 1;
    if (!best || ev > best.ev + 1e-9 || (Math.abs(ev - best.ev) < 1e-9 && p > best.p)) best = { legs: [a, b], o: Math.round(o * 100) / 100, p: Math.round(p * 1000) / 1000, ev: Math.round(ev * 1000) / 1000 };
  }
  return best;
}

// o x10 do dia: 3 a 6 apostas de jogos diferentes (nem a mesma equipa) com odd junta perto de 10 (lo–hi); escolhe a de
// maior valor esperado (hipótese × odd − 1) e, em empate, a mais provável. Pesquisa por camadas: em cada uma juntam-se
// pernas às melhores combinações até aí (beam), sem passar de hi.
export function pickParlay(legs, { lo = 9, hi = 11.5, minP = 0.5, minO = 1.2, maxLegs = 6, beam = 400, skip = () => false } = {}) {
  const L = legs.filter(x => x.p >= minP && x.o >= minO - 1e-9 && !skip(x)).sort((a, b) => b.p * b.o - a.p * a.o).slice(0, 120);
  let layer = L.map((x, i) => ({ ix: [i], o: x.o, p: x.p })).filter(c => c.o <= hi), best = null;
  const clash = (c, x) => c.ix.some(i => L[i].g === x.g || (L[i].tm || []).some(t => (x.tm || []).includes(t)));
  for (let k = 2; k <= maxLegs && layer.length; k++) {
    const next = [];
    for (const c of layer) for (let j = c.ix[c.ix.length - 1] + 1; j < L.length; j++) {
      const x = L[j]; const o = c.o * x.o; if (o > hi || clash(c, x)) continue;
      const n = { ix: c.ix.concat(j), o, p: c.p * x.p };
      if (o >= lo && k >= 3) { const ev = n.p * o - 1; if (!best || ev > best.ev + 1e-9 || (Math.abs(ev - best.ev) < 1e-9 && n.p > best.p)) best = { legs: n.ix.map(i => L[i]), o: Math.round(o * 100) / 100, p: Math.round(n.p * 1000) / 1000, ev: Math.round(ev * 1000) / 1000 }; }
      if (o < lo) next.push(n);
    }
    next.sort((a, b) => b.p * b.o - a.p * a.o);
    layer = next.slice(0, beam);
  }
  return best;
}

// resultado de uma perna: scores = {sigla: pontos}, box = {nomeNormalizado: {pts, reb…}}; null = ainda não se sabe
export function settleLeg(leg, scores, box) {
  if (leg.k === 'ml' || leg.k === 'sp') {
    const mine = scores[leg.t], other = scores[leg.t === leg.home ? leg.away : leg.home];
    if (mine == null || other == null) return null;
    return leg.k === 'ml' ? mine > other : mine + leg.line > other;
  }
  const s = box[norm(leg.who)];
  if (!s) return 'dnp'; // não jogou: a casa anula a perna
  const v = String(leg.stat).split('+').reduce((t, k) => t + (+s[k] || 0), 0);
  return leg.side === 'over' ? v > leg.line : v < leg.line;
}
// a dobradinha inteira: 'win' / 'loss' / null (por decidir). Perna anulada (não jogou) conta como ganha (a odd fica a da outra)
export function settleDouble(d, scores, box) {
  const r = d.legs.map(l => settleLeg(l, scores, box));
  if (r.some(x => x === false)) return 'loss';
  if (r.some(x => x === null)) return null;
  return 'win';
}
// a escada de uma run: dobradinhas por ordem de data → degrau de cada uma (1 a 8), a melhor e os recomeços
export function ladder(list) {
  let step = 1, best = 0, restarts = 0; const out = [];
  for (const d of list) {
    out.push(Object.assign({}, d, { step }));
    if (d.res === 'win') { best = Math.max(best, step); step = step >= 8 ? 1 : step + 1; }
    else if (d.res === 'loss') { best = Math.max(best, step - 1); restarts++; step = 1; }
  }
  return { list: out, step, best, restarts };
}
// placar da ESPN → {sigla: pontos} dos jogos acabados
export function espnScores(json) {
  const out = {};
  for (const ev of (json && json.events) || []) {
    const comp = (ev.competitions || [])[0] || {};
    if (!((comp.status || ev.status || {}).type || {}).completed) continue;
    for (const c of comp.competitors || []) { const a = espnTeam((c.team || {}).abbreviation); if (a) out[a] = +c.score; }
  }
  return out;
}
// texto do Telegram (em inglês, como o resto do aviso)
const STAT_EN = { pts: 'points', reb: 'rebounds', ast: 'assists', fg3: 'threes', stl: 'steals', blk: 'blocks', tov: 'turnovers', fgm: 'field goals', ftm: 'free throws', fta: 'free throws att.', oreb: 'off. rebounds', dreb: 'def. rebounds', fga: 'FG attempts', fg3a: '3PT attempts' };
export function dobraText(d, step) {
  if (!d || !Array.isArray(d.legs)) return '';
  const leg = l => l.k === 'ml' ? '<b>' + l.t + '</b> win' : l.k === 'sp' ? '<b>' + l.t + '</b> ' + (l.line > 0 ? '+' : '') + l.line : '<b>' + l.who + '</b> ' + (l.side === 'over' ? '+' + l.line : 'under ' + l.line) + ' ' + (STAT_EN[l.stat] || l.stat);
  return '\n\n🎯 <b>Daily double</b>' + (step ? ' (step ' + step + ' of 8)' : '') + ': ' + d.legs.map(leg).join(' + ') + ' · odds ' + d.o.toFixed(2) + ' · ' + Math.round(d.p * 100) + '% both hit';
}

// (6 dez) o modelo (ML) como segunda opinião nas linhas de jogadores: hipótese de passar a linha (X ≥ linha + 0,5) com a
// média do modelo e a dispersão do motor (variância = k × média; binomial negativa, ou Poisson com k ≤ 1)
export function mlOver(mu, k, line) {
  if (!(mu > 0) || !isFinite(line)) return null;
  const n = Math.floor(line) + 1; // primeiro valor que passa a linha .5
  let cdf = 0;
  if (!(k > 1.001)) { let pm = Math.exp(-mu); for (let i = 0; i < n; i++) { cdf += pm; pm *= mu / (i + 1); } }
  else { const r = mu / (k - 1), q = r / (r + mu); let pm = Math.pow(q, r); for (let i = 0; i < n; i++) { cdf += pm; pm *= (i + r) / (i + 1) * (1 - q); } }
  return Math.max(0, Math.min(1, 1 - cdf));
}
// junta a opinião do modelo às pernas: só puxa para baixo (quando o modelo vê menos hipótese do que as casas) e tira as
// pernas em que vê 5% ou mais a menos. Devolve uma função que repõe a hipótese das casas depois de escolher.
// quem ganha / handicap pelo modelo dos jogos (ml/equipas.py): g = { casa, m: margem prevista da casa, s: σ }
const erf = x => { const t = 1 / (1 + 0.3275911 * Math.abs(x)), y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); return x >= 0 ? y : -y; };
export const phi = z => 0.5 * (1 + erf(z / Math.SQRT2));
export function mlTeam(leg, g) {
  if (!g || !(g.s > 0) || !isFinite(g.m) || (leg.k !== 'ml' && leg.k !== 'sp')) return null;
  const mt = leg.t === g.casa ? g.m : -g.m; // margem prevista da equipa da aposta
  return phi((mt + (leg.k === 'sp' ? +leg.line : 0)) / g.s);
}
export function mlAdjust(legs, muOf, kOf, { cut = 0.05, gameOf = () => null } = {}) {
  const touched = [];
  for (const l of legs) {
    if (l.k !== 'pr' && l.k !== 'ml' && l.k !== 'sp') continue;
    const mu = l.k === 'pr' ? muOf(l) : null, pm = l.k === 'pr' ? (mu == null ? null : mlOver(mu, kOf(l.stat), l.line)) : mlTeam(l, gameOf(l));
    if (pm == null) continue;
    l.pm = Math.round(pm * 1000) / 1000; l.pb = l.p; touched.push(l);
    if (pm < l.p - cut) l.mlOut = true;
    l.p = Math.min(l.p, (l.p + pm) / 2);
  }
  return () => touched.forEach(l => { l.p = l.pb; delete l.pb; });
}
