// Testa o esquema e as regras de acesso num Postgres local (PGlite), com o essencial do Supabase simulado.
import { PGlite } from '@electric-sql/pglite';
import fs from 'node:fs';

const db = new PGlite();
const sql = fs.readFileSync(new URL('../supabase/schema.sql', import.meta.url), 'utf8');

await db.exec(`
  create role anon nologin; create role authenticated nologin; create role service_role nologin bypassrls;
  create schema auth;
  create table auth.users (id uuid primary key);
  create function auth.uid() returns uuid language sql stable as $$
    select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
  grant usage on schema auth to anon, authenticated, service_role;
  grant execute on function auth.uid() to anon, authenticated, service_role;
  revoke all on schema public from public;
`);
await db.exec(sql);
await db.exec(sql); // idempotente
// Vault e pg_net simulados: a chave do GitHub e os pedidos que o Supabase faria
await db.exec(`
  create schema vault; create table vault.decrypted_secrets (name text, decrypted_secret text);
  create schema net; create table net.calls (url text, body jsonb, headers jsonb);
  create function net.http_post(url text, body jsonb, headers jsonb) returns bigint language sql as $$ insert into net.calls values (url, body, headers) returning 1::bigint $$;
  insert into vault.decrypted_secrets values ('github_dispatch', 'tok-123');
`);
// pg_cron simulado: os agendamentos com nome (o mesmo nome substitui)
await db.exec(`
  create schema cron; create table cron.job (jobname text primary key, schedule text, command text);
  create function cron.schedule(n text, s text, c text) returns bigint language sql as $$
    insert into cron.job values (n, s, c) on conflict (jobname) do update set schedule = excluded.schedule, command = excluded.command returning 1::bigint $$;
`);

const U = { a: '00000000-0000-0000-0000-00000000000a', b: '00000000-0000-0000-0000-00000000000b', c: '00000000-0000-0000-0000-00000000000c' };
await db.exec(`insert into auth.users values ('${U.a}'), ('${U.b}'), ('${U.c}')`);

let fails = 0;
async function as(user, q, params) {
  await db.exec('reset role');
  await db.query(`select set_config('request.jwt.claim.sub', $1, false)`, [user ? U[user] : '']);
  await db.exec(user === 'service' ? 'set role service_role' : user ? 'set role authenticated' : 'set role anon');
  try { return { rows: (await db.query(q, params)).rows }; }
  catch (e) { return { error: e.message }; }
  finally { await db.exec('reset role'); }
}
function expect(label, cond, info) { if (!cond) fails++; console.log((cond ? 'ok   ' : 'FALHA') + ' ' + label + (cond ? '' : ' → ' + JSON.stringify(info))); }

let r;
r = await as('a', 'select public.group_status() s'); expect('estado inicial sem membros', r.rows?.[0].s.has_members === false, r);
r = await as('a', `select public.join_group(null) r`); expect('primeiro a entrar fica admin', r.rows?.[0].r === 'admin', r);
r = await as('b', `select public.join_group('x') r`); expect('sem código definido, B não entra', !!r.error, r);
r = await as('b', `select public.set_invite_code('amigos26')`); expect('B não pode definir código', !!r.error, r);
r = await as('a', `select public.set_invite_code('amigos26')`); expect('admin define código', !r.error, r);
r = await as('b', `select public.get_invite_code() c`); expect('B não vê código', !!r.error, r);
r = await as('b', `select public.join_group('errado') r`); expect('código errado recusado', !!r.error, r);
r = await as('b', `select public.join_group(' AMIGOS26 ') r`); expect('código certo (maiúsculas/espaços) entra', r.rows?.[0].r === 'member', r);
r = await as('b', `select * from public.settings`); expect('B não lê settings', r.rows?.length === 0 || !!r.error, r);

