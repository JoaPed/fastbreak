// Sonda do Polymarket (só leitura, APIs públicas, sem chave). Junta os mercados de jogadores da NBA desta época:
// linha, resultado e o preço ~1 h antes do jogo (histórico do CLOB), e os de hoje com liquidez. Grava em
// /tmp/poly.json (artefacto da tarefa) para comparar com as casas; não mexe no site nem na base.
import { writeFileSync } from 'node:fs';
const G = 'https://gamma-api.polymarket.com', C = 'https://clob.polymarket.com';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const get = async (u, tries = 3) => { for (let i = 0; ; i++) { try { const r = await fetch(u, { headers: { accept: 'application/json' }, signal: AbortSignal.timeout(15000) }); if (r.ok) return r.json(); if (i >= tries || r.status < 429) throw new Error(r.status + ' ' + u); } catch (e) { if (i >= tries) throw e; } await sleep(800 * (i + 1)); } };
const notice = (t, m) => console.log('::notice title=' + t + '::' + String(m).replace(/\n/g, ' ').slice(0, 900));
const PROP = /^(.+?):\s*(Points|Rebounds|Assists|3-Pointers Made|Threes|Steals|Blocks|Turnovers|Pts \+ Reb \+ Ast|Points \+ Rebounds \+ Assists)[^O]*O\/U\s*([\d.]+)/i;
const SINCE = Date.parse('2026-10-20T00:00:00Z');
const evs = new Map(), T0 = Date.now();
for (const closed of ['true', 'false']) for (let off = 0; off < 6000; off += 100) {
  let x; try { x = await get(`${G}/events?tag_slug=nba&closed=${closed}&limit=100&offset=${off}&order=startDate&ascending=false`); } catch (e) { notice('Erro eventos', e.message); break; }
  const a = Array.isArray(x) ? x : (x.data || []); if (!a.length) break;
  let old = 0; for (const e of a) { if (Date.parse(e.startDate || 0) < SINCE) old++; else evs.set(e.id, e); }
  if (old === a.length) break;
  console.log('eventos', closed, off, a.length, old, a[a.length - 1]?.startDate);
  if (Date.now() - T0 > 6 * 60e3) { notice('Aviso', 'tempo esgotado nos eventos'); break; }
}
notice('Eventos NBA desde 20/10', evs.size);
const props = [];
for (const e of evs.values()) for (const m of e.markets || []) {
  const k = PROP.exec(m.question || ''); if (!k) continue;
  let tok = [], pr = [], outs = []; try { tok = JSON.parse(m.clobTokenIds || '[]'); pr = JSON.parse(m.outcomePrices || '[]').map(Number); outs = JSON.parse(m.outcomes || '[]'); } catch (x) { }
  const gs = Date.parse(m.gameStartTime || e.gameStartTime || e.endDate || 0);
  props.push({ q: m.question, ev: e.title, slug: e.slug, name: k[1].trim(), stat: k[2], line: +k[3], gs: gs ? new Date(gs).toISOString() : null, closed: !!m.closed, res: m.closed && pr.length === 2 && Math.max(...pr) > 0.98 ? (pr[0] > 0.5 ? outs[0] : outs[1]) : null, outs, tok: tok[0], vol: +m.volume || 0, liq: +m.liquidity || 0, bid: m.bestBid ?? null, ask: m.bestAsk ?? null, last: m.lastTradePrice ?? null });
}
notice('Mercados de jogadores', props.length + ' · resolvidos ' + props.filter(p => p.res).length + ' · por estatística ' + JSON.stringify(props.reduce((a, p) => (a[p.stat] = (a[p.stat] || 0) + 1, a), {})));
// preço antes do jogo: último ponto do histórico até 60 min antes do início (o 1.º resultado é o da 1.ª saída, "Over"/"Yes")
let done = 0; const todo = props.filter(p => p.tok && p.gs);
async function worker() { while (todo.length && Date.now() - T0 < 15 * 60e3) { if (done % 200 === 0) console.log('historico', done, todo.length); const p = todo.pop(); const t = Math.floor(Date.parse(p.gs) / 1000); try { const h = await get(`${C}/prices-history?market=${p.tok}&startTs=${t - 86400 * 2}&endTs=${t - 3600}&fidelity=10`, 2); const hs = (h.history || []).filter(x => x.t <= t - 3600); if (hs.length) { p.pre = +hs[hs.length - 1].p; p.preN = hs.length; p.preAt = hs[hs.length - 1].t; } } catch (e) { p.preErr = String(e.message).slice(0, 40); } done++; } }
await Promise.all(Array.from({ length: 8 }, worker));
notice('Preço antes do jogo', props.filter(p => p.pre != null).length + ' de ' + props.length + ' · erros ' + props.filter(p => p.preErr).length);
const now = Date.now(), hoje = props.filter(p => !p.closed && p.gs && Date.parse(p.gs) > now - 3 * 3600e3 && Date.parse(p.gs) < now + 36 * 3600e3);
const med = a => { a = a.slice().sort((x, y) => x - y); return a.length ? a[Math.floor(a.length / 2)] : 0; };
notice('Hoje', hoje.length + ' mercados · ' + new Set(hoje.map(p => p.name)).size + ' jogadores · jogos ' + [...new Set(hoje.map(p => p.ev))].join(' | ') + ' · liquidez mediana $' + Math.round(med(hoje.map(p => p.liq))) + ' · spread mediano ' + med(hoje.filter(p => p.bid != null && p.ask != null).map(p => p.ask - p.bid)).toFixed(3));
writeFileSync('/tmp/poly.json', JSON.stringify({ at: new Date().toISOString(), props }));
