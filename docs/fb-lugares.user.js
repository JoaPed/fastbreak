// ==UserScript==
// @name         FB lugares
// @description  Fast Break (Top Shot): lugar na run de cada conta do grupo, preços do mercado e raridade e ASP das cartas, e a run com os prémios, para o site joaped.github.io/fastbreak. Só corre quando vens do site (Classificação → Atualizar lugares). Trocas de Moments entre as tuas contas (A fazer), só depois de tocares em Enviar.
// @match        https://nbatopshot.com/*
// @run-at       document-start
// @inject-into  page
// @grant        none
// @version      60
// ==/UserScript==
window.__fblUS = true;
(()=>{
// FB lugares: na página do Fast Break do Top Shot, pede o lugar na run de cada conta do grupo (endereços vindos do
// nosso site no #fbsync=...) e volta ao site com os resultados. A sessão do Top Shot só é usada aqui, nos pedidos à
// API do próprio Top Shot; para o nosso site vão só os lugares e os preços do mercado. Também manda os Moments das
// trocas do "A fazer" entre as tuas contas, só depois de tocares em "Enviar" (e para o site só volta o que foi).
if (window.__fbl) { window.__fbl.box.style.display = 'block'; return; }
const API = 'https://api.production.atlas.dapperlabs.com/atlas.v1.';
const B64 = { dec: s => JSON.parse(decodeURIComponent(escape(atob(s.replace(/-/g, '+').replace(/_/g, '/'))))), enc: o => btoa(unescape(encodeURIComponent(JSON.stringify(o)))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '') };
let job = null, fresh = false;
try { const m = location.hash.match(/fbsync=([A-Za-z0-9_-]+)/) || String(window.name || '').match(/^fbsync:([A-Za-z0-9_-]+)/); if (m) { job = B64.dec(m[1]); fresh = true; localStorage.setItem('fb-lugares', JSON.stringify(job)); if (/^fbsync:/.test(window.name)) window.name = ''; } } catch (e) {}
if (!job && window.__fblUS) return; // como script automático, só quando vem do site
if (!job) { try { job = JSON.parse(localStorage.getItem('fb-lugares') || 'null'); } catch (e) {} }
const S = window.__fbl = { tok: null, box: document.createElement('div'), log: [] };
const box = S.box;
box.style.cssText = 'position:fixed;z-index:2147483647;left:10px;right:10px;bottom:10px;max-width:420px;margin:0 auto;background:#111;color:#eee;font:14px/1.45 system-ui,sans-serif;padding:12px 14px;border:2px solid #f80;border-radius:12px;box-shadow:0 6px 24px rgba(0,0,0,.5)';
if (document.body) document.body.appendChild(box); else document.addEventListener('DOMContentLoaded', () => document.body.appendChild(box));
const VER = 55; // v54 = a velocidade da v52 (a v53, mais rápida, saiu por cautela com a conta) // versão do leitor: é a do script automático (fb-lugares.user.js) e aparece no título da caixa
const say = (html) => { box.innerHTML = '<b style="color:#f80">Fast Break · lugares</b> <span style="color:#aaa;font-size:12px">v' + VER + '</span><div style="margin-top:6px">' + html + '</div>'; };
if (!job || !Array.isArray(job.accs) || !job.accs.length) { say('Abre isto a partir do site (Classificação → <b>Atualizar lugares</b>), para eu saber que contas procurar.'); return; }
// as leituras (runs, dias, classificações, Moments) vão pela API pública do Top Shot, sem sessão: começa já. As trocas
// precisam da sessão: para essas espera que toques em Leaderboard (a página põe a autorização nos pedidos dela)
const needTok = Array.isArray(job.do) && (job.do.includes('tr') || job.do.includes('pk') || job.do.includes('pkt')); // os packs vão pela API com a sessão (a pública não foi testada)
say(needTok ? 'Toca uma vez em <b>Leaderboard</b> (ou muda de separador) para eu começar…' : 'A começar…');
// a sessão: o cabeçalho que a própria página põe nos pedidos à API (fica só aqui, em memória)
const grab = (n, v) => { try { if (String(n).toLowerCase() === 'authorization' && v && !S.tok) { S.tok = String(v); go(); } } catch (e) {} };
const hs = Headers.prototype.set, ha = Headers.prototype.append;
Headers.prototype.set = function (n, v) { grab(n, v); return hs.apply(this, arguments); };
Headers.prototype.append = function (n, v) { grab(n, v); return ha.apply(this, arguments); };
const wait = ms => new Promise(f => setTimeout(f, ms));
// faz fn(item, i) com n pedidos de cada vez (antes era um a um: com várias contas e 13 dias eram centenas de pedidos
// seguidos); 3 de cada vez para não pedir mais depressa do que a própria página do Top Shot
const pool = async (items, fn, n = 3) => { const q = items.map((x, i) => [x, i]); await Promise.all(Array.from({ length: Math.min(n, q.length) }, async () => { for (let t; (t = q.shift());) await fn(t[0], t[1]); })); };
if (!needTok) setTimeout(() => go(), 2500); // se a página der a sessão antes disto, começa com ela
const APIP = 'https://api.production.atlas.dapperlabs.com/public/atlas.v1.';
const call = async (m, body, tries = 0, pub = !S.tok) => {
  if (pub && /TransferNfts/.test(m)) throw new Error('precisa da sessão: toca em Leaderboard');
  const h = { 'content-type': 'application/json', 'connect-protocol-version': '1' };
  if (!pub) h.authorization = S.tok;
  let r;
  // falha de rede (no telemóvel acontece: "Load failed"): espera um pouco e tenta outra vez (até 3 vezes)
  try { r = await fetch((pub ? APIP : API) + m, { method: 'POST', headers: h, body: JSON.stringify(body) }); }
  catch (err) { if (tries < 3 && !/TransferNfts/.test(m)) { await wait(800 * (tries + 1)); return call(m, body, tries + 1, pub); } throw err; }
  // com sessão, um pedido que a API privada recusa tenta-se na pública
  if (!pub && [401, 403, 404].includes(r.status) && !/TransferNfts/.test(m)) return call(m, body, tries, true);
  // muitos pedidos seguidos: o Top Shot pode pedir para abrandar → espera e tenta outra vez (até 4 vezes)
  if ((r.status === 429 || r.status === 503) && tries < 4) { await wait(1500 * (tries + 1)); return call(m, body, tries + 1, pub); }
  if (!r.ok) { let t = ''; if (r.status === 400) { try { const j = await r.json(); t = ' ' + String(j.message || j.code || '').slice(0, 60); } catch (e) {} } throw new Error(m.split('/').pop() + ' ' + r.status + t); }
  return r.json();
};
// ---- preços ----
const norm = n => String(n || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[.'’`]/g, '').replace(/-/g, ' ').replace(/\b(jr|sr|ii|iii|iv)\b/g, '').replace(/\s+/g, ' ').trim();
// todos os jogadores do Top Shot (nome → id da NBA), guardados neste aparelho uma semana
async function tsPlayers() {
  try { const c = JSON.parse(localStorage.getItem('fb-tsp') || 'null'); if (c && Date.now() - c.at < 7 * 864e5 && Object.keys(c.m).length > 200) return c.m; } catch (e) {}
  let r = null;
  for (const body of [{ product: 'nba' }, {}]) { try { r = await call('PlayerService/GetAllPlayers', body); break; } catch (e) {} }
  if (!r) throw new Error('não li a lista de jogadores');
  const m = {}, seen = new Set();
  const walk = (o, d) => {
    if (!o || typeof o !== 'object' || d > 6 || seen.has(o)) return; seen.add(o);
    if (Array.isArray(o)) { o.forEach(x => walk(x, d + 1)); return; }
    const id = o.playerId || o.nbaId || o.id, nm = o.fullName || o.FullName || o.playerName || o.name || ((o.firstName || o.FirstName) && [o.firstName || o.FirstName, o.lastName || o.LastName].join(' '));
    if (id && /^\d{3,9}$/.test(String(id)) && typeof nm === 'string' && nm.trim()) m[norm(nm)] = String(id);
    Object.values(o).forEach(v => { if (v && typeof v === 'object') walk(v, d + 1); });
  };
  walk(r, 0);
  if (Object.keys(m).length < 50) throw new Error('lista de jogadores vazia');
  try { localStorage.setItem('fb-tsp', JSON.stringify({ at: Date.now(), m })); } catch (e) {}
  return m;
}
// nome do site → id da NBA: nome igual, ou o mesmo apelido com a mesma inicial (só se não houver dúvida)
function matcher(m) {
  const byLast = {};
  Object.entries(m).forEach(([n, id]) => { const w = n.split(' '); if (w.length < 2) return; const k = w.slice(1).join(' ') + '|' + w[0][0]; (byLast[k] = byLast[k] || []).push(id); });
  return name => { const n = norm(name); if (m[n]) return m[n]; const w = n.split(' '); if (w.length < 2) return null; const L = byLast[w.slice(1).join(' ') + '|' + w[0][0]]; return L && L.length === 1 ? L[0] : null; };
}
// [Common/Fandom, Rare, Legendary/Ultimate]: o Moment mais barato à venda de cada um (em cêntimos; null = nenhum à venda)
// e a oferta mais alta por essa mesma edição (o que se recebe ao revendê-lo já: dá o custo real de o comprar para a run)
const PX_TIERS = [['COMMON', 'FANDOM'], ['RARE'], ['LEGENDARY', 'ULTIMATE']];
let edOwner = false, oneTier = false;
async function cheapest(nba, tiers) {
  if (oneTier) tiers = tiers.slice(0, 1);
  const body = { product: 'nba', tier: tiers, hasListings: true, sortByOption: 'LOW_ASK', sortByDirection: 'ASC', limit: '1', offset: '0', playerId: [nba] };
  if (edOwner && job.accs[0]) body.ownerAddress = String(job.accs[0].a).replace(/^0x/, '');
  let r;
  try { r = await call('EditionService/SearchEditions', body); }
  catch (e) {
    if (!edOwner && job.accs[0]) { edOwner = true; return cheapest(nba, tiers); }
    if (tiers.length > 1) { oneTier = true; return cheapest(nba, tiers.slice(0, 1)); }
    throw e;
  }
  const e = (r.editions || [])[0], ask = e && e.lowAskCents != null && +e.lowAskCents > 0 ? +e.lowAskCents : null;
  const off = ask && +e.highestOfferCents > 0 ? +e.highestOfferCents : null;
  return [ask, off && off < ask ? off : null]; // uma oferta igual ou acima do preço não é a dessa edição: fica de fora
}
async function prices(pl) {
  say('A ler a lista de jogadores do Top Shot…');
  const find = matcher(await tsPlayers()), px = { at: new Date().toISOString(), p: {}, miss: [] }, todo = [];
  pl.forEach(([id, name]) => { const n = find(name); if (n) todo.push([id, n]); else px.miss.push(id); });
  let done = 0, fails = 0;
  const work = async () => {
    for (let x; (x = todo.shift());) {
      const row = [], off = [];
      for (const t of PX_TIERS) { try { const c = await cheapest(x[1], t); row.push(c[0]); off.push(c[1]); } catch (e) { row.push(undefined); off.push(null); fails++; } }
      // [3 preços, 3 ofertas]: quem ainda tem o site antigo lê só os 3 primeiros
      if (row.some(v => v !== undefined)) px.p[x[0]] = row.map(v => v === undefined ? null : v).concat(off);
      // pelos usos (escalão + ASP): a mais barata à venda com pelo menos 1, 2, 3 e 4 usos (p. ex. um Rare de ASP > 50 $ dá 3;
      // um Common de ASP > 10 $ dá 2)
      try { const es = await editionsOf(x[1]), u = [null, null, null, null];
        es.forEach(e => { const a = askOf(e); if (!a) return; const n = usesOfEd(e.tier, e.averageSalePriceCents != null ? +e.averageSalePriceCents : null);
          for (let k = 1; k <= 4; k++) if (n >= k && (u[k - 1] == null || a < u[k - 1])) u[k - 1] = a; });
        if (u.some(v => v != null)) (px.u = px.u || {})[x[0]] = u; } catch (e) { /* fica só pelo escalão */ }
      done++; if (done % 5 === 0) say('A ler os preços… ' + done + ' de ' + (done + todo.length) + ' jogadores');
      if (fails > 30 && Object.keys(px.p).length < 3) throw new Error('o mercado não respondeu');
    }
  };
  await Promise.all([1, 2, 3, 4, 5, 6, 7, 8].map(work));
  if (fails) px.fails = fails;
  return px;
}
// ---- raridade e ASP de cada carta do grupo ----
// O site manda, por jogador, os sets das cartas que o grupo tem (job.cs = [[id, nome, [sets]]]). Aqui pedem-se as edições
// desse jogador e ficam as desses sets: [set, paralelo, escalão, ASP em cêntimos, tiragem, série, setID e playID da Flow,
// data da jogada]
// nome do set sem o número da série no fim (na blockchain "Base Set6", no site "Base Set")
const setBase = n => norm(n).replace(/\s*\d+$/, '');
// data (2026-04-19) a partir do que vier: texto ISO, "Apr 19, 2026" ou segundos
const isoDay = v => { if (v == null || v === '') return null; const t = /^\d{9,11}$/.test(String(v)) ? +v * 1000 : /^\d{12,14}$/.test(String(v)) ? +v : Date.parse(String(v).replace(' +0000 UTC', 'Z').replace(' ', 'T')) || Date.parse(String(v)); return isFinite(t) && t > 0 ? new Date(t).toISOString().slice(0, 10) : null; };
const ED_TIERS = ['COMMON', 'FANDOM', 'RARE', 'LEGENDARY', 'ULTIMATE'];
// a mais barata à venda de uma edição, em cêntimos (o campo pode vir em cêntimos, em dólares ou num objeto)
function askOf(e) {
  const val = (k, v) => { if (v == null || v === '') return null; if (typeof v === 'object') { const c = v.cents != null ? +v.cents : v.amountCents != null ? +v.amountCents : null; if (c > 0) return Math.round(c); const d = +(v.amount != null ? v.amount : v.value); return d > 0 ? Math.round(d * 100) : null; } const n = +v; return n > 0 ? (/cent/i.test(k) ? Math.round(n) : Math.round(n * 100)) : null; };
  const rx = /^(low(est)?.?ask|min.?ask|floor.?price)(.?cents)?$/i;
  for (const [k, v] of Object.entries(e || {})) if (rx.test(k)) { const x = val(k, v); if (x) return x; }
  for (const o of Object.values(e || {})) if (o && typeof o === 'object' && !Array.isArray(o)) for (const [k, v] of Object.entries(o)) if (rx.test(k)) { const x = val(k, v); if (x) return x; }
  return null;
}
// usos por run de uma edição (regras do grupo): mínimo do escalão (Common/Fandom 1, Rare 2, Legendary 4, Ultimate ∞)
// e o ASP só sobe (≤ 10 $ 1, ≤ 50 $ 2, ≤ 300 $ 3, ≤ 1000 $ 4, mais ∞; 0 não conta)
const usesOfEd = (tier, asp) => { const t = String(tier || '').toUpperCase(), f = /ULTIMATE/.test(t) ? 99 : /LEGENDARY/.test(t) ? 4 : /RARE/.test(t) ? 2 : 1, a = +asp || 0, b = a <= 0 ? 0 : a <= 1000 ? 1 : a <= 5000 ? 2 : a <= 30000 ? 3 : a <= 100000 ? 4 : 99; return Math.max(f, b); };
let edLimit = '100', edMode = 0; // 0: sem escalão · 1: todos os escalões juntos · 2: um escalão de cada vez
const pick = (o, rx, d = 0) => { if (!o || typeof o !== 'object' || d > 2) return null; for (const [k, v] of Object.entries(o)) { if (rx.test(k) && v != null && typeof v !== 'object' && String(v) !== '') return v; } for (const v of Object.values(o)) { if (v && typeof v === 'object' && !Array.isArray(v)) { const r = pick(v, rx, d + 1); if (r != null) return r; } } return null; };
async function editionsOf(nba) {
  const all = [];
  const page = async (tier, off) => { const body = { product: 'nba', playerId: [nba], limit: edLimit, offset: String(off) }; if (tier) body.tier = tier; return (await call('EditionService/SearchEditions', body)).editions || []; };
  const run = async tier => { for (let off = 0, k = 0; k < 8; k++) { const es = await page(tier, off); all.push(...es); if (es.length < +edLimit) break; off += es.length; } };
  for (;;) {
    try {
      if (edMode === 0) await run(null); else if (edMode === 1) await run(ED_TIERS); else for (const t of ED_TIERS) await run([t]);
      return all;
    } catch (e) {
      all.length = 0;
      if (edLimit === '100') { edLimit = '50'; continue; }
      if (edMode < 2) { edMode++; continue; }
      throw e;
    }
  }
}
async function editions(cs) {
  const find = matcher(await tsPlayers()), ed = { at: new Date().toISOString(), p: {}, miss: [] }, todo = [];
  cs.forEach(([id, name, sets]) => { const n = find(name); if (n) todo.push([id, n, new Set((sets || []).map(setBase))]); else ed.miss.push(id); });
  let done = 0, fails = 0;
  const work = async () => {
    for (let x; (x = todo.shift());) {
      try {
        const es = await editionsOf(x[1]);
        if (!ed.keys && es[0]) ed.keys = Object.keys(es[0]).concat(Object.keys(es[0].set || {}).map(k => 'set.' + k)).slice(0, 60);
        if (!ed.askKeys) { const e0 = es.find(e => Object.keys(e).some(k => /ask|price|listing/i.test(k))); if (e0) ed.askKeys = Object.entries(e0).filter(([k]) => /ask|price|listing/i.test(k)).map(([k, v]) => k + '=' + (v && typeof v === 'object' ? JSON.stringify(v).slice(0, 60) : String(v).slice(0, 20))).slice(0, 12); }
        const rows = [], mk = {};
        es.forEach(e => {
          const set = (e.set && (e.set.name || e.set.setName)) || e.setName || '';
          const par = e.parallel && typeof e.parallel === 'object' ? (e.parallel.name || e.parallel.label || '') : (e.parallel || e.parallelName || '');
          const asp = e.averageSalePriceCents != null ? +e.averageSalePriceCents : null, ask = askOf(e);
          if (ask) ed.nAsk = (ed.nAsk || 0) + 1;
          // mercado: a mais barata à venda de cada raridade (e número de usos), de qualquer set
          if (ask) { const u = usesOfEd(e.tier, asp), k = String(e.tier || '') + '|' + u; if (!mk[k] || ask < mk[k][1]) mk[k] = [u, ask, String(e.tier || ''), asp, set, String(par || ''), pick(e, /flow.?set.?id|set.?flow.?id/i), pick(e, /flow.?play.?id|play.?flow.?id/i)]; }
          if (!x[2].has(setBase(set))) return;
          rows.push([set, String(par || ''), String(e.tier || ''), asp, e.maxMintSize != null ? +e.maxMintSize : null, pick(e.set, /series(number)?$|^flowSeries/i), pick(e, /flow.?set.?id|set.?flow.?id/i), pick(e, /flow.?play.?id|play.?flow.?id/i), isoDay(pick(e, /date.?of.?moment|moment.?date|play.?date|game.?date/i)), ask,
            // emblemas da edição (Rookie Year, Rookie of the Year, Top Shot Debut…): os dias do Pro com emblema precisam deles
            (Array.isArray(e.badges) ? e.badges : []).map(b => b && (b.slug || b.slugV2)).filter(Boolean),
            // a oferta mais alta pela edição (vende-se já, sem esperar por um comprador)
            +e.highestOfferCents > 0 ? +e.highestOfferCents : null]);
        });
        ed.p[x[0]] = rows;
        const mkl = Object.values(mk).sort((a, b) => a[0] - b[0]); if (mkl.length) (ed.mk = ed.mk || {})[x[0]] = mkl;
      } catch (e) { fails++; }
      done++; if (done % 5 === 0) say('A ler a raridade e o ASP das cartas… ' + done + ' de ' + (done + todo.length) + ' jogadores');
      if (fails > 30 && Object.keys(ed.p).length < 3) throw new Error('as edições não responderam');
    }
  };
  await Promise.all([1, 2, 3, 4, 5, 6, 7, 8].map(work));
  if (fails) ed.fails = fails;
  return ed;
}
// ---- Pro: para cada jogador, a carta mais barata à venda de cada família de sets do Pro (e de qualquer set) ----
// job.pro = [[id, nome]]; devolve p[id] = {mgle|holo|debut|any: [preço em cêntimos, escalão, set, ASP]}
// e, com job.prd = [[data, {sets: [[id, nome, [escalões]]], badges: [slug], all}]] (as regras dos dias do Pro que
// faltam), p[id]['d' + data] = a carta mais barata que conta nesse dia (set certo, com o escalão, ou o emblema)
const PRO_FAM = [['mgle', /metallic gold/i], ['holo', /holo|top shot 50|cosmic/i], ['debut', /debut/i]];
const proFits = (e, q) => {
  const tier = String(e.tier || '').replace(/^MOMENT_TIER_/, '').toUpperCase(), sid = String(e.setId || (e.set && e.set.id) || '');
  const bs = (Array.isArray(e.badges) ? e.badges : []).map(b => b && (b.slug || b.slugV2)).filter(Boolean);
  const setOk = !(q.sets || []).length || q.sets.some(z => String(z[0]) === sid && (!(z[2] || []).length || z[2].map(t => String(t).toUpperCase()).includes(tier)));
  const bOk = !(q.badges || []).length || (q.all ? q.badges.every(x => bs.includes(x)) : q.badges.some(x => bs.includes(x)));
  return setOk && bOk;
};
async function proMarket(pl, rules) {
  const find = matcher(await tsPlayers()), out = { at: new Date().toISOString(), p: {}, miss: [] }, todo = [];
  pl.forEach(([id, name]) => { const n = find(name); if (n) todo.push([id, n]); else out.miss.push(id); });
  let done = 0, fails = 0;
  const work = async () => {
    for (let x; (x = todo.shift());) {
      try {
        const es = await editionsOf(x[1]), r = {};
        es.forEach(e => {
          const ask = askOf(e); if (!ask) return;
          const set = (e.set && (e.set.name || e.set.setName)) || e.setName || '', asp = e.averageSalePriceCents != null ? +e.averageSalePriceCents : null;
          const row = [ask, String(e.tier || '').replace(/^MOMENT_TIER_/, ''), set, asp];
          if (!r.any || ask < r.any[0]) r.any = row;
          PRO_FAM.forEach(([k, rx]) => { if (rx.test(set) && (!r[k] || ask < r[k][0])) r[k] = row; });
          (rules || []).forEach(([d, q]) => { const k = 'd' + d; if (q && proFits(e, q) && (!r[k] || ask < r[k][0])) r[k] = row; });
        });
        if (Object.keys(r).length) out.p[x[0]] = r;
      } catch (e) { fails++; }
      done++; if (done % 5 === 0) say('A ler os preços do Pro… ' + done + ' de ' + (done + todo.length) + ' jogadores');
      if (fails > 30 && Object.keys(out.p).length < 3) throw new Error('as edições não responderam');
    }
  };
  await Promise.all([1, 2, 3, 4, 5, 6, 7, 8].map(work));
  if (fails) out.fails = fails;
  out.days = (rules || []).map(r => r[0]); // dias com preço certo (pela regra do dia)
  return out;
}
// ---- picks do dia (PredictionService): os jogos abertos, a % do pessoal em cada opção e o limite de pontos ----
async function picks(addr) {
  const r = await call('PredictionService/ListPredictionEvents', { product: 'nba' });
  const ev = (r.events || []).filter(e => e.status === 'open').map(e => { const m = e.metadata || {};
    return { id: e.eventId, t: e.pickType, d: e.description, lock: e.lockTime, max: +e.maxPoints || 0, x: +e.multiplier || 2, risk: !!e.stakeAtRisk, n: +e.totalEntries || 0,
      home: (m.home_team || {}).alias || null, away: (m.away_team || {}).alias || null, hid: (m.home_team || {}).reference || null,
      o: (e.options || []).map(o => { const md = o.metadata || {}; return [o.label, +o.pickPercentage || 0, md.id || null, md.side || null, md.threshold != null ? +md.threshold : null, md.stat_key || null]; }) }; });
  const out = { at: new Date().toISOString(), ev };
  try { const u = await call('PredictionService/GetUserPredictionSummary', { product: 'nba', userFlowAddress: String(addr || '').replace(/^0x/, '') }); out.cap = +u.dailyActivePointsCap || null; out.free = !!u.freePicks; } catch (e) {}
  return out;
}
// a run mais recente de um tipo: das ativas, a mais nova pela data no id; e, se houver, uma ainda mais nova pelo id
// (prefixo + AAAA-MM-DD) nos últimos dias (a lista das ativas pode ainda trazer a run que acabou, ou não vir)
const runDay = id => (String(id || '').match(/(\d{4}-\d{2}-\d{2})/) || [])[1] || '';
async function latestRun(runs, test, prefix, back) {
  let run = runs.filter(test).sort((a, b) => runDay(b.id).localeCompare(runDay(a.id)))[0] || null;
  for (let k = 1; k >= -back; k--) {
    const day = new Date(Date.now() + k * 864e5).toISOString().slice(0, 10);
    if (run && runDay(run.id) >= day) break;
    try { const res = await call('GameEngineService/SearchContests', { product: 'nba', runId: prefix + day }); if ((res.contests || []).length) { run = { id: prefix + day, name: null }; break; } } catch (err) {}
  }
  return run;
}
// ---- Historic: lendas e Roster Points dos dias abertos, resultados simulados (e os 40 primeiros) dos dias fechados ----
const H_KEYS = ['points', 'rebounds', 'assists', 'steals', 'blocks', 'turnovers', 'three_points_made', 'double_double', 'triple_double', 'field_goals_made', 'field_goals_att', 'offensive_rebounds'];
// ---- packs (pedido do João, 30 nov): todos os packs do Top Shot (loja e mercado), o que falta sair e o que vale ----
// DistributionService (notas/topshot-api.md, sonda de 18 nov). Valor esperado de um pack = soma, por posição no pack,
// do low ask médio do que ainda pode sair nessa posição (cada Moment pesa pelo que falta dele). Para o site vão só
// números públicos (preços, quantidades, nomes, a imagem do pack): nada da sessão.
// a melhor oferta por um Moment, se a resposta a trouxer (os nomes dos campos não são certos)
const offerOf = o => { for (const k of ['highestOffer', 'highOffer', 'topOffer', 'bestOffer', 'highestBid']) { const c = cents(o, k); if (c > 0) return c; } return null; };
const cents = (o, k) => { // dinheiro de um campo: ...Cents em cêntimos; sem "Cents", em dólares (número ou texto)
  if (!o) return null; const c = o[k + 'Cents']; if (c != null && c !== '' && isFinite(+c)) return Math.round(+c);
  const v = o[k]; if (v == null || v === '') return null; if (typeof v === 'object') return cents(v, 'value') ?? cents(v, 'amount');
  return isFinite(+v) ? Math.round(+v * 100) : null; };
const imgOf = o => { // a 1.ª imagem que o objeto do pack traga (os nomes dos campos não são certos)
  const seen = new Set(); let out = null;
  const walk = (x, d) => { if (out || !x || d > 4 || seen.has(x)) return; if (typeof x === 'string') { if (/^https:\/\/[^\s"']+\.(png|jpe?g|webp|gif)(\?|$)/i.test(x)) out = x; return; } if (typeof x !== 'object') return; seen.add(x);
    const ks = Object.keys(x).sort((a, b) => (/image|asset|art/i.test(b) ? 1 : 0) - (/image|asset|art/i.test(a) ? 1 : 0)); for (const k of ks) walk(x[k], d + 1); };
  walk(o, 0); return out; };
async function readPacks(test) {
  // diagnóstico de cada pedido dos detalhes (quantos deram, o 1.º erro e os campos da 1.ª resposta): a API dos
  // detalhes ainda não está confirmada; com test só se leem os detalhes de 12 packs (para ver depressa se dá)
  const diag = {}, note = (k, ok, v) => { const g = diag[k] = diag[k] || { ok: 0, fail: 0 }; if (ok) { g.ok++; if (!g.keys && v && typeof v === 'object') g.keys = Object.keys(v).slice(0, 12).join(','); } else { g.fail++; if (!g.err) g.err = String((v && v.message) || v).slice(0, 80); } };
  const forms = id => [{ product: 'nba', distributionId: id }, { distributionId: id }, { product: 'nba', id }, { id }, { product: 'nba', distributionIds: [id] }];
  const good = {};
  const viaSite = async (m, body) => {
    const r = await fetch('/api/atlas/atlas.v1.' + m, { method: 'POST', credentials: 'include', headers: { 'content-type': 'application/json', 'connect-protocol-version': '1' }, body: JSON.stringify(body) });
    if (!r.ok) { let t = ''; try { const j = await r.json(); t = ' ' + String(j.message || j.code || '').slice(0, 60); } catch (e) {} throw new Error(m.split('/').pop() + ' ' + r.status + ' (site)' + t); }
    return r.json();
  };
  const dc = async (k, m, body) => {
    const id = body.distributionId, extra = Object.assign({}, body); delete extra.distributionId;
    const L = good[k] != null ? [good[k]] : forms(id).map((_, i) => i);
    let last = null;
    for (const i of L) {
      try { const bd = Object.assign({}, forms(id)[i], extra); let r; try { r = await viaSite(m, bd); } catch (e1) { if (/ 401| 403| 404/.test(String(e1.message))) r = await call(m, bd); else throw e1; } if (good[k] == null) { good[k] = i; (diag[k] = diag[k] || { ok: 0, fail: 0 }).form = Object.keys(forms(id)[i]).join('+'); } note(k, true, r); return r; }
      catch (err) { last = err; if (!/ 400/.test(String(err.message))) break; }
    }
    note(k, false, last); return null;
  };
  say('A ler os packs…');
  const by = new Map(), add = list => (list || []).forEach(d => { if (d && d.id && !by.has(d.id)) by.set(d.id, d); });
  // à venda no mercado (os mais recentes primeiro) e os da loja que estão a decorrer
  for (let off = 0; off < 6000; off += 24) { // todos os que têm packs à venda (até 250 páginas)
    let r = null; try { r = await call('DistributionService/SearchDistributions', { product: 'nba', hasPackListings: true, sortByOption: 'START_TIME', sortByDirection: 'DESC', limit: '24', offset: String(off) }); } catch (err) { if (!off) throw err; break; }
    const L = (r && r.distributions) || []; add(L); say('A procurar os packs… ' + by.size); if (L.length < 24) break;
  }
  try { const now = new Date().toISOString(); add(((await call('DistributionService/GetDistributions', { product: 'nba', isEnabled: true, byStartDateBefore: now, byEndDateAfter: now, byHasBuyback: false, limit: '200', includeFeaturedEditions: true })) || {}).distributions); } catch (err) {}
  // todos (cada pack são 3 pedidos): primeiro os da loja a decorrer, depois os do mercado com mais à venda
  const all = [...by.values()], open = d => Date.parse(d.endTime || 0) > Date.now() && Date.parse(d.startTime || 0) < Date.now();
  all.sort((a, b) => (open(b) - open(a)) || ((+b.packNumListed || 0) - (+a.packNumListed || 0)));
  const list = [];
  const sel = test ? all.slice(0, 12) : all;
  await pool(sel, async (d, i) => {
    say('A ler os packs… ' + (i + 1) + ' de ' + sel.length);
    const id = d.id, x = { id, t: d.title || '', img: imgOf(d), tier: d.tier || null, st: d.startTime || null, en: d.endTime || null, n: +d.numberOfPackSlots || null,
      price: cents(d, 'price'), la: cents(d, 'packLowAsk'), asp: cents(d, 'packAverageSalePrice'), last: cents(d, 'packLastPurchasePrice'), listed: +d.packNumListed || 0,
      tot: +d.totalPackCount || null, avail: d.availableSupply != null ? +d.availableSupply : null };
    try { const c = await dc('resumo', 'DistributionService/GetDistributionContentSummary', { distributionId: id }); if (!c) throw 0; const cc = c.summary || c.contentSummary || c; x.left = cc.unopenedCount != null ? +cc.unopenedCount : null; if (cc.totalPackCount != null) x.tot = +cc.totalPackCount; x.byT = cc.remainingByTier || null; x.byT0 = cc.originalCountsByTier || null; } catch (err) {}
    // low ask e ASP de cada Moment do pack (só os que ainda faltam sair)
    const ed = new Map();
    try { const r = await dc('edições', 'DistributionService/GetDistributionEditions', { distributionId: id, hideOpened: false }); ((r && r.editions) || []).forEach(e => { const k = e.editionId || (e.edition && e.edition.id); if (!diag.edKeys) diag.edKeys = Object.keys(e).slice(0, 30).join(','); if (k) ed.set(k, { la: cents(e, 'lowAsk'), asp: cents(e, 'averageSalePrice'), of: offerOf(e), rem: e.remainingCount != null ? +e.remainingCount : null, tot: e.originalCount != null ? +e.originalCount : null }); }); } catch (err) {}
    try {
      const o0 = await dc('odds', 'DistributionService/GetDistributionPackOdds', { distributionId: id }); if (!o0) throw new Error('sem odds'); const o = o0.odds || o0.packOdds || o0;
      let ev = 0, okSlots = 0, noR = 1, noL = 1, nOf = 0, nAsp = 0; const top = new Map();
      // o valor de cada Moment: a melhor oferta (o que se recebe já, se houver), senão o preço médio de venda (ASP), e o
      // low ask só quando não há mais nada (há low asks de $99 999 que não querem dizer nada); nunca acima do low ask
      const valOf = (m, la) => { const c = [m.of, m.asp].find(z => z > 0); if (c != null) return la > 0 ? Math.min(c, la) : c; return la; };
      const rk = t => (/ULTIMATE/i.test(t) ? 4 : /LEGENDARY/i.test(t) ? 3 : /RARE/i.test(t) ? 2 : 1);
      for (const sl of (o && o.slots) || []) {
        let w = 0, v = 0, wa = 0, wr = 0, wl = 0;
        for (const e of sl.editions || []) {
          if (!diag.oddsKeys) diag.oddsKeys = Object.keys(e).slice(0, 30).join(',');
          const r = e.remainingCount != null ? +e.remainingCount : +e.count || 0, m = Object.assign({ of: offerOf(e) }, ed.get(e.editionId) || {}), la = m.la ?? cents(e, 'lowAsk'), val = valOf(m, la);
          if (r > 0 && val != null) { w += r; v += r * val; if (m.of > 0) nOf++; else if (m.asp > 0) nAsp++; }
          if (r > 0) { const k2 = rk(e.tier || ''); wa += r; if (k2 >= 2) wr += r; if (k2 >= 3) wl += r; }
          const k = e.editionId; if (k && val != null && !top.has(k)) top.set(k, [e.playerName || '', e.setName || '', e.tier || '', la, m.asp ?? null, m.tot ?? (+e.count || null), m.rem ?? (e.remainingCount != null ? +e.remainingCount : null), e.oneInX != null ? +e.oneInX : null, m.of ?? null, val]);
        }
        if (w > 0) { ev += v / w; okSlots++; }
        if (wa > 0) { noR *= 1 - wr / wa; noL *= 1 - wl / wa; }
      }
      if (okSlots) x.ev = Math.round(ev);
      x.evBy = nOf ? 'ofertas' : nAsp ? 'vendas' : 'low ask';
      // a hipótese de sair pelo menos um Rare (ou melhor) e um Legendary (ou melhor) num pack, pelo que ainda falta sair
      x.pR = +(1 - noR).toFixed(4); x.pL = +(1 - noL).toFixed(4);
      x.evSlots = okSlots; x.slots = ((o && o.slots) || []).length;
      // os melhores jogadores do pack: os 5 que valem mais (com o low ask, o ASP, a oferta, quantos havia e quantos faltam)
      x.top = [...top.values()].filter(z => z[6] !== 0).sort((a, b) => b[9] - a[9]).slice(0, 5); // só os que ainda podem sair
      if (o && o.remainingPackCount != null) x.left = +o.remainingPackCount;
    } catch (err) { x.err = String(err.message || err).slice(0, 60); }
    list.push(x);
  });
  return { v: 1, at: new Date().toISOString(), n: all.length, list, diag, test: !!test };
}
// (17 dez) os mais usados («Most Used Players»: GetContestStats) dos dias a ±36 h: % de lineups com cada jogador.
// Vai com a classificação («Dia a dia») ou sozinho («Mais usados», rápido: só a run do Classic e estes pedidos)
async function readUse(out, csAll) {
  try {
    if (!csAll) {
      let runs = []; try { runs = (await call('GameEngineService/ListActiveRuns', { product: 'nba' })).runs || []; } catch (err) {}
      const run = runs.find(r => r.mode === 'RUN_MODE_CLASSIC' && !/historic|pro/i.test(r.id + ' ' + (r.name || ''))) || (job.tsRun ? { id: job.tsRun } : null);
      if (!run) throw new Error('não encontrei a run do Classic');
      csAll = (await call('GameEngineService/SearchContests', { product: 'nba', runId: run.id })).contests || [];
    }
    const near = csAll.filter(c => c.locksAt && Math.abs(Date.parse(c.locksAt) - Date.now()) < 36 * 3600e3);
    out.use = { at: new Date().toISOString(), days: [] };
    // o site liga os jogadores pelo nome (como nos lineups): id da NBA → nome
    const nmOf = {}; if (near.length) try { Object.entries(await tsPlayers()).forEach(([n, id]) => { if (!nmOf[id]) nmOf[id] = n; }); } catch (err) {}
    for (const c of near) {
      say('A ler os mais usados…');
      const st = await call('GameEngineService/GetContestStats', { contestId: c.id }), p = {};
      (st.playerUsage || []).forEach(u => { if (+u.lineupPct >= 0.3 && nmOf[String(u.playerId)]) p[nmOf[String(u.playerId)]] = Math.round(+u.lineupPct * 10) / 10; });
      out.use.days.push({ date: (String(c.id).match(/(\d{4}-\d{2}-\d{2})$/) || [])[1] || etDay(c.locksAt), id: c.id, n: +st.submissions || 0, p });
    }
  } catch (err) { out.useErr = String(err.message || err).slice(0, 60); }
}
async function readHist(withPx, oldRun) {
  say('A ler o Historic…');
  let runs = [], run = null;
  // (11 dez) uma run do Historic que já acabou, pedida pelo site (job.hOld): os lugares do grupo em cada dia dela
  if (oldRun) run = { id: oldRun.id, name: oldRun.name || null };
  else {
  try { runs = (await call('GameEngineService/ListActiveRuns', { product: 'nba' })).runs || []; } catch (err) {}
  // a run do Historic mais recente (das ativas ou pelo id run-fb-historic-AAAA-MM-DD); se não houver nenhuma, a que o site já conhece
  run = await latestRun(runs, r => /historic/i.test(r.id + ' ' + (r.name || '')) || r.league === 'simulation', 'run-fb-historic-', 14);
  if (!run && job.hRun) run = { id: job.hRun, name: null };
  }
  if (!run) throw new Error('não encontrei a run do Historic');
  let cs = [], page = null;
  for (let i = 0; i < 5; i++) { const x = await call('GameEngineService/SearchContests', Object.assign({ product: 'nba', runId: run.id }, page ? { pageToken: page } : {})); cs = cs.concat(x.contests || []); page = x.nextPageToken; if (!page) break; }
  cs.sort((a, b) => String(a.locksAt).localeCompare(String(b.locksAt)));
  const now = Date.now(), out = { v: 1, at: new Date().toISOString(), run: { id: run.id, name: run.name || null }, keys: H_KEYS, days: [] };
  for (const c of cs) {
    const d = { id: c.id, locks: c.locksAt, open: Date.parse(c.locksAt) > now };
    // (18 dez) dias fechados que o site já tem completos: não se leem outra vez (o site junta-os com os que já tinha)
    if (!d.open && !oldRun && (job.hKnown || []).includes(c.id)) { d.skip = 1; out.days.push(d); continue; }
    say('A ler o Historic… dia ' + String(c.id).split('-').pop());
    let ce = null;
    try { const g = (await call('GameEngineService/GetContest', { contestId: c.id })).contest || {}; ce = g.callerEntry || null; d.games = (g.slateGames || []).map(x => [x.gameId, x.homeTeamId, x.awayTeamId, x.scheduledAt]); if (!out.rubric) { out.rubric = (g.scoringRubric || {}).entries || null; out.budget = g.rosterBudget || null; } d.bands = ((g.reward || {}).bands || []).map(b => [+b.rankLow, +b.rankHigh, +b.amount]); d.entries = +g.totalEntries || null; } catch (e) { d.err = String(e.message).slice(0, 60); }
    if (d.open && oldRun) { out.days.push(d); continue; }
    if (d.open) { try { const sl = await call('GameEngineService/GetPlayerSlots', { contestId: c.id }); d.players = (sl.players || []).map(p => [p.playerId, p.playerName, p.teamId, +p.rosterPoints, (p.ownedMomentFlowIds || []).length, Math.round((+p.ownershipPct || 0) * 10) / 10]); } catch (e) { d.err = String(e.message).slice(0, 60); } }
    else {
      try { const bx = await call('GameEngineService/GetGameBoxScores', { contestId: c.id }); d.lines = []; (bx.games || []).forEach(G => (G.lines || []).forEach(l => { const st = l.stats || {}; if (Object.keys(st).length) d.lines.push([l.playerId, l.playerName, l.teamId].concat(H_KEYS.map(k => +st[k] || 0))); })); } catch (e) { d.err = String(e.message).slice(0, 60); }
      try { const sl = await call('GameEngineService/GetPlayerSlots', { contestId: c.id }); d.rp = (sl.players || []).map(p => [p.playerId, +p.rosterPoints, Math.round((+p.ownershipPct || 0) * 10) / 10]); } catch (e) {}
      try { const st = await call('GameEngineService/GetContestStandings', { contestId: c.id, limit: 40 }); d.top = (st.rows || []).map(r => +r.score); } catch (e) {}
      // o lugar, os pontos e o lineup de cada conta do grupo nesse dia (como no Classic: 1 pedido para o lugar e outro
      // para a linha dela na classificação)
      for (const a of (job && job.accs) || []) {
        const ak = String(a.a).replace(/^0x/, '').toLowerCase();
        try {
          const r = await call('LeaderboardService/GetSubjectRank', { leaderboardId: c.leaderboardId || ('contest:' + c.id), subjectId: ak });
          if (!r.found) { (d.no = d.no || []).push(ak); continue; }
          const e = r.entry || {}, x = (d.mine = d.mine || {})[ak] = { rank: +e.rank, score: e.displayScore != null ? +e.displayScore : +e.score };
          const cur = btoa(JSON.stringify({ s: +e.score, t: +e.tiebreakerScore + 1, a: 0, u: '' })).replace(/=+$/, '');
          // (17 dez) no Historic há muitos empates (equipas iguais = mesmos pontos e desempate): com 2 linhas a conta
          // ficava muitas vezes de fora («lineup por ler»). Agora 100 linhas e segue o marcador até a encontrar (até 5×)
          let row = null, cu = cur;
          for (let pg = 0; pg < 5 && !row && cu; pg++) {
            const st = await call('GameEngineService/GetContestStandings', { contestId: c.id, limit: 100, cursor: cu });
            row = (st.rows || []).find(z => String(z.flowAddress || '').toLowerCase() === ak) || null;
            const rs = st.rows || [];
            cu = st.hasMore && st.nextCursor && rs.length && rs.every(z => +z.score === +e.score) ? st.nextCursor : null;
          }
          if (row) { x.lu = (row.lineup || []).slice().sort((p, q) => +p.slotIndex - +q.slotIndex).filter(z => z.playerId).map(z => String(z.playerId)); if (row.score != null) x.score = +row.score; }
        } catch (e) { d.mineErr = d.mineErr || String(e.message || e).slice(0, 60); }
      }
      // reserva: o lineup de quem está a ler (vem com o dia); fica pela conta dele se o endereço vier, senão como "_me"
      if (ce && typeof ce === 'object') {
        try {
          d.ceKeys = Object.keys(ce).slice(0, 25);
          const ad = String(pick(ce, /flow.?address|^address$/i) || '').replace(/^0x/, '').toLowerCase() || '_me';
          const slots = ce.slots || ce.lineup || [];
          const lu = slots.slice().sort((p, q) => +p.slotIndex - +q.slotIndex).filter(z => z.playerId).map(z => String(z.playerId));
          const rk = +(pick(ce, /^rank$/i) || 0), sc = pick(ce, /^(display.?)?score$/i);
          if ((rk || lu.length) && !((d.mine || {})[ad] && d.mine[ad].rank)) (d.mine = d.mine || {})[ad] = Object.assign({ rank: rk || null, lu }, sc != null ? { score: +sc } : {});
          else if (lu.length && d.mine && d.mine[ad] && !(d.mine[ad].lu || []).length) d.mine[ad].lu = lu; // o lugar veio, o lineup não
        } catch (e) {}
      }
    }
    out.days.push(d);
  }
  // preço das cartas das lendas (a mais barata à venda de cada raridade): ter a carta dá desconto no custo da lenda
  // (Common 5%, Rare 10%, Legendary 15%, Ultimate 20%); só as que custam 45 ou mais, onde o desconto conta
  // só na leitura dos preços (hpx): a do dia a dia fica mais rápida e o site guarda os preços da última
  if (withPx) try {
    const ids = new Set(); out.days.forEach(d => { (d.rp || []).forEach(r => { if (+r[1] >= 45) ids.add(String(r[0])); }); (d.players || []).forEach(r => { if (+r[3] >= 45) ids.add(String(r[0])); }); });
    const todo = [...ids], px = {}; let n = 0;
    const work = async () => { for (let id; (id = todo.shift());) { const row = []; for (const t of [['COMMON', 'FANDOM'], ['RARE'], ['LEGENDARY'], ['ULTIMATE']]) { try { row.push((await cheapest(id, t))[0]); /* só o preço: cheapest dá [preço, oferta] */ } catch (e) { row.push(null); } } if (row.some(v => v)) px[id] = row; if (++n % 5 === 0) say('A ler os preços das lendas… ' + n + ' de ' + ids.size); } };
    await Promise.all([1, 2, 3, 4, 5, 6].map(work));
    out.px = px; out.pxAt = new Date().toISOString();
  } catch (e) { out.pxErr = String(e.message || e).slice(0, 60); }
  return out;
}
let started = false;
async function go() {
  if (started) return; started = true;
  // o que ler (o site manda em job.do): ranks = lugares e dias · picks · px = preços dos jogadores · ed = cartas (ASP).
  // Sem job.do (links antigos): tudo
  const want = new Set(Array.isArray(job.do) && job.do.length ? job.do : ['ranks', 'picks', 'px', 'ed']);
  try {
    const out = { v: 1, sv: 37, do: [...want], at: new Date().toISOString(), accs: [], bands: [], cut: {} };
    // trocas entre contas (A fazer do site): só depois de tocares em "Enviar"; manda cada Moment para a conta indicada
    if (want.has('tr') && Array.isArray(job.tr) && job.tr.length) { out.tr = await sendMoments(job.tr); if (!out.tr) { started = false; return; } }
    // lu = os lineups que cada conta levou em cada dia (vai também pelos lugares, que dão o marcador de cada um)
    if (want.has('ranks') || want.has('lu')) await readRanks(out, want.has('lu'));
    else if (want.has('use')) await readUse(out);
    // a classificação do Pro (só as contas principais jogam o Pro): lugar na run e em cada dia já fechado
    if (want.has('ranks')) { try { out.proranks = await readProRanks(); } catch (err) { out.proRanksErr = String(err.message || err).slice(0, 80); } }
    // a run (dias, objetivos de cada dia e prémios): para criar/completar a run no site se a blockchain falhar
    if (want.has('run')) { try { out.runs = await readRun(); } catch (err) { out.runErr = String(err.message || err).slice(0, 80); } }
    // o Pro (com a run e com os preços do Pro): cada dia, os objetivos e as cartas que contam (sets e escalões, ou emblemas)
    if (want.has('run') || want.has('pro')) { try { out.prorun = await readProRun(); } catch (err) { out.proErr = String(err.message || err).slice(0, 80); } }
    // preços: o mais barato à venda de cada jogador que o site pediu, em cada escalão (como no Marketplace do Top Shot)
    if (want.has('px') && Array.isArray(job.pl) && job.pl.length) { try { out.px = await prices(job.pl); } catch (err) { out.px = { at: new Date().toISOString(), p: {}, err: String(err.message || err).slice(0, 80) }; } }
    // picks do dia (jogos abertos e % do pessoal): servem para o pick do dia na Jornada
    if (want.has('picks')) { try { say('A ler os picks…'); out.picks = await picks(job.accs[0] && job.accs[0].a); } catch (err) { out.picksErr = String(err.message || err).slice(0, 80); } }
    // Historic: lendas de hoje e resultados dos dias que passaram (para sugerir a equipa)
    if (want.has('hist') || want.has('hpx')) { try { out.hist = await readHist(want.has('hpx')); } catch (err) { out.histErr = String(err.message || err).slice(0, 80); } }
    if (want.has('hold') && job.hOld && job.hOld.id) { try { out.histOld = await readHist(false, job.hOld); } catch (err) { out.histErr = String(err.message || err).slice(0, 80); } }
    // packs: os do Top Shot, o que falta sair e o valor esperado
    if (want.has('pk') || want.has('pkt')) { try { out.packs = await readPacks(!want.has('pk')); } catch (err) { out.packsErr = String(err.message || err).slice(0, 80); } }
    // raridade e ASP das cartas que o grupo tem (vai pelo set de cada carta)
    if (want.has('pro') && Array.isArray(job.pro) && job.pro.length) { try { out.pro = await proMarket(job.pro, Array.isArray(job.prd) ? job.prd : []); } catch (err) { out.pro = { at: new Date().toISOString(), p: {}, err: String(err.message || err).slice(0, 80) }; } }
    if (want.has('ed') && Array.isArray(job.cs) && job.cs.length) { try { out.ed = await editions(job.cs); } catch (err) { out.ed = { at: new Date().toISOString(), p: {}, err: String(err.message || err).slice(0, 80) }; } }
    // resultados grandes (ex.: todos os packs) vão comprimidos (gzip) para o endereço de volta não ficar enorme
    let back = (job.back || 'https://joaped.github.io/fastbreak/') + '#fbranks=' + B64.enc(out);
    if (back.length > 60000 && typeof CompressionStream !== 'undefined') {
      try {
        const buf = new Uint8Array(await new Response(new Blob([JSON.stringify(out)]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer());
        let bin = ''; for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
        back = (job.back || 'https://joaped.github.io/fastbreak/') + '#fbranksz=' + btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
      } catch (e) {}
    }
    const luN = (out.days || []).reduce((t, d) => t + Object.values(d.accs || {}).filter(a => a.lu && a.lu.length).length, 0);
    say('Feito: ' + [out.tr ? out.tr.done.length + ' Moments mandados' : '', want.has('ranks') || want.has('lu') ? out.accs.filter(x => x.found).length + ' contas na classificação' : '', want.has('lu') ? luN + ' lineups em ' + (out.days || []).length + ' dias' : '', out.picks ? out.picks.ev.length + ' picks' : out.picksErr ? 'picks: ' + out.picksErr : '', out.px ? 'preços de ' + Object.keys(out.px.p).length + ' jogadores' : '', out.ed ? 'cartas de ' + Object.keys(out.ed.p).length + ' jogadores' : '', out.pro ? 'preços do Pro de ' + Object.keys(out.pro.p).length + ' jogadores' : '', out.runs ? out.runs.map(r => (r.name || r.id) + ': ' + r.days.length + ' dias').join(', ') || 'nenhuma run Classic' : out.runErr ? 'run: ' + out.runErr : '', out.packs ? 'packs: ' + out.packs.list.length : out.packsErr ? 'packs: ' + out.packsErr : '', out.hist ? 'Historic: ' + out.hist.days.filter(d => d.lines && d.lines.length).length + ' dias jogados, ' + ((out.hist.days.find(d => d.players && d.players.length) || {}).players || []).length + ' lendas no próximo dia' : out.histErr ? 'Historic: ' + out.histErr : ''].filter(Boolean).join(', ') + '. A voltar ao site…');
    try { localStorage.removeItem('fb-lugares'); } catch (e) {}
    setTimeout(() => { location.href = back; }, 900);
  } catch (err) { started = false; say('Não deu: ' + String(err.message || err).slice(0, 120) + '. Toca outra vez em <b>Leaderboard</b> para tentar de novo.'); S.tok = null; }
}
// ---- trocas entre contas ----
// O site manda a lista do "A fazer" de uma conta: [{k: chave do A fazer, fid: id do Moment, name, tier, from/to: endereço
// sem 0x, fromL/toL: nome da conta}]. Mostra a lista e só manda quando tocas em "Enviar". Antes de cada um confirma
// que o Moment está mesmo na conta de onde sai (GetNFT); depois manda (NFTService/TransferNfts, o pedido que o Top Shot
// usa quando ofereces um Moment) e espera até ele aparecer na outra conta. Volta ao site com o que foi e o que não foi.
const addrK = a => String(a || '').replace(/^0x/i, '').toLowerCase();
function sendMoments(list) {
  return new Promise(done => {
    const esc = t => String(t == null ? '' : t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const groups = {}; list.forEach(x => { (groups[x.fromL + ' → ' + x.toL] = groups[x.fromL + ' → ' + x.toL] || []).push(x); });
    const BTN = 'margin:8px 8px 0 0;padding:10px 14px;font-weight:700;border-radius:9px;border:0;';
    say('<div><b>' + list.length + ' Moment' + (list.length > 1 ? 's' : '') + ' para mandar</b> (só os desta conta, ' + esc(list[0].fromL) + '):</div>' +
      Object.entries(groups).map(([g, xs]) => '<div style="margin-top:6px;color:#aaa">' + esc(g) + '</div>' + xs.map(x => '<div>· <b>' + esc(x.name) + '</b>' + (x.tier ? ' <span style="color:#f80">' + esc(x.tier) + '</span>' : '') + (x.serial ? ' #' + esc(x.serial) : '') + '</div>').join('')).join('') +
      '<div><button id="fbtrgo" style="' + BTN + 'background:#f80;color:#111">Enviar</button><button id="fbtrno" style="' + BTN + 'background:#333;color:#eee">Cancelar</button></div>');
    box.querySelector('#fbtrno').onclick = () => { say('Cancelado: não mandei nada.'); done(null); };
    box.querySelector('#fbtrgo').onclick = async () => {
      const res = { done: [], fail: [] }, lines = [];
      const show = () => say(lines.join('<br>'));
      for (const x of list) {
        lines.push('· ' + esc(x.name) + ': a mandar…'); show();
        const set = t => { lines[lines.length - 1] = '· ' + esc(x.name) + ': ' + t; show(); };
        try {
          // está nesta conta? (o Top Shot também recusaria; assim sabe-se porquê)
          const nf = ((await call('NFTService/GetNFT', { nftId: String(x.fid), product: 'nba' })) || {}).nft || {};
          const own = addrK(nf.ownerAddress);
          if (own && own === addrK(x.to)) { set('já estava na ' + esc(x.toL) + ' ✓'); res.done.push(x.k); continue; }
          if (own && own !== addrK(x.from)) { set('<span style="color:#f88">não está na ' + esc(x.fromL) + '</span>'); res.fail.push([x.k, 'não está na conta']); continue; }
          // o endereço vai no formato em que o Top Shot o devolve (com ou sem 0x)
          const to = /^0x/i.test(String(nf.ownerAddress || '')) ? '0x' + addrK(x.to) : addrK(x.to);
          const r = await call('NFTService/TransferNfts', { nftIds: [String(x.fid)], product: 'nba', recipientFlowAddress: to, entity: 'ENTITY_NFT' });
          if (/fail|error|reject/i.test(String(r && r.status))) { set('<span style="color:#f88">recusado (' + esc(r.status) + ')</span>'); res.fail.push([x.k, String(r.status)]); continue; }
          set('enviado, a confirmar…');
          let ok = false;
          for (let i = 0; i < 12 && !ok; i++) { await wait(1500); try { const n2 = ((await call('NFTService/GetNFT', { nftId: String(x.fid), product: 'nba' })) || {}).nft || {}; ok = addrK(n2.ownerAddress) === addrK(x.to); } catch (e) {} }
          set(ok ? 'na ' + esc(x.toL) + ' ✓' : 'enviado (ainda a chegar à ' + esc(x.toL) + ')');
          res.done.push(x.k);
        } catch (err) { set('<span style="color:#f88">não deu: ' + esc(String(err.message || err).slice(0, 60)) + '</span>'); res.fail.push([x.k, String(err.message || err).slice(0, 60)]); }
      }
      lines.push('<br><b>' + res.done.length + ' de ' + list.length + ' mandados.</b> A voltar ao site…'); show();
      await wait(1500); done(res);
    };
  });
}
// a run Classic da NBA (a que está a decorrer e, se o Top Shot já a mostrar, a seguinte): dias com os objetivos,
// jogadores por lineup e prémios da run e de cada dia. Vai também uma amostra dos campos (sem objetos) para se
// perceber o formato se alguma coisa não for lida.
const prim = o => { const r = {}; Object.entries(o || {}).slice(0, 40).forEach(([k, v]) => { if (v == null || typeof v !== 'object') r[k] = typeof v === 'string' ? v.slice(0, 80) : v; }); return r; };
// ---- Pro: a run, os dias, os objetivos e a regra de cartas de cada dia ----
async function readProRun() {
  say('A ler o Pro…');
  let runs = [];
  try { runs = (await call('GameEngineService/ListActiveRuns', { product: 'nba' })).runs || []; } catch (err) {}
  let run = await latestRun(runs, r => r.mode === 'RUN_MODE_PRO' || /nba-pro/.test(String(r.id)), 'run-nba-pro-', 7);
  if (!run) return null;
  let cs = [], page = null;
  for (let i = 0; i < 6; i++) { const res = await call('GameEngineService/SearchContests', Object.assign({ product: 'nba', runId: run.id }, page ? { pageToken: page } : {})); cs = cs.concat(res.contests || []); page = res.nextPageToken || null; if (!page) break; }
  cs.sort((a, b) => String(a.locksAt).localeCompare(String(b.locksAt)));
  const days = [];
  for (const c of cs) {
    say('A ler o Pro… dia ' + (cs.indexOf(c) + 1) + ' de ' + cs.length);
    let g = c;
    try { const x = await call('GameEngineService/GetContest', { contestId: c.id }); g = Object.assign({}, c, x.contest || x); } catch (err) {}
    const q = g.requirement || {};
    days.push({ id: c.id, date: (String(c.id).match(/(\d{4}-\d{2}-\d{2})$/) || [])[1] || etDay(c.locksAt), locks: c.locksAt || null,
      objs: (g.objectives || []).map(o => ({ k: o.statKey || null, a: o.statAbbreviation || null, t: +o.target })),
      req: { sets: (q.sets || []).map(z => [String(z.id || ''), z.name || '', (z.tiers || []).map(String)]), badges: (q.badges || []).map(z => [z.slug || '', z.name || '']), all: !!q.matchAllBadges },
      bands: bandsOf(g) });
  }
  return { at: new Date().toISOString(), id: run.id, name: run.name || null, ends: run.endsAt || null, bands: bandsOf(run), qual: run.reward && run.reward.qualifier ? +run.reward.qualifier.rankHigh : null, days };
}
const bandsOf = x => (((x || {}).reward || {}).bands || []).map(b => [+b.rankLow, +b.rankHigh, +b.amount, b.label || '']);
const etDay = t => { const ms = Date.parse(t); return isFinite(ms) ? new Date(ms - 4 * 3600e3).toISOString().slice(0, 10) : null; };
async function readRun() {
  say('A ler a run e os prémios…');
  let runs = [];
  try { runs = (await call('GameEngineService/ListActiveRuns', { product: 'nba' })).runs || []; } catch (err) {}
  let nba = runs.filter(r => (!r.league || r.league === 'nba') && (r.mode === 'RUN_MODE_CLASSIC' || /classic/i.test(String(r.id) + ' ' + (r.name || ''))));
  // sem a lista das runs ativas (a API pública pode não a dar): procura a run Classic que começou nos últimos dias
  // pelo id (run-nba-classic-AAAA-MM-DD), a mais recente com dias
  if (!nba.length) {
    for (let k = 1; k >= -7 && !nba.length; k--) {
      const id = 'run-nba-classic-' + new Date(Date.now() + k * 864e5).toISOString().slice(0, 10);
      try { const res = await call('GameEngineService/SearchContests', { product: 'nba', runId: id }); if ((res.contests || []).length) nba = [{ id, name: null }]; } catch (err) {}
    }
  }
  const out = [];
  for (const r of nba.slice(0, 4)) {
    const x = { id: r.id, name: r.name || null, mode: r.mode || null, starts: r.startsAt || r.startAt || r.opensAt || null, ends: r.endsAt || null, bands: bandsOf(r), qual: r.reward && r.reward.qualifier ? +r.reward.qualifier.rankHigh : null, miles: ((r.reward || {}).milestones || []).map(m => [+m.threshold || 0, m.label || '']).filter(m => m[0] > 0), raw: prim(r), days: [] };
    try {
      let cs = [], page = null;
      for (let i = 0; i < 6; i++) {
        const res = await call('GameEngineService/SearchContests', Object.assign({ product: 'nba', runId: r.id }, page ? { pageToken: page } : {}));
        cs = cs.concat(res.contests || []);
        page = res.nextPageToken || null; if (!page) break;
      }
      // sem os objetivos na lista dos dias (a API pública pode não os dar): lê-se cada dia (GetContest)
      for (const c of cs) {
        if ((c.objectives || []).length) continue;
        say('A ler os objetivos… ' + (cs.indexOf(c) + 1) + ' de ' + cs.length);
        try { const g = await call('GameEngineService/GetContest', { contestId: c.id }), gc = g.contest || g; ['objectives', 'reward', 'lineupSize', 'numPlayers', 'rosterSize', 'maxLineupSize', 'playerCount', 'name', 'status', 'locksAt'].forEach(k => { if (gc[k] != null && (c[k] == null || (Array.isArray(c[k]) && !c[k].length))) c[k] = gc[k]; }); } catch (err) {}
      }
      x.days = cs.map((c, i) => ({
        id: c.id, date: (String(c.id).match(/(\d{4}-\d{2}-\d{2})$/) || [])[1] || etDay(c.locksAt || c.startsAt), name: c.name || null, locks: c.locksAt || null, status: c.status || null,
        n: +(c.lineupSize || c.numPlayers || c.rosterSize || c.maxLineupSize || c.playerCount || 0) || null,
        objs: (c.objectives || []).map(o => Object.assign({ k: o.statKey || null, a: o.statAbbreviation || null, t: +o.target, ty: o.type || o.objectiveType || o.scope || o.aggregation || o.mode || null }, i === 0 ? { raw: prim(o) } : {})),
        bands: bandsOf(c), raw: i === 0 ? prim(c) : undefined,
      })).sort((a, b) => String(a.date).localeCompare(String(b.date)));
    } catch (err) { x.daysErr = String(err.message || err).slice(0, 80); }
    out.push(x);
  }
  return out;
}
// lugares na run e em cada dia, de cada conta do grupo
// ---- classificação do Pro: só as contas principais (job.accs com acc 'main'); dias que já fecharam ----
async function readProRanks() {
  const accs = (job.accs || []).filter(a => !a.acc || a.acc === 'main'); if (!accs.length) return null;
  say('A ler a classificação do Pro…');
  let runs = [];
  try { runs = (await call('GameEngineService/ListActiveRuns', { product: 'nba' })).runs || []; } catch (err) {}
  let run = await latestRun(runs, r => r.mode === 'RUN_MODE_PRO' || /nba-pro/.test(String(r.id)), 'run-nba-pro-', 7);
  if (!run) return null;
  const ak = a => String(a.a).replace(/^0x/, '').toLowerCase(), lb = run.leaderboardId || ('run:' + run.id);
  const out = { at: new Date().toISOString(), run: { id: run.id, name: run.name || null, ends: run.endsAt || null }, bands: ((run.reward || {}).bands || []).map(b => [+b.rankLow, +b.rankHigh, +b.amount, b.label || '']), qual: run.reward && run.reward.qualifier ? +run.reward.qualifier.rankHigh : null, accs: [], days: [] };
  const accOut = [];
  await pool(accs, async (a, i) => {
    try { const r = await call('LeaderboardService/GetSubjectRank', { leaderboardId: lb, subjectId: ak(a) }), e = r.entry || {}; if (r.totalCount) out.total = +r.totalCount;
      accOut[i] = ({ a: a.a, found: !!r.found, rank: r.found ? +e.rank : null, wins: r.found ? +(e.displayScore != null ? e.displayScore : e.score) : 0 }); } catch (err) { accOut[i] = ({ a: a.a, err: String(err.message || err).slice(0, 60) }); }
  });
  out.accs.push(...accOut);
  let cs = [], page = null;
  for (let i = 0; i < 6; i++) { const res = await call('GameEngineService/SearchContests', Object.assign({ product: 'nba', runId: run.id }, page ? { pageToken: page } : {})); cs = cs.concat(res.contests || []); page = res.nextPageToken || null; if (!page) break; }
  cs = cs.filter(c => c.locksAt && Date.parse(c.locksAt) <= Date.now() && !(job.proKnown || []).includes(c.id)).sort((a, b) => String(a.locksAt).localeCompare(String(b.locksAt))); // (18 dez) sem os dias acabados que o site já tem
  let k = 0; const dd = [], work = [];
  for (const c of cs) {
    const d = { id: c.id, date: (String(c.id).match(/(\d{4}-\d{2}-\d{2})$/) || [])[1] || null, final: /FINAL/.test(c.status || ''), bands: ((c.reward || {}).bands || []).map(b => [+b.rankLow, +b.rankHigh, +b.amount, b.label || '']), accs: {}, no: [] };
    dd.push(d); accs.forEach(a => work.push([c, d, a]));
  }
  await pool(work, async ([c, d, a]) => {
      try { const r = await call('LeaderboardService/GetSubjectRank', { leaderboardId: c.leaderboardId || ('contest:' + c.id), subjectId: ak(a) }); if (r.totalCount) d.total = +r.totalCount;
        if (r.found) { const e = r.entry || {}; d.accs[ak(a)] = { rank: +e.rank, score: +e.score, won: +e.score >= 1e6, ds: e.displayScore != null ? +e.displayScore : null }; } else d.no.push(ak(a)); } catch (err) {}
      say('A ler a classificação do Pro… dia ' + Math.ceil(++k / accs.length) + ' de ' + cs.length);
  });
  dd.forEach(d => d.no.sort((x, y) => accs.findIndex(a => ak(a) === x) - accs.findIndex(a => ak(a) === y)));
  out.days.push(...dd);
  return out;
}
async function readRanks(out, withLu) {
  {
    say('A ver a run…');
    let runs = [];
    try { runs = (await call('GameEngineService/ListActiveRuns', { product: 'nba' })).runs || []; } catch (err) {} // sem a lista: vai pela run do site
    // a run do site: a que começa no mesmo dia (o id do Top Shot tem a data de início: run-nba-classic-AAAA-MM-DD). Com
    // uma run nova já a decorrer, a que acabou deixa de vir nas ativas: usa-se a que o site conhece (para ler os últimos dias)
    const cls = runs.filter(r => (/classic/i.test(r.id) && r.league === 'nba' && r.mode === 'RUN_MODE_CLASSIC') || /nba-classic/.test(r.id));
    // (com folga de 3 dias, caso o 1.º dia do site não seja o mesmo do Top Shot)
    const dOf = id => { const m = String(id || '').match(/(\d{4}-\d{2}-\d{2})/); return m ? Date.parse(m[1]) : NaN; };
    const gap = id => Math.abs(dOf(id) - Date.parse(job.runStart));
    const near = id => !job.runStart || gap(id) <= 3 * 864e5;
    const mine = job.runStart ? cls.filter(r => near(r.id)).sort((a, b) => gap(a.id) - gap(b.id))[0] : null;
    const known = job.tsRun && near(job.tsRun) ? job.tsRun : job.runStart ? 'run-nba-classic-' + job.runStart : null;
    const run = mine || (known && !cls.some(r => r.id === known) ? { id: known, name: null, leaderboardId: 'run:' + known } : null) || cls.find(r => r.id === known) || cls[0] || null;
    if (!run) throw new Error('não encontrei a run Classic da NBA');
    const lb = run.leaderboardId || ('run:' + run.id); Object.assign(out, { run: { id: run.id, name: run.name, ends: run.endsAt }, bands: ((run.reward || {}).bands || []).map(b => [+b.rankLow, +b.rankHigh, +b.amount, b.label || '']), qual: run.reward && run.reward.qualifier ? +run.reward.qualifier.rankHigh : null, miles: ((run.reward || {}).milestones || []).map(m => [+m.threshold || 0, m.label || '']).filter(m => m[0] > 0), accs: [], cut: {} });
    let n = 0; const accOut = [];
    await pool(job.accs, async (a, i) => {
      try {
        const r = await call('LeaderboardService/GetSubjectRank', { leaderboardId: lb, subjectId: String(a.a).replace(/^0x/, '').toLowerCase() });
        const e = r.entry || {};
        if (r.totalCount) out.total = +r.totalCount;
        accOut[i] = { a: a.a, found: !!r.found, rank: r.found ? +e.rank : null, wins: r.found ? +(e.displayScore != null ? e.displayScore : e.score) : 0, tb: r.found ? +e.tiebreakerScore : null, user: (e.user || {}).username || null };
      } catch (err) { accOut[i] = { a: a.a, err: String(err.message || err).slice(0, 80) }; }
      say('A ler os lugares… ' + (++n) + ' de ' + job.accs.length);
    });
    out.accs.push(...accOut);
    // cada dia da run (os que já fecharam e o de hoje, se já começou): lugar de cada conta nesse dia e se ganhou.
    // Os dias que o site já tem fechados (job.known) não se voltam a pedir.
    // nomes dos jogadores (id da NBA → nome), para o site ligar os lineups aos seus jogadores
    const idName = {};
    // (os nomes e a lista dos dias pedem-se ao mesmo tempo)
    const namesP = withLu ? tsPlayers().then(m => Object.entries(m).forEach(([n, id]) => { if (!idName[id]) idName[id] = n; })).catch(() => {}) : null;
    try {
      const csP = call('GameEngineService/SearchContests', { product: 'nba', runId: run.id });
      if (namesP) await namesP;
      const csAll = (await csP).contests || [];
      await readUse(out, csAll);
      const cs = csAll
        .filter(c => c.locksAt && Date.parse(c.locksAt) <= Date.now() && !(job.known || []).includes(c.id))
        .sort((a, b) => String(a.locksAt).localeCompare(String(b.locksAt)));
      out.days = [];
      const dd = [], work = [];
      for (const c of cs) {
        const d = { luv: withLu ? 1 : undefined, id: c.id, locks: c.locksAt || null, date: (String(c.id).match(/(\d{4}-\d{2}-\d{2})$/) || [])[1] || null, name: c.name, final: /FINAL/.test(c.status || ''), objs: (c.objectives || []).map(o => [o.statAbbreviation || o.statKey, +o.target]), accs: {}, asked: job.accs.map(a => String(a.a).replace(/^0x/, '').toLowerCase()), bands: ((c.reward || {}).bands || []).map(b => [+b.rankLow, +b.rankHigh, +b.amount, b.label || '']) };
        const lbc = c.leaderboardId || ('contest:' + c.id);
        dd.push(d);
        for (const a of job.accs) work.push([c, d, lbc, a]);
      }
      // cada conta em cada dia (o lugar e, com lineups, o lineup que levou): 3 pedidos de cada vez
      let k = 0;
      await pool(work, async ([c, d, lbc, a]) => {
          try {
            const r = await call('LeaderboardService/GetSubjectRank', { leaderboardId: lbc, subjectId: String(a.a).replace(/^0x/, '').toLowerCase() });
            if (r.totalCount) d.total = +r.totalCount;
            // respondeu e a conta não está no dia: não levou lineup (o site deixa o dia sem jogadores)
            if (!r.found) (d.no = d.no || []).push(String(a.a).replace(/^0x/, '').toLowerCase());
            if (r.found) {
              const e = r.entry || {}, ak = String(a.a).replace(/^0x/, '').toLowerCase(), x = d.accs[ak] = { rank: +e.rank, score: +e.score, won: +e.score >= 1e6, ds: e.displayScore != null ? +e.displayScore : null };
              // o lineup que levou: a classificação do dia anda por marcador (pontos + desempate da linha anterior);
              // com os dele (desempate + 1) a 1.ª linha é ele
              if (withLu) try {
                const cur = btoa(JSON.stringify({ s: +e.score, t: +e.tiebreakerScore + 1, a: 0, u: '' })).replace(/=+$/, '');
                const st = await call('GameEngineService/GetContestStandings', { contestId: c.id, limit: 2, cursor: cur });
                const row = (st.rows || []).find(z => String(z.flowAddress || '').toLowerCase() === ak);
                if (row) { x.lu = (row.lineup || []).slice().sort((p, q) => +p.slotIndex - +q.slotIndex).filter(z => z.playerId).map(z => [String(z.playerId), idName[String(z.playerId)] || '']); if (row.lineupHidden) x.luh = 1; }
              } catch (err) {}
            }
          } catch (err) {}
          say((withLu ? 'A ler os lineups… ' : 'A ler os dias… ') + Math.ceil(++k / Math.max(1, job.accs.length)) + ' de ' + cs.length);
      });
      // a ordem das contas que não estão num dia fica a das contas do grupo (os pedidos acabam por ordens diferentes)
      const ord = job.accs.map(a => String(a.a).replace(/^0x/, '').toLowerCase());
      dd.forEach(d => { if (d.no) d.no.sort((x, y) => ord.indexOf(x) - ord.indexOf(y)); });
      out.days.push(...dd);
    } catch (err) { out.daysErr = String(err.message || err).slice(0, 80); }
    // vitórias de quem está nos lugares que contam (corte do top 50 e do último lugar pago), se a API deixar saltar
    const lastPaid = out.bands.length ? Math.max(...out.bands.map(b => b[1])) : 250;
    for (const k of [...new Set([out.qual || 50, lastPaid])]) {
      try { const p = await call('LeaderboardService/GetLeaderboardPage', { leaderboardId: lb, limit: 1, offset: k - 1 }); const e = (p.entries || [])[0]; if (e && +e.rank >= k - 5 && +e.rank <= k + 5) out.cut[k] = +(e.displayScore != null ? e.displayScore : e.score); } catch (e) {}
    }
  }
}
})()