// partilhado
r = await as('a', `insert into public.runs (id, name, start_date, end_date) values ('run-1', 'Run 1', '2026-10-20', '2026-10-30')`); expect('admin cria run', !r.error, r);
r = await as('b', `insert into public.runs (id, name, start_date, end_date) values ('run-x', 'X', '2026-10-20', '2026-10-30')`); expect('membro não cria run', !!r.error, r);
r = await as('b', `select id from public.runs`); expect('membro lê runs', r.rows?.length === 1, r);
r = await as('c', `select id from public.runs`); expect('não-membro não lê runs', r.rows?.length === 0, r);
r = await as(null, `select id from public.runs`); expect('anónimo não lê runs', !!r.error || r.rows?.length === 0, r);
r = await as('service', `insert into public.odds_days (date, players) values ('2026-10-20', '{"1":{"pts":{"line":20.5}}}')`); expect('tarefa automática escreve odds', !r.error, r);
r = await as('service', `insert into public.job_state (key, value) values ('stats', '{}') on conflict (key) do update set value = excluded.value`); expect('tarefa automática escreve o seu estado (job_state)', !r.error, r);
r = await as('service', `select value from public.job_state`); expect('tarefa automática lê o seu estado', r.rows?.length === 1, r);
r = await as('service', `insert into public.nba_players (id, name) values ('1', 'Teste') on conflict (id) do update set name = excluded.name`); expect('tarefa automática escreve jogadores', !r.error, r);
r = await as('b', `select * from public.job_state`); expect('membro não lê job_state', !!r.error || r.rows?.length === 0, r);
// a leitura dos packs: o admin escreve, o grupo lê, um membro não altera
r = await as('a', `insert into public.packs_reads (id, doc) values ('nba', '{"n":1}')`); expect('admin guarda a leitura dos packs', !r.error, r);
r = await as('b', `select doc from public.packs_reads`); expect('membro lê os packs', r.rows?.length === 1, r);
r = await as('b', `update public.packs_reads set doc = '{}'`); expect('membro não altera os packs', !r.error && !(r.rowCount > 0), r);
r = await as('b', `select date from public.odds_days`); expect('membro lê odds', r.rows?.length === 1, r);
r = await as('service', `insert into public.odds_books (date, players) values ('2026-10-20', '{"1":{"pts":{"fanduel":[20.5,0.52]}}}')`); expect('tarefa automática guarda as odds por casa', !r.error, r);
r = await as('b', `select date from public.odds_books`); expect('membro não lê as odds por casa', !!r.error || r.rows?.length === 0, r);
r = await as('b', `update public.odds_days set source = 'x'`); expect('membro não altera odds (0 linhas)', !r.error, r);
r = await as('service', `select source from public.odds_days`); expect('… e as odds ficaram iguais', r.rows?.[0].source === null, r);

// privado
r = await as('b', `insert into public.user_runs (run_id, roster) values ('run-1', '{"203999":{"uses":2}}')`); expect('B guarda o seu plantel', !r.error, r);
r = await as('a', `select * from public.user_runs`); expect('A não vê o plantel de B', r.rows?.length === 0, r);
r = await as('a', `insert into public.user_runs (user_id, run_id) values ('${U.b}', 'run-1') on conflict do nothing`); expect('A não escreve por B', !!r.error, r);
r = await as('c', `insert into public.user_runs (run_id) values ('run-1')`); expect('não-membro não guarda plantel', !!r.error, r);

