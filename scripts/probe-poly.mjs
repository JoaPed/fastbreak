// Sonda do Polymarket (só leitura, API pública, sem chave): que mercados da NBA há (jogos e jogadores), que
// estatísticas, que linhas e quanto dinheiro. Escreve um resumo no registo da tarefa; não guarda nada.
const BASE = 'https://gamma-api.polymarket.com';
const get = async (path) => { const r = await fetch(BASE + path, { headers: { accept: 'application/json' } }); if (!r.ok) throw new Error(r.status + ' ' + path); return r.json(); };
const notice = (t, m) => console.log('::notice title=' + t + '::' + String(m).replace(/\n/g, ' ').slice(0, 900));
let evs = [];
for (const q of ['/events?tag_slug=nba&closed=false&limit=200', '/events?tag_slug=nba&active=true&closed=false&limit=200&offset=200']) {
  try { const x = await get(q); evs = evs.concat(Array.isArray(x) ? x : (x.data || [])); } catch (e) { notice('Erro', e.message); }
}
const seen = new Set(); evs = evs.filter(e => !seen.has(e.id) && seen.add(e.id));
notice('Eventos NBA abertos', evs.length);
const now = Date.now(), soon = evs.filter(e => { const t = Date.parse(e.startDate || e.endDate || 0); return t && t - now < 3 * 86400e3 && t - now > -86400e3; });
notice('Eventos nos próximos 3 dias', soon.length + ' · ' + soon.slice(0, 15).map(e => e.title).join(' | '));
const stats = {}, players = new Set(), rows = [];
const STAT = /(points|pts|rebounds|reb|assists|ast|threes|3-pointers|three|steals|blocks|turnovers|pra|pts\s*\+|double|triple|field goals|free throws)/i;
for (const e of evs) for (const m of e.markets || []) {
  const q = m.question || m.title || '';
  const pr = (() => { try { return JSON.parse(m.outcomePrices || '[]').map(Number); } catch (x) { return []; } })();
  const isProp = /:\s|o\/u|over|\+/i.test(q) && STAT.test(q) && !/win|champion|mvp|series|spread/i.test(q);
  if (!isProp) continue;
  const st = (q.match(STAT) || [''])[0].toLowerCase(), pl = (q.split(/[:(]/)[0] || '').trim();
  stats[st] = (stats[st] || 0) + 1; players.add(pl);
  rows.push({ q, ev: e.title, p: pr, vol: Math.round(+m.volume || 0), liq: Math.round(+m.liquidity || 0), bid: m.bestBid, ask: m.bestAsk, start: e.startDate });
}
notice('Mercados de jogadores', rows.length + ' · jogadores ' + players.size + ' · por estatística ' + JSON.stringify(stats));
const vols = rows.map(r => r.vol).sort((a, b) => a - b), liqs = rows.map(r => r.liq).sort((a, b) => a - b), med = a => a.length ? a[Math.floor(a.length / 2)] : 0;
notice('Dinheiro nos mercados de jogadores', 'volume mediano $' + med(vols) + ' · máximo $' + (vols[vols.length - 1] || 0) + ' · liquidez mediana $' + med(liqs) + ' · com spread (ask-bid) mediano ' + med(rows.filter(r => r.bid != null && r.ask != null).map(r => +(r.ask - r.bid).toFixed(3)).sort((a, b) => a - b)));
rows.sort((a, b) => b.vol - a.vol).slice(0, 40).forEach((r, i) => console.log('PROP ' + i + ' ' + JSON.stringify(r)));
// exemplos de títulos para perceber o formato
console.log('TITULOS ' + JSON.stringify(evs.slice(0, 40).map(e => [e.title, (e.markets || []).length, (e.markets || []).slice(0, 4).map(m => m.question)])).slice(0, 8000));
