// TESTE (ramo temporário): como ficavam a dobradinha e o x10 de hoje com o modelo (ML). Não grava nada.
import { supa, must, etDate, addDays, sgoName, norm } from './lib.mjs';
import { sgoLegs, pickDouble, pickParlay, mlAdjust } from './dobra.mjs';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const SGO = (process.env.SGO_API_KEY || '').trim(), SGO_API = 'https://api.sportsgameodds.com/v2', date = '2026-12-06', now = Date.now();
const sb = await supa();
const catalog = await must(sb.from('nba_players').select('id,name,team'));
const runs = await must(sb.from('run_days').select('date,objectives').eq('date', date));
const want = new Set(); for (const r of runs) for (const o of r.objectives || []) for (const x of String(o.stat || '').split(/[+-]/)) want.add(x);
const qs = 'leagueID=NBA&oddsAvailable=true&limit=50&startsAfter=' + encodeURIComponent(new Date(Math.max(Date.parse(date + 'T04:00:00Z'), now)).toISOString()) + '&startsBefore=' + encodeURIComponent(addDays(date, 1) + 'T08:00:00Z');
const js = await (await fetch(SGO_API + '/events?' + qs, { headers: { 'x-api-key': SGO } })).json();
const evs = (js.data || []).filter(e => { const t = e.status && e.status.startsAt; return t && etDate(t) === date; });
console.log('jogos:', evs.length, '· objetivos de hoje:', [...want].join(','));
const inj = new Set((await must(sb.from('injuries').select('id,status'))).filter(x => ['out', 'ofs', 'doubtful', 'questionable', 'dtd'].includes(x.status)).map(x => x.id));
const byNorm = new Map(catalog.map(p => [norm(p.name), p.id])), teamOf = new Map(catalog.map(p => [p.id, p.team]));
const mk = () => { const L = evs.flatMap(ev => sgoLegs(ev, sgoName)); L.forEach(l => { if (l.k !== 'pr') return; l.id = byNorm.get(norm(l.who)); const t = l.id && teamOf.get(l.id); if (t && !l.tm.includes(t)) l.tm.push(t); }); return L; };
const skip = l => l.mlOut || (l.k === 'pr' && (inj.has(norm(l.who)) || !byNorm.has(norm(l.who))));
const show = (t, b) => console.log(t + ': ' + (!b ? 'nada' : 'odd ' + b.o + ' · casas ' + Math.round(b.legs.reduce((x, l) => x * (l.pb ?? l.p), 1) * 1000) / 10 + '% · ' + b.legs.map(l => (l.k === 'pr' ? l.who + ' +' + l.line + ' ' + l.stat : l.t + ' ' + l.k + (l.line != null ? ' ' + l.line : '')) + ' @' + l.o + ' (casas ' + Math.round((l.pb ?? l.p) * 100) + '%' + (l.pm != null ? ', modelo ' + Math.round(l.pm * 100) + '%' : '') + ')').join(' + ')));
const x10 = L => { const overs = L.filter(l => l.k === 'pr' && l.side === 'over'), ofDay = overs.filter(l => String(l.stat).split('+').every(s => want.has(s))); return (ofDay.length >= 6 && pickParlay(ofDay, { skip })) || pickParlay(overs, { skip }); };
// sem modelo (como hoje), com as odds de agora
let L = mk(); show('dobradinha sem modelo', pickDouble(L, { skip })); show('x10 sem modelo', x10(L));
// com o modelo
L = mk();
const M = JSON.parse(readFileSync(new URL('../docs/data/ml-medias.json', import.meta.url))), D = M.dias[date], FBc = createRequire(import.meta.url)('../docs/core.js');
mlAdjust(L, l => { const v = l.id && D[l.id], i = M.stats.indexOf(l.stat); return v && i >= 0 && v[i] != null ? v[i] : null; }, s => (FBc.STATS[s] || {}).k || 1);
console.log('linhas de jogadores com modelo:', L.filter(l => l.pm != null).length, '· postas de parte:', L.filter(l => l.mlOut).length);
show('dobradinha com modelo', pickDouble(L, { skip })); show('x10 com modelo', x10(L));
// a perna do Stirtz: de onde vem a hipótese de 60%?
for (const ev of evs) for (const o of Object.values(ev.odds || {})) if (o && o.statID === 'rebounds' && /STIRTZ/i.test(o.statEntityID || '') && o.periodID === 'game' && o.betTypeID === 'ou')
  console.log('Stirtz', o.sideID, 'fairOdds', o.fairOdds, 'fairOU', o.fairOverUnder, 'bookOdds', o.bookOdds, 'bookOU', o.bookOverUnder, 'casas', JSON.stringify(Object.fromEntries(Object.entries(o.byBookmaker || {}).map(([k, b]) => [k, [b.odds, b.overUnder, b.available]]))));