// resumos e perfis
r = await as('b', `insert into public.summaries (run_id, wins, losses) values ('run-1', 3, 1)`); expect('B publica resumo', !r.error, r);
r = await as('a', `select wins from public.summaries`); expect('A vê resumo de B', r.rows?.[0]?.wins === 3, r);
r = await as('a', `update public.summaries set wins = 0 where user_id = '${U.b}'`); r = await as('a', `select wins from public.summaries`); expect('A não altera resumo de B', r.rows?.[0]?.wins === 3, r);
r = await as('b', `update public.summaries set share = '{"roster":{"jokic":[2,3,1]},"use":{"jokic":["2026-10-21"]}}' where user_id = '${U.b}'`); expect('B partilha o plano no resumo', !r.error, r);
r = await as('a', `select share from public.summaries`); expect('A vê o plano partilhado de B', r.rows?.[0]?.share?.roster?.jokic?.[1] === 3, r);
r = await as('c', `select share from public.summaries`); expect('não-membro não vê planos partilhados', !r.rows?.length, r);
r = await as('a', `update public.summaries set share = null where user_id = '${U.b}'`); r = await as('b', `select share from public.summaries`); expect('A não apaga a partilha de B', !!r.rows?.[0]?.share, r);
r = await as('b', `insert into public.profiles (display_name, topshot_username) values ('Bruno', 'bruno_ts')`); expect('B cria perfil', !r.error, r);
r = await as('b', `select share_plan from public.profiles`); expect('partilha ligada por defeito', r.rows?.[0]?.share_plan === true, r);
r = await as('b', `update public.profiles set acc_prefs = '{"main":{"color":"#FF8A00","alias":"Eu"}}'::jsonb`); expect('B guarda a cor e a alcunha das contas', !r.error, r);
r = await as('b', `update public.profiles set share_plan = false`); r = await as('a', `select share_plan from public.profiles`); expect('B desliga a partilha e o grupo vê isso', !r.error && r.rows?.[0]?.share_plan === false, r);
r = await as('a', `select display_name from public.profiles`); expect('A vê perfil de B', r.rows?.[0]?.display_name === 'Bruno', r);
r = await as('b', `insert into public.profiles (user_id, display_name) values ('${U.a}', 'falso')`); expect('B não cria perfil de A', !!r.error, r);
r = await as('b', `update public.profiles set flow_address = 'xyz'`); expect('endereço Flow inválido recusado', !!r.error, r);
r = await as('b', `update public.profiles set smurfs = '[{"id":"s1","flow_address":"0x0000000000000001"},{"id":"s2"}]'`); expect('B guarda 2 contas smurf', !r.error, r);
r = await as('b', `update public.profiles set smurfs = '[{"id":"s1"},{"id":"s2"},{"id":"s3"}]'`); expect('mais de 2 smurfs recusado', !!r.error, r);
r = await as('b', `update public.profiles set collection = '{"players":{"x":{"moments":2}}}'`); expect('B guarda a coleção', !r.error, r);
r = await db.query(`insert into public.nba_teams (id, stats) values ('BOS', '{"n":10}')`); r = await as('b', `select id from public.nba_teams`); expect('membro lê os dados das equipas', r.rows?.length === 1, r);
r = await as('b', `update public.nba_teams set stats = '{}'`); r = await as('b', `select stats from public.nba_teams`); expect('membro não altera os dados das equipas', r.rows?.[0]?.stats?.n === 10, r);
r = await as('c', `select id from public.nba_teams`); expect('não-membro não lê os dados das equipas', !r.rows?.length, r);
r = await db.query(`insert into public.chain_results (user_id, game_id, account, win) values ('${U.b}', 'g1', 'main', true), ('${U.b}', 'g1', 's1', false)`); expect('resultados da principal e da smurf no mesmo dia', true, r);
r = await as('a', `select account from public.chain_results where user_id = '${U.b}' order by account`); expect('o grupo vê os resultados por conta', r.rows?.length === 2 && r.rows[1].account === 's1', r);

r = await as('service', `insert into public.injuries (id, name, team, status, return_date) values ('stephen-curry', 'Stephen Curry', 'GSW', 'dtd', '2026-10-21')`); expect('tarefa automática escreve o relatório de lesões', !r.error, r);
r = await as('b', `select status from public.injuries`); expect('membro lê as lesões', r.rows?.[0]?.status === 'dtd', r);
r = await as('b', `delete from public.injuries`); r = await as('service', `select count(*)::int n from public.injuries`); expect('membro não apaga as lesões', r.rows?.[0].n === 1, r);
r = await as('c', `select id from public.injuries`); expect('não-membro não lê as lesões', !r.rows?.length, r);
r = await as('service', `insert into public.market_asks (listing_id, nft_id, price, player, player_id, tier) values ('L1', 1, 2.5, 'Nikola Jokić', 'nikola-jokic', 'Common')`); expect('tarefa do mercado escreve os preços', !r.error, r);
r = await as('b', `select price from public.market_asks where player_id = 'nikola-jokic'`); expect('membro lê os preços', +r.rows?.[0]?.price === 2.5, r);
r = await as('b', `insert into public.market_sales (listing_id, nft_id, price, sold_at, player, player_id) values ('x', 1, 1, now(), 'a', 'a')`); expect('membro não escreve vendas', !!r.error, r);
r = await as('c', `select listing_id from public.market_asks`); expect('não-membro não lê os preços', !r.rows?.length, r);
r = await as('b', `insert into public.alerts (email, ntfy) values (true, 'fastbreak-abc123xyz')`); expect('B liga os seus avisos', !r.error, r);
r = await as('b', `update public.alerts set ntfy = 'mau tópico!'`); expect('tópico do ntfy inválido recusado', !!r.error, r);
r = await as('a', `select * from public.alerts`); expect('A não vê os avisos de B (tópico privado)', r.rows?.length === 0, r);
r = await as('a', `insert into public.alerts (user_id, email) values ('${U.b}', false) on conflict (user_id) do update set email = false`); r = await as('service', `select email from public.alerts where user_id = '${U.b}'`); expect('A não muda os avisos de B', r.rows?.[0]?.email === true, r);
r = await as('service', `select ntfy from public.alerts`); expect('tarefa automática lê os avisos', r.rows?.[0]?.ntfy === 'fastbreak-abc123xyz', r);
r = await as('c', `insert into public.alerts (email) values (true)`); expect('não-membro não liga avisos', !!r.error, r);

