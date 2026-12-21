// Sonda: o que traz o gamelog desta época da ESPN para um jogador (só leitura, ESPN pública).
import { parseEspnGamelog } from './lib.mjs';
const q = process.argv[2] || 'Dariq Whitehead';
const s = await (await fetch('https://site.web.api.espn.com/apis/common/v3/search?region=us&lang=en&limit=5&type=player&query=' + encodeURIComponent(q))).json();
const it = (s.items || []).find(x => /basketball/.test(JSON.stringify(x))) || (s.items || [])[0] || {};
console.log('PROCURA', JSON.stringify((s.items || []).slice(0, 3).map(x => [x.id, x.displayName, x.league || x.sport])).slice(0, 400));
const id = it.id;
for (const y of [2027, 2026]) {
  const r = await fetch('https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/' + id + '/gamelog?season=' + y);
  const j = r.ok ? await r.json() : null;
  console.log('GAMELOG', y, r.status, j ? JSON.stringify({ names: j.names, nEvents: Object.keys(j.events || {}).length, seasonTypes: (j.seasonTypes || []).map(st => [st.displayName, (st.categories || []).map(c => [c.type, c.displayName, (c.events || []).length])]), ev0: Object.values(j.events || {})[0] }).slice(0, 2500) : '');
  if (j) console.log('PARSE', y, JSON.stringify(parseEspnGamelog(j).slice(-3)));
}
const r2 = await fetch('https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/' + id + '/gamelog');
const j2 = r2.ok ? await r2.json() : null;
console.log('GAMELOG sem season', r2.status, j2 ? JSON.stringify({ nEvents: Object.keys(j2.events || {}).length, seasonTypes: (j2.seasonTypes || []).map(st => [st.displayName, (st.categories || []).map(c => [c.type, (c.events || []).length])]) }).slice(0, 800) : '');
