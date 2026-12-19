// Sonda do Polymarket (só leitura, APIs públicas, sem chave). Compara os mercados de jogadores do Polymarket com a
// média das casas (ficheiro do ramo dados-motor): mesmo jogador, estatística, linha e dia; preço ~1 h antes do jogo
// e resultado. Escreve só no registo da tarefa; não mexe no site nem na base.
import { gunzipSync } from 'node:zlib';
const G = 'https://gamma-api.polymarket.com', C = 'https://clob.polymarket.com';
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function get(u, tries = 2) { for (let i = 0; ; i++) { let r; try { r = await fetch(u, { headers: { accept: 'application/json' }, signal: AbortSignal.timeout(15000) }); if (r.ok) return r.json(); } catch (e) { if (i >= tries) throw e; } if (r && (i >= tries || (r.status < 429 && r.status !== 408))) throw new Error(r.status + ' ' + (await r.text()).slice(0, 120)); await sleep(800 * (i + 1)); } }
const notice = (t, m) => console.log('::notice title=' + t + '::' + String(m).replace(/\n/g, ' ').slice(0, 1500));
const T0 = Date.now();
// 1) casas: dados-motor
const raw = await fetch('https://raw.githubusercontent.com/JoaPed/fastbreak/dados-motor/dados.json.gz').then(r => r.arrayBuffer());
const D = JSON.parse(gunzipSync(Buffer.from(raw)).toString());
const books = D.books || {}, dates = Object.keys(books).sort();
notice('Casas', dates.length + ' dias ' + dates[0] + ' a ' + dates[dates.length - 1]);
const SINCE = Date.parse(dates[0]) - 3 * 86400e3;
// 2) Polymarket: eventos de jogos desde aí
const evs = new Map();
for (let off = 0; off < 3000; off += 100) {
  let a; try { a = await get(`${G}/events?tag_slug=nba&closed=true&limit=100&offset=${off}&order=startDate&ascending=false`); } catch (e) { notice('Erro eventos', e.message); break; }
  a = Array.isArray(a) ? a : (a.data || []); if (!a.length) break;
  let old = 0; for (const e of a) { if (Date.parse(e.startDate || 0) < SINCE) old++; else evs.set(e.id, e); }
  if (old === a.length) break;
}
const first = [...evs.values()].find(e => (e.markets || []).some(m => / O\/U /.test(m.question || '')));
if (first) { const m = first.markets.find(m => / O\/U /.test(m.question)); console.log('AMOSTRA evento', JSON.stringify({ ...first, markets: undefined }).slice(0, 1500)); console.log('AMOSTRA mercado', JSON.stringify(m).slice(0, 2500)); }
const STAT = { 'points': 'pts', 'rebounds': 'reb', 'assists': 'ast', '3-pointers made': 'fg3', 'threes': 'fg3', 'steals': 'stl', 'blocks': 'blk' };
const PROP = /^(.+?):\s*(Points|Rebounds|Assists|3-Pointers Made|Threes|Steals|Blocks)\s*O\/U\s*([\d.]+)\s*$/i;
const slugify = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[.'’]/g, '').replace(/\b(jr|sr|ii|iii|iv)\b/g, '').trim().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const etDate = ms => new Date(ms - 5 * 3600e3).toISOString().slice(0, 10);
const cand = [];
let nProps = 0;
for (const e of evs.values()) for (const m of e.markets || []) {
  const k = PROP.exec(m.question || ''); if (!k) continue; nProps++;
  const gs = Date.parse(m.gameStartTime || e.gameStartTime || '') || null;
  const sd = (e.slug || '').match(/\d{4}-\d{2}-\d{2}/); const date = sd ? sd[0] : gs ? etDate(gs) : null;
  if (!date || !books[date]) continue;
  const pl = slugify(k[1]), st = STAT[k[2].toLowerCase()], line = +k[3];
  const bk = books[date]?.[pl]?.[st]; if (!bk) continue;
  const same = Object.entries(bk).filter(([, v]) => v[0] === line); if (!same.length) continue;
  let tok = [], pr = [], outs = []; try { tok = JSON.parse(m.clobTokenIds || '[]'); pr = JSON.parse(m.outcomePrices || '[]').map(Number); outs = JSON.parse(m.outcomes || '[]'); } catch (x) { }
  if (!(pr.length === 2 && Math.max(...pr) > 0.98)) continue;
  const overIdx = /over|yes/i.test(outs[0] || '') ? 0 : 1;
  cand.push({ date, pl, st, line, gs, tok: tok[overIdx], over: pr[overIdx] > 0.5 ? 1 : 0, book: same.reduce((s, [, v]) => s + v[1], 0) / same.length, nb: same.length, vol: +m.volume || 0, q: m.question });
}
notice('Polymarket', evs.size + ' eventos · ' + nProps + ' mercados de jogadores · iguais às casas (mesma linha, resolvidos): ' + cand.length);
// 3) preço antes do jogo (o histórico do CLOB passou para a Data API v2)
const D2 = 'https://data-api.polymarket.com/v2';
try { const spec = await get(D2 + '/openapi.json'); const ks = Object.keys(spec.paths || {}).filter(k => /hist/i.test(k)); console.log('SPEC ' + JSON.stringify(ks.map(k => [k, spec.paths[k]])).slice(0, 4000)); } catch (e) { notice('Spec', e.message); }
let errs = [], todo = cand.filter(c => c.tok && c.gs).slice();
async function hist(c) {
  const t = Math.floor(c.gs / 1000);
  const tryU = [`${D2}/prices-history?token_id=${c.tok}&start=${t - 6 * 3600}&end=${t - 1800}`, `${D2}/prices-history?token_id=${c.tok}&as_of=${t - 3600}`];
  for (const u of tryU) { try { const h = await get(u, 1); if (!globalThis._nr || globalThis._nr < 3) { globalThis._nr = (globalThis._nr || 0) + 1; console.log('RESP ' + JSON.stringify(h).slice(0, 300)); } const hs = (h.history || h.data || h.prices || h.points || []).filter(x => (x.t ?? x.ts ?? x.timestamp ?? x.time) <= t - 1800 && (x.t ?? x.ts ?? x.timestamp ?? x.time) >= t - 86400); if (hs.length) { const z = hs[hs.length - 1]; c.pre = +(z.p ?? z.price ?? z.mid ?? z.value); c.preAt = new Date((z.t ?? z.ts ?? z.timestamp ?? z.time) * 1000).toISOString(); c.npts = hs.length; return; } } catch (e) { if (errs.length < 4) errs.push(e.message); } }
}
async function worker() { while (todo.length && Date.now() - T0 < 16 * 60e3) await hist(todo.pop()); }
await Promise.all(Array.from({ length: 8 }, worker));
if (errs.length) notice('Erros do histórico', errs.join(' || '));
const wp = cand.filter(c => c.pre != null); const bins = [0, .02, .1, .3, .5, .7, .9, .98, 1.01]; notice('Distribuição', bins.slice(0, -1).map((b, i) => b + '-' + bins[i + 1] + ':' + wp.filter(c => c.pre >= b && c.pre < bins[i + 1]).length).join(' ') + ' · com volume>0: ' + wp.filter(c => c.vol > 0).length + ' · amostra extremos ' + JSON.stringify(wp.filter(c => c.pre <= .02 || c.pre >= .98).slice(0, 8).map(c => [c.q, c.date, c.pre, c.preAt, c.gs && new Date(c.gs).toISOString(), c.over, +c.book.toFixed(2), Math.round(c.vol)])));
const ok = cand.filter(c => c.pre != null && c.pre > 0.02 && c.pre < 0.98);
const ll = (p, y) => -(y ? Math.log(Math.min(Math.max(p, 1e-3), 1 - 1e-3)) : Math.log(1 - Math.min(Math.max(p, 1e-3), 1 - 1e-3)));
function score(a, tag) {
  if (!a.length) return tag + ': 0';
  const n = a.length, bP = a.reduce((s, c) => s + (c.pre - c.over) ** 2, 0) / n, bB = a.reduce((s, c) => s + (c.book - c.over) ** 2, 0) / n;
  const lP = a.reduce((s, c) => s + ll(c.pre, c.over), 0) / n, lB = a.reduce((s, c) => s + ll(c.book, c.over), 0) / n;
  const hit = f => Math.round(100 * a.filter(c => (f(c) > 0.5) === !!c.over).length / n);
  // bootstrap simples da diferença do Brier
  const d = a.map(c => (c.pre - c.over) ** 2 - (c.book - c.over) ** 2); let lo = 0; const B = 500, ms = [];
  for (let b = 0; b < B; b++) { let s = 0; for (let i = 0; i < n; i++) s += d[(Math.random() * n) | 0]; ms.push(s / n); }
  ms.sort((x, y) => x - y);
  return `${tag}: n=${n} · Brier Poly ${bP.toFixed(4)} vs casas ${bB.toFixed(4)} (dif. IC95% ${ms[12].toFixed(4)} a ${ms[487].toFixed(4)}) · logloss ${lP.toFixed(4)} vs ${lB.toFixed(4)} · acerto lado favorito ${hit(c => c.pre)}% vs ${hit(c => c.book)}%`;
}
notice('Resultado (todos)', score(ok, 'todos') + ' · preço obtido em ' + cand.filter(c => c.pre != null).length + ' de ' + cand.length);
for (const st of ['pts', 'reb', 'ast', 'fg3', 'stl', 'blk']) console.log('::notice title=Por estatística ' + st + '::' + score(ok.filter(c => c.st === st), st));
notice('Com dinheiro (volume ≥ $500)', score(ok.filter(c => c.vol >= 500), 'vol≥500'));
const dis = ok.filter(c => Math.abs(c.pre - c.book) >= 0.05);
notice('Quando discordam ≥5%', `n=${dis.length} · Poly mais perto em ${dis.filter(c => Math.abs(c.pre - c.over) < Math.abs(c.book - c.over)).length} · casas mais perto em ${dis.filter(c => Math.abs(c.pre - c.over) > Math.abs(c.book - c.over)).length}`);
// mistura: média 50/50
const mix = ok.map(c => ({ ...c, pre: (c.pre + c.book) / 2 }));
notice('Média Poly+casas vs casas', score(mix, 'mistura'));
console.log('EXEMPLOS ' + JSON.stringify(ok.slice(0, 15).map(c => [c.date, c.q, c.pre, +c.book.toFixed(3), c.over, Math.round(c.vol)])));
// 4) hoje: o que há aberto e com que liquidez
const today = etDate(Date.now()); let ab = [];
for (let off = 0; off < 400; off += 100) { let a; try { a = await get(`${G}/events?tag_slug=nba&closed=false&limit=100&offset=${off}`); } catch (e) { break; } a = Array.isArray(a) ? a : (a.data || []); if (!a.length) break; ab = ab.concat(a.filter(e => (e.slug || '').includes(today))); }
const hm = ab.flatMap(e => (e.markets || []).filter(m => PROP.test(m.question || '')).map(m => ({ ev: e.title, q: m.question, liq: +m.liquidity || 0, bid: +m.bestBid || 0, ask: +m.bestAsk || 1 })));
const med = a => { a = a.slice().sort((x, y) => x - y); return a.length ? a[Math.floor(a.length / 2)] : 0; };
notice('Hoje (' + today + ')', ab.length + ' jogos · ' + hm.length + ' mercados de jogadores · ' + new Set(hm.map(m => m.q.split(':')[0])).size + ' jogadores · liquidez mediana $' + Math.round(med(hm.map(m => m.liq))) + ' · spread mediano ' + med(hm.map(m => m.ask - m.bid)).toFixed(3) + ' · com spread ≤ 4%: ' + hm.filter(m => m.ask - m.bid <= 0.04).length);