// membros
r = await as('b', `delete from public.members where user_id = '${U.a}'`); r = await as('a', `select count(*)::int n from public.members`); expect('membro não expulsa admin', r.rows?.[0].n === 2, r);
r = await as('b', `update public.members set role = 'admin' where user_id = '${U.b}'`); r = await as('a', `select role from public.members where user_id = '${U.b}'`); expect('membro não se promove', r.rows?.[0].role === 'member', r);
r = await as('b', `select public.request_job('odds') r`); expect('membro não pede tarefas', !!r.error, r);
r = await as('a', `select public.request_job('rm -rf') r`); expect('tarefa desconhecida recusada', !!r.error, r);
r = await as('a', `select public.request_job('odds') r`); expect('admin pede as odds', r.rows?.[0].r.ok === true, r);
r = await as('a', `select public.request_job('odds') r`); expect('segundo pedido logo a seguir fica à espera do primeiro', r.rows?.[0].r.ok === false, r);
await db.exec('reset role'); r = { rows: (await db.query(`select url, body, headers from net.calls`)).rows }; expect('pedido acorda logo a tarefa no GitHub (uma vez, com a chave do Vault)', r.rows?.length === 1 && /pedidos\.yml\/dispatches$/.test(r.rows[0].url) && r.rows[0].body.ref === 'main' && r.rows[0].headers.Authorization === 'Bearer tok-123', r);
r = await as('a', `select public.wake_requests()`); expect('o site não chama o GitHub diretamente', !!r.error, r);
r = await as('a', `select public.dispatch_workflow('odds.yml', '{}')`); expect('o site não corre tarefas do GitHub', !!r.error, r);
r = await as('a', `select public.schedule_jobs()`); expect('o site não mexe nos agendamentos', !!r.error, r);
await db.exec('reset role');
r = { rows: (await db.query(`select public.schedule_jobs() n`)).rows }; await db.query(`select public.schedule_jobs()`);
const cj = (await db.query(`select jobname, schedule, command from cron.job order by jobname`)).rows;
expect('horas marcadas no Supabase: estatísticas, odds e lesões (e volta a correr sem duplicar)', r.rows[0].n === 8 && cj.length === 8 && cj.some(j => j.jobname === 'fb-lesoes-noite' && /lesoes\.yml/.test(j.command)) && cj.some(j => j.jobname === 'fb-odds-pre' && /odds\.yml.*--pre/.test(j.command)) && cj.some(j => /calendario\.yml/.test(j.command)), cj);
await db.exec('delete from net.calls');
await db.query(`select public.dispatch_workflow('odds.yml', '{"dates":"--pre"}')`); await db.query(`select public.dispatch_workflow('../x.yml')`);
const nc = (await db.query(`select url, body from net.calls`)).rows;
expect('acorda a tarefa certa com os parâmetros; nomes estranhos recusados', nc.length === 1 && /workflows\/odds\.yml\/dispatches$/.test(nc[0].url) && nc[0].body.inputs.dates === '--pre' && nc[0].body.ref === 'main', nc);
r = await as('b', `select public.job_requests() r`); expect('membro não vê os pedidos', r.rows?.[0].r === null, r);
r = await as('a', `select public.job_requests() r`); expect('admin vê o pedido', !!r.rows?.[0].r?.odds?.at, r);
r = await as('a', `select value from public.job_state`); expect('job_state continua fechado ao site', !r.rows?.length, r);
r = await as(null, `select public.request_job('odds') r`); expect('anónimo não pede tarefas', !!r.error, r);
r = await as('a', `delete from public.members where user_id = '${U.b}'`); r = await as('a', `select count(*)::int n from public.members`); expect('admin remove membro', r.rows?.[0].n === 1, r);
r = await as('b', `select id from public.runs`); expect('removido deixa de ver runs', r.rows?.length === 0, r);

console.log(fails ? `\n${fails} falha(s)` : '\ntodas as regras passaram');
process.exit(fails ? 1 : 0);
