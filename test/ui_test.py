# Testa o site completo num Chromium sem ecrã, com o Supabase falso (test/fake-supabase.js).
import os
import base64, json, pathlib, re, sys
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
docs = root / 'docs'
fake = (root / 'test' / 'fake-supabase.js').read_text()
fx = json.loads((root / 'test' / 'fixtures' / 'run.json').read_text())
RID = fx['app/state']['activeRun']
run, roster, odds = fx['runs/' + RID], fx['rosters/' + RID], fx['odds/' + RID]
shots = root / 'test' / 'shots'; shots.mkdir(exist_ok=True)

def seeded():
    days = []
    for i, d in enumerate(run['days']):
        games = [g[:3] + ['espn:4019%05d' % (i * 20 + j + 1)] for j, g in enumerate(d['games'])]
        days.append({'run_id': 'run-1', 'date': d['date'], 'objectives': d['objectives'], 'games': games, 'chain_game_id': None})
    # forma dos últimos jogos (alguns em alta, outros em baixa) para o separador Forma
    def with_form(i, a):
        k = 1 + ((i % 5) - 2) * 0.12
        l5 = {s: round(a[s] * k, 1) for s in ('pts', 'reb', 'ast', 'fg3', 'stl', 'blk')}; l5['min'] = 33
        games = [['2026-10-%02d' % (14 - g), 'BOS', 33, round(a['pts'] * k * (0.8 + 0.1 * g)), round(a['reb'] * k), round(a['ast'] * k), round(a['fg3'] * k), 9, 18, 6, 4, 5, 2, round(a['stl']), round(a['blk']), 1] for g in range(5)]
        return dict(a, min=34, form={'n10': 8, 'n5': 5, 'l10': l5, 'l5': l5, 'last': '2026-10-14', 'games': games})
    players = [{'id': pid, 'name': p['name'], 'team': p['team'], 'avg': with_form(i, p['avg']), 'gp': 20, 'updated_at': '2026-10-15T09:20:00Z'} for i, (pid, p) in enumerate(roster['players'].items())]
    odds_rows = [{'date': d, 'players': o['players'], 'source': 'The Odds API · 6 casas', 'updated_at': '2026-10-15T15:10:00Z'} for d, o in odds['days'].items()]
    # o SAC @ MIN de 21 out dá na SPORT TV 2 (vem do guia da Sport TV, em players._tv); e um dia só com a TV (sem odds)
    for r_ in odds_rows:
        if r_['date'] == '2026-10-21': r_['players'] = dict(r_['players'], _tv={'SAC@MIN': 'SPORT TV 2'})
    if not any(r_['date'] == '2026-10-21' for r_ in odds_rows): odds_rows.append({'date': '2026-10-21', 'players': {'_tv': {'SAC@MIN': 'SPORT TV 2'}}, 'updated_at': '2026-10-21T06:13:00Z'})
    # dia 1: o 1.º jogo dá na SPORT TV 1 (para o cartão «Jogos de hoje»)
    g1_ = [d_ for d_ in run['days'] if d_['date'] == '2026-10-20'][0]['games'][0]
    for r_ in odds_rows:
        if r_['date'] == '2026-10-20': r_['players'] = dict(r_['players'], _tv={g1_[0] + '@' + g1_[1]: 'SPORT TV 1'}, _prime=[g1_[0] + '@' + g1_[1]])
    if not any(r_['date'] == '2026-10-20' for r_ in odds_rows): odds_rows.append({'date': '2026-10-20', 'players': {'_tv': {g1_[0] + '@' + g1_[1]: 'SPORT TV 1'}, '_prime': [g1_[0] + '@' + g1_[1]]}, 'updated_at': '2026-10-20T06:13:00Z'})
    friend_days = {run['days'][0]['date']: 'win', run['days'][1]['date']: 'win'}
    return {
        'users': [{'id': 'u-amigo', 'email': 'amigo@x.pt', 'password': 'segredo1'}, {'id': 'u-eu', 'email': 'eu@x.pt', 'password': 'segredo1', 'user_metadata': {'name': 'João'}}],
        'session': None, 'calls': [],
        'tables': {
            'members': [{'user_id': 'u-amigo', 'role': 'admin'}],
            'settings': [{'key': 'invite', 'value': {'code': 'amigos26'}}],
            'profiles': [{'user_id': 'u-amigo', 'display_name': 'Rui', 'topshot_username': 'rui_ts'}],
            'runs': [{'id': 'run-1', 'name': 'Run 1 · Classic', 'mode': 'classic', 'start_date': run['days'][0]['date'], 'end_date': run['days'][-1]['date'], 'prizes': run['prizes'], 'active': True, 'chain_run_id': 'cr1', 'fictitious': True}],
            'run_days': days, 'nba_players': players, 'odds_days': odds_rows,
            'chain_runs': [{'id': 'cr1', 'name': 'Classic - Run 1', 'run_start': 1792540800, 'run_end': 1793404800}],
            'chain_games': [], 'user_runs': [],
            'summaries': [{'user_id': 'u-amigo', 'run_id': 'run-1', 'wins': 2, 'losses': 0, 'expected': 7.4, 'prize_probs': [{'wins': 5, 'p': 0.93}, {'wins': 7, 'p': 0.6}, {'wins': 9, 'p': 0.18}], 'days': friend_days, 'next_p': 0.71}],
            'chain_results': [
                {'user_id': 'u-amigo', 'game_id': 'g1', 'chain_run_id': 'cr1', 'date': run['days'][0]['date'], 'points': 151, 'win': True, 'lineup': ['Shai Gilgeous-Alexander', 'Jalen Brunson']},
                {'user_id': 'u-eu', 'game_id': 'g1', 'chain_run_id': 'cr1', 'date': run['days'][0]['date'], 'points': 138, 'win': True, 'lineup': ['Shai Gilgeous-Alexander', 'Cade Cunningham', 'Tyrese Maxey', 'Jaylen Brown', 'Jalen Brunson']},
            ],
        },
    }

# o site em inglês (docs/app.en.js) tem de estar gerado a partir do app.js atual
import subprocess
chk = subprocess.run(['node', str(root / 'scripts' / 'build-en.mjs'), '--check'], capture_output=True, text=True)
print('inglês:', (chk.stdout or chk.stderr).strip())
if chk.returncode and not __import__('os').environ.get('FB_SKIP_EN'): sys.exit(1)  # FB_SKIP_EN=1: só para ensaios a meio de uma mudança

errors = []
# a aba Run saiu da barra (30 nov): abre-se pelo botão do perfil, tal como os Ajustes
def go_sub(pg, tab, sub):  # o botão do perfil abre a página "Tu"; cada linha leva a uma parte da run ou dos ajustes
    pg.click('#meBtn'); pg.wait_for_timeout(300); pg.click('#tab-me button[data-action="goto"][data-tab="' + tab + '"][data-sub="' + sub + '"]'); pg.wait_for_timeout(200)
def go_run(pg, sub='premios'):
    go_sub(pg, 'run', sub)
def tsn(n):  # o nome como o leitor o manda (sem acentos, minúsculas, sem hífen)
    import unicodedata
    return ' '.join(re.sub(r"[.'’`]", '', unicodedata.normalize('NFD', n).encode('ascii', 'ignore').decode().lower()).replace('-', ' ').split())
def plview(pg, mode):  # (15 dez) Plantel: Tabela e o interruptor «Resultados» (feito = tabela com resultados)
    pg.click('#plView button[data-v="valor"]'); pg.wait_for_timeout(300)
    if pg.locator('#plRes').count() and (pg.locator('#plRes').get_attribute('aria-checked') == 'true') != (mode == 'feito'): pg.click('#plRes'); pg.wait_for_timeout(300)
def go_aj(pg):  # os Ajustes na parte em que se estava (como antes)
    sub = pg.evaluate("(() => { try { return (JSON.parse(localStorage.getItem('fb-sub') || '{}').ajustes) || 'perfil'; } catch (e) { return 'perfil'; } })()")
    go_sub(pg, 'ajustes', sub if sub in ('perfil', 'prefs', 'admin', 'dados') else 'perfil')

def new_page(b, db):
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    if db is not None: pg.add_init_script('window.__FAKE_DB = ' + json.dumps(db) + ';')
    def serve(route):
        name = route.request.url.split('site.test/')[1].split('?')[0] or 'index.html'
        f = docs / name
        if name.startswith('vendor/supabase'): return route.fulfill(status=200, content_type='application/javascript', body=fake)  # o Supabase falso
        if name == 'config.js':
            return route.fulfill(status=200, content_type='application/javascript', body="window.FB_CONFIG={supabaseUrl:'https://teste.supabase.co',supabaseKey:'anon-teste'};")
        if not f.exists(): return route.fulfill(status=404, body='')
        ext = name.rsplit('.', 1)[-1]
        if ext in ('png', 'webp'): return route.fulfill(status=200, content_type='image/' + ext, body=f.read_bytes())
        if ext == 'svg': return route.fulfill(status=200, content_type='image/svg+xml', body=f.read_bytes())
        ct = {'html': 'text/html', 'js': 'application/javascript', 'css': 'text/css', 'webmanifest': 'application/manifest+json'}.get(ext, 'text/plain')
        route.fulfill(status=200, content_type=ct + '; charset=utf-8', body=f.read_text())
    pg.route('https://site.test/**', serve)
    pg.route('**/data/ml.json', lambda r: r.fulfill(status=404, body=''))  # previsões do modelo (ML): fora dos testes, que ficam iguais todos os dias
    pg.route('https://cdn.jsdelivr.net/**', lambda r: r.fulfill(status=200, content_type='application/javascript', body=fake))
    pg.route('https://fonts.googleapis.com/**', lambda r: r.abort())
    pg.route('https://fonts.gstatic.com/**', lambda r: r.abort())
    pg.route('https://a.espncdn.com/**', lambda r: r.abort())  # fotos dos jogadores: sem rede no teste (fica a inicial)
    box = {'game': {'gameStatus': 2, 'period': 2, 'homeTeam': {'teamTricode': 'SAC', 'players': [{'personId': 1627734, 'name': 'Domantas Sabonis', 'statistics': {'reboundsTotal': 7, 'points': 9}}]}, 'awayTeam': {'teamTricode': 'X', 'players': []}}}
    def espn(r):
        url = r.request.url
        if 'scoreboard' in url:
            evs = [{'id': '4019%05d' % k, 'status': {'type': {'state': 'in'}, 'period': 2}} for k in range(1, 400)]
            return r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'events': evs}))
        summ = {'header': {'competitions': [{'status': {'period': 2, 'displayClock': '5:12'}}]}, 'boxscore': {'players': [{'team': {'abbreviation': 'SAC'}, 'statistics': [{'keys': ['minutes', 'points', 'rebounds', 'assists'], 'labels': ['MIN', 'PTS', 'REB', 'AST'], 'athletes': [{'athlete': {'displayName': 'Domantas Sabonis'}, 'stats': ['20', '9', '7', '3']}]}]}]}}
        return r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(summ))
    pg.route('https://site.api.espn.com/**', espn)
    # blockchain Flow falsa: carteira com 450 Moments; lotes de mais de 150 dão erro de cálculo (para testar a divisão dos lotes)
    allnames = [p['name'] for p in roster['players'].values()]
    LOCKED = LOCKED_IDS
    wallets = {'0xe7fb03955ade55fa': allnames[:12] + ['Sue Bird', 'Michael Jordan'], '0x0000000000000a01': allnames[12:24]}
    def cad(v): return json.dumps(base64.b64encode(json.dumps(v).encode()).decode())
    def S(x): return {'type': 'String', 'value': x}
    # set de cada Moment: Base Set (Common, /15000), Metallic Gold LE (Rare, /499) e Holo Icon (pela tiragem /49: Legendary)
    def setof(k): return ('Holo Icon', 90, 49) if k % 23 == 0 else ('Metallic Gold LE', 33, 499) if k % 7 == 0 else ('Base Set', 2, 15000)
    def row(k, names):
        nm, sid, _ = setof(k)
        return {'type': 'Array', 'value': [S(names[k % len(names)]), S(nm), S('8'), S(str(k)), S(str(sid)), S(str(k % 50)), S(''), S(''), S(str(1000 + k))]}
    def editions(sets):
        def d(pairs): return {'type': 'Dictionary', 'value': [{'key': {'type': 'UInt32', 'value': str(a)}, 'value': b} for a, b in pairs]}
        cnt = {2: 15000, 33: 499, 90: 49}
        return d([(sid, d([(pl, {'type': 'UInt32', 'value': str(cnt.get(int(sid), 1000))}) for pl in range(50)])) for sid in sets])
    def flow(r):
        body = json.loads(r.request.post_data); code = base64.b64decode(body['script']).decode()
        args = [json.loads(base64.b64decode(a)) for a in body['arguments']]
        h = {'access-control-allow-origin': '*'}
        if 'TopShotLocking' in code:  # Moments trancados (LOCKED: ids; por defeito nenhum)
            ids = [x['value'] for x in args[0]['value']]
            return r.fulfill(status=200, content_type='application/json', headers=h, body=cad({'type': 'Dictionary', 'value': [{'key': {'type': 'UInt64', 'value': i}, 'value': {'type': 'UFix64', 'value': '1810000000.00000000'}} for i in ids if int(i) in LOCKED]}))
        if 'sets: [UInt32]' in code:
            return r.fulfill(status=200, content_type='application/json', headers=h, body=cad(editions([x['value'] for x in args[0]['value']])))
        names = wallets.get(args[0]['value'], allnames[:3])
        if 'sets: [UInt32]' in code:
            return r.fulfill(status=200, content_type='application/json', headers=h, body=cad(editions([x['value'] for x in args[0]['value']])))
        if 'getPrice' in code:  # preço pedido dos Moments à venda (o id 5 a $12.5)
            return r.fulfill(status=200, content_type='application/json', headers=h, body=cad({'type': 'Dictionary', 'value': [{'key': {'type': 'UInt64', 'value': '5'}, 'value': {'type': 'UFix64', 'value': '12.50000000'}}]}))
        if 'TopShotMarketV3' in code:
            # um Moment à venda no mercado V3 (continua na coleção: id 5) e um no mercado antigo V1 (fora da coleção)
            return r.fulfill(status=200, content_type='application/json', headers=h, body=cad({'type': 'Array', 'value': [row(5, names), {'type': 'Array', 'value': [S('Jalen Brunson'), S('Rookie Debut'), S('2'), S('999999'), S('7'), S('3'), S(''), S('')]}]}))
        if 'ids: [UInt64]' in code:
            ids = [int(x['value']) for x in args[1]['value']]
            if len(ids) > 150: return r.fulfill(status=400, content_type='application/json', headers=h, body='{"code":400,"message":"computation exceeds limit (100000)"}')
            return r.fulfill(status=200, content_type='application/json', headers=h, body=cad({'type': 'Array', 'value': [row(k, names) for k in ids]}))
        n = 450 if args[0]['value'] == '0xe7fb03955ade55fa' else 60
        o = 1000 if LOCKED and args[0]['value'] != '0xe7fb03955ade55fa' else 0  # no C2 a smurf tem ids próprios (como na blockchain)
        return r.fulfill(status=200, content_type='application/json', headers=h, body=cad({'type': 'Array', 'value': [{'type': 'UInt64', 'value': str(k + o)} for k in range(1, n + 1)]}))
    pg.route('https://rest-mainnet.onflow.org/**', flow)
    return pg

LOCKED_IDS = set()  # Moments trancados na blockchain falsa (o teste C2 tranca todos)
def width(pg): return pg.evaluate('document.documentElement.scrollWidth')
def lineup_card(pg): return pg.locator('#tab-hoje .card').filter(has=pg.locator('button[data-k="lineup"], button[data-k="aovivo"]'))
def wait_opcoes(pg, ms=90000): pg.wait_for_function("() => !document.getElementById('opProg')", timeout=ms); pg.wait_for_timeout(200)
def store(pg, expr): return pg.evaluate('JSON.stringify(' + expr + ')')

with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ---------- A: primeiro utilizador cria o grupo e a run ----------
    pg = new_page(b, None)
    pg.goto('https://site.test/'); pg.wait_for_timeout(600)
    print('A entrada:', pg.locator('#gate').inner_text().replace('\n', ' | ')[:120])
    pg.screenshot(path=str(shots / 'entrada.png'))
    pg.click('button[data-action="auth-mode"]'); pg.wait_for_timeout(100)
    pg.fill('#auName', 'João'); pg.fill('#auEmail', 'joao@x.pt'); pg.fill('#auPass', '123')
    pg.click('#auSubmit'); pg.wait_for_timeout(300)
    print('A palavra-passe curta:', pg.locator('.err').inner_text())
    pg.fill('#auName', 'João'); pg.fill('#auEmail', 'joao@x.pt'); pg.fill('#auPass', 'segredo1')
    pg.click('#auSubmit'); pg.wait_for_timeout(400)
    print('A grupo vazio:', pg.locator('#gate').inner_text().replace('\n', ' | ')[:160])
    pg.click('#joinForm button[type="submit"]'); pg.wait_for_timeout(400)
    print('A perfil (nome preenchido):', pg.input_value('#pfName'))
    pg.fill('#pfTs', 'joao_ts'); pg.click('#profForm button[type="submit"]'); pg.wait_for_timeout(700)
    print('A sem runs:', pg.locator('#tab-hoje').inner_text().replace('\n', ' | ')[:120])
    go_aj(pg); pg.wait_for_timeout(300); go_sub(pg, 'ajustes', 'admin'); pg.wait_for_timeout(500)
    pg.fill('#invCode', 'amigos26'); pg.click('#inviteForm button'); pg.wait_for_timeout(300)
    # as runs já não se criam à mão (chegam da blockchain): o Admin tem as leituras do Top Shot
    print('A admin sem criar runs:', pg.locator('#newRunForm').count() == 0, '· leituras:', ' / '.join(pg.locator('#tab-ajustes button[data-action="ranks-go"]').all_inner_texts()))
    print('A base:', store(pg, '{runs: __FAKE_DB.tables.runs.map(r=>[r.id,r.active]), dias: __FAKE_DB.tables.run_days.length, convite: __FAKE_DB.tables.settings, membros: __FAKE_DB.tables.members, perfil: __FAKE_DB.tables.profiles}'))
    pg.wait_for_timeout(300); print('A tarefas:', pg.locator('#tab-ajustes .card').filter(has_text='Tarefas').inner_text().replace('\n', ' | '))
    pg.click('#tab-ajustes button[data-action="job-odds"]'); pg.wait_for_timeout(800)
    print('A pedir odds:', pg.locator('#toast').inner_text(), '·', pg.locator('#tab-ajustes .card').filter(has_text='Tarefas').inner_text().replace('\n', ' | '), '·', store(pg, '__FAKE_DB.tables.job_state'))
    print('A largura ajustes:', width(pg))
    pg.close()

    # ---------- B: amigo entra com o código e usa o planeador ----------
    pg = new_page(b, seeded())
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')  # dia 2, antes dos jogos (o dia 1 já fechou na blockchain)
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(400)
    pg.fill('#joinCode', 'errado'); pg.click('#joinForm button[type="submit"]'); pg.wait_for_timeout(300)
    print('B código errado:', pg.locator('.err').inner_text())
    pg.fill('#joinCode', 'AMIGOS26'); pg.click('#joinForm button[type="submit"]'); pg.wait_for_timeout(400)
    pg.click('#profForm button[type="submit"]'); pg.wait_for_timeout(900)
    print('B hoje sem plantel:', pg.locator('#tab-hoje').inner_text().replace('\n', ' | ')[:100])
    print('B resultado da blockchain aplicado:', store(pg, '(__FAKE_DB.tables.user_runs[0]||{}).plan'))
    pg.click('#t-plantel'); pg.wait_for_timeout(300)
    pg.locator('#plSub button[data-action="add-player"]').first.click(); pg.wait_for_timeout(200)
    pg.click('#sheetPanel button[data-action="paste-sheet"]'); pg.wait_for_timeout(200)
    pg.fill('#pasteText', 'Jokic 2\nWembanyama 3\nShai Gilgeous-Alexander 2\nLuka 2\nBrunson 3, Cade Cunningham 3\nSabonis 4\nGobert 5; Maxey 3\nJalen Johnson 4\nDaniels 5\nMobley 4\nChet 4\nLopez 5\nAnthony Edwards 3\nMitchell 3\nCurry 2\nSengun 4\nZzzz Inventado 1')
    pg.click('button[data-action="paste-preview"]'); pg.wait_for_timeout(200)
    print('B correspondências:', ' / '.join(pg.locator('#pasteOut li').all_inner_texts())[:500])
    pg.click('button[data-action="paste-apply"]'); pg.wait_for_timeout(1200)
    print('B plantel:', pg.locator('#plBody .pl-card').count(), 'jogadores · largura', width(pg))
    pg.screenshot(path=str(shots / 'plantel.png'))
    pg.locator('#plBody .pl-card').first.click(); pg.wait_for_timeout(200)
    pg.click('#sheetPanel button[data-action="uses"][data-d="1"]'); pg.wait_for_timeout(900)
    pg.click('#sheetPanel button[data-action="close-sheet"]')

    pg.click('#t-hoje'); pg.wait_for_timeout(500)
    print('B hoje:', pg.locator('.hero').inner_text().replace('\n', ' | ')[:200])
    print('B lineup:', pg.locator('#tab-hoje .list .row').count(), 'jogadores · largura', width(pg))
    pg.wait_for_timeout(800)
    tvs_ = [r.locator('.nm').inner_text() for r in pg.locator('.hero .list .row').all() if r.locator('.tv-tag').count()]
    print('B sem canal no plantel:', tvs_, '· ok' if not tvs_ else '· ERRO')
    # partilhar o lineup: imagem como o cartão (cabeçalho com o previsto e o anel da vitória)
    if pg.locator('#tab-hoje button[data-action="lu-share"]').count():
        pg.click('#tab-hoje button[data-action="lu-share"]'); pg.wait_for_timeout(4000)
        src_ = pg.locator('.share-img').get_attribute('src') if pg.locator('.share-img').count() else ''
        b64_ = pg.evaluate('''async (u) => { if (!u) return ''; const b = await (await fetch(u)).blob(); return await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(String(r.result).split(',')[1]); r.readAsDataURL(b); }); }''', src_)
        if b64_: (shots / 'partilha-lineup.png').write_bytes(base64.b64decode(b64_))
        wh_ = pg.evaluate('() => { const i = document.querySelector(".share-img"); return i ? [i.naturalWidth, i.naturalHeight] : null; }')
        # só a imagem: a folha já não mostra o texto
        tx_ = pg.locator('#sheetPanel').inner_text()
        print('B partilha sem texto:', '· ok' if 'Previsto' not in tx_ and 'de vitória' not in tx_ else '· ERRO')
        print('B imagem para partilhar:', wh_, '· ok' if wh_ and wh_[0] == 1080 and wh_[1] > 1100 else '· ERRO')
        # Android: a partilha é chamada logo no toque (a cópia do texto não fica à espera) e, se recusar imagem+texto,
        # tenta só a imagem antes de descarregar
        # Android: só a imagem (sem texto nem cópia, que fazia falhar a partilha) e nunca descarrega
        pg.evaluate('''() => { window._sh = []; window._dl = 0; navigator.clipboard.writeText = () => { window._sh.push('copiar'); return Promise.resolve(); };
          HTMLAnchorElement.prototype.click = function () { if (this.download) window._dl++; };
          navigator.canShare = () => true; navigator.share = d => { window._sh.push(Object.keys(d).sort().join('+')); return Promise.reject(Object.assign(new Error('x'), { name: 'NotAllowedError' })); }; }''')
        pg.click('#sheetPanel button[data-action="share-go"]'); pg.wait_for_timeout(600)
        sh_ = pg.evaluate('() => [window._sh, window._dl]')
        print('B partilha no Android:', sh_, '· ok' if sh_ == [['files'], 0] else '· ERRO')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(shots / 'hoje.png'))
    # ajuda ao toque: o (?) do lineup abre a explicação numa folha
    pg.locator('#tab-hoje button[data-action="help"][data-k="lineup"]').click(); pg.wait_for_timeout(200)
    print('B ajuda do lineup:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:160])
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    # Opções para hoje (antes dos jogos): o plano, tudo pelo dia, guardar um jogador
    pg.click('#tab-hoje button[data-action="opcoes"]'); wait_opcoes(pg)
    print('B opções:', ' // '.join(x.replace('\n', ' | ')[:200] for x in pg.locator('#sheetPanel .op-card').all_inner_texts()))
    pg.locator('#sheetPanel button[data-action="help"][data-k="opcoes"]').click(); pg.wait_for_timeout(200)
    print('B ajuda dentro da folha:', pg.locator('#sheetPanel #help-opcoes').count(), '·', pg.locator('#sheetPanel button[data-k="opcoes"]').get_attribute('aria-expanded'))
    pg.screenshot(path=str(shots / 'opcoes.png'), full_page=True)
    alt = pg.locator('#sheetPanel .op-card').filter(has_not_text='o melhor').locator('button[data-action="op-use"]')
    (alt if alt.count() else pg.locator('#sheetPanel button[data-action="op-use"]')).first.click(); pg.wait_for_timeout(1500)
    print('B opção escolhida:', pg.locator('#toast').inner_text(), '·', store(pg, '__FAKE_DB.tables.user_runs[0].plan.locks'), '·', store(pg, '__FAKE_DB.tables.user_runs[0].plan.bans'), '· hoje:', pg.locator('.hero .win-ring .wr-v').inner_text().replace('\n', ' '))
    pg.click('#tab-hoje button[data-action="opcoes"]'); wait_opcoes(pg)
    clear = pg.locator('#sheetPanel .op-card').filter(has_text='sem as tuas escolhas').locator('button[data-action="op-use"]')
    if clear.count():
        clear.click(); pg.wait_for_timeout(1200)
        print('B voltou ao plano:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.locks'), store(pg, '__FAKE_DB.tables.user_runs[0].plan.bans'))
    else:
        print('B opções (2.ª vez):', ' // '.join(x.replace('\n', ' | ')[:120] for x in pg.locator('#sheetPanel .op-card').all_inner_texts()))
        pg.click('#sheetPanel button[data-action="close-sheet"]')
    # ao vivo: passa sozinho quando o 1.º jogo começa (sem botão)
    print('B antes dos jogos:', pg.locator('.hero .jc-txt').inner_text().replace('\n', ' '))
    pg.clock.set_fixed_time('2026-10-22T02:40:00Z')
    pg.evaluate('document.dispatchEvent(new Event("visibilitychange"))')
    pg.wait_for_function('() => { const l = (__FAKE_DB.tables.user_runs[0].plan || {}).live; return l && Object.values(l)[0] && Object.keys(Object.values(l)[0].players || {}).length; }', timeout=15000)
    pg.wait_for_timeout(500)
    print('B ao vivo (sozinho):', pg.locator('.hero .jc-txt').inner_text().replace('\n', ' '))
    print('B ao vivo:', store(pg, 'Object.values(__FAKE_DB.tables.user_runs[0].plan.live)[0].players'))
    print('B placar ao vivo:', pg.locator('.hero .lv-sub').first.inner_text().replace('\n', ' '))
    rf_ = pg.locator('.hero button.live-rf')
    sb_ = []; pg.on('request', lambda rq: sb_.append(rq.url) if 'scoreboard' in rq.url else None)
    if rf_.count(): rf_.first.click(); pg.wait_for_timeout(1500)
    print('B botão atualizar também lê o placar dos jogos:', len(sb_), '· ok' if len(sb_) >= 2 else '· ERRO')  # (19 dez) ao vivo + jogos em baixo
    # iPhone: depois do teclado o ecrã fica mais curto; a app volta a medir sem perder o scroll nem a página (20 dez)
    vh_ = pg.evaluate("""() => { window.scrollTo(0, 200); const y = window.scrollY; const a = window.__vpHeal();
      Object.defineProperty(window, 'innerHeight', { configurable: true, get: () => 300 });
      const b = window.__vpHeal(); delete window.innerHeight; const app = document.getElementById('app');
      return [a, b, window.scrollY === y, getComputedStyle(app).display !== 'none', !!document.querySelector('.tabbar')]; }""")
    print('B iPhone volta a medir o ecrã depois do teclado:', vh_, '· ok' if vh_ == [False, True, True, True, True] else '· ERRO')
    chips_ = ' | '.join(pg.locator('.hero .lv-chip.on').all_inner_texts())
    print('B ao vivo sem canal no plantel:', pg.locator('.hero .lv-li .tv-tag').count(), '· ok' if pg.locator('.hero .lv-li .tv-tag').count() == 0 else '· ERRO')
    print('B botão atualizar ao vivo:', rf_.count(), chips_, '· ok' if rf_.count() == 1 and pg.locator('.hero button.live-rf[aria-busy="true"]').count() == 0 and 'Q2 5:12' in chips_ else '· ERRO')
    pg.locator('.hero').first.screenshot(path=str(shots / 'ao-vivo-atualizar.png'))

    go_run(pg); pg.wait_for_timeout(400)
    print('B run (prémios):', pg.locator('#tab-run .run-board').inner_text().replace('\n', ' | '), '// distribuição:', pg.locator('#tab-run .dist i').count(), 'barras ·', pg.locator('#tab-run .dist-legend').inner_text().replace('\n', ' '))
    pg.screenshot(path=str(shots / 'run-premios.png'), full_page=True)
    print('B run (página Tu):', ' | '.join(pg.locator('#tab-me .me-row').all_inner_texts()) if pg.locator('#tab-me .me-row').count() else pg.locator('#tab-run .me-back').inner_text().replace('\n', ' '))

    pg.click('#t-grupo'); pg.wait_for_timeout(2900)
    pg.click('button[data-action="group-refresh"]'); pg.wait_for_timeout(500)
    print('B grupo:', ' // '.join(pg.locator('#tab-grupo .gc tbody tr').all_inner_texts()).replace('\n', ' ')[:400])
    print('B grupo largura:', width(pg))
    pg.screenshot(path=str(shots / 'grupo.png'))
    pg.locator('#tab-grupo .gc tbody tr').first.click(); pg.wait_for_timeout(200)
    print('B folha amigo:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:200])
    pg.click('#sheetPanel button[data-action="close-sheet"]')

    go_aj(pg); pg.wait_for_timeout(400)
    # clique à velocidade humana: carregar, esperar, largar
    pg.fill('#pfTs2', '@outro_nome'); pg.fill('#pfFlow2', '0xe7fb03955ade55fa')
    box = pg.locator('#pfForm button[type="submit"]').bounding_box()
    pg.mouse.move(box['x'] + 10, box['y'] + 10); pg.mouse.down(); pg.wait_for_timeout(150); pg.mouse.up(); pg.wait_for_timeout(500)
    print('B perfil guardado (clique humano):', store(pg, '__FAKE_DB.tables.profiles.find(p=>p.user_id==="u-eu")'))
    print('B ajustes sem admin:', pg.locator('#inviteForm').count() == 0, '· secções:', pg.locator('#tab-ajustes h2').all_inner_texts())
    print('B resumo publicado:', store(pg, '__FAKE_DB.tables.summaries.find(s=>s.user_id==="u-eu")'))
    print('B plantel gravado:', store(pg, 'Object.keys(__FAKE_DB.tables.user_runs[0].roster).length'), 'jogadores')
    pg.click('#t-plantel'); pg.wait_for_timeout(300)
    pg.click('#tab-plantel button[data-action="sub"][data-sub="colecao"]'); pg.wait_for_timeout(300); 
    pg.click('#plSub button[data-action="wallet-sheet"]'); pg.wait_for_timeout(1500)
    print('B carteira:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:420])
    pg.screenshot(path=str(shots / 'carteira.png'))
    pg.click('#sheetPanel button[data-action="wallet-apply"]'); pg.wait_for_timeout(1200)
    print('B plantel depois da carteira:', store(pg, '{n: Object.keys(__FAKE_DB.tables.user_runs[0].roster).length, jokic: __FAKE_DB.tables.user_runs[0].roster["jokic"]}'))
    print('B escalões dos sets:', store(pg, '__FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection.sets'))
    pg.click('#plSub button[data-action="wallet-sheet"]'); pg.wait_for_timeout(1500)
    print('B ler outra vez:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:200])
    pg.click('#sheetPanel [data-action="close-sheet"]'); pg.wait_for_timeout(300)
    print('B usos pelo escalão:', store(pg, 'Object.fromEntries(Object.entries(__FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection.players).slice(0, 4).map(([k, c]) => [k, [c.bySet, c.uses]]))'))
    pg.wait_for_timeout(300)
    print('B coleção (sem o cartão dos escalões por set):', pg.locator('#plSub select[data-tier-set]').count() == 0, '·', pg.locator('#plSub .col-sum').inner_text().replace('\n', ' | ')[:200])
    # Coleção (9 dez): menus Ordenar/Mostrar; Duplicados (2+ Moments) e À venda (com o preço pedido)
    print('B coleção menus:', pg.locator('#plSub #colSortSel').count() == 1 and pg.locator('#plSub #colShowSel').count() == 1 and pg.locator('#plSub button[data-action="col-sort"]').count() == 0 or 'ERRO')
    pg.select_option('#colShowSel', 'sale'); pg.wait_for_timeout(300)
    vt = ' | '.join(pg.locator('#colList li').all_inner_texts()).replace('\n', ' ')
    print('B coleção à venda:', vt[:200], '· ok' if '$12.50' in vt and pg.locator('#colList li').count() == 2 else '· ERRO')
    pg.select_option('#colShowSel', 'dup'); pg.wait_for_timeout(300)
    dn = int(store(pg, 'Object.values(__FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection.players).filter(x => x.moments > 1).length'))
    print('B coleção duplicados:', pg.locator('#colList li').count(), 'jogadores ·', 'ok' if dn > 0 and pg.locator('#colList li:not(.col-lg)').count() == dn else 'ERRO (' + str(dn) + ')')  # + as lendas com 2 cartas
    pg.select_option('#colSortSel', 'name'); pg.wait_for_timeout(300)
    if os.environ.get('FB_SHOTS_COL'):
        for th in ['light', 'dark']:
            pg.emulate_media(color_scheme=th); pg.wait_for_timeout(300)
            pg.locator('#plSub .col-tools').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            bb = pg.locator('#plSub .col-tools').bounding_box(); lb = pg.locator('#colList').bounding_box()
            pg.screenshot(path=os.environ['FB_SHOTS_COL'] + '/col-' + th + '.png', clip={'x': 0, 'y': bb['y'] - 8, 'width': 390, 'height': min(560, lb['y'] + lb['height'] - bb['y'] + 16)})
        pg.emulate_media(color_scheme='light')
    pg.select_option('#colShowSel', ''); pg.select_option('#colSortSel', 'uses'); pg.wait_for_timeout(300)
    # escalão carta a carta: das cartas de um jogador, a melhor (Holo Icon, Legendary pela tiragem) passa a Common → usos 1
    name1 = [x['name'] for x in roster['players'].values()][1]; pid1 = list(roster['players'])[1]
    pg.click('#tab-plantel button[data-action="sub"][data-sub="plantel"]'); pg.wait_for_timeout(300)
    pg.locator('#plBody .pl-card').filter(has_text=name1).first.click(); pg.wait_for_timeout(300)
    cc = pg.locator('#sheetPanel .card').filter(has_text='As tuas cartas')
    print('B cartas de', name1 + ':', cc.inner_text().replace('\n', ' | ')[:260] if cc.count() else 'sem cartão', '· seletores:', pg.locator('#sheetPanel select[data-mo-tier]').count())
    if cc.count():
        fid = pg.locator('#sheetPanel select[data-mo-tier]').first.get_attribute('data-mo-tier')
        pg.select_option('#sheetPanel select[data-mo-tier="%s"]' % fid, 'Common'); pg.wait_for_timeout(900)
        print('B carta', fid, '→ Common:', pg.locator('#toast').inner_text(), '· Luka:', store(pg, '__FAKE_DB.tables.user_runs[0].roster["luka"] && __FAKE_DB.tables.user_runs[0].roster["luka"].uses'), '·', store(pg, '{mt: __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection.mt, usos: __FAKE_DB.tables.user_runs[0].roster["%s"].uses}' % pid1))
        print('B depois:', pg.locator('#sheetPanel .card').filter(has_text='As tuas cartas').locator('.list-head').inner_text().replace('\n', ' ')[:160])
        pg.locator('#sheetPanel button[data-action="help"][data-k="cartas"]').click(); pg.wait_for_timeout(200)
        print('B ajuda das cartas (na folha):', pg.locator('#sheetPanel #help-cartas').inner_text()[:120])
        pg.evaluate('document.querySelector("#sheetPanel .mo-row").scrollIntoView()'); pg.wait_for_timeout(100)
        pg.screenshot(path=str(shots / 'cartas.png'))
        pg.select_option('#sheetPanel select[data-mo-tier="%s"]' % fid, 'Rare+'); pg.wait_for_timeout(900)
        print('B carta → Rare+ (3 usos):', pg.locator('#toast').inner_text())
        pg.select_option('#sheetPanel select[data-mo-tier="%s"]' % fid, 'Legendary'); pg.wait_for_timeout(900)
        print('B carta', fid, '→ Legendary:', store(pg, '{mt: __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection.mt, usos: __FAKE_DB.tables.user_runs[0].roster["%s"].uses}' % pid1))
        print('B aprendido (Luka, 2 Holo Icon):', store(pg, '{usos: __FAKE_DB.tables.user_runs[0].roster["luka"] && __FAKE_DB.tables.user_runs[0].roster["luka"].uses, tl: __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection.tl}'), '·', pg.locator('#toast').inner_text())
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    go_aj(pg); pg.wait_for_timeout(300)
    pg.click('#tab-ajustes button[data-action="logout"]'); pg.wait_for_timeout(300)
    print('B depois de sair:', pg.locator('#auSubmit').inner_text())
    # Moments novos desde a última leitura: tira 3 da coleção guardada, entra outra vez e lê a carteira
    pg.evaluate('(() => { const c = __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection; Object.keys(c.items).slice(0, 3).forEach(k => delete c.items[k]); })()')
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    pg.click('#t-plantel'); pg.wait_for_timeout(300); pg.click('#tab-plantel button[data-action="sub"][data-sub="colecao"]'); pg.wait_for_timeout(300)
    pg.click('#plSub button[data-action="wallet-sheet"]'); pg.wait_for_timeout(1500)
    nn = pg.locator('#sheetPanel .note.info').filter(has_text='Moments novos')
    print('B Moments novos:', nn.inner_text().replace('\n', ' ')[:200] if nn.count() else 'ERRO sem aviso')
    pg.click('#sheetPanel button[data-action="wallet-apply"]'); pg.wait_for_timeout(300)
    print('B aviso ao guardar:', pg.locator('#toast').inner_text(), '· ok' if '+3' in pg.locator('#toast').inner_text() else '· ERRO')
    pg.wait_for_timeout(1000)
    go_aj(pg); pg.wait_for_timeout(300); pg.click('#tab-ajustes button[data-action="logout"]'); pg.wait_for_timeout(300)

    # ---------- C0 (1 dez): com várias contas, quando muda alguma coisa aparece logo uma pré-visualização do plano
    # (pesquisa local a partir do que se via) e depois o plano a sério, que a substitui ----------
    db = seeded(); T = db['tables']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'smurfs': [{'id': 's1', 'topshot_username': 'joao_smurf'}]})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in roster['players']}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    pg = new_page(b, db)
    pg.add_init_script("(() => { const h = window.__calcHist = []; let v = ''; Object.defineProperty(window, 'FB_CALC', { get: () => v, set: x => { v = x; h.push(x); }, configurable: true }); })()")
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate('window.__calcHist.length = 0')
    go_sub(pg, 'ajustes', 'prefs'); pg.wait_for_timeout(400)
    pg.click('#tab-ajustes button[data-action="form-level"][data-level="1.5"]'); pg.wait_for_timeout(6000)
    h0 = pg.evaluate('window.__calcHist.slice()')
    print('C0 pré-visualização com contas:', h0, '· ok' if 'previa' in h0 and 'fio' in h0 and h0.index('previa') < h0.index('fio') else '· ERRO')
    pg.close()

    # ---------- C: conta com uma smurf (coleções juntas, plano conjunto, transferências) ----------
    db = seeded(); T = db['tables']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa', 'smurfs': [{'id': 's1', 'topshot_username': 'joao_smurf', 'flow_address': '0x0000000000000a01'}]})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in roster['players']}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T['chain_results'].append({'user_id': 'u-eu', 'account': 's1', 'game_id': 'g1', 'chain_run_id': 'cr1', 'date': run['days'][0]['date'], 'points': 140, 'win': True, 'lineup': ['Nikola Jokić']})
    # mercado (tarefa "Mercado"): Jokić à venda e vendido
    T['market_asks'] = [{'listing_id': 'l1', 'nft_id': 1, 'price': 3.5, 'player': 'Nikola Jokić', 'player_id': 'nikola-jokic', 'tier': 'Common', 'serial': 9876, 'set_name': 'Base Set', 'active': True},
                        {'listing_id': 'l2', 'nft_id': 2, 'price': 2.25, 'player': 'Nikola Jokić', 'player_id': 'nikola-jokic', 'tier': 'Common', 'serial': 14001, 'set_name': 'Base Set', 'active': True},
                        {'listing_id': 'l3', 'nft_id': 3, 'price': 89, 'player': 'Nikola Jokić', 'player_id': 'nikola-jokic', 'tier': 'Rare', 'serial': 77, 'set_name': 'Metallic Gold LE', 'active': True},
                        {'listing_id': 'l4', 'nft_id': 4, 'price': 1, 'player': 'Nikola Jokić', 'player_id': 'nikola-jokic', 'tier': 'Common', 'serial': 5, 'set_name': 'Base Set', 'active': False}]
    T['market_sales'] = [{'listing_id': 's1', 'nft_id': 5, 'price': 2.4, 'sold_at': '2026-10-16T09:00:00Z', 'player': 'Nikola Jokić', 'player_id': 'nikola-jokic', 'tier': 'Common'},
                         {'listing_id': 's2', 'nft_id': 6, 'price': 95, 'sold_at': '2026-10-15T20:00:00Z', 'player': 'Nikola Jokić', 'player_id': 'nikola-jokic', 'tier': 'Rare'}]
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    print('C contas:', pg.locator('#tab-hoje .j-accs').inner_text().replace('\n', ' | ') if pg.locator('#tab-hoje .j-accs').count() else 'sem seletor')
    print('C a fazer (sem carteiras):', pg.locator('#tab-hoje .todo').inner_text().replace('\n', ' | ')[:300] if pg.locator('#tab-hoje .todo').count() else 'nada')
    print('C hoje (sem carteiras):', pg.locator('#tab-hoje .j-accs').inner_text().replace('\n', ' ')[:160], '//', ' / '.join(pg.locator('#tab-hoje .note').all_inner_texts())[:200])
    try: pg.wait_for_function('() => { const p = (__FAKE_DB.tables.user_runs[0] || {}).plan || {}; return p.smurfs && p.smurfs.s1 && p.smurfs.s1.played; }', timeout=15000)  # gravação atrasada pelo cálculo
    except Exception: pass
    print('C resultado da smurf lido:', store(pg, '{played: __FAKE_DB.tables.user_runs[0].plan.smurfs && __FAKE_DB.tables.user_runs[0].plan.smurfs.s1.played, jokic: __FAKE_DB.tables.user_runs[0].roster.jokic}'))
    pg.click('#t-plantel'); pg.wait_for_timeout(600)
    pg.click('#tab-plantel button[data-action="sub"][data-sub="colecao"]'); pg.wait_for_timeout(300); 
    pg.click('#plSub button[data-action="wallet-sheet"]'); pg.wait_for_timeout(2500)
    print('C carteiras:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:300])
    pg.screenshot(path=str(shots / 'smurf-carteiras.png'))
    pg.click('#sheetPanel button[data-action="wallet-apply"]'); pg.wait_for_timeout(2500)
    print('C coleção guardada:', store(pg, '(() => { const c = __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection; return { contas: c.accounts, jokic: c.players.jokic, sga: c.players.sga }; })()'))
    pg.screenshot(path=str(shots / 'smurf-plantel.png'), full_page=True)
    pg.click('#t-hoje'); pg.wait_for_timeout(800)
    print('C hoje:', pg.locator('#tab-hoje .j-accs').inner_text().replace('\n', ' ')[:200])
    print('C a fazer:', pg.locator('#tab-hoje .todo').inner_text().replace('\n', ' | ')[:400] if pg.locator('#tab-hoje .todo').count() else 'nada')
    print('C mandar hoje:', ' / '.join(pg.locator('#tab-hoje .card').nth(1).all_inner_texts()).replace('\n', ' | ')[:300])
    pg.click('#t-plantel'); pg.wait_for_timeout(300); pg.click('#tab-plantel button[data-action="sub"][data-sub="plantel"]'); pg.wait_for_timeout(300); pg.click('#t-hoje'); pg.wait_for_timeout(500)
    pg.screenshot(path=str(shots / 'smurf-hoje.png'), full_page=True)
    pg.click('#tab-hoje button[data-action="acc"][data-acc="s1"]'); pg.wait_for_timeout(500)
    print('C hoje smurf:', pg.locator('.hero').inner_text().replace('\n', ' | ')[:160], '// lineup:', ' / '.join(pg.locator('#tab-hoje .list .row .nm').all_inner_texts()))
    pg.screenshot(path=str(shots / 'smurf-hoje-s1.png'), full_page=True)
    # (21 dez) «Porquê» da conta principal: quem joga nessa noite na smurf (com o único Moment) não aparece como troca
    s1n_ = pg.locator('#tab-hoje .list .row .nm').all_inner_texts()
    pg.click('#tab-hoje button[data-action="acc"][data-acc="main"]'); pg.wait_for_timeout(400)
    pg.click('#tab-hoje button[data-action="sub"][data-sub="porque"]'); pg.wait_for_timeout(400)
    fora_ = [x.replace('\n', ' ') for x in pg.locator('#tab-hoje .basis-day .row').filter(has_text='Fora:').all_inner_texts()]
    bad_ = [f for f in fora_ if any(n in f for n in s1n_) and 'rende menos' in f]
    print('C porquê com smurf:', fora_, '· smurf leva:', s1n_, '· ok' if not bad_ and any('joga na conta' in f and '0%' not in f for f in fora_) else '· ERRO')
    pg.click('#tab-hoje button[data-action="sub"][data-sub="lineup"]'); pg.wait_for_timeout(300)
    pg.click('#tab-hoje button[data-action="acc"][data-acc="s1"]'); pg.wait_for_timeout(400)
    go_run(pg); pg.wait_for_timeout(300); go_sub(pg, 'run', 'contas'); pg.wait_for_timeout(500)
    trc = pg.locator('#tab-run .card').filter(has_text='Transferências')
    print('C transferências:', trc.inner_text().replace('\n', ' | ')[:400] if trc.count() else 'sem cartão')
    print('C a fazer por conta:', [x.replace('\n', ' ') for x in pg.locator('#tab-hoje .todo .todo-grp > span').all_inner_texts()])
    go_sub(pg, 'run', 'premios'); pg.wait_for_timeout(300)
    pg.click('#t-hoje'); pg.wait_for_timeout(400)
    print('C a fazer (com trocas):', pg.locator('#tab-hoje .todo').inner_text().replace('\n', ' | ')[:300] if pg.locator('#tab-hoje .todo').count() else 'nada')
    # mandar um Moment marcado como feito: o plano passa a contar com ele na outra conta (sai o "Mandar de")
    trk = pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[data-k*="|tr|"][aria-pressed="false"]')
    if trk.count():
        k0 = trk.first.get_attribute('data-k'); m0 = trk.count()
        pid_, acc_ = k0.split('|tr|')[1].split('|')[0], k0.split('>')[1].split('|')[0]
        pg.click('#tab-hoje button[data-action="acc"][data-acc="%s"]' % acc_); pg.wait_for_timeout(500)
        badge = lambda: pg.evaluate("(n) => [...document.querySelectorAll('#tab-hoje .row')].filter(r => r.textContent.includes(n) && r.textContent.includes('Mandar de')).length", nm_)
        nm_ = pg.evaluate("(id) => (__FAKE_DB.tables.user_runs[0].roster[id] || {}).name || id", pid_); nm_ = nm_.split(' ')[-1]
        b0 = badge()
        pg.click('#tab-hoje button[data-action="acc"][data-acc="main"]'); pg.wait_for_timeout(400)
        pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[data-k="%s"]' % k0).click(); pg.wait_for_timeout(2500)
        pg.click('#tab-hoje button[data-action="acc"][data-acc="%s"]' % acc_); pg.wait_for_timeout(500)
        print('C mandado (%s → %s): trocas por fazer %d → %d · "Mandar de" na conta %d → %d' % (pid_, acc_, m0, pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[data-k*="|tr|"][aria-pressed="false"]').count(), b0, badge()))
        pg.click('#tab-hoje button[data-action="acc"][data-acc="main"]'); pg.wait_for_timeout(400)
        pg.evaluate("localStorage.removeItem('fb-todo')")
    n0 = pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[aria-pressed="false"]').count()
    if n0:
        pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)').first.click(); pg.wait_for_timeout(300)
        pg.click('#tab-hoje .todo button[data-action="todo-show"]'); pg.wait_for_timeout(200); pg.locator('#tab-hoje .todo').screenshot(path=str(shots / 'a-fazer.png')); pg.click('#tab-hoje .todo button[data-action="todo-show"]'); pg.wait_for_timeout(200)
        n1 = pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[aria-pressed="false"]').count(); seen = pg.locator('#tab-hoje .todo button[data-action="todo-show"]').inner_text()
        saved = pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('fb-todo') || '{}')).length")
        go_run(pg); pg.wait_for_timeout(300); pg.click('#t-hoje'); pg.wait_for_timeout(400)
        n2 = pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[aria-pressed="false"]').count() if saved >= 1 else -1  # (o "mandado" de cima também conta)
        pg.click('#tab-hoje .todo button[data-action="todo-show"]'); pg.wait_for_timeout(200)
        pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[aria-pressed="true"]').first.click(); pg.wait_for_timeout(300)
        n3 = pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[aria-pressed="false"]').count()
        print('C a fazer com visto:', n0, '→', n1, '·', seen, '· guardado e de volta à Hoje:', n2, '· desmarcado:', n3, '· ok' if n1 == n0 - 1 and n2 == n1 and n3 == n0 else '· ERRO')
        n0m = pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[aria-pressed="false"]').count()
        # (1 dez) a bolinha em cima à direita marca todas de uma vez (e tocar outra vez desmarca)
        if pg.locator('#tab-hoje .todo .todo-all').count():
            pg.locator('#tab-hoje .todo .todo-all').click(); pg.wait_for_timeout(400)
            na = pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[aria-pressed="false"]').count()
            print('C marcar todas:', n0m, '→', na, '· ok' if na == 0 else '· ERRO')
        else: print('C marcar todas: só uma por fazer (sem bolinha)', n0m, '· ok' if n0m <= 1 else '· ERRO')
    else: print('C a fazer com visto: ERRO sem itens para marcar')
    pg.click('#tab-hoje button[data-action="opcoes"]'); wait_opcoes(pg, 120000)
    print('C opções smurf:', ' // '.join(x.replace('\n', ' | ')[:200] for x in pg.locator('#sheetPanel .op-card').all_inner_texts()))
    pg.click('#sheetPanel button[data-action="close-sheet"]')
    go_run(pg); pg.wait_for_timeout(500)
    print('C run prémios:', pg.locator('#tab-run .run-board').inner_text().replace('\n', ' | ')[:300])
    go_sub(pg, 'run', 'contas'); pg.wait_for_timeout(300); 
    print('C run contas:', pg.locator('#tab-run .card').first.inner_text().replace('\n', ' | ')[:300])
    print('C run transferências:', pg.locator('#tab-run .card').last.inner_text().replace('\n', ' | ')[:300])
    pg.screenshot(path=str(shots / 'smurf-run.png'), full_page=True)
    t0 = __import__('time').time()
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300); 
    pg.select_option('#buyModeSel', 'more'); pg.wait_for_timeout(200)
    pg.click('#plSub button[data-action="buy-run"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=120000)
    print('C compras com smurf (%.1f s):' % (__import__('time').time() - t0), ' // '.join(x.replace('\n', ' | ')[:400] for x in pg.locator('#buyOut .card').all_inner_texts()[:2]))
    pg.screenshot(path=str(shots / 'compras-smurf.png'), full_page=True)
    pg.select_option('#buyModeSel', 'new'); pg.wait_for_timeout(200)
    pg.click('#plSub button[data-action="buy-run"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=120000)
    names2 = [x.split('. ', 1)[-1] for x in pg.locator('#buyOut .buy-row .nm').all_inner_texts()]
    two = [x for x in pg.locator('#buyOut .buy-row').all_inner_texts() if '2.º ' in x or 'mesmo dia' in x]
    print('C compras Todos com smurf:', len(names2), 'candidatos ·', ', '.join(names2), '· 2.º Moment:', len(two))
    # preço máximo: só quem tem um Moment Rare à venda até esse preço (o Jokić Rare está a $89)
    pg.fill('#buyMax', '50'); pg.click('#plSub button[data-action="buy-run"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=120000)
    print('C compras até $50:', pg.locator('#buyOut').inner_text().replace('\n', ' | ')[:240])
    pg.fill('#buyMax', ''); pg.evaluate("document.getElementById('buyMax').dispatchEvent(new Event('input', {bubbles: true}))"); pg.evaluate("document.getElementById('buyMax').blur()")
    pg.wait_for_function("() => { const c = [...document.querySelectorAll('#plSub .card')].find(x => /Os Rare que mais compensam/.test(x.textContent)); return c && !/A testar|a atualizar/.test(c.textContent); }", timeout=180000)
    tips = pg.locator('#plSub .card').filter(has_text='Os Rare que mais compensam').inner_text().replace('\n', ' | ')
    print('C sugestões Rare com smurf:', tips[:400], '· 2.º Moment:', tips.count('2.º '))
    pg.click('#t-plantel'); pg.wait_for_timeout(300); pg.click('#tab-plantel button[data-action="sub"][data-sub="plantel"]'); pg.wait_for_timeout(300); 
    pg.click('#t-plantel'); pg.wait_for_timeout(500)
    pg.screenshot(path=str(shots / 'smurf-matriz.png'))
    print('C noites na outra conta (plano por dia):', pg.locator('#plSub .pl-days .s-ot').count(), '·', pg.locator('#plSub .legend').inner_text().replace('\n', ' '))
    # a página Tu com duas contas: uma linha por conta (30 nov)
    pg.click('#meBtn'); pg.wait_for_timeout(600)
    accs_ = pg.locator('#tab-me .me-acc').all_inner_texts()
    pg.screenshot(path=str(shots / 'tu-contas.png'))
    print('C Tu com várias contas:', [' '.join(x.split())[:50] for x in accs_], '· ok' if len(accs_) == 2 else '· ERRO')
    pg.click('#t-plantel'); pg.wait_for_timeout(500)
    pg.locator('#plBody .pl-card').filter(has_text='Jokić').first.click(); pg.wait_for_timeout(300)
    print('C folha Jokić:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:300])
    pg.wait_for_timeout(500); print('C mercado Jokić:', pg.locator('#sheetPanel .mkt-box').inner_text().replace('\n', ' | ') if pg.locator('#sheetPanel .mkt-box').count() else '-')
    print('C Jokić nas contas:', pg.locator('#sheetPanel .note').first.inner_text().replace('\n', ' | ') if pg.locator('#sheetPanel .note').count() else '-')
    # com Moments na coleção os usos de cada conta são os da melhor carta, sem stepper, e o que estava gravado à mão é apagado
    print('C usos fixos pela coleção:', ' / '.join(pg.locator('#sheetPanel .uses-fixed').all_inner_texts()), '· steppers:', pg.locator('#sheetPanel button[data-action="uses"]').count(), '· gravado:', store(pg, '__FAKE_DB.tables.user_runs[0].roster.jokic'))
    pg.click('#sheetPanel button[data-action="close-sheet"]')
    both = pg.evaluate('(() => { const col = __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection.players, r = __FAKE_DB.tables.user_runs[0].roster; return Object.keys(r).find(id => col[id] && col[id].owners && col[id].owners.main && col[id].owners.s1 && !(r[id].su && r[id].su.s1 != null)); })()')
    if both:
        pg.select_option('#plFilt', 'todos'); pg.wait_for_timeout(400)  # (2 dez) por defeito só mostra quem tem peso no dia
        pg.locator('#plSub .pl-card[data-id="' + both + '"]').click(); pg.wait_for_timeout(300)
        print('C Moments nas duas contas (' + both + '):', pg.locator('#sheetPanel .note').first.inner_text().replace('\n', ' | ')[:300] if pg.locator('#sheetPanel .note').count() else '-', '· usos por conta:', ' / '.join(pg.locator('#sheetPanel .stepper .v, #sheetPanel [data-action="uses"] ~ .v').all_inner_texts())[:80])
        pg.click('#sheetPanel button[data-action="close-sheet"]')
    # «Todas» (3 dez): as duas contas uma por baixo da outra, com o menu e o filtro só uma vez; tocar numa conta volta a ela
    pg.select_option('#plFilt', 'lineup'); pg.wait_for_timeout(300)
    pg.click('#plAcc button[data-v="all"]'); pg.wait_for_timeout(600)
    # (15 dez) uma lista só: cada jogador uma vez, com a letra da conta na faixa dos dias e os usos de cada conta
    ids_ = pg.eval_on_selector_all('#plBody .pl-card', 'els => els.map(e => e.dataset.id)'); al_ = pg.eval_on_selector_all('#plBody .pl-days i[data-rg]', 'els => els.map(e => +e.dataset.rg)')
    print('C plantel todas as contas:', len(ids_), sorted(set(al_)), 'menus:', pg.locator('#plBody #plFilt').count(), '· ok' if len(ids_) >= 3 and len(ids_) == len(set(ids_)) and pg.locator('#plBody .pl-acch').count() == 0 and 1 in al_ and 2 in al_ and pg.locator('#plBody #plFilt').count() == 1 and pg.locator('#plBody .legend').count() == 1 else '· ERRO')
    if os.environ.get('FB_SHOTS_COL'):
        pg.select_option('#plFilt', 'todos'); pg.wait_for_timeout(400)
        for th in ['light', 'dark']:
            pg.emulate_media(color_scheme=th); pg.wait_for_timeout(300)
            c_ = pg.locator('#plBody .card').first; c_.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            bb = c_.bounding_box(); pg.screenshot(path=os.environ['FB_SHOTS_COL'] + '/todas-lista-' + th + '.png', clip={'x': 0, 'y': bb['y'], 'width': 390, 'height': min(1400, bb['height'])}, full_page=True)
        pg.emulate_media(color_scheme='light'); pg.select_option('#plFilt', 'lineup'); pg.wait_for_timeout(300)
    # (15 dez) «Todas» na Tabela: uma tabela só, com a letra da conta que joga cada um em cada dia
    pg.select_option('#plFilt', 'todos'); pg.wait_for_timeout(300)
    plview(pg, 'valor'); pg.wait_for_timeout(600)
    nt_ = pg.locator('#plBody .hm-grid').count(); acl_ = pg.eval_on_selector_all('#plBody .hm-grid [data-rg]', 'els => els.map(e => +e.dataset.rg)'); us_ = pg.locator('#plBody .hm-grid .mx-name small').first.inner_text() if pg.locator('#plBody .hm-grid .mx-name small').count() else ''
    print('C tabela de todas:', nt_, sorted(set(acl_)), us_, '· ok' if nt_ == 1 and 1 in acl_ and 2 in acl_ and '·' in us_ else '· ERRO')
    # (15 dez) menus da conta e da vista; «Tabela + resultados»; a seta esconde os dias que passaram
    plview(pg, 'feito'); pg.wait_for_timeout(500)
    nh0_ = pg.locator('#plBody .hm-head > span').count(); hb_ = pg.locator('#plBody .pl-hide').count()
    if hb_: pg.click('#plBody .pl-hide'); pg.wait_for_timeout(400)
    nh1_ = pg.locator('#plBody .hm-head > span').count()
    d1_ = pg.locator('#plBody .hm-head > span').nth(1).inner_text().split('\n')[0].strip()
    print('C dias escondidos: o 1.º dia mostrado é o', d1_, '· ok' if d1_ == '2' else '· ERRO')  # (15 dez) o número é o do dia, não a posição
    if hb_: pg.click('#plBody .pl-hide'); pg.wait_for_timeout(400)
    print('C vista e dias passados: sem «Resultados» em Todas', pg.locator('#plRes').count(), 'colunas', nh0_, '→', nh1_, '· ok' if pg.locator('#plRes').count() == 0 and pg.locator('#plAcc button[data-v="all"]').get_attribute('aria-pressed') == 'true' and hb_ == 1 and nh1_ < nh0_ else '· ERRO')
    plview(pg, 'valor'); pg.wait_for_timeout(400)
    if os.environ.get('FB_SHOTS_COL'):
        for th in ['light', 'dark']:
            pg.emulate_media(color_scheme=th); pg.wait_for_timeout(300)
            c_ = pg.locator('#plBody .card').first; c_.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            c_.screenshot(path=os.environ['FB_SHOTS_COL'] + '/todas-tab-' + th + '.png')
        pg.emulate_media(color_scheme='light')
    pg.click('#plView button[data-v="plano"]'); pg.wait_for_timeout(400); pg.select_option('#plFilt', 'lineup'); pg.wait_for_timeout(300)
    pg.click('#plAcc button[data-v="main"]'); pg.wait_for_timeout(500)
    print('C plantel volta a uma conta:', pg.locator('#plBody .pl-acch').count(), '· ok' if pg.locator('#plBody .pl-acch').count() == 0 and pg.locator('#plBody .pl-card').count() else '· ERRO')
    # (15 dez) «Valem a pena na run»: no plano, ou com usos e um dia em que faz ≥ 10% do alvo (metade da parte de um)
    pg.select_option('#plFilt', 'todos'); pg.wait_for_timeout(300); nall_ = pg.locator('#plBody .pl-card').count()
    pg.select_option('#plFilt', 'run'); pg.wait_for_timeout(300); nrun_ = pg.locator('#plBody .pl-card').count()
    pg.select_option('#plFilt', 'peso'); pg.wait_for_timeout(300); npeso_ = pg.locator('#plBody .pl-card').count()
    print('C valem a pena na run:', nrun_, 'de', nall_, '(com peso no dia:', npeso_, ')', '· ok' if 0 < nrun_ <= nall_ and nrun_ >= npeso_ else '· ERRO')
    pg.select_option('#plFilt', 'lineup'); pg.wait_for_timeout(300)
    # (15 dez) as tuas contas: alcunha e cor de cada conta (só para ti); aparecem no seletor das contas
    go_aj(pg); pg.wait_for_timeout(400)
    pg.click('#tab-ajustes button[data-action="ap-color"][data-acc="s1"][data-v="#7C4DFF"]'); pg.wait_for_timeout(400)
    pg.fill('#apA_s1', 'Smurfinho'); pg.click('#apForm button[type="submit"]'); pg.wait_for_timeout(600)
    ap_ = store(pg, 'JSON.stringify(__FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").acc_prefs || null)')
    pg.click('#t-plantel'); pg.wait_for_timeout(500)
    sw_ = pg.locator('#plAcc button[data-v="s1"]'); swt_ = sw_.inner_text() if sw_.count() else ''
    # (15 dez) por agora a cor só aparece no «Todas»: no seletor só a alcunha
    pg.click('#plAcc button[data-v="all"]'); pg.wait_for_timeout(500); lg_ = pg.locator('#plBody .legend .acc-sw').evaluate_all('els => els.map(e => e.style.background)')
    print('C cor e alcunha das contas:', ap_, swt_, lg_, '· ok' if 'Smurfinho' in (ap_ or '') and '#7C4DFF' in (ap_ or '') and swt_.strip() == 'Smurfinho' and any('124, 77, 255' in x for x in lg_) else '· ERRO')
    pg.click('#plAcc button[data-v="main"]'); pg.wait_for_timeout(400)
    go_aj(pg); pg.wait_for_timeout(300); pg.fill('#apA_s1', ''); pg.click('#apForm button[type="submit"]'); pg.wait_for_timeout(500)
    pg.click('#t-plantel'); pg.wait_for_timeout(500)
    pg.select_option('#plFilt', 'todos'); pg.wait_for_timeout(300)
    one = pg.evaluate('(() => { const col = __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection.players; return Object.keys(__FAKE_DB.tables.user_runs[0].roster).find(id => !col[id]); })()')
    if one:
        pg.locator('#plSub .pl-card[data-id="' + one + '"]').click(); pg.wait_for_timeout(300)
        print('C um só Moment (' + one + '):', pg.locator('#sheetPanel .note').first.inner_text().replace('\n', ' | ')[:300] if pg.locator('#sheetPanel .note').count() else '-')
        pg.click('#sheetPanel button[data-action="close-sheet"]')
    go_aj(pg); pg.wait_for_timeout(400)
    pg.click('#tab-ajustes button[data-action="sm-add"]'); pg.wait_for_timeout(200)
    pg.fill('#smTs1', 'segunda'); pg.fill('#smFlow1', '0x123')
    pg.click('#pfForm button[type="submit"]'); pg.wait_for_timeout(400)
    print('C endereço inválido:', pg.locator('#toast').inner_text())
    pg.fill('#smFlow1', '0x0000000000000b02'); pg.click('#pfForm button[type="submit"]'); pg.wait_for_timeout(2500)
    print('C smurfs guardadas:', store(pg, '__FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").smurfs'))
    pg.screenshot(path=str(shots / 'smurf-ajustes.png'), full_page=True)
    print('C largura:', width(pg))
    # procura de um plano melhor em segundo plano: não muda nada sozinha, mostra a sugestão na Jornada
    pg.click('#t-hoje'); pg.wait_for_timeout(300)
    try:
        pg.wait_for_function('() => !!window.FB_IMP', timeout=150000); pg.wait_for_timeout(500)
        print('C procura de plano melhor:', pg.evaluate('JSON.stringify(window.FB_IMP)'), '· cartão:', pg.locator('#tab-hoje .card.better').count(), '· plano mudou sozinho:', store(pg, '!!(__FAKE_DB.tables.user_runs[0].plan || {}).hint'))
        if pg.locator('#tab-hoje .card.better').count():
            print('C plano melhor (cartão):', pg.locator('#tab-hoje .card.better').inner_text().replace('\n', ' | ')[:300])
            pg.click('#tab-hoje button[data-action="better-use"]'); pg.wait_for_timeout(6000)
            print('C usar o plano melhor:', pg.locator('#toast').inner_text(), '· guardado:', store(pg, '__FAKE_DB.tables.user_runs.filter(r => r.plan && r.plan.hint).map(r => r.user_id + "/" + r.run_id)'), '· cartão:', pg.locator('#tab-hoje .card.better').count())
    except Exception as e:
        print('C procura de plano melhor: não correu em 150 s')
    pg.click('#t-hoje'); pg.wait_for_timeout(600)
    # trocas: na Jornada já não há "Enviar no Top Shot" (mandam-se à mão, na Coleção); continuam as trocas a fazer
    nsend = pg.locator('#tab-hoje .todo .todo-send, #tab-hoje [data-action="tr-go"]').count(); ntr = pg.locator('#tab-hoje .todo .todo-grp-s').count()
    print('C trocas sem Enviar no Top Shot:', nsend, 'botões ·', ntr, 'grupos de trocas', '· ok' if nsend == 0 and ntr > 0 else '· ERRO')
    # (6 dez) cada grupo de trocas tem «Copiar nome» com o nome no Top Shot da conta que recebe; a principal chama-se
    # pelo nome dela no Top Shot (não «Principal»)
    grp_ = pg.locator('#tab-hoje .todo .todo-grp-s').all_inner_texts(); cps_ = pg.locator('#tab-hoje .todo .todo-copy').evaluate_all('bs => bs.map(b => b.dataset.v)')
    nick_ = store(pg, '((__FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu") || {}).topshot_username || "")').strip('"')
    if os.environ.get('FB_SHOTS_TODO'):
        pg.locator('#tab-hoje .todo').scroll_into_view_if_needed(); pg.evaluate('document.querySelector("#tab-hoje .todo").scrollIntoView({block: "start"})'); pg.wait_for_timeout(200)
        bb_ = pg.locator('#tab-hoje .todo').bounding_box(); bb_ = {'x': 0, 'y': max(0, bb_['y']), 'width': 390, 'height': min(bb_['height'], 520)}
        pg.screenshot(path=os.environ['FB_SHOTS_TODO'] + '/todo-claro.png', clip=bb_); pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(300); pg.screenshot(path=os.environ['FB_SHOTS_TODO'] + '/todo-escuro.png', clip=bb_); pg.emulate_media(color_scheme='light')
    print('C trocas: copiar o nome de quem recebe:', [g.replace('\n', ' ') for g in grp_], cps_, '· ok' if ntr and len(cps_) == ntr and all(cps_) and not any('Principal' in g for g in grp_ if nick_) else '· ERRO')
    pg.close()

    # ---------- C2: smurf com todos os Moments trancados (lock de 1 ano): nenhum se manda; cada conta só joga com os seus ----------
    LOCKED_IDS.update(list(range(1, 451)) + list(range(1001, 1061)) + [999999])
    db = seeded(); T = db['tables']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa', 'smurfs': [{'id': 's1', 'topshot_username': 'joao_smurf', 'flow_address': '0x0000000000000a01'}]})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in roster['players']}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    pg.click('#t-plantel'); pg.wait_for_timeout(600)
    pg.click('#tab-plantel button[data-action="sub"][data-sub="colecao"]'); pg.wait_for_timeout(300)
    pg.click('#plSub button[data-action="wallet-sheet"]'); pg.wait_for_timeout(2500)
    wtxt = pg.locator('#sheetPanel').inner_text()
    pg.locator('#sheetPanel').screenshot(path=str(shots / 'carteira-trancados.png'))
    print('C2 aviso ao ler a carteira:', [l for l in wtxt.split('\n') if 'rancad' in l][:3], '· ok' if 'Moments trancados' in wtxt and 'Nikola Jokić' in wtxt.split('Moments trancados', 1)[1] else '· ERRO')
    pg.click('#sheetPanel button[data-action="wallet-apply"]'); pg.wait_for_timeout(3500)
    nlk = store(pg, '(() => { const c = __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection; const v = Object.values(c.items); return [v.filter(x => x.lk).length, v.filter(x => !x.v).length]; })()')  # os à venda no mercado antigo (fora da carteira) não contam
    go_run(pg); pg.wait_for_timeout(300); go_sub(pg, 'run', 'contas'); pg.wait_for_timeout(800)
    trc = pg.locator('#tab-run .card').filter(has_text='Transferências')
    trt = trc.inner_text().replace('\n', ' | ')[:300] if trc.count() else 'sem cartão'
    pg.click('#t-hoje'); pg.wait_for_timeout(500)
    ntr = pg.locator('#tab-hoje .todo .todo-ck:not(.todo-all)[data-k*="|tr|"]').count()
    main_ids = set(json.loads(store(pg, '(() => { const c = __FAKE_DB.tables.profiles.find(p => p.user_id === "u-eu").collection; return Object.values(c.items).filter(x => x.a === "main").map(x => x.p); })()')))
    s1_lu = json.loads(store(pg, '(() => { const s = (__FAKE_DB.tables.user_runs[0].plan.smurfs || {}).s1 || {}; return (s.hold || {}).ids || []; })()'))
    pg.click('#tab-hoje button[data-action="acc"][data-acc="s1"]'); pg.wait_for_timeout(600)
    s1_names = pg.locator('#tab-hoje .list .row .nm').all_inner_texts()
    bad = [n for n in s1_names if any(n == (roster['players'][pid]['name'] if pid in roster['players'] else '') for pid in main_ids)]
    print('C2 trancados:', nlk, '· transferências:', trt[:160], '· "Mandar" no A fazer:', ntr, '· smurf joga com da principal:', bad, '· ok' if json.loads(nlk)[0] >= json.loads(nlk)[1] and ntr == 0 and not bad and all('Brunson' in x for x in trt.split(' | JB | ')[0:0]) and trc.locator('.row').filter(has_not_text='Brunson').count() == 0 else '· ERRO')
    # ficha de um jogador da principal: a carta diz "trancado" e não tem "Mandar…"
    pg.click('#tab-hoje button[data-action="acc"][data-acc="main"]'); pg.wait_for_timeout(500)
    pg.locator('#tab-hoje button[data-action="player"]').first.click(); pg.wait_for_timeout(700)
    pg.locator('#sheetPanel button', has_text='Cartas').first.click(); pg.wait_for_timeout(400)
    cards_txt = pg.locator('#sheetPanel').inner_text()
    print('C2 ficha: trancado', 'trancado' in cards_txt, '· Mandar…', pg.locator('#sheetPanel button[data-action="card-send"]').count(), '· ok' if 'trancado' in cards_txt and pg.locator('#sheetPanel button[data-action="card-send"]').count() == 0 else '· ERRO')
    pg.close()
    LOCKED_IDS.clear()

    # ---------- C3: "Não jogo" num dia: o plano não conta com ele, aparece o aviso e dá para voltar atrás ----------
    db = seeded(); T = db['tables']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in roster['players']}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    eb0 = pg.locator('#tab-hoje .hero .eyebrow').first.inner_text()
    pg.locator('#tab-hoje .hero button[data-action="day-off"]').click(); pg.wait_for_timeout(2500)
    off = store(pg, '__FAKE_DB.tables.user_runs[0].plan.off')
    note = pg.locator('#tab-hoje .off-note').inner_text() if pg.locator('#tab-hoje .off-note').count() else ''
    eb1 = pg.locator('#tab-hoje .hero .eyebrow').first.inner_text() if pg.locator('#tab-hoje .hero .eyebrow').count() else ''
    lu_next = pg.locator('#tab-hoje .hero .jc-list .nm').all_inner_texts()
    print('C3 não jogo hoje:', eb0.split('·')[0].strip(), '→', eb1.split('·')[0].strip(), '· aviso:', note[:80], '· guardado:', off, '· ok' if 'Não jogas hoje' in note and '"2026-10-21":true' in off.replace(' ', '') and eb1.startswith('Dia') and len(lu_next) == 5 else '· ERRO')
    strip2 = pg.locator('#tab-hoje .day-strip .ds').nth(1).inner_text().replace('\n', ' ')
    hl = pg.locator('#tab-hoje .hero').inner_text()
    print('C3 faixa e lineup do dia:', strip2, '· ok' if 'não' in strip2 and 'Lineup do dia desde' not in hl else '· ERRO')
    pg.screenshot(path=str(shots / 'nao-jogo.png'), full_page=False)
    print('C3 largura:', width(pg), '· ok' if width(pg) <= 390 else '· ERRO')
    pg.locator('#tab-hoje .off-note button[data-action="day-on"]').click(); pg.wait_for_timeout(2500)
    eb2 = pg.locator('#tab-hoje .hero .eyebrow').first.inner_text()
    print('C3 afinal jogo:', eb2.split('·')[0].strip(), '· ok' if eb2.startswith('Hoje') and not pg.locator('#tab-hoje .off-note').count() else '· ERRO')
    pg.close()

    # ---------- C4: três contas e o Jokić em duas: mais um Moment dele ainda conta (a 3.ª conta passa a jogá-lo) ----------
    db = seeded(); T = db['tables']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa',
                          'smurfs': [{'id': 's1', 'topshot_username': 'smurf_um'}, {'id': 's2', 'topshot_username': 'smurf_dois'}],
                          'collection': {'accounts': ['main', 's1', 's2'], 'players': {'jokic': {'owners': {'main': 1, 's1': 1}, 'uses': 2}}}})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in roster['players']}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300)
    pg.select_option('#buyModeSel', 'more'); pg.wait_for_timeout(200)
    pg.fill('#buySearch', 'Jok'); pg.wait_for_timeout(200)
    pg.click('#buyFound button[data-action="buy-pick"][data-id="jokic"]'); pg.wait_for_timeout(300)
    try: pg.wait_for_selector('#buyProg', state='detached', timeout=120000)
    except Exception: pass
    out = pg.locator('#buyOut').inner_text().replace('\n', ' | ')
    print('C4 Jokić em 2 de 3 contas:', out[:200], '· ok' if out.strip() and 'escalão acima' not in out else '· ERRO')
    pg.close()
    # nas 3 contas: diz que já há um por conta
    T['profiles'][-1]['collection']['players']['jokic']['owners'] = {'main': 1, 's1': 1, 's2': 1}
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300)
    pg.select_option('#buyModeSel', 'more'); pg.wait_for_timeout(200)
    pg.select_option('#buyUsesSel', '2'); pg.wait_for_timeout(200)
    pg.fill('#buySearch', 'Jok'); pg.wait_for_timeout(200)
    pg.click('#buyFound button[data-action="buy-pick"][data-id="jokic"]'); pg.wait_for_timeout(800)
    out = pg.locator('#buyOut').inner_text().replace('\n', ' | ')
    print('C4 Jokić nas 3 contas:', out[:200], '· ok' if '3 Moments' in out and 'tantos como as contas' in out else '· ERRO')
    pg.close()
    # 1 Rare (principal) e 2 Commons (smurf_dois): a 2.ª jogada de cada conta precisa do Rare, por isso um 2.º Rare ainda conta
    T['profiles'][-1]['collection']['players']['jokic']['owners'] = {'main': 1, 's2': 2}
    T['profiles'][-1]['collection']['items'] = {'f1': {'p': 'jokic', 'a': 'main', 's': 'Metallic Gold LE'}, 'f2': {'p': 'jokic', 'a': 's2', 's': 'Base Set'}, 'f3': {'p': 'jokic', 'a': 's2', 's': 'Base Set'}}
    T['profiles'][-1]['collection']['mt'] = {'f1': 'Rare', 'f2': 'Common', 'f3': 'Common'}
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300)
    pg.select_option('#buyModeSel', 'more'); pg.wait_for_timeout(200)
    pg.select_option('#buyUsesSel', '2'); pg.wait_for_timeout(200)
    pg.fill('#buySearch', 'Jok'); pg.wait_for_timeout(200)
    pg.click('#buyFound button[data-action="buy-pick"][data-id="jokic"]'); pg.wait_for_timeout(300)
    try: pg.wait_for_selector('#buyProg', state='detached', timeout=120000)
    except Exception: pass
    out = pg.locator('#buyOut').inner_text().replace('\n', ' | ')
    print('C4 Jokić 1 Rare + 2 Commons em 3 contas:', out[:200], '· ok' if out.strip() and 'escalão acima' not in out and '2.º Rare' in out else '· ERRO')
    pg.close()
    # avaliar com «Qualquer» (sem escolher escalão): testa cada escalão que serve, também o de 4 usos (não só o Rare)
    T['profiles'][-1]['collection']['players']['jokic']['owners'] = {'main': 1}
    T['profiles'][-1]['collection']['items'] = {'f1': {'p': 'jokic', 'a': 'main', 's': 'Metallic Gold LE'}}
    T['profiles'][-1]['collection']['mt'] = {'f1': 'Rare'}
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300)
    pg.fill('#buySearch', 'Jok'); pg.wait_for_timeout(200)
    pg.click('#buyFound button[data-action="buy-pick"][data-id="jokic"]'); pg.wait_for_timeout(300)
    try: pg.wait_for_selector('#buyProg', state='detached', timeout=180000)
    except Exception: pass
    out = pg.locator('#buyOut').inner_text().replace('\n', ' | ')
    nb_ = pg.locator('#buyOut .buy-card').count()
    print('C4 Jokić todos os escalões:', nb_, out[:260], '· ok' if nb_ >= 2 and 'Testei' in out and 'Legendary' in out else '· ERRO')
    pg.close()
    # suplente com smurfs: o Moment dele está só noutra conta → diz de onde mandar (ou em que conta já joga)
    T['profiles'][-1]['collection'] = {'accounts': ['main', 's1', 's2'], 'players': {pid: {'owners': {'s1': 1}, 'uses': 2} for pid in roster['players']}}
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    bz = pg.locator('#tab-hoje .bench-row')
    bt = bz.first.inner_text().replace('\n', ' ') if bz.count() else ''
    bn = bz.first.locator('.bnm').inner_text() if bz.count() else '?'
    td = pg.locator('#tab-hoje .todo').inner_text() if pg.locator('#tab-hoje .todo').count() else ''
    print('C4 suplente noutra conta:', bt[:140], '| para fazer:', bn in td, '· ok' if (('Mandar de' in bt and bn in td) or '⚠ joga na' in bt) else '· ERRO')
    # o suplente: todos os que podem ir (não só 8), com procura e «Ver todos»
    pg.locator('#tab-hoje .bench-row button').first.click(); pg.wait_for_timeout(800)
    nall_ = pg.locator('#benchList li[data-n]').count(); nvis_ = pg.locator('#benchList li[data-n]:not([hidden])').count()
    if pg.locator('#benchAllBtn').count(): pg.click('#benchAllBtn'); pg.wait_for_timeout(200)
    nvis2_ = pg.locator('#benchList li[data-n]:not([hidden])').count()
    last_ = pg.locator('#benchList li[data-n] .nm').last.inner_text() if nall_ else ''
    if pg.locator('#benchSearch').count(): pg.fill('#benchSearch', last_.split()[-1]); pg.wait_for_timeout(200)
    nq_ = pg.locator('#benchList li[data-n]:not([hidden])').count()
    print('C4 suplente: todos com procura:', nall_, nvis_, nvis2_, last_, nq_, '· ok' if nall_ > 8 and nvis_ == 8 and nvis2_ == nall_ and 1 <= nq_ < nall_ else '· ERRO')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # a mesma carta (uma só, no smurf_um) não pode ser suplente em duas contas; e o para fazer mostra o de cada conta
    # (a conta que tem a carta também conta: a 24 nov o único Sarr da JPolas era suplente na JPolas e na Main)
    seen_, sent_, warn_ = {}, [], ''
    for acc_ in ['main', 's2', 's1']:
        ch_ = pg.locator('#tab-hoje .acc-chip[data-acc="%s"]' % acc_)
        if ch_.count(): ch_.first.click(); pg.wait_for_timeout(1500)
        bz_ = pg.locator('#tab-hoje .bench-row')
        if bz_.count():
            seen_[acc_] = bz_.first.locator('.bnm').inner_text()
            if 'Mandar de' in bz_.first.inner_text(): sent_.append(seen_[acc_])
    # na última conta, os suplentes das outras aparecem na lista com aviso (dá para escolher na mesma)
    if pg.locator('#tab-hoje .bench-row button').count():
        pg.locator('#tab-hoje .bench-row button').first.click(); pg.wait_for_timeout(800)
        if pg.locator('#benchAllBtn').count(): pg.click('#benchAllBtn'); pg.wait_for_timeout(200)
        w_ = pg.locator('#benchList li[data-n]').filter(has_text='suplente na')
        warn_ = w_.first.locator('.nm').inner_text() if w_.count() else ''
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    td_ = pg.locator('#tab-hoje .todo').inner_text() if pg.locator('#tab-hoje .todo').count() else ''
    names_ = list(seen_.values())
    print('C4 suplente da mesma carta em 2 contas:', seen_, '| aviso:', warn_, '· ok' if len(names_) >= 2 and len(names_) == len(set(names_)) and all(n in td_ for n in sent_) and warn_ and warn_ in [n for a, n in seen_.items() if a != 's1'] else '· ERRO')
    pg.close()
    # marcado como mandado ANTES da última leitura da carteira (que o diz ainda na outra conta): volta a aparecer por fazer
    T['profiles'][-1]['collection']['read_at'] = '2026-10-21T14:00:00Z'
    old = {'run-1|tr|%s|s1>main|2026-10-21' % pid: 1760000000000 for pid in roster['players']}
    pg = new_page(b, db)
    pg.add_init_script("localStorage.setItem('fb-todo', %s)" % json.dumps(json.dumps(old)))
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    bz = pg.locator('#tab-hoje .bench-row')
    bt = bz.first.inner_text().replace('\n', ' ') if bz.count() else ''
    bn = bz.first.locator('.bnm').inner_text() if bz.count() else '?'
    nd_ = pg.locator('#tab-hoje .todo .todo-li:not(.done)').filter(has_text=bn).count()
    print('C4 marcado antes de ler a carteira:', bt[:80], '| por fazer:', nd_, '· ok' if ('Mandar de' not in bt or nd_ >= 1) else '· ERRO')
    pg.close()
    # já o jogou uma vez e aqui só tem um Common: a 2.ª jogada precisa do Rare, que está noutra conta → manda o Rare,
    # e aparece no «Para fazer»
    pids = list(roster['players'])
    T['profiles'][-1]['collection'] = {'accounts': ['main', 's1', 's2'], 'players': {pid: {'owners': {'main': 1, 's1': 1}, 'uses': 2} for pid in pids},
        'items': {**{'c' + str(i): {'p': pid, 'a': 'main', 's': 'Base Set'} for i, pid in enumerate(pids)}, **{'r' + str(i): {'p': pid, 'a': 's1', 's': 'Metallic Gold LE'} for i, pid in enumerate(pids)}},
        'mt': {**{'c' + str(i): 'Common' for i in range(len(pids))}, **{'r' + str(i): 'Rare' for i in range(len(pids))}}}
    T['user_runs'][0]['plan'] = {'played': {'2026-10-21': {'done': True, 'result': 'win', 'lineup': pids, 'edited': True}}}
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-22T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    bz = pg.locator('#tab-hoje .bench-row')
    bt = bz.first.inner_text().replace('\n', ' ') if bz.count() else ''
    bn = bz.first.locator('.bnm').inner_text() if bz.count() else '?'
    td = pg.locator('#tab-hoje .todo').inner_text() if pg.locator('#tab-hoje .todo').count() else ''
    print('C4 suplente precisa do Rare:', bt[:120], '| para fazer:', bn in td, '· ok' if (('Mandar o Rare de' in bt and bn in td) or '⚠ joga na' in bt) else '· ERRO')
    # depois do 1.º jogo do dia o lineup fecha: já não há nada a mandar para hoje (28 nov)
    ti0 = pg.locator('#tab-hoje .todo .todo-pl').count()
    pg.clock.set_fixed_time('2026-10-22T23:40:00Z'); go_run(pg); pg.wait_for_timeout(300); pg.click('#t-hoje'); pg.wait_for_timeout(800)
    ti1 = pg.locator('#tab-hoje .todo .todo-pl').count()
    print('C4 a fazer depois do 1.º jogo:', ti0, '→', ti1, '· ok' if ti0 and not ti1 else '· ERRO')
    T['user_runs'][0]['plan'] = {}
    pg.close()

    # ---------- C5: dobradinha do dia (vem em odds_days.players._dobra; o motor não a vê) ----------
    db = seeded(); T = db['tables']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa'})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in roster['players']}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    dob = {'legs': [{'k': 'ml', 't': 'POR', 'g': 'POR@MIL', 'home': 'MIL', 'away': 'POR', 'tip': '2026-10-22T00:00:00Z', 'o': 1.62, 'p': 0.62},
                    {'k': 'pr', 'who': 'Nikola Jokic', 'id': 'jokic', 'stat': 'reb', 'side': 'over', 'line': 11.5, 'g': 'DEN@PHX', 'home': 'PHX', 'away': 'DEN', 'tip': '2026-10-22T02:00:00Z', 'o': 1.27, 'p': 0.79}], 'o': 2.05, 'p': 0.49}
    x10 = {'legs': [dict(dob['legs'][0]), dict(dob['legs'][1]), {'k': 'ml', 't': 'BOS', 'g': 'BOS@NYK', 'home': 'NYK', 'away': 'BOS', 'tip': '2026-10-21T23:30:00Z', 'o': 1.9, 'p': 0.5},
                    {'k': 'ml', 't': 'LAL', 'g': 'GSW@LAL', 'home': 'LAL', 'away': 'GSW', 'tip': '2026-10-22T02:30:00Z', 'o': 2.1, 'p': 0.46}], 'o': 8.21 * 1.2, 'p': 0.11}
    for r in T['odds_days']:
        if r['date'] == '2026-10-21': r['players'] = dict(r['players'], _dobra=dob, _x10=x10)
    T['odds_days'] = [r for r in T['odds_days'] if r['date'] != '2026-10-20'] + [{'date': '2026-10-20', 'players': {'_dobra': dict(dob, res='win')}, 'updated_at': '2026-10-20T07:00:00Z'}]
    pg = new_page(b, db); pg.set_viewport_size({'width': 390, 'height': 844})
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    c = pg.locator('#tab-hoje .db-card'); ct = c.first.inner_text().replace('\n', ' | ') if c.count() else ''
    above = pg.evaluate("(() => { const a = document.querySelector('#tab-hoje .db-card'), b = document.querySelector('#tab-hoje .pick-card'), t = document.querySelector('#tab-hoje .todo'); return (!b || !!(a && (a.compareDocumentPosition(b) & 4))) && (!t || !!(a && (t.compareDocumentPosition(a) & 4))); })()")  # a fazer → dobradinha → pick
    if c.count(): c.first.screenshot(path=str(shots / 'dobradinha.png'))
    bold = c.first.locator('.db-leg .small b').all_inner_texts() if c.count() else []
    print('C5 dobradinha: equipas a negrito:', bold, '· ok' if bold[:2] == ['POR', 'DEN'] else '· ERRO')
    print('C5 dobradinha:', ct[:160], '· ok' if 'Degrau 2 de 8' in ct and 'Jokić +11,5 ressaltos' in ct and '2,05' in ct and 'POR' in ct and above else '· ERRO')
    pg.close()
    # a escada vem do dia anterior, mesmo de outra run: duas que bateram antes da run → degrau 4 (as contas da run ficam só desta)
    T['odds_days'] += [{'date': d, 'players': {'_dobra': dict(dob, res='win')}, 'updated_at': d + 'T07:00:00Z'} for d in ('2026-10-17', '2026-10-18')]
    pg = new_page(b, db); pg.set_viewport_size({'width': 390, 'height': 844})
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    c2 = pg.locator('#tab-hoje .db-card:not(.x10-card)'); ct2 = c2.first.inner_text().replace('\n', ' | ') if c2.count() else ''
    print('C5 escada do dia anterior:', ct2[-120:], '· ok' if 'Degrau 4 de 8' in ct2 and 'Nesta run: 1 de 1' in ct2 else '· ERRO')
    xc = pg.locator('#tab-hoje .x10-card'); xt = xc.first.inner_text().replace('\n', ' | ') if xc.count() else ''
    after = pg.evaluate("(() => { const a = document.querySelector('#tab-hoje .db-card:not(.x10-card)'), b = document.querySelector('#tab-hoje .x10-card'); return !!(a && b && (a.compareDocumentPosition(b) & 4)); })()")
    if xc.count(): xc.first.screenshot(path=str(shots / 'x10.png'))
    print('C5 x10 do dia:', xt[:160], '· ok' if 'x10 do dia' in xt and '4 apostas' in xt and '9,85' in xt and 'BOS' in xt and 'Baterem todas' in xt and after else '· ERRO')
    pg.close()
    # (26 dez) ao vivo (já começou o 1.º jogo) as apostas do dia continuam lá, no fim
    pg = new_page(b, db); pg.set_viewport_size({'width': 390, 'height': 844})
    pg.clock.set_fixed_time('2026-10-22T00:20:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    lvb_ = [pg.locator('#tab-hoje .lv-list').count(), pg.locator('#tab-hoje .db-card:not(.x10-card)').count(), pg.locator('#tab-hoje .x10-card').count()]
    print('C5 apostas ao vivo (ao vivo, dobradinha, x10):', lvb_, '· ok' if lvb_[0] > 0 and lvb_[1] == 1 and lvb_[2] == 1 else '· ERRO')
    pg.close()

    # ---------- D: admin apaga as runs de teste ----------
    db = seeded(); T = db['tables']
    T['runs'][0]['fictitious'] = False
    import time as _t
    T['chain_runs'].insert(0, {'id': 'cr-nova', 'name': 'Classic - Run 2 - NBA 2026-27 Season', 'run_start': int(_t.time()) - 3600, 'run_end': int(_t.time()) + 10 * 86400})
    for k in ('teste-261015', 'teste-261016'):
        T['runs'].append({'id': k, 'name': 'Run de teste', 'mode': 'classic', 'start_date': '2026-10-15', 'end_date': '2026-10-25', 'prizes': [], 'active': False, 'fictitious': True})
        T['run_days'].append({'run_id': k, 'date': '2026-10-16', 'objectives': [{'stat': 'pts', 'target': 120}], 'games': [], 'chain_game_id': None})
    pg = new_page(b, db)
    pg.on('dialog', lambda d: d.accept())
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'amigo@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(1500)
    go_aj(pg); pg.wait_for_timeout(400)
    go_sub(pg, 'ajustes', 'admin'); pg.wait_for_timeout(300)
    print('D sem botão para criar runs de teste:', pg.locator('#tab-ajustes button[data-action="test-run"]').count() == 0)
    pg.click('#tab-ajustes button[data-action="del-tests"]'); pg.wait_for_timeout(2000)
    print('D depois de apagar:', store(pg, '__FAKE_DB.tables.runs.map(r => r.id)'), '· botão:', pg.locator('#tab-ajustes button[data-action="del-tests"]').count())
    imp = pg.locator('#tab-ajustes .card').filter(has_text='por importar')
    print('D runs por importar:', imp.inner_text().replace('\n', ' | ')[:200] if imp.count() else 'nenhuma')
    if imp.count():
        imp.locator('button[data-action="chain-import"]').first.click(); pg.wait_for_timeout(2500)
        print('D run importada:', store(pg, '(() => { const r = __FAKE_DB.tables.runs.find(x => x.chain_run_id === "cr-nova") || {}; return { id: r.id, nome: r.name, ativa: r.active, dias: __FAKE_DB.tables.run_days.filter(d => d.run_id === r.id).length, outras_ativas: __FAKE_DB.tables.runs.filter(x => x.active).length }; })()'))
    pg.close()

    # ---------- E: lesões, em que se baseia, avisos e dicas de compra (run a sério) ----------
    import datetime
    db = seeded(); T = db['tables']
    T['runs'][0]['fictitious'] = False
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa'})
    mine = list(roster['players'])[:16]
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in mine + ['chet']}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    # Chet (OKC): sem o SGA mede muito mais (para o "substituto direto" do suplente); [jogos, min, pts, reb, ast, fg3, stl, blk, fgm, fga, tov]
    for p_ in T['nba_players']:
        if p_['id'] == 'chet': p_['avg'] = dict(p_['avg'], sem={'sga': [6, 34, p_['avg']['pts'] * 1.7, p_['avg']['reb'] * 1.2, 3, 2, 1, 2, 9, 18, 2]})
    T['chain_results'] = []
    now_iso = '2026-10-20T14:30:00Z'
    T['injuries'] = [
        {'id': 'maxey', 'name': 'Tyrese Maxey', 'team': 'PHI', 'status': 'out', 'label': 'Out', 'detail': 'Ankle', 'comment': 'Maxey will miss Tuesday.', 'return_date': None, 'updated_at': now_iso},
        {'id': 'sga', 'name': 'Shai Gilgeous-Alexander', 'team': 'OKC', 'status': 'dtd', 'label': 'Day-To-Day', 'detail': 'Knee · Tendinitis (left)', 'comment': 'SGA is questionable.', 'return_date': None, 'updated_at': now_iso},
    ]
    pg = new_page(b, db)
    sent = []
    def ntfy(r):
        sent.append(r.request.post_data)
        r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body='{}')
    pg.route('https://ntfy.sh/**', ntfy)
    # o Prime Video (lista da NBA, por cidades): BOS @ DET neste dia
    pg.route('**/data/prime-video.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({'games': []})))  # (vem do placar da ESPN: _prime)
    pg.clock.set_fixed_time('2026-10-20T15:00:00Z')  # dia 1, antes dos jogos
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    print('E lineup dia 1:', ' / '.join(lineup_card(pg).locator('.row .nm').all_inner_texts()))
    pg.wait_for_timeout(5000)
    print('E a fazer:', pg.locator('#tab-hoje .todo').inner_text().replace('\n', ' | ')[:300] if pg.locator('#tab-hoje .todo').count() else 'nada')
    if pg.locator('#tab-hoje button[data-action="fold"][data-k="jogos"][aria-expanded="false"]').count(): pg.click('#tab-hoje button[data-action="fold"][data-k="jogos"]'); pg.wait_for_timeout(300)
    gc = pg.locator('#tab-hoje .card').filter(has=pg.locator('.gcard'))
    if gc.count(): gc.first.screenshot(path=str(shots / 'jogos-de-hoje.png'))  # só quem joga hoje: já não há lista para abrir
    print('E jogos de hoje:', gc.first.inner_text().replace('\n', ' | ')[:240] if gc.count() else 'ERRO sem cartão', '· caras:', gc.first.locator('.face').count() if gc.count() else 0)
    gt_ = [x.inner_text().replace('\n', ' ') for x in pg.locator('#tab-hoje .gcard').all() if x.locator('.tv-tag').count()]
    st_ = [x for x in gt_ if 'SPORT TV' in x]; pv_ = [x for x in gt_ if 'Prime Video' in x]
    print('E jogos de hoje com o canal da Sport TV e o Prime Video:', gt_, '· ok' if len(st_) == 1 and 'SPORT TV 1' in st_[0] and len(pv_) == 1 and 'DET' in pv_[0] and 'BOS' in pv_[0] else '· ERRO')
    rk = lineup_card(pg).locator('.row').filter(has=pg.locator('.pill.risk'))
    print('E dia a dia no lineup:', rk.inner_text().replace('\n', ' ')[:160] if rk.count() else 'ERRO sem ⚠', '· ok' if rk.count() and 'se não jogar' not in rk.inner_text() and 'Dúvida 50%' in rk.inner_text() and 'Dia a dia' not in rk.inner_text() and lineup_card(pg).locator('.bench-row').count() else '· ERRO')  # com suplente não diz nada; com a %
    lineup_card(pg).screenshot(path=str(shots / 'lineup-lesao-pct.png'))
    # suplente: por baixo dos 5; entra pelo SGA (dia a dia); escolher outro na folha
    bz = lineup_card(pg).locator('.bench-row')
    print('E suplente:', bz.inner_text().replace('\n', ' ')[:160] if bz.count() else 'ERRO sem suplente', '· ok' if bz.count() and 'Gilgeous' not in bz.locator('.bnm').inner_text() and lineup_card(pg).locator('.bench-sep').count() == 1 and 'entra' not in bz.inner_text() and 'se não jogar' not in rk.inner_text() else '· ERRO')
    lineup_card(pg).screenshot(path=str(shots / 'suplente-claro.png'))
    pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(200); lineup_card(pg).screenshot(path=str(shots / 'suplente-escuro.png')); pg.emulate_media(color_scheme='light')
    if bz.count():
        bz.locator('button').click(); pg.wait_for_timeout(500)
        opts = pg.locator('#sheetPanel button[data-action="bench-pick"][data-id]:not([data-id=""])')
        pg.locator('#sheetPanel').screenshot(path=str(shots / 'suplente-folha.png'))
        dxl = pg.locator('#sheetPanel .bench-opt.dir'); dxt = dxl.inner_text().replace('\n', ' ') if dxl.count() else ''
        print('E substituto direto:', dxt[:160], '· ok' if 'Holmgren' in dxt and 'Direto' in dxt and 'com ele faz' in dxt and pg.locator('#sheetPanel .bench-add.on[aria-pressed="true"]').count() == 1 else '· ERRO')
        # tocar na linha abre a ficha do jogador; o «←» volta à lista do suplente
        n1 = pg.locator('#sheetPanel .bench-opt').nth(1).locator('.nm').inner_text()
        pg.locator('#sheetPanel .bench-opt').nth(1).click(); pg.wait_for_timeout(400)
        h3_ = pg.locator('#sheetPanel h3').first.inner_text() if pg.locator('#sheetPanel h3').count() else ''
        pg.click('#sheetPanel button[data-action="sheet-back"]'); pg.wait_for_timeout(400)
        print('E suplente → ficha do jogador:', h3_, '· ok' if n1 and (n1 in h3_ or h3_ in n1) and pg.locator('#benchList').count() and pg.locator('#sheetPanel .bench-add').count() else '· ERRO')
        n2 = opts.nth(1).locator('xpath=..').locator('.nm').inner_text() if opts.count() > 1 else ''
        if n2: opts.nth(1).click(); pg.wait_for_timeout(500)
        print('E suplente escolhido:', n2, '· ok' if n2 and n2 == lineup_card(pg).locator('.bench-row .bnm').inner_text() else '· ERRO')
    pg.click('#tab-hoje button[data-action="opcoes"]'); wait_opcoes(pg, 120000)
    tt = pg.locator('#sheetPanel .op-card h2').all_inner_texts()
    print('E sugestões com dúvida:', ' | '.join(tt), '·', ' / '.join(pg.locator('#sheetPanel .op-card .c-warn').all_inner_texts())[:120], '· ok' if any('Sem riscos' in t for t in tt) else '· ERRO sem alternativa sem riscos')
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(300)
    print('E lesões e forma (fechado):', pg.locator('#tab-hoje .card').filter(has_text='Lesões e forma').inner_text().replace('\n', ' | ')[:200])
    pg.click('#tab-hoje button[data-action="fold"][data-k="lesoes"]'); pg.wait_for_timeout(300)
    print('E lesões e forma:', pg.locator('#tab-hoje .card').filter(has_text='Lesões e forma').inner_text().replace('\n', ' | ')[:400])
    # Jornada: faixa com os dias da run; um dia mais à frente mostra a previsão do plano para esse dia
    print('E faixa dos dias:', ' · '.join(x.replace('\n', ' ') for x in pg.locator('#tab-hoje .day-strip .ds').all_inner_texts()), '· com lesão:', pg.locator('#tab-hoje .ds .ds-inj').count())
    pg.locator('#tab-hoje .day-strip .ds').nth(3).click(); pg.wait_for_timeout(300)
    print('E dia 4:', pg.locator('.hero').inner_text().replace('\n', ' | ')[:220], '· opções:', pg.locator('#tab-hoje button[data-action="opcoes"]').count(), '· a fazer:', pg.locator('#tab-hoje .todo').count(),
          '· jogos:', pg.locator('#tab-hoje .card h2').filter(has_text='Jogos').all_inner_texts())
    print('E dia 4 lesões:', pg.locator('#tab-hoje .card').filter(has_text='Lesões e forma').inner_text().replace('\n', ' | ')[:300] if pg.locator('#tab-hoje .card').filter(has_text='Lesões e forma').count() else '-')
    pg.click('#tab-hoje button[data-action="sub"][data-sub="porque"]'); pg.wait_for_timeout(300)
    print('E dia 4 porquê:', pg.locator('#tab-hoje .basis-day .list-head').first.inner_text().replace('\n', ' '), '·', pg.locator('#tab-hoje .basis-day .pv .u').first.inner_text() if pg.locator('#tab-hoje .basis-day .pv .u').count() else '-')
    pg.click('#tab-hoje button[data-action="sub"][data-sub="lineup"]'); pg.wait_for_timeout(200)
    pg.screenshot(path=str(shots / 'jornada-dia4.png'), full_page=True)
    pg.click('#t-hoje'); pg.wait_for_timeout(300)
    print('E tocar em Jornada volta ao próximo dia:', pg.locator('.hero .eyebrow').inner_text(), '·', pg.locator('#tab-hoje .ds[aria-pressed="true"]').inner_text().replace('\n', ' '))
    # suplente do último dia com suplente: ninguém que os lineups dos dias antes já gastam todo (aqui todos têm 2 usos)
    nds_ = pg.locator('#tab-hoje .day-strip .ds').count(); per_ = []; bo_ = []
    for i_ in range(nds_):
        pg.locator('#tab-hoje .day-strip .ds').nth(i_).click(); pg.wait_for_timeout(250)
        per_.append((lineup_card(pg).locator('.row .nm').all_inner_texts(), lineup_card(pg).locator('.bench-row button').count() > 0))
    last_ = max([i_ for i_, x in enumerate(per_) if x[1]] or [0])
    cnt_ = {}
    for ns_, _ in per_[:last_]:
        for n_ in ns_: cnt_[n_] = cnt_.get(n_, 0) + 1
    pg.locator('#tab-hoje .day-strip .ds').nth(last_).click(); pg.wait_for_timeout(250)
    if lineup_card(pg).locator('.bench-row button').count():
        lineup_card(pg).locator('.bench-row button').first.click(); pg.wait_for_timeout(500)
        if pg.locator('#benchAllBtn').count(): pg.click('#benchAllBtn'); pg.wait_for_timeout(200)
        bo_ = pg.locator('#benchList .bench-opt .nm').all_inner_texts()
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    gone_ = [n_ for n_ in bo_ if cnt_.get(n_, 0) >= 2]
    print('E suplente do dia', last_ + 1, 'com usos:', len(bo_), 'opções · sem usos:', gone_, '· ok' if last_ > 3 and bo_ and not gone_ else '· ERRO')
    pg.click('#t-hoje'); pg.wait_for_timeout(300)
    for _ in range(60):
        if pg.locator('#tab-hoje .card').filter(has_text='Melhores compras').count(): break
        pg.wait_for_timeout(500)
    buy = pg.locator('#tab-hoje .card').filter(has_text='Melhores compras')
    print('E melhores compras (Jornada):', buy.inner_text().replace('\n', ' | ')[:300] if buy.count() else 'nenhuma', '· fotos:', buy.locator('.face').count() if buy.count() else 0)
    pg.screenshot(path=str(shots / 'hoje-completo.png'), full_page=True)
    go_run(pg); pg.wait_for_timeout(500)
    print('E run prémios:', ' // '.join(x.replace('\n', ' | ')[:250] for x in pg.locator('#tab-run .card').all_inner_texts()[:2]))
    pg.screenshot(path=str(shots / 'run-premios-2.png'), full_page=True)
    print('E run sem compras (uma casa só, Comprar):', pg.locator('#tab-run button[data-action="buy-open"]').count() == 0)
    pg.click('#t-hoje'); pg.wait_for_timeout(400)
    if pg.locator('#tab-hoje .buy-more-link').count():
        pg.locator('#tab-hoje .buy-more-link').first.click(); pg.wait_for_timeout(500)
        print('E abrir melhor compra:', pg.locator('#plSubBar button[aria-selected="true"]').inner_text(), '·', pg.locator('#plSub .card').first.inner_text().replace('\n', ' | ')[:200])
        pg.click('#t-hoje'); pg.wait_for_timeout(400)
    print('E linhas com lesão:', ' / '.join(x.replace('\n', ' ') for x in pg.locator('#tab-hoje .row').filter(has=pg.locator('.pill.duv, .pill.fora, .pill.dout')).all_inner_texts())[:300])
    # «Pouco provável» (Doubtful) a vermelho, «Dúvida» a amarelo
    cl_ = pg.evaluate('''() => { const mk = c => { const s = document.createElement('span'); s.className = 'pill ' + c; document.body.appendChild(s); const v = getComputedStyle(s).color; s.remove(); return v; };
      const t = document.createElement('span'); t.style.color = 'var(--bad)'; document.body.appendChild(t); const bad = getComputedStyle(t).color; t.style.color = 'var(--warn)'; const warn = getComputedStyle(t).color; t.remove(); return [mk('dout'), mk('duv'), bad, warn]; }''')
    print('E Pouco provável a vermelho:', cl_, '· ok' if cl_[0] == cl_[2] and cl_[0] != cl_[1] else '· ERRO')
    pg.click('#tab-hoje button[data-action="sub"][data-sub="porque"]'); pg.wait_for_timeout(300); 
    print('E em que se baseia:', pg.locator('#tab-hoje .basis-day').inner_text().replace('\n', ' | ')[:900])
    pg.screenshot(path=str(shots / 'hoje-baseia.png'), full_page=True)
    print('E próximos lineups publicados:', store(pg, 'Object.keys((__FAKE_DB.tables.user_runs[0].plan.next || {}).main || {})'))
    pg.locator('#tab-hoje .basis-day button[data-action="player"]').first.click(); pg.wait_for_timeout(300)
    print('E ficha (partes):', ' | '.join(pg.locator('#sheetPanel .ptabs button').all_inner_texts()), '· resumo visível:', pg.locator('#sheetPanel .ptab[data-ptab="res"]').is_visible(), '· foto:', pg.locator('#sheetPanel .face').count())
    # (17 dez) Últimos jogos: tocar num jogo abre a ficha desse jogo (ESPN: placar do dia → jogo pelo adversário)
    if pg.locator('#sheetPanel button[data-action="ptab"][data-v="jogos"]').count():
        pg.click('#sheetPanel button[data-action="ptab"][data-v="jogos"]'); pg.wait_for_timeout(200)
        gr_ = pg.locator('#sheetPanel tr[data-action="game-past"]').first
        gd_, go_, gt_ = gr_.get_attribute('data-date'), gr_.get_attribute('data-opp'), gr_.get_attribute('data-team')
        def espn_past(r):
            u_ = r.request.url; H_ = {'access-control-allow-origin': '*'}
            if 'scoreboard' in u_:
                evs = [{'id': '777', 'status': {'type': {'state': 'post'}}, 'competitions': [{'competitors': [{'homeAway': 'away', 'team': {'abbreviation': go_}, 'score': '120'}, {'homeAway': 'home', 'team': {'abbreviation': gt_}, 'score': '90'}]}]}] if 'dates=' + gd_.replace('-', '') in u_ else []
                return r.fulfill(status=200, content_type='application/json', headers=H_, body=json.dumps({'events': evs}))
            summ = {'header': {'competitions': [{'competitors': [{'homeAway': 'away', 'team': {'abbreviation': go_}, 'score': '120'}, {'homeAway': 'home', 'team': {'abbreviation': gt_}, 'score': '90'}], 'status': {'type': {'state': 'post'}}}]},
                    'boxscore': {'players': [{'team': {'abbreviation': go_}, 'statistics': [{'labels': ['MIN', 'PTS', 'FG', 'REB', 'AST', 'PF'], 'athletes': [{'athlete': {'displayName': 'Beltrano', 'shortName': 'B. Beltrano'}, 'stats': ['34', '31', '11-20', '6', '7', '2']}, {'athlete': {'displayName': 'Sicrano', 'shortName': 'S. Sicrano'}, 'stats': ['28', '12', '5-9', '11', '1', '4']}]}]},
                                             {'team': {'abbreviation': gt_}, 'statistics': [{'labels': ['MIN', 'PTS', 'FG', 'REB', 'AST', 'PF'], 'athletes': [{'athlete': {'displayName': 'Fulano', 'shortName': 'F. Fulano'}, 'stats': ['20', '5', '2-7', '2', '4', '5']}, {'athlete': {'displayName': 'Zé Ninguém', 'shortName': 'Z. Ninguém'}, 'didNotPlay': True, 'reason': 'DNP-CD', 'stats': []}]}]}]}}
            return r.fulfill(status=200, content_type='application/json', headers=H_, body=json.dumps(summ))
        pg.route('https://site.api.espn.com/**', espn_past)  # por cima da rota normal (sai a seguir)
        gr_.click(); pg.wait_for_timeout(800)
        gb_ = pg.locator('#sheetPanel').inner_text().replace('\n', ' ')
        print('E ficha do jogo (Últimos jogos):', gd_, go_, gt_, '|', gb_[:160], '· ok' if 'F. Fulano' in gb_ and '120' in gb_ and 'PF' in gb_ and 'FG' in gb_ and '2-7' in gb_ else '· ERRO')
        # (29 dez) as duas equipas juntas, ordenadas por PTS; ordenar por REB; só uma equipa; quem não jogou fica no fim
        nm_ = lambda: [x.strip() for x in pg.locator('#gbBox tbody th .cn').all_inner_texts()]
        o1_ = nm_(); pg.click('#gbBox button[data-action="gb-sort"]:has-text("REB")'); pg.wait_for_timeout(200); o2_ = nm_()
        pg.click('#gbBox button[data-action="gb-sort"]:has-text("REB")'); pg.wait_for_timeout(200); o3_ = nm_()
        pg.click('#gbBox button[data-action="gb-team"][data-v="' + gt_ + '"]'); pg.wait_for_timeout(200); o4_ = nm_()
        print('E ficha do jogo ordenar:', o1_, o2_, o3_, o4_, '· ok' if o1_[:3] == ['B. Beltrano', 'S. Sicrano', 'F. Fulano'] and o2_[:3] == ['S. Sicrano', 'B. Beltrano', 'F. Fulano'] and o3_[0] == 'F. Fulano' and o3_[-1] == 'Z. Ninguém' and o4_ == ['F. Fulano', 'Z. Ninguém'] else '· ERRO')
        pg.click('#gbBox button[data-action="gb-team"][data-v="all"]'); pg.click('#gbBox button[data-action="gb-sort"]:has-text("PTS")'); pg.wait_for_timeout(200)
        # (31 dez) ordenar por uma coluna da direita não faz a tabela voltar ao início
        x1_ = pg.evaluate("() => { const w = document.querySelector('#gbBox .cmp-wrap'); w.scrollLeft = w.scrollWidth; return w.scrollLeft; }")
        pg.locator('#gbBox button[data-action="gb-sort"]').last.click(); pg.wait_for_timeout(200)
        x2_ = pg.evaluate("() => document.querySelector('#gbBox .cmp-wrap').scrollLeft")
        print('E ficha ordenar sem saltar:', x1_, x2_, '· ok' if x1_ > 0 and abs(x2_ - x1_) < 2 else '· ERRO')
        for th_ in ['light', 'dark']:
            pg.evaluate("t => document.documentElement.setAttribute('data-theme', t)", th_); pg.wait_for_timeout(200); pg.screenshot(path='/home/claude/work/gbox-%s.png' % th_)
        pg.unroute('https://site.api.espn.com/**', espn_past)
        pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(300)
        pg.locator('#tab-hoje .basis-day button[data-action="player"]').first.click(); pg.wait_for_timeout(300)
    pg.click('#sheetPanel button[data-action="ptab"][data-v="porque"]'); pg.wait_for_timeout(200)
    print('E ficha (em que se baseia):', pg.locator('#sheetPanel .basis').inner_text().replace('\n', ' | ')[:700])
    print('E odds com a hora da leitura:', '· ok' if re.search(r'Odds de [^|]*lidas (há|agora)', pg.locator('#sheetPanel .basis').inner_text()) else '· ERRO')  # (17 dez)
    pg.screenshot(path=str(shots / 'ficha-baseia.png'), full_page=True)
    pg.click('#sheetPanel button[data-action="close-sheet"]')
    pg.click('#tab-hoje button[data-action="sub"][data-sub="comparar"]'); pg.wait_for_timeout(300); 
    print('E comparar (hoje):', pg.locator('#tab-hoje table.cmp tbody tr').count(), 'jogadores · jogos seguidos:', pg.locator('#tab-hoje table.cmp tbody tr').filter(has_text='2.º seguido').count())
    pg.click('#tab-hoje button[data-action="cmp-sort"][data-col="l5"]'); pg.wait_for_timeout(300)
    print('E comparar ordenado:', pg.locator('#tab-hoje table.cmp thead button[aria-sort="descending"]').inner_text())
    pg.locator('#tab-hoje table.cmp tbody tr').filter(has_text='Gilgeous').click(); pg.wait_for_timeout(300)
    print('E ficha SGA (lesão):', pg.locator('#sheetPanel .note').first.inner_text().replace('\n', ' | ')[:300], '//', pg.locator('#sheetPanel .basis').inner_text().replace('\n', ' | ')[:400])
    pg.screenshot(path=str(shots / 'ficha-lesao.png'), full_page=True)
    pg.click('#sheetPanel button[data-action="close-sheet"]')
    pg.click('#tab-hoje button[data-action="sub"][data-sub="lineup"]'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(shots / 'hoje-lineup.png'), full_page=True)
    pg.click('#t-plantel'); pg.wait_for_timeout(500)
    pg.click('#tab-plantel button[data-action="sub"][data-sub="plantel"]'); pg.wait_for_timeout(300)
    print('E sem botão Acertar usos:', pg.locator('#plSub button[data-action="uses-sheet"]').count() == 0)
    pg.fill('#rosterFilter', 'lebron'); pg.wait_for_timeout(300)
    pg.locator('#plBody .pl-card').first.click(); pg.wait_for_timeout(300)
    pg.locator('#sheetPanel button[data-action="uses"][data-d="1"]').first.click(); pg.wait_for_timeout(150)
    pg.locator('#sheetPanel button[data-action="uses"][data-d="1"]').first.click(); pg.wait_for_timeout(2500)
    print('E usos na ficha (LeBron):', store(pg, '__FAKE_DB.tables.user_runs[0].roster.lebron'), '· mostrado:', pg.locator('#sheetPanel output').first.inner_text())
    pg.screenshot(path=str(shots / 'ficha-usos.png'))
    pg.click('#sheetPanel button[data-action="close-sheet"]')
    pg.fill('#rosterFilter', ''); pg.wait_for_timeout(300)
    print('E sub-separadores do plantel:', pg.locator('#plSubBar').inner_text().replace('\n', ' | '))
    pg.click('#tab-plantel button[data-action="sub"][data-sub="lesoes"]'); pg.wait_for_timeout(300); 
    lz_ = pg.locator('#plSub').inner_text()
    print('E lesões:', lz_.replace('\n', ' | ')[:400])
    # (27 nov) hoje com a %, o plantel no resto da run com a faixa dos dias e a procura que filtra tudo
    nd_ = pg.locator('#plSub .inj-run .inj-d').count() + pg.locator('#plSub .inj-gone button').count()
    pg.fill('#injSearch', 'shai'); pg.wait_for_timeout(200)
    vis_ = [x for x in pg.locator('#plSub .inj-f > li[data-n]:visible .nm').all_inner_texts()]
    pg.fill('#injSearch', ''); pg.wait_for_timeout(200)
    # (3 dez) ao tocar na procura, a caixa sobe para o cimo do ecrã (com o teclado, os resultados ficavam escondidos)
    pg.evaluate('document.activeElement.blur(); window.scrollTo(0, 0)'); pg.wait_for_timeout(400); y0_ = pg.locator('#injSearch').bounding_box()['y']
    pg.click('#injSearch'); pg.wait_for_timeout(900); y1_ = pg.locator('#injSearch').bounding_box()['y']; kb_ = pg.evaluate('document.body.classList.contains("kb-search")')
    pg.evaluate('document.activeElement.blur()'); pg.wait_for_timeout(400); kb2_ = pg.evaluate('document.body.classList.contains("kb-search")')
    print('E procura sobe para o cimo:', round(y0_), '→', round(y1_), kb_, kb2_, '· ok' if (y0_ <= 90 or 40 <= y1_ <= 90) and kb_ and not kb2_ else '· ERRO')
    pg.evaluate('window.scrollTo(0, 0)')
    hoje_ = pg.locator('#plSub #injMine').inner_text() if pg.locator('#plSub #injMine').count() else ''
    hs_ = [h.lower() for h in pg.locator('#plSub .inj-sec h3').all_inner_texts()]
    ordem_ = [k for k, h in enumerate(hs_) if 'especialistas' in h] + [k for k, h in enumerate(hs_) if 'resto da run' in h]
    print('E lesões: hoje sem os que estão fora, depois os especialistas, depois a run:', 'Maxey' not in hoje_, hs_, '· ok' if 'Maxey' not in hoje_ and 'Gilgeous' in hoje_ and ordem_ == sorted(ordem_) and any('especialistas' in h for h in hs_) else '· ERRO')
    print('E lesões por secções:', nd_, vis_, '· ok' if ('hoje' in lz_.lower() or 'próximo dia' in lz_.lower()) and 'resto da run' in lz_.lower() and 'Dúvida 50%' in lz_ and nd_ and vis_ and all('Gilgeous' in x for x in vis_) and 'Dia a dia' not in lz_ else '· ERRO')
    pg.screenshot(path=str(shots / 'jogadores-lesoes.png'), full_page=True)
    pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(200); pg.screenshot(path=str(shots / 'jogadores-lesoes-escuro.png'), full_page=True); pg.emulate_media(color_scheme='light')
    pg.locator('#plSub .card').filter(has_text='No teu plantel').locator('button[data-action="pl-sheet"]').filter(has_text='Maxey').first.click(); pg.wait_for_timeout(300)
    print('E ficha Maxey:', pg.locator('#sheetPanel .note').first.inner_text().replace('\n', ' | ')[:300])
    pg.click('#sheetPanel button[data-action="inj-ignore"]'); pg.wait_for_timeout(1200)
    print('E ignorar relatório:', store(pg, '__FAKE_DB.tables.user_runs[0].roster.maxey'), '·', pg.locator('#sheetPanel .note').first.inner_text().replace('\n', ' | ')[:160])
    pg.click('#sheetPanel button[data-action="inj-ignore"]'); pg.wait_for_timeout(1200)
    pg.click('#sheetPanel button[data-action="close-sheet"]')
    pg.click('#tab-plantel button[data-action="sub"][data-sub="forma"]'); pg.wait_for_timeout(300); 
    print('E forma (meus):', pg.locator('#plSub').inner_text().replace('\n', ' | ')[:500])
    pg.screenshot(path=str(shots / 'jogadores-forma.png'), full_page=True)
    nq_ = pg.locator('#plSub .card:has(h2:text-matches("Quem conta no dia")) .frow').count()
    print('E forma quem conta no dia:', nq_, '· ok' if nq_ >= 5 else '· ERRO')  # (15 dez) todos os que contam, não só os quentes
    print('E forma dias no menu:', pg.locator('#formaDaySel option').count())
    pg.fill('#formaSearch', 'max'); pg.wait_for_timeout(300)
    print('E forma procurar:', pg.locator('#formaRes').inner_text().replace('\n', ' | ')[:300])
    pg.screenshot(path=str(shots / 'jogadores-forma-procurar.png'), full_page=True)
    pg.fill('#formaSearch', ''); pg.wait_for_timeout(200)
    pg.select_option('#formaDaySel', index=1); pg.wait_for_timeout(300)
    print('E forma muda de dia:', pg.locator('#plSub h2').all_inner_texts()[1:2], '· ok' if any('dia 2' in x for x in pg.locator('#plSub h2').all_inner_texts()) else '· ERRO')
    print('E forma (dia 2):', pg.locator('#plSub .frow').count(), 'linhas ·', (pg.locator('#plSub .frow').first.inner_text().replace('\n', ' | ') if pg.locator('#plSub .frow').count() else ''))
    if pg.locator('#plSub .frow').count():
        pg.locator('#plSub .frow').last.click(); pg.wait_for_timeout(300)
        print('E ficha da forma:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:200]); pg.click('#sheetPanel button[data-action="close-sheet"]')
    go_aj(pg); pg.wait_for_timeout(400)
    print('E ajustes sem avisos (desligados por agora):', pg.locator('#tab-ajustes h2').all_inner_texts() if go_aj(pg) is None and pg.wait_for_timeout(400) is None else '')
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300); 
    t0 = __import__('time').time()
    pg.click('#plSub button[data-action="buy-run"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=90000)
    print('E compras (%.1f s):' % (__import__('time').time() - t0), ' // '.join(x.replace('\n', ' | ')[:330] for x in pg.locator('#buyOut .card').all_inner_texts()[:3]))
    nb = pg.locator('#buyOut .buy-row').count()
    print('E compras, resumo:', pg.locator('#buyOut .buy-intro').inner_text() if pg.locator('#buyOut .buy-intro').count() else 'ERRO sem resumo', '· botão:', pg.locator('#buyOut button[data-action="buy-more"]').inner_text() if pg.locator('#buyOut button[data-action="buy-more"]').count() else 'sem mais')
    if pg.locator('#buyOut button[data-action="buy-more"]').count():
        pg.click('#buyOut button[data-action="buy-more"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyMoreProg', state='detached', timeout=90000); pg.wait_for_timeout(200)
        print('E testar mais:', nb, '→', pg.locator('#buyOut .buy-row').count(), '·', pg.locator('#buyOut .buy-intro').inner_text(), '· ok' if pg.locator('#buyOut .buy-row').count() > nb else '· ERRO')
    pg.screenshot(path=str(shots / 'compras.png'), full_page=True)
    pg.fill('#buySearch', 'Curry'); pg.wait_for_timeout(200)
    pg.click('#buyFound button[data-action="buy-pick"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=90000)
    print('E avaliar Curry:', pg.locator('#buyOut').inner_text().replace('\n', ' | ')[:400])
    pg.select_option('#buyModeSel', 'more'); pg.wait_for_timeout(200)
    pg.click('#plSub button[data-action="buy-run"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=90000)
    print('E mais usos:', ' // '.join(x.replace('\n', ' | ')[:200] for x in pg.locator('#buyOut .card').all_inner_texts()[:2]))
    pg.click('#t-grupo'); pg.wait_for_timeout(600)
    print('E grupo:', ' // '.join(pg.locator('#tab-grupo .gc tbody tr').all_inner_texts()).replace('\n', ' ')[:300])
    pg.screenshot(path=str(shots / 'grupo-aros.png'), full_page=True)
    # nomes do Top Shot do grupo: os dos outros primeiro, o meu no fim; tocar copia (e a ficha do amigo também tem Copiar)
    print('E nomes Top Shot:', ' | '.join(x.replace('\n', ' ') for x in pg.locator('#tab-grupo .ts-names .ts-name').all_inner_texts()))
    pg.evaluate("() => { window._cp = []; navigator.clipboard.writeText = v => { window._cp.push(v); return Promise.resolve(); }; }")
    pg.click('#tab-grupo .ts-name[data-v="rui_ts"]'); pg.wait_for_timeout(300)
    print('E copiar nome:', pg.evaluate('window._cp'), '/', pg.locator('#toast').inner_text() if pg.locator('#toast').count() else '?')
    pg.locator('#tab-grupo .gc tbody tr[data-acc="main"]').filter(has_text='Rui').first.click(); pg.wait_for_timeout(400)
    pg.click('#sheetPanel button[data-action="copy-ts"]'); pg.wait_for_timeout(200); print('E copiar na ficha:', pg.evaluate('window._cp'))
    pg.click('#sheetPanel .sheet-bar [data-action="close-sheet"]'); pg.wait_for_timeout(300)
    print('E largura:', width(pg))
    # folhas: × sempre em cima à direita; ‹ quando há folha anterior; o voltar do telemóvel volta/fecha sem sair da app
    sheet_t = lambda: pg.locator('#sheetPanel h3').first.inner_text() if pg.evaluate('!document.getElementById("sheet").hidden') else '(fechada)'
    pg.click('#t-hoje'); pg.wait_for_timeout(300); pg.click('#tab-hoje button[data-action="sub"][data-sub="lineup"]'); pg.wait_for_timeout(300)
    pg.locator('#tab-hoje .list button[data-action="player"]').first.click(); pg.wait_for_timeout(400)
    print('E folha (× / ‹):', pg.locator('#sheetPanel .sheet-bar [data-action="close-sheet"]').count(), '/', pg.locator('#sheetPanel .sheet-bar [data-action="sheet-back"]').count())
    if pg.locator('#sheetPanel button[data-action="ptab"][data-v="res"]').count(): pg.click('#sheetPanel button[data-action="ptab"][data-v="res"]'); pg.wait_for_timeout(200)
    pg.click('#sheetPanel button[data-action="ban"]'); pg.wait_for_function("() => !document.getElementById('choiceProg')", timeout=60000); pg.wait_for_timeout(200)
    pg.click('#sheetPanel .sheet-bar [data-action="sheet-back"]'); pg.wait_for_timeout(300)
    print('E ‹ volta à ficha:', sheet_t())
    pg.click('#sheetPanel button[data-action="ban"]'); pg.wait_for_function("() => !document.getElementById('choiceProg')", timeout=60000); pg.wait_for_timeout(200)
    pg.go_back(); pg.wait_for_timeout(400); print('E voltar do telemóvel 1:', sheet_t())
    pg.go_back(); pg.wait_for_timeout(400); print('E voltar do telemóvel 2:', sheet_t(), '· na app:', pg.url, pg.evaluate('!document.getElementById("app").hidden'))
    pg.close()

    # ---------- F: jogos de hoje ao vivo e jogos seguidos (relógio no dia 1, a meio do 2.º jogo) ----------
    db = seeded(); T = db['tables']
    T['runs'][0]['fictitious'] = False
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T['chain_results'] = []; T['injuries'] = []
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-20T23:45:00Z')
    d0 = run['days'][0]
    def comp(away, home, a, h): return [{'competitors': [{'homeAway': 'away', 'team': {'abbreviation': away}, 'score': str(a)}, {'homeAway': 'home', 'team': {'abbreviation': home}, 'score': str(h)}]}]
    def board(r):
        url = r.request.url
        if 'scoreboard' in url and 'dates=20261019' in url:   # véspera: PHI e NYK jogaram (2.º jogo seguido no dia 1)
            evs = [{'id': '1', 'date': '2026-10-19T23:30:00Z', 'status': {'type': {'state': 'post', 'shortDetail': 'Final'}, 'period': 4}, 'competitions': comp('PHI', 'NYK', 101, 99)}]
        elif 'scoreboard' in url:
            evs = []
            for j, g in enumerate(d0['games']):
                st = 'post' if g[2] < '2026-10-20T23:00' else 'in' if g[2] < '2026-10-20T23:45' else 'pre'
                evs.append({'id': '4019%05d' % (j + 1), 'date': g[2], 'status': {'type': {'state': st, 'shortDetail': {'post': 'Final', 'in': '2nd 4:12', 'pre': ''}[st]}, 'period': 2 if st == 'in' else 4}, 'competitions': comp(g[0], g[1], 55 + j, 48 + j)})
        else:
            evs = None
        if evs is not None: return r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'events': evs}))
        summ = {'boxscore': {'players': [{'team': {'abbreviation': 'PHI'}, 'statistics': [{'keys': ['minutes', 'points', 'rebounds', 'assists'], 'labels': ['MIN', 'PTS', 'REB', 'AST'], 'athletes': [{'athlete': {'displayName': 'Jaylen Brown'}, 'stats': ['20', '14', '3', '2']}, {'athlete': {'displayName': 'LeBron James'}, 'stats': ['18', '11', '5', '6']}]}]}]}}
        return r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(summ))
    pg.route('https://site.api.espn.com/**', board)
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    card = pg.locator('#tab-hoje .card').filter(has_text='Jogos de hoje')
    print('F jogos de hoje:', card.inner_text().replace('\n', ' | ')[:400] if card.count() else 'sem cartão')
    print('F a fazer:', pg.locator('#tab-hoje .todo').inner_text().replace('\n', ' | ')[:200] if pg.locator('#tab-hoje .todo').count() else 'nada')
    pg.wait_for_function('() => { const l = (__FAKE_DB.tables.user_runs[0].plan || {}).live; return l && Object.values(l)[0] && Object.values(l)[0].active; }', timeout=15000); pg.wait_for_timeout(2500)
    print('F lineup ao vivo:', ' / '.join(x.replace('\n', ' ') for x in lineup_card(pg).locator('.row').all_inner_texts()))
    print('F ao vivo (sozinho):', store(pg, 'Object.values((__FAKE_DB.tables.user_runs[0].plan.live)||{})[0]?.players || null'))
    print('F jogos de hoje (ao vivo):', pg.locator('#tab-hoje .card').filter(has_text='Jogos de hoje').inner_text().replace('\n', ' | ')[:400])
    pg.screenshot(path=str(shots / 'ao-vivo.png'), full_page=True)
    # Opções para hoje durante os jogos: com o que já aconteceu, manter / tirar um / poupar os que faltam
    print('F botão opções:', pg.locator('#tab-hoje .hero button[data-action="opcoes"]').count())
    pg.locator('#tab-hoje .hero button[data-action="opcoes"]').click(); pg.wait_for_timeout(600)
    print('F opções (logo):', pg.locator('#opHead').inner_text().replace('\n', ' | ')[:300], '·', pg.locator('#opCards').inner_text().replace('\n', ' ')[:80])
    wait_opcoes(pg)
    print('F opções ao vivo:', ' // '.join(x.replace('\n', ' | ')[:200] for x in pg.locator('#sheetPanel .op-card').all_inner_texts()))
    print('F lineup submetido:', ' / '.join(pg.locator('#sheetPanel .chips button[aria-pressed="true"]').all_inner_texts()))
    pg.screenshot(path=str(shots / 'opcoes-ao-vivo.png'))
    if pg.locator('#sheetPanel button[data-action="op-use"]').count():
        pg.locator('#sheetPanel button[data-action="op-use"]').last.click(); pg.wait_for_timeout(1500)
        print('F escolha aplicada:', pg.locator('#toast').inner_text(), '· sugestão:', pg.locator('#tab-hoje .note.sug').inner_text().replace('\n', ' | ')[:200] if pg.locator('#tab-hoje .note.sug').count() else 'sem sugestão')
    pg.click('#tab-hoje button[data-action="sub"][data-sub="comparar"]'); pg.wait_for_timeout(400)
    print('F comparar (seguidos):', pg.locator('#tab-hoje table.cmp tbody tr').filter(has_text='2.º seguido').count(), 'de', pg.locator('#tab-hoje table.cmp tbody tr').count())
    pg.click('#tab-hoje button[data-action="sub"][data-sub="porque"]'); pg.wait_for_timeout(400)
    print('F porquê (seguidos):', pg.locator('#tab-hoje .card').filter(has_text='Em que se baseia').inner_text().replace('\n', ' | ')[:500])
    print('F largura:', width(pg))
    pg.close()

    # ---------- G: análise das previsões, histórico e especialistas (relógio no dia 2, de manhã) ----------
    db = seeded(); T = db['tables']
    T['runs'][0]['fictitious'] = False
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    d1 = run['days'][0]['date']
    proj = {d1: {'P': 0.62, 'lineup': ['sga', 'jbrown', 'cade', 'brunson', 'wemby'], 'o': [{'stat': 'pts', 'T': 130, 'mu': 128.4, 'sd': 13.1}], 'at': '2026-10-20T18:40:00Z',
        'pl': {'sga': [[31.6], 7.4, 'o', 0, 0.5], 'jbrown': [[26.3], 7.1, 'o', 1, 1], 'cade': [[26.9], 7.0, 'a', 0, 1], 'brunson': [[24.1], 6.8, 'o', 1, 1], 'wemby': [[24.0], 6.9, 'a', 0, 1], 'maxey': [[26.8], 7.0, 'o', 1, 1]}}}
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]},
        'plan': {'proj': proj, 'played': {d1: {'done': True, 'result': 'win', 'lineup': ['sga', 'jbrown', 'cade', 'brunson', 'wemby'], 'chain': True, 'points': 141}}}, 'updated_at': '2026-10-21T10:00:00Z'}]
    T['injuries'] = []
    # jogos de ontem nos últimos jogos (o que fizeram): sga não jogou (jogou antes e depois), os outros sim
    for p_ in T['nba_players']:
        g = p_['avg']['form']['games']
        pts = {'jbrown': 31, 'cade': 22, 'brunson': 18, 'wemby': 30, 'maxey': 35}.get(p_['id'])
        if pts is not None: g.insert(0, [d1, 'X', 34, pts, 5, 4, 2, 10, 20, 4, 3, 4, 2, 1, 1, 1])
        if p_['id'] == 'sga': g.insert(0, ['2026-10-21', 'X', 30, 28, 5, 6, 1, 10, 20, 3, 8, 8, 2, 1, 1, 1])
        if p_['id'] == 'dlillard': p_['avg']['fg3'] = 3.6; p_['avg']['pts'] = 9
    T['chain_results'] = [{'user_id': 'u-eu', 'account': 'main', 'game_id': 'h%d' % k, 'chain_run_id': 'old%d' % (k // 10), 'date': '2026-0%d-%02d' % (3 + k // 10, 1 + k % 10), 'points': 120 + k, 'win': k % 3 != 0, 'lineup': ['Stephen Curry', 'Nikola Jokić'] if k % 2 else ['Stephen Curry', 'Jalen Brunson']} for k in range(20)]
    T['chain_games'] = [{'id': 'h%d' % k, 'run_id': 'old%d' % (k // 10), 'deadline': 0, 'num_players': 5, 'stats': [{'name': ['THREE_POINTERS_MADE', 'REBOUNDS', 'POINTS', 'THREE_POINTERS_MADE', 'ASSISTS'][k % 5], 'type': 1, 'valueNeeded': [13, 45, 130, 14, 30][k % 5]}]} for k in range(20)]
    T['chain_runs'] = [{'id': 'old0', 'name': 'Classic - Run 30', 'run_start': 1772323200, 'run_end': 1773187200}, {'id': 'old1', 'name': 'Classic - Run 31', 'run_start': 1774915200, 'run_end': 1775779200}] + T['chain_runs']
    # o Rui partilha o plano: tem o Jalen Johnson (só o usa no dia 8), o Gobert (usa-o nos dias 2 e 9) e o Mobley
    dates = [d['date'] for d in run['days']]
    T['summaries'][0]['share'] = {'roster': {'jjohnson': [2, 2, 1], 'gobert': [2, 2, 2], 'mobley': [1, 1, 1], 'curry': [3, 3, 1]},
        'use': {'jjohnson': [dates[7]], 'gobert': [dates[1], dates[8]], 'mobley': [dates[1]]},
        'lineups': {dates[1]: ['gobert', 'mobley', 'curry', 'jokic', 'sabonis'], dates[2]: ['curry', 'jokic']},
        # (17 dez) os mais usados do Top Shot, lidos pelo Rui (pelo nome, como vêm do leitor)
        # (18 dez) '_m' como vinha do resumo/localStorage (o Map virado {}): já não pode partir o Grupo
        'tsuse': {'at': '2026-10-21T14:00:00Z', 'days': [{'date': d_, 'n': 1722, '_m': {'n': len(T['nba_players']), 'm': {}}, 'p': {tsn(p_['name']): 84.2 if k_ == 0 else 3.1 for k_, p_ in enumerate(T['nba_players'])}} for d_ in dates]}}
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    # (18 dez) na Jornada a % não vai na cara: vai na ficha do jogador (Resumo)
    uh_ = 1 if pg.locator('#tab-hoje .use-pct').count() == 0 else 0
    pg.locator('#tab-hoje button.row[data-action="player"]').first.click(); pg.wait_for_timeout(300)
    un_ = pg.locator('#sheetPanel .use-note').inner_text() if pg.locator('#sheetPanel .use-note').count() else ''
    print('G ficha com a % do Top Shot:', un_[:90], '· ok' if re.search(r'No Top Shot: (84|3)% dos lineups deste dia \(\d+ de 1722\)', un_) else '· ERRO')
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    print('G previsões guardadas:', store(pg, 'Object.keys(__FAKE_DB.tables.user_runs[0].plan.proj).sort()'), '· reais de ontem:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.proj["' + d1 + '"].act'))
    snap = pg.evaluate('JSON.stringify(Object.entries(__FAKE_DB.tables.user_runs[0].plan.proj).filter(([d]) => d > "' + d1 + '").map(([d, x]) => [d, x.P, x.lineup.length, Object.keys(x.pl).length, x.o])[0])')
    print('G previsão do dia 2:', snap)
    go_run(pg); pg.wait_for_timeout(300)
    go_sub(pg, 'run', 'analise'); pg.wait_for_timeout(400)
    print('G análise:', ' // '.join(x.replace('\n', ' | ')[:260] for x in pg.locator('#tab-run .card').all_inner_texts()))
    pg.screenshot(path=str(shots / 'run-analise.png'), full_page=True)
    pg.locator('#tab-run button[data-action="day"]').first.click(); pg.wait_for_timeout(400)
    print('G dia fechado (na Jornada):', pg.locator('#tab-hoje .ds[aria-pressed="true"]').inner_text().replace('\n', ' '), '·', ' // '.join(x.replace('\n', ' | ')[:300] for x in pg.locator('#tab-hoje .card').all_inner_texts()[1:2]))
    pg.screenshot(path=str(shots / 'dia-previsto-real.png'), full_page=True)
    go_run(pg); pg.wait_for_timeout(300)
    go_sub(pg, 'run', 'historico'); pg.wait_for_timeout(800)
    print('G histórico:', ' // '.join(x.replace('\n', ' | ')[:300] for x in pg.locator('#tab-run .card').all_inner_texts()))
    pg.screenshot(path=str(shots / 'run-historico.png'), full_page=True)
    pg.click('#t-plantel'); pg.wait_for_timeout(300)
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(500)
    spec = pg.locator('#plSub .card').filter(has_text='Especialistas')
    print('G especialistas (menus):', ' | '.join(spec.locator('#specStatSel option').all_inner_texts()), '· ok' if spec.locator('#specStatSel option').count() >= 10 and spec.locator('#specScopeSel option').count() == 2 else '· ERRO')
    pg.select_option('#specStatSel', 'fg3'); pg.wait_for_timeout(300)
    spec = pg.locator('#plSub .card').filter(has_text='Especialistas')
    print('G especialistas 3PM:', spec.locator('li').count(), 'linhas ·', ' / '.join(x.replace('\n', ' ') for x in spec.locator('li').all_inner_texts()[:5]))
    spec.screenshot(path=str(shots / 'especialistas.png'))
    pg.click('#t-grupo'); pg.wait_for_timeout(400)
    pg.click('#tab-grupo button[data-action="sub"][data-sub="lineups"]'); pg.wait_for_timeout(400)
    print('G lineups do grupo:', ' // '.join(x.replace('\n', ' | ')[:220] for x in pg.locator('#tab-grupo .card').all_inner_texts()[:2]))
    print('G jogadores em comum sublinhados:', pg.locator('#tab-grupo .card').first.locator('.lu-same').count())
    # (18 dez) à direita a % dos lineups do Top Shot (do maior para o menor) e também quem ninguém de nós leva
    ux_ = pg.locator('#tab-grupo .card').first.locator('.lu-ts b').all_inner_texts()
    nn_ = pg.locator('#tab-grupo .card').first.get_by_text('ninguém de nós').count()
    print('G mais usados (% do Top Shot à direita):', len(ux_), ux_[:3], 'sem ninguém de nós:', nn_, '· ok' if ux_ and ux_[0] == '84%' and nn_ > 0 and uh_ > 0 and 'lida há' in pg.locator('#tab-grupo .sec-head').first.inner_text() and pg.locator('#tab-grupo .lu-n').count() == 0 else '· ERRO')
    pg.screenshot(path=str(shots / 'grupo-lineups.png'), full_page=True)
    pg.click('#tab-grupo button[data-action="sub"][data-sub="emprestimos"]'); pg.wait_for_timeout(300)
    print('G empréstimos (antes):', pg.locator('#tab-grupo .card.panel').nth(1).inner_text().replace('\n', ' | ')[:300])
    pg.click('#tab-grupo button[data-action="borrow-run"]'); pg.wait_for_selector('#borrowProg', state='detached', timeout=90000); pg.wait_for_timeout(300)
    print('G empréstimos:', ' // '.join(x.replace('\n', ' | ')[:420] for x in pg.locator('#borrowOut .card').all_inner_texts()) or pg.locator('#borrowOut').inner_text())
    pg.screenshot(path=str(shots / 'grupo-emprestimos.png'), full_page=True)
    # (20 dez) «Quem tem…»: procura um jogador nos plantéis dos amigos, com os usos e os dias livres; o filtro de usos.
    # O Rui tem 2 Moments do Gobert: continua a ter 2 usos (os da melhor carta; antes dividia pelos Moments e dava 1)
    pg.fill('#borrowSearch', 'gobert'); pg.wait_for_timeout(300)
    bf_ = pg.locator('#borrowFind').inner_text().replace('\n', ' | ')
    nd_ = pg.locator('#borrowFind .bw-o .bw-d').count()
    pg.click('#tab-grupo button[data-action="borrow-u"][data-u="3"]'); pg.wait_for_timeout(200)
    bf4_ = pg.locator('#borrowFind').inner_text().replace('\n', ' | ')
    pg.click('#tab-grupo button[data-action="borrow-u"][data-u="0"]'); pg.wait_for_timeout(200)
    print('G quem tem (Gobert):', bf_[:300], '// 3+:', bf4_[:120], '· dias na faixa:', nd_, '· ok' if 'Rui' in bf_ and 'Rare · 2 usos' in bf_ and '×' not in bf_ and ('Livre' in bf_ or 'Sem dias livres' in bf_) and 'Ninguém' in bf4_ and '3+' in bf4_ and nd_ > 0 else '· ERRO')
    pg.screenshot(path=str(shots / 'grupo-quem-tem.png'), full_page=True)
    print('G partilha publicada:', store(pg, 'Object.keys((__FAKE_DB.tables.summaries.find(s=>s.user_id==="u-eu")||{}).share||{})'), '· usos de um jogador:', store(pg, '((__FAKE_DB.tables.summaries.find(s=>s.user_id==="u-eu")||{}).share||{}).roster?.sga'))
    go_aj(pg); pg.wait_for_timeout(300)
    go_sub(pg, 'ajustes', 'perfil'); pg.wait_for_timeout(300)
    pg.click('#tab-ajustes button[data-action="share-plan"][data-v="0"]'); pg.wait_for_timeout(3500)
    print('G deixar de partilhar:', store(pg, '__FAKE_DB.tables.profiles.find(p=>p.user_id==="u-eu").share_plan'), '· partilha no resumo:', store(pg, '(__FAKE_DB.tables.summaries.find(s=>s.user_id==="u-eu")||{}).share'))
    go_sub(pg, 'ajustes', 'prefs'); pg.wait_for_timeout(300)
    pg.click('#tab-ajustes button[data-action="theme"][data-v="dark"]'); pg.wait_for_timeout(200)
    bg = lambda: pg.evaluate('getComputedStyle(document.body).backgroundColor')
    print('G tema escuro:', pg.evaluate('document.documentElement.dataset.theme'), bg(), '·', pg.evaluate('[...document.querySelectorAll("meta[name=theme-color]")].map(m => m.content).join(" ")'))
    pg.reload(); pg.wait_for_timeout(800)
    print('G tema depois de recarregar:', pg.evaluate('document.documentElement.dataset.theme'), bg())
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    go_aj(pg); pg.wait_for_timeout(300)
    pg.click('#tab-ajustes button[data-action="theme"][data-v="auto"]'); pg.wait_for_timeout(200)
    print('G tema automático:', pg.evaluate('document.documentElement.dataset.theme || "auto"'), bg())
    # modo Natal: ligar nas Preferências carrega o natal.css; desligar tira-o (e fica neste aparelho)
    pg.click('#tab-ajustes button[data-action="xmas"][data-v="on"]'); pg.wait_for_timeout(600)
    xm = pg.evaluate('[document.documentElement.classList.contains("xmas"), !!document.getElementById("xmasCss"), getComputedStyle(document.querySelector(".card.hero") || document.body, "::before").backgroundImage.includes("campo") || !document.querySelector(".card.hero"), localStorage.getItem("fb-xmas")]')
    pg.screenshot(path=str(shots / 'natal-ajustes.png'))
    # a página nunca fica mais larga que o ecrã (o trenó a sair pela direita fazia-a deslizar para o lado no iPhone)
    wx = [pg.evaluate("(t => { document.getAnimations().forEach(a => { a.pause(); a.currentTime = t }); return document.documentElement.scrollWidth - innerWidth })(" + str(ms) + ")") for ms in (0, 5000, 11000, 20000)]
    print('G modo Natal sem deslizar para o lado:', wx, '· ok' if max(wx) <= 0 else '· ERRO')
    pg.click('#tab-ajustes button[data-action="xmas"][data-v="off"]'); pg.wait_for_timeout(300)
    # modelo (ML) nos dias sem odds: opção nas Preferências (fica neste aparelho)
    mlt = pg.locator('#tab-ajustes').inner_text()
    pg.click('#tab-ajustes button[data-action="ml-on"][data-v="0"]'); pg.wait_for_timeout(300)
    mloff = pg.evaluate('localStorage.getItem("fb-ml")')
    pg.click('#tab-ajustes button[data-action="ml-on"][data-v="1"]'); pg.wait_for_timeout(300)
    mlok = 'Previsão dos dias sem odds' in mlt and 'Ainda sem previsões do modelo' in mlt and mloff == '0' and pg.evaluate('localStorage.getItem("fb-ml")') == '1'
    print('G modelo (ML) nas Preferências:', mloff, '· ok' if mlok else '· ERRO')
    xo = pg.evaluate('[document.documentElement.classList.contains("xmas"), localStorage.getItem("fb-xmas")]')
    pg.click('#tab-ajustes button[data-action="xmas"][data-v="auto"]'); pg.wait_for_timeout(200)
    xa = pg.evaluate('document.documentElement.classList.contains("xmas")')  # por defeito fica desligado
    print('G modo Natal:', xm, xo, xa, '· ok' if xm == [True, True, True, 'on'] and xo == [False, 'off'] and xa is False else '· ERRO')
    print('G largura:', width(pg))
    pg.close()

    # ---------- H: run nova ativa (o site estava numa run de teste) e dias que passaram sem resultado ----------
    db = seeded(); T = db['tables']
    T['runs'][0]['fictitious'] = False
    T['runs'].append({'id': 'teste-261015', 'name': 'Run de teste', 'mode': 'classic', 'start_date': '2026-10-15', 'end_date': '2026-10-25', 'prizes': [], 'active': False, 'fictitious': True})
    T['run_days'] += [{'run_id': 'teste-261015', 'date': '2026-10-%02d' % (15 + i), 'objectives': [{'stat': 'pts', 'target': 120}], 'games': [['PHX', 'CHI', '2026-10-%02dT23:00:00Z' % (15 + i), 't%d' % i]], 'chain_game_id': None} for i in range(11)]
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T['chain_results'] = []; T['injuries'] = []
    pg = new_page(b, db)
    pg.add_init_script("try { localStorage.setItem('fb-run', 'teste-261015'); localStorage.setItem('fb-run-act', 'teste-261015'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-22T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    print('H run mostrada:', pg.locator('#hdr, header').first.inner_text().replace('\n', ' | ')[:120], '· aviso:', pg.locator('#toast').inner_text() if pg.locator('#toast').count() else '-')
    print('H hoje:', pg.locator('.hero .jc-txt, .hero .hero-top').first.inner_text().replace('\n', ' | ')[:80])
    print('H a fazer:', pg.locator('#tab-hoje .todo').inner_text().replace('\n', ' | ')[:300] if pg.locator('#tab-hoje .todo').count() else 'nada')
    gc = pg.locator('#tab-hoje .card').filter(has_text='Jogos de hoje')
    print('H jogos de hoje:', gc.inner_text().replace('\n', ' | ')[:300] if gc.count() else 'sem cartão')
    lineup_teams = lineup_card(pg).locator('.row .ps').all_inner_texts()
    day3 = [g[:2] for g in run['days'][2]['games']]; teams3 = set(t for g in day3 for t in g)
    print('H lineup só com quem joga hoje:', all(any(t in x for t in teams3) for x in lineup_teams), len(lineup_teams))
    pg.screenshot(path=str(shots / 'hoje-dia3.png'), full_page=True)
    print('H faixa (antes):', ' · '.join(x.replace('\n', ' ') for x in pg.locator('#tab-hoje .day-strip .ds').all_inner_texts()[:3]))
    pg.locator('#tab-hoje .todo button[data-action="past-lu"]').first.click(); pg.wait_for_timeout(300)
    print('H registar dia 1 (A fazer):', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:200])
    for _ in range(5): pg.locator('#sheetPanel .lu-ic.add[data-action="past-lu-pick"]').first.click(); pg.wait_for_timeout(120)
    pg.click('#sheetPanel button[data-action="past-lu-save"]'); pg.wait_for_timeout(1500)
    print('H dia 1 registado:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played'), '·', pg.locator('#runMeta').inner_text())
    print('H faixa:', ' · '.join(x.replace('\n', ' ') for x in pg.locator('#tab-hoje .day-strip .ds').all_inner_texts()[:5]))
    pg.locator('#tab-hoje .day-strip .ds').nth(0).click(); pg.wait_for_timeout(300)
    print('H dia 1 (passado):', pg.locator('.hero').inner_text().replace('\n', ' | ')[:160], '·', pg.locator('#tab-hoje button[data-action="past-lu"]').inner_text())
    pg.locator('#tab-hoje .day-strip .ds').nth(1).click(); pg.wait_for_timeout(300)
    print('H dia 2 (sem resultado):', pg.locator('.hero').inner_text().replace('\n', ' | ')[:160], '·', pg.locator('#tab-hoje button[data-action="past-lu"]').inner_text())
    pg.screenshot(path=str(shots / 'jornada-passado.png'), full_page=True)
    pg.click('#t-hoje'); pg.wait_for_timeout(300)
    jg = pg.locator('#tab-hoje .card').filter(has=pg.locator('button[data-k="jogosdia"]'))
    print('H jogos do dia 3:', jg.first.inner_text().replace('\n', ' | ')[:300] if jg.count() else 'sem cartão')
    pg.close()

    # ---------- K: os dias fecham sozinhos com as fichas dos jogos (ESPN), sem registar à mão ----------
    ESPN_AB = {'NYK': 'NY', 'SAS': 'SA', 'GSW': 'GS', 'UTA': 'UTAH', 'WAS': 'WSH', 'NOP': 'NO'}
    KEYS = ['minutes', 'points', 'fieldGoalsMade-fieldGoalsAttempted', 'threePointFieldGoalsMade-threePointFieldGoalsAttempted', 'freeThrowsMade-freeThrowsAttempted', 'rebounds', 'assists', 'turnovers', 'steals', 'blocks', 'offensiveRebounds', 'defensiveRebounds', 'fouls', 'plusMinus']
    LABELS = ['MIN', 'PTS', 'FG', '3PT', 'FT', 'REB', 'AST', 'TO', 'STL', 'BLK', 'OREB', 'DREB', 'PF', '+/-']
    def ath(name, pts, fg3='1-4', reb=5, dnp=False):
        if dnp: return {'athlete': {'displayName': name}, 'didNotPlay': True, 'reason': "COACH'S DECISION", 'stats': []}
        return {'athlete': {'displayName': name}, 'stats': ['30', str(pts), '8-17', fg3, '3-4', str(reb), '4', '2', '1', '0', '1', str(reb - 1), '2', '+3']}
    g_by_id, g_by_date = {}, {}
    for i_, d_ in enumerate(run['days']):
        for j_, g_ in enumerate(d_['games']):
            gid_ = '4019%05d' % (i_ * 20 + j_ + 1); g_by_id[gid_] = g_; g_by_date.setdefault(d_['date'].replace('-', ''), []).append((gid_, g_))
    def k_route(lines, calls):
        # placar e fichas como os da ESPN (siglas NY, SA…; 5 suplentes em cada equipa; jogos acabados)
        def h(r):
            url = r.request.url; hdr = {'access-control-allow-origin': '*'}; calls.append(url.split('/nba/')[1])
            if 'scoreboard' in url:
                evs = [{'id': gid, 'date': g[2], 'status': {'type': {'state': 'post', 'shortDetail': 'Final', 'completed': True}, 'period': 4},
                        'competitions': [{'competitors': [{'homeAway': 'away', 'team': {'abbreviation': ESPN_AB.get(g[0], g[0])}, 'score': '104'}, {'homeAway': 'home', 'team': {'abbreviation': ESPN_AB.get(g[1], g[1])}, 'score': '116'}]}]}
                       for gid, g in g_by_date.get(url.split('dates=')[1][:8], [])]
                return r.fulfill(status=200, content_type='application/json', headers=hdr, body=json.dumps({'events': evs}))
            if 'event=' not in url: return r.fulfill(status=200, content_type='application/json', headers=hdr, body='{}')  # plantéis (fotos): nada
            g = g_by_id[url.split('event=')[1][:9]]
            teams = [{'team': {'abbreviation': ESPN_AB.get(t, t)}, 'statistics': [{'keys': KEYS, 'labels': LABELS, 'athletes': lines.get(t, []) + [ath('Suplente %s %d' % (t, k), 2 + k) for k in range(5)]}]} for t in g[:2]]
            return r.fulfill(status=200, content_type='application/json', headers=hdr, body=json.dumps({'header': {'competitions': [{'status': {'type': {'state': 'post', 'completed': True}}}]}, 'boxscore': {'players': teams}}))
        return h
    seedK = json.loads((root / 'data' / 'seed' / 'runs' / 'run-1-classic-2026-27.json').read_text())
    d1, d2 = run['days'][0]['date'], run['days'][1]['date']
    lu1 = ['sga', 'brunson', 'wemby', 'cade', 'maxey']
    def k_db(plan, uses):
        db = seeded(); T = db['tables']
        T['runs'][0]['fictitious'] = False
        for i_, d_ in enumerate(T['run_days']): d_['objectives'] = seedK['days'][i_]['objectives']  # dia 1: 120 PTS; dia 2: 18 3PM + 30 3PA
        T['members'].append({'user_id': 'u-eu', 'role': 'member'})
        T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
        T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': uses.get(pid, 2), 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': plan, 'updated_at': '2026-10-21T08:00:00Z'}]
        T['chain_results'] = []; T['injuries'] = []
        return db
    # K0: ao vivo com um titular de fora (Wembanyama) e o KAT no banco a jogar: entra no lugar dele e conta na barra;
    # sem sugestão de troca; partilhar faz a imagem de como estamos
    db0 = k_db({'live': {d1: {'active': True, 'lineup': lu1, 'bench': 'kat', 'players': {'cade': {'state': 'fim', 'vals': {'pts': 22}}, 'maxey': {'state': 'jogo', 'q': 2, 'vals': {'pts': 9}}, 'brunson': {'state': 'jogo', 'q': 2, 'vals': {'pts': 7}}, 'kat': {'state': 'jogo', 'q': 2, 'vals': {'pts': 8}}}}}}, {})
    db0['tables']['injuries'] = [{'id': 'wemby', 'name': 'Victor Wembanyama', 'team': 'SAS', 'status': 'out', 'label': 'Out', 'detail': 'Ankle', 'comment': None, 'return_date': None, 'updated_at': '2026-10-20T20:00:00Z'}]
    pg = new_page(b, db0)
    pg.route('https://site.api.espn.com/**', lambda r: r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body='{}'))
    pg.clock.set_fixed_time('2026-10-20T23:55:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    h0 = pg.locator('#tab-hoje .hero').first.inner_text().replace('\n', ' | ')
    sug0 = pg.locator('#tab-hoje .note.sug').count()
    print('K0 banco ao vivo:', h0[:260], '· sugestão:', sug0, '· ok' if 'Entra do banco (Wembanyama fora)' in h0 and h0.startswith('Hoje') and '46 | / 120' in h0 and sug0 == 0 else '· ERRO')
    pg.click('#tab-hoje button[data-action="lu-share"]'); pg.wait_for_timeout(3000)
    t0 = pg.locator('#sheetPanel h3').inner_text() if pg.locator('#sheetPanel h3').count() else ''
    print('K0 partilhar ao vivo:', t0, '· ok' if t0 == 'Partilhar como estamos' and pg.locator('#sheetPanel img.share-img').count() == 1 else '· ERRO')
    pg.close()
    # K0b: o do banco a jogar mal e há quem ainda não jogou: o placar mostra o lineup do Top Shot (com o do banco), o cartão
    # "Lugar do X (fora)" põe o banco e as melhores trocas (pontos, usos, dias do plano; quem não tem usos não aparece);
    # tocar no do banco abre as trocas; «Troquei» passa a seguir o lineup novo
    db0 = k_db({'live': {d1: {'active': True, 'lineup': lu1, 'bench': 'kat', 'players': {'cade': {'state': 'fim', 'vals': {'pts': 22}}, 'maxey': {'state': 'jogo', 'q': 4, 'vals': {'pts': 25}}, 'brunson': {'state': 'jogo', 'q': 4, 'vals': {'pts': 20}}, 'kat': {'state': 'jogo', 'q': 4, 'vals': {'pts': 4}}}}}}, {'giannis': 1, 'jokic': 3, 'curry': 0})
    db0['tables']['injuries'] = [{'id': 'wemby', 'name': 'Victor Wembanyama', 'team': 'SAS', 'status': 'out', 'label': 'Out', 'detail': 'Ankle', 'comment': None, 'return_date': None, 'updated_at': '2026-10-20T20:00:00Z'}]
    for p_ in db0['tables']['nba_players']:
        if p_['id'] in ('jokic', 'giannis', 'curry', 'lebron'): p_['team'] = 'SAS' if p_['id'] in ('jokic', 'giannis') else 'OKC'
    pg = new_page(b, db0)
    pg.route('https://site.api.espn.com/**', lambda r: r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body='{}'))
    pg.clock.set_fixed_time('2026-10-21T01:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    hb = pg.locator('#tab-hoje .hero').first.inner_text().replace('\n', ' | ')
    so = pg.locator('#tab-hoje .note.so').first.inner_text().replace('\n', ' | ') if pg.locator('#tab-hoje .note.so').count() else ''
    print('K0b placar ao vivo:', hb[:200], '· ok' if 'Entra do banco (Wembanyama fora)' in hb and 'Novo' not in hb and '71 | / 120' in hb else '· ERRO')
    print('K0b trocas:', so[:400], '· ok' if so.startswith('Lugar do Wembanyama (fora)') and 'Towns' in so and 'Antetokounmpo' in so and 'usos 3→2' in so and 'Dia 11' in so and 'Curry' not in so else '· ERRO')
    pg.click('#tab-hoje .hero .lv-row[data-id="kat"]'); pg.wait_for_timeout(1000)
    sh = pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')
    pg.click('#sheetPanel button[data-action="swap-to"][data-id="jokic"]'); pg.wait_for_timeout(2500)
    lu_b = json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.live["%s"].lineup' % d1))
    hb2 = pg.locator('#tab-hoje .hero').first.inner_text().replace('\n', ' | ')
    print('K0b troquei:', lu_b, '·', hb2[:160], '· ok' if 'Lugar do Wembanyama' in sh and lu_b == ['sga', 'brunson', 'jokic', 'cade', 'maxey'] and 'Jokić' in hb2 and 'Towns' not in hb2 else '· ERRO')
    pg.close()
    # K0c (3 dez, o caso do João): app fechada a noite toda (sem ao vivo); o Wembanyama não jogou e o suplente escolhido
    # era o KAT: ao abrir de manhã o dia fecha com o KAT no lugar dele (vitória 125/120, sem ele seria derrota 106)
    plc = {'proj': {d1: {'P': 0.76, 'lineup': lu1, 'o': [{'stat': 'pts', 'T': 120, 'mu': 132, 'sd': 18}], 'pl': {}, 'at': '2026-10-20T18:35:00Z'}}, 'bench': {d1: 'kat'}}
    pg = new_page(b, k_db(plc, {pid: 1 for pid in lu1 + ['kat']}))
    pg.route('https://site.api.espn.com/**', k_route({'OKC': [ath('Shai Gilgeous-Alexander', 35)], 'SAS': [ath('Victor Wembanyama', 0, dnp=True)],
        'NYK': [ath('Jalen Brunson', 21), ath('Karl-Anthony Towns', 19)], 'PHI': [ath('Tyrese Maxey', 28)], 'DET': [ath('Cade Cunningham', 22)]}, []))
    pg.clock.set_fixed_time('2026-10-21T08:10:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(9000)
    pc_ = json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"] || null' % d1) or 'null') or {}
    print('K0c suplente sem ao vivo:', pc_.get('result'), pc_.get('lineup'), pc_.get('tot'), '· ok' if pc_.get('result') == 'win' and 'kat' in (pc_.get('lineup') or []) and 'wemby' not in (pc_.get('lineup') or []) and (pc_.get('tot') or [0])[0] == 125 else '· ERRO')
    pg.close()
    # K1 (o caso do utilizador): dia 1 registado à mão como derrota; o ao vivo só leu o 1.º jogo (Cade) e o Maxey a meio;
    # os outros jogos acabaram com a app fechada. Ao abrir de manhã, lê as fichas que faltam e completa o dia.
    pl1 = {'sga': [[29.5], 7, 'o', 0, 1], 'brunson': [[26.0], 6.8, 'o', 0, 1], 'wemby': [[26.1], 7, 'o', 0, 1], 'cade': [[24.0], 6.5, 'o', 0, 1], 'maxey': [[26.4], 7, 'o', 0, 1], 'kat': [[20.0], 6, 'a', 0, 1], 'lebron': [[21.0], 6, 'a', 1, 1]}
    plan1 = {'proj': {d1: {'P': 0.76, 'lineup': lu1, 'o': [{'stat': 'pts', 'T': 120, 'mu': 132, 'sd': 18}], 'pl': pl1, 'at': '2026-10-20T18:35:00Z'}},
             'live': {d1: {'active': True, 'lineup': lu1, 'players': {'cade': {'state': 'fim', 'vals': {'pts': 22}}, 'maxey': {'state': 'jogo', 'q': 3, 'vals': {'pts': 15}}}}},
             'played': {d1: {'done': True, 'result': 'loss', 'lineup': lu1}}}
    calls = []
    pg = new_page(b, k_db(plan1, {pid: 1 for pid in lu1}))
    pg.route('https://site.api.espn.com/**', k_route({'OKC': [ath('Shai Gilgeous-Alexander', 35), ath('Chet Holmgren', 0, dnp=True)], 'SAS': [ath('Victor Wembanyama', 12)],
        'NYK': [ath('Jalen Brunson', 21), ath('Karl-Anthony Towns', 19)], 'PHI': [ath('Tyrese Maxey', 28), ath('LeBron James', 14)], 'DET': [ath('Cade Cunningham', 22)]}, calls))
    pg.clock.set_fixed_time('2026-10-21T08:10:00Z')  # 9:10 em Lisboa: os jogos do dia 1 acabaram de madrugada
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_function('() => ((__FAKE_DB.tables.user_runs[0].plan.played || {})["%s"] || {}).box' % d1, timeout=15000); pg.wait_for_timeout(800)
    print('K1 dia 1 completo:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"]' % d1), '· reais:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.proj["%s"].act' % d1))
    print('K1 usos (sem descontar outra vez):', store(pg, 'Object.fromEntries(%s.map(id => [id, __FAKE_DB.tables.user_runs[0].roster[id].uses]))' % json.dumps(lu1)), '· pedidos à ESPN:', sorted(set(calls)))
    pg.locator('#tab-hoje .day-strip .ds').nth(0).click(); pg.wait_for_timeout(600)
    print('K1 dia 1 (Jornada):', pg.locator('.hero').inner_text().replace('\n', ' | ')[:200])
    pva = pg.locator('#tab-hoje .card').filter(has_text='Previsto vs real')
    print('K1 previsto vs real:', pva.inner_text().replace('\n', ' | ')[:420])
    print('K1 jogos do dia:', pg.locator('#tab-hoje .card').filter(has=pg.locator('h2', has_text='Jogos do dia')).inner_text().replace('\n', ' | ')[:300])
    pg.screenshot(path=str(shots / 'dia-fechado-estatisticas.png'), full_page=True)
    # mudar os jogadores (folha igual à do lineup da Jornada): o que cada um fez nesse dia e o resultado
    pg.click('#tab-hoje button[data-action="past-lu"]'); pg.wait_for_timeout(600)
    print('K1 folha (dia fechado):', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:360])
    pg.screenshot(path=str(shots / 'mudar-jogadores.png'))
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    print('K1 aviso:', ' / '.join(pg.locator('#tab-hoje .note').all_inner_texts())[:200], '·', pg.locator('.hero .hero-top').inner_text().replace('\n', ' '))
    go_run(pg); pg.wait_for_timeout(300); go_sub(pg, 'run', 'dias'); pg.wait_for_timeout(400)
    print('K1 run → dias:', ' // '.join(x.replace('\n', ' ') for x in pg.locator('#tab-run .drow').all_inner_texts()[:4]), '·', pg.locator('#tab-run .drow').count(), 'dias')
    pg.screenshot(path=str(shots / 'run-dias.png'), full_page=True)
    pg.locator('#tab-run .drow').nth(2).click(); pg.wait_for_timeout(400)
    print('K1 tocar no dia 3:', pg.locator('#t-hoje').get_attribute('aria-selected'), pg.locator('#tab-hoje .ds[aria-pressed="true"]').inner_text().replace('\n', ' '))
    print('K1 largura:', width(pg))
    pg.close()
    # K2: dia 2 (3PM + 3PA) sem nada registado e sem ao vivo (app fechada durante os jogos): fecha sozinho com o lineup
    # guardado antes do 1.º jogo, desconta os usos; "Não joguei" desfaz e não volta a fechar
    lu2 = ['curry', 'luka', 'ant', 'mitchell', 'jokic']
    plan2 = {'proj': {d2: {'P': 0.55, 'lineup': lu2, 'o': [{'stat': 'fg3', 'T': 18, 'mu': 17.1, 'sd': 3.9}, {'stat': 'fg3a', 'T': 30, 'mu': 41, 'sd': 6}], 'pl': {pid: [[3.5, 9], 1.8, 'o', 0, 1] for pid in lu2}, 'at': '2026-10-21T22:40:00Z'}},
             'played': {d1: {'done': True, 'result': 'loss', 'lineup': lu1, 'box': True, 'points': 118, 'tot': [118]}}}
    calls = []
    pg = new_page(b, k_db(plan2, {pid: 1 for pid in lu1}))
    pg.route('https://site.api.espn.com/**', k_route({'GSW': [ath('Stephen Curry', 30, '7-14')], 'LAL': [ath('Luka Dončić', 33, '5-11')], 'MIN': [ath('Anthony Edwards', 27, '4-9')], 'CLE': [ath('Donovan Mitchell', 25, '2-6')], 'DEN': [ath('Nikola Jokić', 26, '1-2')]}, calls))
    pg.clock.set_fixed_time('2026-10-22T08:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_function('() => ((__FAKE_DB.tables.user_runs[0].plan.played || {})["%s"] || {}).done' % d2, timeout=15000); pg.wait_for_timeout(300)
    print('K2 aviso:', pg.locator('#toast').inner_text())
    print('K2 dia 2 fechado sozinho:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"]' % d2), '· usos:', store(pg, 'Object.fromEntries(%s.map(id => [id, __FAKE_DB.tables.user_runs[0].roster[id].uses]))' % json.dumps(lu2)))
    print('K2 pedidos à ESPN:', len([c for c in calls if 'summary' in c]), 'fichas ·', len([c for c in calls if 'scoreboard' in c]), 'placares')
    # cada leitura do placar com endereço novo (&_=), para a cache da ESPN não devolver o placar de há minutos
    sb_ = [c for c in calls if 'scoreboard' in c]
    print('K2 placar sem cache:', len(sb_), 'leituras', '· ok' if sb_ and all('&_=' in c for c in sb_) else '· ERRO')
    pg.wait_for_timeout(700)
    print('K2 cabeçalho:', pg.locator('#runMeta').inner_text(), '· faixa:', ' · '.join(x.replace('\n', ' ') for x in pg.locator('#tab-hoje .day-strip .ds').all_inner_texts()[:3]))
    pg.locator('#tab-hoje .day-strip .ds').nth(1).click(); pg.wait_for_timeout(500)
    print('K2 dia 2:', pg.locator('.hero').inner_text().replace('\n', ' | ')[:200])
    # mudar os jogadores do dia (o lineup que foi mesmo submetido): sai o Jokić, entra outro; resultado refeito
    pg.click('#tab-hoje button[data-action="past-lu"]'); pg.wait_for_timeout(300)
    pg.click('#sheetPanel button[data-action="past-lu-pick"][data-id="jokic"]'); pg.wait_for_timeout(150)
    other = pg.locator('#sheetPanel .lu-ic.add[data-action="past-lu-pick"]').first
    print('K2 mudar jogadores:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:200], '· entra:', other.get_attribute('data-id'))
    other.click(); pg.wait_for_timeout(150); pg.click('#sheetPanel button[data-action="past-lu-save"]'); pg.wait_for_timeout(1500)
    print('K2 lineup mudado:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"]' % d2), '· aviso:', pg.locator('#toast').inner_text())
    pg.click('#tab-hoje button[data-action="past-lu"]'); pg.wait_for_timeout(300)
    pg.click('#sheetPanel button[data-action="undo-result"]'); pg.wait_for_timeout(2500)
    print('K2 não joguei:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"]' % d2), '· usos:', store(pg, '%s.map(id => __FAKE_DB.tables.user_runs[0].roster[id].uses)' % json.dumps(lu2)), '·', pg.locator('.hero .hero-top').inner_text().replace('\n', ' '))
    pg.close()
    # K4: quem começa a usar o site a meio da run: o dia 1 não tem lineup nem resultado; escolhe os jogadores e o dia fecha
    calls = []
    pg = new_page(b, k_db({}, {}))
    pg.route('https://site.api.espn.com/**', k_route({'OKC': [ath('Shai Gilgeous-Alexander', 35)], 'SAS': [ath('Victor Wembanyama', 12)], 'NYK': [ath('Jalen Brunson', 21)], 'PHI': [ath('Tyrese Maxey', 28)], 'DET': [ath('Cade Cunningham', 22)]}, calls))
    pg.clock.set_fixed_time('2026-10-22T08:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(1500)
    pg.locator('#tab-hoje .day-strip .ds').nth(0).click(); pg.wait_for_timeout(500)
    print('K4 dia 1 sem nada:', pg.locator('.hero').inner_text().replace('\n', ' | ')[:120], '· botões:', ' / '.join(pg.locator('#tab-hoje .ctr-btn button').all_inner_texts()))
    pg.click('#tab-hoje button[data-action="past-lu"]'); pg.wait_for_timeout(300)
    for pid in lu1: pg.click('#sheetPanel button[data-action="past-lu-pick"][data-id="%s"]' % pid); pg.wait_for_timeout(80)
    pg.click('#sheetPanel button[data-action="past-lu-save"]'); pg.wait_for_timeout(1500)
    print('K4 dia 1 escolhido:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"]' % d1), '· usos:', store(pg, '%s.map(id => __FAKE_DB.tables.user_runs[0].roster[id].uses)' % json.dumps(lu1)), '· aviso:', pg.locator('#toast').inner_text())
    pg.close()
    # K5: o dia 1 fechou pelas estatísticas com o lineup da app; depois a leitura do Top Shot diz que levaste outro
    # (e ganhaste): o lineup é acertado e o total refeito com as fichas desse lineup (não fica o do lineup antigo)
    import unicodedata as _ud, re
    def _tsn(n):
        n = ''.join(c for c in _ud.normalize('NFD', n) if _ud.category(c) != 'Mn').lower()
        n = re.sub(r"[.'’`]", '', n).replace('-', ' '); n = re.sub(r'\b(jr|sr|ii|iii|iv)\b', '', n); return re.sub(r'\s+', ' ', n).strip()
    A5 = 'e7fb03955ade55fa'; lu5 = ['sga', 'brunson', 'wemby', 'kat', 'lebron']
    rk5 = {'v': 1, 'sv': 14, 'do': ['ranks'], 'at': '2026-10-21T08:00:00Z', 'run': {'id': 'r1'}, 'accs': [{'a': A5, 'found': True, 'rank': 300, 'wins': 1}], 'bands': [], 'cut': {}, 'total': 2000,
           'days': [{'luv': 1, 'id': 'c1', 'date': d1, 'final': True, 'total': 2314, 'asked': [A5], 'accs': {A5: {'rank': 120, 'score': 1000600, 'won': True, 'lu': [['1', _tsn(roster['players'][x]['name'])] for x in lu5]}}}]}
    db5 = k_db({'played': {d1: {'done': True, 'result': 'loss', 'lineup': lu1, 'box': True, 'points': 118, 'tot': [118]}}}, {pid: 1 for pid in lu1})
    [x.update({'flow_address': '0x' + A5}) for x in db5['tables']['profiles'] if x['user_id'] == 'u-eu']
    calls = []
    pg = new_page(b, db5)
    pg.add_init_script("try { localStorage.setItem('fb-ranks', " + json.dumps(json.dumps(rk5)) + "); } catch (e) {}")
    pg.route('https://site.api.espn.com/**', k_route({'OKC': [ath('Shai Gilgeous-Alexander', 35)], 'SAS': [ath('Victor Wembanyama', 12)], 'NYK': [ath('Jalen Brunson', 21), ath('Karl-Anthony Towns', 40)],
        'PHI': [ath('Tyrese Maxey', 28), ath('LeBron James', 14)], 'DET': [ath('Cade Cunningham', 22)], 'LAL': [ath('LeBron James', 14)]}, calls))
    pg.clock.set_fixed_time('2026-10-21T08:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    try: pg.wait_for_function('() => ((__FAKE_DB.tables.user_runs[0].plan.played || {})["%s"] || {}).tot + "" !== "118"' % d1, timeout=15000)
    except Exception as e_: print('K5 sem mudança:', e_)
    pg.wait_for_timeout(2500)
    print('K5 dia 1 acertado:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"]' % d1))
    pg.close()
    # K6: o dia 1 fechou pelas estatísticas com o lineup da app, mas o Top Shot não tem a conta na classificação do
    # dia (não levou lineup): o dia fica sem jogadores (derrota) e os usos voltam
    rk6 = {'v': 1, 'sv': 16, 'do': ['ranks'], 'at': '2026-10-21T08:00:00Z', 'run': {'id': 'r1'}, 'accs': [{'a': A5, 'found': True, 'rank': 300, 'wins': 1}], 'bands': [], 'cut': {}, 'total': 2000,
           'days': [{'id': 'c1', 'date': d1, 'final': True, 'total': 2314, 'asked': [A5], 'no': [A5], 'accs': {}}]}
    db6 = k_db({'played': {d1: {'done': True, 'result': 'win', 'lineup': lu1, 'box': True, 'points': 118, 'tot': [118]}}}, {pid: 1 for pid in lu1})
    [x.update({'flow_address': '0x' + A5}) for x in db6['tables']['profiles'] if x['user_id'] == 'u-eu']
    pg = new_page(b, db6)
    pg.add_init_script("try { localStorage.setItem('fb-ranks', " + json.dumps(json.dumps(rk6)) + "); } catch (e) {}")
    pg.route('https://site.api.espn.com/**', k_route({}, []))
    pg.clock.set_fixed_time('2026-10-21T08:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    try: pg.wait_for_function('() => ((__FAKE_DB.tables.user_runs[0].plan.played || {})["%s"] || {}).none' % d1, timeout=15000)
    except Exception as e_: print('K6 sem mudança:', e_)
    pg.wait_for_timeout(1500)
    print('K6 dia sem lineup:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"]' % d1), '· usos:', store(pg, '%s.map(id => __FAKE_DB.tables.user_runs[0].roster[id].uses)' % json.dumps(lu1)))
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.locator('#tab-hoje .day-strip .ds').nth(0).click(); pg.wait_for_timeout(500)
    print('K6 dia 1:', pg.locator('#tab-hoje .hero .hero-top').inner_text().replace('\n', ' '), '·', 'Não levaste lineup' in pg.locator('#tab-hoje').inner_text())
    pg.click('#t-grupo'); pg.wait_for_timeout(800)
    print('K6 classificação:', pg.locator('#tab-grupo table.gc tbody tr.me td.c').first.inner_text())
    pg.close()
    # K6d (1 dez): o concurso do dia veio sem data no id (o Top Shot nem sempre a põe): o lugar do dia fica no dia
    # certo da run pela hora a que fechou, e na Classificação aparece o lugar (não só ✓/✕)
    rk6d = {'v': 1, 'sv': 16, 'do': ['ranks'], 'at': '2026-10-21T08:00:00Z', 'run': {'id': 'r1'}, 'accs': [{'a': A5, 'found': True, 'rank': 300, 'wins': 1}], 'bands': [], 'cut': {}, 'total': 2000,
            'days': [{'id': 'contest-sem-data', 'date': None, 'locks': d1 + 'T23:00:00Z', 'final': True, 'total': 2314, 'asked': [A5], 'accs': {A5: {'rank': 77, 'won': True}}}]}
    db6d = k_db({'played': {d1: {'done': True, 'result': 'win', 'lineup': lu1, 'box': True, 'points': 130, 'tot': [130]}}}, {pid: 1 for pid in lu1})
    [x.update({'flow_address': '0x' + A5}) for x in db6d['tables']['profiles'] if x['user_id'] == 'u-eu']
    pg = new_page(b, db6d)
    pg.add_init_script("try { localStorage.setItem('fb-ranks', " + json.dumps(json.dumps(rk6d)) + "); } catch (e) {}")
    pg.route('https://site.api.espn.com/**', k_route({}, []))
    pg.clock.set_fixed_time('2026-10-21T08:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(800)
    c6d = pg.locator('#tab-grupo .gc tbody tr.me td.c').first.inner_text() if pg.locator('#tab-grupo .gc tbody tr.me td.c').count() else ''
    print('K6d dia sem data no id:', repr(c6d), '· ok' if '77' in c6d else '· ERRO')
    pg.close()
    # K6e (1 dez): o plano ao abrir fica guardado no aparelho (reabrir com o mesmo = logo) e, quando muda alguma coisa
    # (aqui: o peso da forma), é refeito noutro fio sem congelar o ecrã
    pg = new_page(b, k_db({}, {pid: 1 for pid in lu1}))
    pg.route('https://site.api.espn.com/**', k_route({}, []))
    pg.clock.set_fixed_time('2026-10-20T08:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    c1 = pg.evaluate('window.FB_CALC || ""')
    pg.wait_for_function("() => new Promise(ok => { const q = indexedDB.open('fb-plano', 1); q.onsuccess = () => { const g = q.result.transaction('p').objectStore('p').get('last'); g.onsuccess = () => ok(!!(g.result && g.result.length)); g.onerror = () => ok(false); }; q.onerror = () => ok(false); })", timeout=20000); pg.wait_for_timeout(3000)  # o plano é guardado pouco depois (e o último cálculo acaba)
    pg.reload(); pg.wait_for_timeout(2500)
    c2 = pg.evaluate('window.FB_CALC || ""'); lu_ok = pg.locator('#tab-hoje .card').count() > 0
    if pg.locator('#auEmail').is_visible(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500); c2 = pg.evaluate('window.FB_CALC || ""'); lu_ok = pg.locator('#tab-hoje .card').count() > 0
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    go_sub(pg, 'ajustes', 'prefs'); pg.wait_for_timeout(400)
    if pg.locator('#tab-ajustes button[data-action="form-level"][data-level="1.5"]').count():
        pg.click('#tab-ajustes button[data-action="form-level"][data-level="1.5"]'); pg.wait_for_timeout(60); busy = pg.locator('#calcBusy').count() and pg.locator('#calcBusy').is_visible(); pg.wait_for_timeout(3500)
    c3 = pg.evaluate('window.FB_CALC || ""'); busy_off = not (pg.locator('#calcBusy').count() and pg.locator('#calcBusy').is_visible())
    # o catálogo dos jogadores também fica no aparelho (ao reabrir só vêm os que mudaram)
    cat6 = pg.evaluate("""() => new Promise(ok => { const q = indexedDB.open('fb-plano', 1); q.onsuccess = () => { const g = q.result.transaction('p').objectStore('p').get('cat'); g.onsuccess = () => ok(g.result ? g.result.rows.length : 0); g.onerror = () => ok(-1); }; q.onerror = () => ok(-2); })""")
    print('K6e catálogo guardado:', cat6, 'jogadores', '· ok' if cat6 and cat6 > 10 else '· ERRO')
    print('K6e plano: ao abrir', c1, '· ao reabrir', c2, '· ao mudar', c3, '· aviso', bool(busy), '→', not busy_off, '· ok' if c1 == 'aqui' and c2 == 'guardado' and c3 == 'fio' and lu_ok and busy_off else '· ERRO')
    pg.close()
    # K6f (1 dez): no Mudar, «Comprar para hoje»: quem não tens, joga hoje e sobe o prémio (com preços lidos por alguém)
    db6f = k_db({}, {pid: 1 for pid in lu1}); T6f = db6f['tables']
    T6f.setdefault('summaries', []).append({'user_id': 'u-x', 'run_id': 'run-1', 'updated_at': '2026-10-20T08:00:00Z', 'share': {'px': {'at': '2026-10-20T08:00:00Z', 'p': dict({p_['id']: [50, 150, 600] for p_ in T6f['nba_players']}, **{'x%d' % k: [100, 200, 300] for k in range(40)})}}})  # 50+ preços: «preços lidos»
    [p_.update({'gp': 0}) for p_ in T6f['nba_players'] if p_['id'] == 'chet']  # ainda sem jogos na NBA (G League): não aparece
    pg = new_page(b, db6f)
    pg.route('https://site.api.espn.com/**', k_route({}, []))
    pg.clock.set_fixed_time('2026-10-20T08:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    lu_idle6f = "() => { const b = document.getElementById('luBody'); return b && !b.classList.contains('busy') && !document.getElementById('luProg'); }"
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle6f, timeout=60000)
    try: pg.wait_for_selector('#luBuy .lu-buy', timeout=60000)
    except Exception: pass
    try: pg.wait_for_function("() => document.querySelector('#luBuy .lu-buy') && !document.querySelector('#luBuy .lu-buy-up.muted') || [...document.querySelectorAll('#luBuy .lu-buy-up')].every(e => e.textContent !== '…')", timeout=60000)
    except Exception: pass
    rows6f = pg.locator('#luBuy .lu-row').all_inner_texts()
    print('K6f comprar para hoje:', [' '.join(x.split())[:70] for x in rows6f], '· ok' if 0 < len(rows6f) <= 5 and all('$' in x and '…' not in x for x in rows6f) and any('%' in x for x in rows6f) and not any('Chet' in x for x in rows6f) else '· ERRO')
    if rows6f:
        pg.locator('#luBuy .lu-buy').scroll_into_view_if_needed(); pg.screenshot(path=str(shots / 'mudar-comprar.png'))
        # o plano muda com a folha aberta (fixar um jogador): o bloco fica à vista enquanto se refaz e volta com o novo
        pg.locator('#luBody .lu-row button[data-action="lu-lock"]').first.click(); pg.wait_for_timeout(700)
        mid6f = pg.locator('#luBuy .lu-row').count()
        try: pg.wait_for_function("() => !document.querySelector('#luBuy .lu-buy-why')", timeout=60000)
        except Exception: pass
        pg.wait_for_timeout(1500)
        end6f = pg.locator('#luBuy .lu-row').count()
        print('K6f com o plano a mudar:', mid6f, '→', end6f, '· ok' if mid6f > 0 and end6f > 0 else '· ERRO')
    pg.close()
    # K6b: um dia sem lineup a que as estatísticas puseram o total do lineup sugerido: o total sai e fica 0
    db6 = k_db({'played': {d1: {'done': True, 'result': 'loss', 'lineup': [], 'ts': True, 'none': True, 'box': True, 'tot': [118], 'points': 118}}}, {pid: 2 for pid in lu1})
    [x.update({'flow_address': '0x' + A5}) for x in db6['tables']['profiles'] if x['user_id'] == 'u-eu']
    pg = new_page(b, db6)
    pg.add_init_script("try { localStorage.setItem('fb-ranks', " + json.dumps(json.dumps(rk6)) + "); } catch (e) {}")
    pg.route('https://site.api.espn.com/**', k_route({}, []))
    pg.clock.set_fixed_time('2026-10-21T08:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    try: pg.wait_for_function('() => !((__FAKE_DB.tables.user_runs[0].plan.played || {})["%s"] || {}).tot' % d1, timeout=15000)
    except Exception as e_: print('K6b sem mudança:', e_)
    pg.wait_for_timeout(1000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.locator('#tab-hoje .day-strip .ds').nth(0).click(); pg.wait_for_timeout(500)
    print('K6b total tirado:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.played["%s"]' % d1), '· feito:', pg.locator('#tab-hoje .hero .gb-n').all_inner_texts())
    pg.close()
    # M: lineup de hoje mantido. 1) o primeiro lineup do dia fica; 2) um dele fica Fora: só ele sai (aviso); 3) outro
    # passa a render muito mais: troca (aviso com +pp) e fica no histórico
    def m_login(dbm):
        p_ = new_page(b, dbm); p_.clock.set_fixed_time('2026-10-20T15:00:00Z')
        p_.goto('https://site.test/'); p_.wait_for_timeout(500)
        p_.fill('#auEmail', 'eu@x.pt'); p_.fill('#auPass', 'segredo1'); p_.click('#auSubmit'); p_.wait_for_timeout(3000)
        return p_
    HM = '__FAKE_DB.tables.user_runs[0].plan'
    dbm = seeded(); Tm = dbm['tables']; Tm['runs'][0]['fictitious'] = False
    Tm['members'].append({'user_id': 'u-eu', 'role': 'member'}); Tm['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    Tm['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    Tm['chain_results'] = []; Tm['injuries'] = []
    pg = m_login(dbm)
    hm1 = json.loads(store(pg, HM + '.hold'))
    print('M1 lineup do dia:', hm1['ids'], '·', [e['k'] for e in json.loads(store(pg, HM + '.lhist["' + d1 + '"]'))])
    dbm = json.loads(pg.evaluate('JSON.stringify(__FAKE_DB)')); dbm['session'] = None; pg.close()
    # M0 (2 dez): o lineup fixo antes do 1.º jogo é o que o ao vivo segue, mesmo abrindo a app só a meio dos jogos
    # (antes ia para o lineup que o plano calculava nessa altura, que podia já ser outro: «a equipa mudou» — chnelo e Marquez)
    db0 = json.loads(json.dumps(dbm)); P0 = db0['tables']['user_runs'][0]['plan']
    teams_d1 = set(t for g in run['days'][0]['games'] for t in g[:2])
    swap_in = next((pid for pid in list(roster['players'])[:16] if pid not in hm1['ids'] and roster['players'][pid].get('team') in teams_d1), None)
    if swap_in:
        held0 = hm1['ids'][:-1] + [swap_in]; P0['hold'] = {'d': d1, 'ids': held0, 'x': hm1.get('x')}
        p0 = new_page(b, db0); p0.clock.set_fixed_time('2026-10-20T20:10:00Z')  # o 1.º jogo começou às 19:00
        p0.goto('https://site.test/'); p0.wait_for_timeout(500)
        p0.fill('#auEmail', 'eu@x.pt'); p0.fill('#auPass', 'segredo1'); p0.click('#auSubmit'); p0.wait_for_timeout(3500)
        try: p0.wait_for_function('() => { const l = (__FAKE_DB.tables.user_runs[0].plan || {}).live; return l && l["%s"] && (l["%s"].lineup || []).length; }' % (d1, d1), timeout=15000)
        except Exception: pass
        lv0 = json.loads(store(p0, '((__FAKE_DB.tables.user_runs[0].plan.live || {})["%s"] || {}).lineup || []' % d1))
        print('M0 ao vivo segue o lineup fixo:', sorted(lv0) == sorted(held0), '· ok' if sorted(lv0) == sorted(held0) else '· ERRO', lv0, held0)
        p0.close()
        # M0b (3 dez, o caso do João): sem lineup fixo nessa conta, com alguém do lineup fora no relatório; o ao vivo segue
        # o da última previsão antes do 1.º jogo (não um calculado já com os jogos a decorrer) e o suplente escolhido
        db0b = json.loads(json.dumps(dbm)); P0b = db0b['tables']['user_runs'][0]['plan']; P0b.pop('hold', None); P0b.pop('lhist', None)
        bn0 = next((pid for pid in list(roster['players'])[:16] if pid not in held0 and roster['players'][pid].get('team') in teams_d1), None)
        P0b['proj'] = {d1: {'P': 0.6, 'lineup': held0, 'o': [], 'pl': {}, 'at': '2026-10-20T18:30:00Z'}}; P0b['bench'] = {d1: bn0}
        db0b['tables']['injuries'] = [{'id': held0[0], 'name': held0[0], 'team': '', 'status': 'out', 'label': 'Out', 'detail': 'Ankle', 'comment': '', 'return_date': None, 'updated_at': '2026-10-20T18:40:00Z'}]
        p0 = new_page(b, db0b); p0.clock.set_fixed_time('2026-10-20T20:10:00Z')
        p0.goto('https://site.test/'); p0.wait_for_timeout(500)
        p0.fill('#auEmail', 'eu@x.pt'); p0.fill('#auPass', 'segredo1'); p0.click('#auSubmit'); p0.wait_for_timeout(3500)
        try: p0.wait_for_function('() => { const l = (__FAKE_DB.tables.user_runs[0].plan || {}).live; return l && l["%s"] && (l["%s"].lineup || []).length; }' % (d1, d1), timeout=15000)
        except Exception: pass
        lvb = json.loads(store(p0, '((__FAKE_DB.tables.user_runs[0].plan.live || {})["%s"] || {})' % d1) or '{}')
        okb = sorted(lvb.get('lineup') or []) == sorted(held0) and lvb.get('bench') == bn0
        print('M0b ao vivo sem lineup fixo segue a previsão:', lvb.get('lineup'), 'suplente', lvb.get('bench'), '· ok' if okb else '· ERRO', held0, bn0)
        p0.close()
    else: print('M0 sem jogador para trocar · ERRO')
    dbm['tables']['injuries'] = [{'id': hm1['ids'][1], 'name': hm1['ids'][1], 'team': '', 'status': 'out', 'label': 'Out', 'detail': 'Ankle', 'comment': '', 'return_date': None, 'updated_at': '2026-10-20T14:30:00Z'}]
    pg = m_login(dbm); pg.wait_for_timeout(5000)
    hm2 = json.loads(store(pg, HM + '.hold'))['ids']
    print('M2 fora:', hm1['ids'][1], '· mantêm-se', len([x for x in hm1['ids'] if x in hm2]), 'de 5 ·', json.loads(store(pg, HM + '.lhist["' + d1 + '"]'))[-1], '· aviso:', pg.locator('#sheetPanel h3').inner_text() if pg.locator('#sheet').is_visible() else 'nenhum')
    dbm = json.loads(pg.evaluate('JSON.stringify(__FAKE_DB)')); dbm['session'] = None; pg.close()
    dbm['tables']['injuries'] = []
    star_ = [x for x in list(roster['players'])[:16] if x not in hm2][0]
    for r_ in dbm['tables']['odds_days']:
        if r_['date'] == d1: r_['players'].pop(star_, None)
    for p_ in dbm['tables']['nba_players']:
        if p_['id'] == star_: p_['avg'] = dict(p_['avg'], pts=45, reb=14, ast=12, fg3=6)
    pg = m_login(dbm); pg.wait_for_timeout(8000)
    ev_ = json.loads(store(pg, HM + '.lhist["' + d1 + '"]'))[-1]
    print('M3 troca melhor:', star_, 'entra:', star_ in json.loads(store(pg, HM + '.hold'))['ids'], '·', ev_['k'], 'run +%.1f%%' % (100 * ev_.get('g', 0)), '· aviso:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:160] if pg.locator('#sheet').is_visible() else 'nenhum')
    if pg.locator('#sheet').is_visible(): pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(300)
    print('M3 linha:', pg.locator('#tab-hoje .hold-line').inner_text().replace('\n', ' '))
    pg.click('#tab-hoje .hold-line'); pg.wait_for_timeout(400)
    print('M3 histórico:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:300])
    pg.close()
    # N: durante os jogos dá para mudar o lineup levado (mesmo quem já começou): a app segue esses
    N_AB = {'NYK': 'NY', 'SAS': 'SA', 'GSW': 'GS'}
    N_KEYS = ['minutes', 'points', 'fieldGoalsMade-fieldGoalsAttempted', 'threePointFieldGoalsMade-threePointFieldGoalsAttempted', 'freeThrowsMade-freeThrowsAttempted', 'rebounds', 'assists', 'turnovers', 'steals', 'blocks', 'offensiveRebounds', 'defensiveRebounds', 'fouls', 'plusMinus']
    def n_ath(name, pts): return {'athlete': {'displayName': name}, 'stats': ['24', str(pts), '8-17', '1-4', '3-4', '5', '4', '2', '1', '0', '1', '4', '2', '+3']}
    N_D1 = run['days'][0]['date']
    n_games = {('4019%05d' % (j + 1)): gm for j, gm in enumerate(run['days'][0]['games'])}
    N_ST = {0: ('post', 4, 'Final'), 1: ('in', 3, '3rd 5:12'), 2: ('pre', 0, '1:30 AM')}
    N_LINES = {'BOS': [n_ath('Jaylen Brown', 0)], 'DET': [n_ath('Cade Cunningham', 24)], 'PHI': [n_ath('Tyrese Maxey', 19), n_ath('Jaylen Brown', 17)], 'NYK': [n_ath('Jalen Brunson', 14), n_ath('Karl-Anthony Towns', 12)]}
    def n_h(r):
        url = r.request.url; hdr = {'access-control-allow-origin': '*'}
        if 'scoreboard' in url:
            evs = [{'id': gid, 'date': gm[2], 'status': {'type': {'state': N_ST[i][0], 'shortDetail': N_ST[i][2], 'completed': N_ST[i][0] == 'post'}, 'period': N_ST[i][1]},
                    'competitions': [{'competitors': [{'homeAway': 'away', 'team': {'abbreviation': N_AB.get(gm[0], gm[0])}, 'score': '70'}, {'homeAway': 'home', 'team': {'abbreviation': N_AB.get(gm[1], gm[1])}, 'score': '74'}]}]} for i, (gid, gm) in enumerate(n_games.items())]
            return r.fulfill(status=200, content_type='application/json', headers=hdr, body=json.dumps({'events': evs}))
        if 'event=' not in url: return r.fulfill(status=200, content_type='application/json', headers=hdr, body='{}')
        gid = url.split('event=')[1][:9]; i = list(n_games).index(gid); gm = n_games[gid]
        if N_ST[i][0] == 'pre': return r.fulfill(status=200, content_type='application/json', headers=hdr, body=json.dumps({'header': {'competitions': [{'status': {'type': {'state': 'pre'}}}]}, 'boxscore': {'players': []}}))
        teams = [{'team': {'abbreviation': N_AB.get(t, t)}, 'statistics': [{'keys': N_KEYS, 'athletes': N_LINES.get(t, []) + [n_ath('Suplente %s %d' % (t, k), 2) for k in range(5)]}]} for t in gm[:2]]
        return r.fulfill(status=200, content_type='application/json', headers=hdr, body=json.dumps({'header': {'competitions': [{'status': {'type': {'state': N_ST[i][0], 'completed': N_ST[i][0] == 'post'}, 'period': N_ST[i][1]}}]}, 'boxscore': {'players': teams}}))
    dbn = seeded(); T = dbn['tables']
    T['runs'][0]['fictitious'] = False
    for d_ in T['run_days']: d_['games'] = [gm[:3] + ['espn:4019%05d' % (j + 1)] for j, gm in enumerate(d_['games'])] if d_['date'] == N_D1 else d_['games']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    lu = ['sga', 'brunson', 'wemby', 'cade', 'maxey']
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {'live': {N_D1: {'active': True, 'lineup': lu}}}, 'updated_at': '2026-10-20T10:00:00Z'}]
    T['chain_results'] = []; T['injuries'] = []
    pg = new_page(b, dbn)
    pg.route('https://site.api.espn.com/**', n_h)
    pg.clock.set_fixed_time('2026-10-21T00:30:00Z')
    pg.set_viewport_size({'width': 390, 'height': 1300})
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(5000)
    print('N lineup levado mantido:', sorted(pg.locator('#tab-hoje .day-hero .jc-list button[data-id]').evaluate_all('els => els.map(e => e.dataset.id)')), '· diag:', pg.locator('#tab-hoje .live-diag').inner_text().replace('\n', ' ') if pg.locator('#tab-hoje .live-diag').count() else 'sem linha')
    print('N botões ao vivo:', pg.locator('#tab-hoje .day-hero .jc-btns').inner_text().replace(chr(10), ' | '))
    # os melhores até agora: o teu lineup (Brunson 14 + Cade 24 + Maxey 19 = 57), o melhor com os teus e o melhor na NBA
    pg.wait_for_timeout(2500)
    tl = pg.locator('#tab-hoje .top-lu .top-tile')
    tt = [x.replace('\n', ' ') for x in tl.all_inner_texts()]
    pg.click('#tab-hoje .top-lu .top-tile[data-v="mine"]'); pg.wait_for_timeout(500)
    tm = pg.locator('#tab-hoje .top-lu .top-row .top-nm b').all_inner_texts()
    print('N os melhores:', tt, '· com os teus:', tm, '· ok' if len(tt) == 3 and tt[0].endswith(' 57') and len(tm) == 5 and 'Cade Cunningham' in tm and pg.locator('#tab-hoje .top-lu .top-tile[data-v="mine"][aria-pressed="true"]').count() == 1 else '· ERRO')
    pg.click('#tab-hoje button[data-action="live-lu"]'); pg.wait_for_timeout(2500)
    print('N folha:', pg.locator('#sheetPanel').inner_text().replace(chr(10), ' | ')[:700])
    pg.click('#sheetPanel button[data-action="past-lu-pick"][data-id="brunson"]'); pg.wait_for_timeout(300)
    pg.click('#sheetPanel button[data-action="past-lu-pick"][data-id="jbrown"]'); pg.wait_for_timeout(300)
    pg.locator('#sheetPanel').screenshot(path=str(shots / 'mudar-ao-vivo.png'))
    pg.click('#sheetPanel button[data-action="live-lu-save"]'); pg.wait_for_timeout(3000)
    print('N aviso:', pg.locator('#toast').inner_text())
    print('N ao vivo:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.live'))
    print('N placar:', pg.locator('#tab-hoje .day-hero').inner_text().replace(chr(10), ' | ')[:500])
    pg.close()
    # N2: dia já jogado sem previsão guardada nesta conta (ex.: smurf que jogou num dia sem lineup no plano): o cartão
    # do lineup mostra o que cada um fez; e os melhores do dia (o teu lineup, com os teus, na NBA)
    N_ST = {k_: ('post', 4, 'Final') for k_ in range(12)}
    dbn2 = seeded(); T = dbn2['tables']
    T['runs'][0]['fictitious'] = False
    for d_ in T['run_days']: d_['games'] = [gm[:3] + ['espn:4019%05d' % (j + 1)] for j, gm in enumerate(d_['games'])] if d_['date'] == N_D1 else d_['games']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {'played': {N_D1: {'done': True, 'result': 'loss', 'lineup': ['brunson', 'kat', 'cade', 'maxey', 'jbrown']}}}, 'updated_at': '2026-10-20T10:00:00Z'}]
    T['chain_results'] = []; T['injuries'] = []
    pg = new_page(b, dbn2)
    pg.route('https://site.api.espn.com/**', n_h)
    pg.clock.set_fixed_time('2026-10-22T20:30:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    pg.click('#tab-hoje button[data-action="hd"][data-date="' + N_D1 + '"]'); pg.wait_for_timeout(4000)
    luc = pg.locator('#tab-hoje .card').filter(has=pg.locator('h2', has_text='Lineup')).first
    vs = luc.locator('.pv .v').all_inner_texts()
    tops = [x.replace('\n', ' ') for x in pg.locator('#tab-hoje .top-lu .top-tile').all_inner_texts()]
    print('N2 lineup sem previsão:', vs, '· melhores do dia:', tops, '· ok' if len(vs) == 5 and '24,0' in vs and len(tops) == 3 else '· ERRO')
    pg.close()
    # N3: titular que não jogou (jogo acabado e não está na ficha) → contam os números do suplente guardado no ao vivo
    N_ST = {k_: ('post', 4, 'Final') for k_ in range(12)}; N_ST[[i_ for i_, g_ in enumerate(n_games.values()) if 'NYK' in g_[:2]][0]] = ('in', 3, '3rd 5:12')  # um jogo ainda a decorrer: o dia continua ao vivo
    dbn3 = seeded(); T = dbn3['tables']
    T['runs'][0]['fictitious'] = False
    for d_ in T['run_days']: d_['games'] = [gm[:3] + ['espn:4019%05d' % (j + 1)] for j, gm in enumerate(d_['games'])] if d_['date'] == N_D1 else d_['games']
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {'live': {N_D1: {'active': True, 'lineup': ['sga', 'brunson', 'cade', 'maxey'], 'bench': 'kat'}}}, 'updated_at': '2026-10-20T10:00:00Z'}]
    T['chain_results'] = []; T['injuries'] = []
    pg = new_page(b, dbn3)
    pg.route('https://site.api.espn.com/**', n_h)
    pg.clock.set_fixed_time('2026-10-21T02:30:00Z')
    pg.set_viewport_size({'width': 390, 'height': 1300})
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(6000)
    if pg.locator('.hero button.live-rf').count(): pg.click('.hero button.live-rf'); pg.wait_for_timeout(3000)
    lvp_ = json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.live["%s"].players' % N_D1) or '{}')
    sga_ = lvp_.get('sga') or {}
    row_ = pg.locator('.hero .lv-li').filter(has_text='Shai').first.inner_text().replace(chr(10), ' ') if pg.locator('.hero .lv-li').filter(has_text='Shai').count() else ''
    print('N3 suplente entra:', sga_, '|', row_, '· ok' if sga_.get('subBy') == 'kat' and (sga_.get('vals') or {}).get('pts') == 12 and 'conta o Towns' in row_ else '· ERRO')
    pg.close()
    # T: o script do Top Shot manda os Moments (API falsa): confirma o dono, manda, espera que chegue e volta ao site
    A_, B_ = 'e7fb03955ade55fa', '1111aaaa2222bbbb'
    tjob = {'do': ['tr'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}],
            'tr': [{'k': 'k1', 'fid': '111', 'name': 'Nikola Jokić', 'tier': 'Legendary', 'from': A_, 'to': B_, 'fromL': 'Principal', 'toL': 'Terose'},
                   {'k': 'k2', 'fid': '333', 'name': 'Shai Gilgeous-Alexander', 'tier': 'Common', 'from': A_, 'to': B_, 'fromL': 'Principal', 'toL': 'Terose'}]}
    towner = {'111': '0x' + A_, '333': '0x9999888877776666'}; tcalls = []
    def tapi(r):
        m = r.request.url.split('atlas.v1.')[1]; bd = json.loads(r.request.post_data or '{}'); tcalls.append(m)
        if m == 'NFTService/GetNFT': return r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'nft': {'id': bd['nftId'], 'ownerAddress': towner[bd['nftId']]}}))
        if m == 'NFTService/TransferNfts':
            for i in bd['nftIds']: towner[i] = bd['recipientFlowAddress']
            return r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'dapperInvocationId': 'x', 'status': 'PENDING'}))
        return r.fulfill(status=404, body='')
    pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
    pg.route('https://api.production.atlas.dapperlabs.com/**', tapi)
    pg.goto('https://nbatopshot.com/fastbreak#fbsync=' + base64.urlsafe_b64encode(json.dumps(tjob).encode()).decode().rstrip('='))
    pg.evaluate((docs / 'fb-lugares.js').read_text()); pg.evaluate("new Headers().set('authorization', 'Bearer x')"); pg.wait_for_timeout(500)
    tl = pg.locator('body > div').last.inner_text().replace('\n', ' | ')
    sent0 = tcalls.count('NFTService/TransferNfts')
    pg.click('#fbtrgo'); pg.wait_for_url('https://site.test/**', timeout=30000)
    tback = json.loads(base64.urlsafe_b64decode(pg.url.split('fbranks=')[1] + '=='))
    print('T script das trocas:', tl[:160], '| antes de Enviar:', sent0, '| volta:', tback.get('tr'), '· ok' if sent0 == 0 and tback['tr']['done'] == ['k1'] and tback['tr']['fail'][0][0] == 'k2' and towner['111'].endswith(B_) else '· ERRO')
    pg.close()
    # T2: run que já acabou (o Top Shot já não a dá como ativa): o leitor usa a run que o site conhece para ler os lugares
    rcalls = []
    def rapi(r):
        m = r.request.url.split('atlas.v1.')[1]; bd = json.loads(r.request.post_data or '{}'); rcalls.append((m, bd))
        H = {'access-control-allow-origin': '*'}
        if m == 'GameEngineService/ListActiveRuns': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'runs': []}))
        if m == 'LeaderboardService/GetSubjectRank': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'found': True, 'entry': {'rank': '7', 'displayScore': '9', 'tiebreakerScore': '1'}, 'totalCount': '3000'}))
        # (17 dez) o dia de hoje ainda aberto (fecha daqui a 2 h): os mais usados vêm de GetContestStats
        if m == 'GameEngineService/SearchContests': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'contests': [] if bd.get('runId') != 'run-nba-classic-2026-10-20' else [{'id': 'contest-hoje', 'locksAt': (__import__('datetime').datetime.utcnow() + __import__('datetime').timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M:%SZ')}]}))
        if m == 'PlayerService/GetAllPlayers': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'players': [{'id': '1629638', 'fullName': 'Nickeil Alexander-Walker'}] + [{'id': str(9000 + i), 'fullName': 'Jogador %d' % i} for i in range(220)]}))
        if m == 'GameEngineService/GetContestStats': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'submissions': '1722', 'playerUsage': [{'playerId': '1629638', 'lineupCount': '1450', 'lineupPct': 84.20441347270615}, {'playerId': '204456', 'lineupCount': '1', 'lineupPct': 0.058}]}))
        return r.fulfill(status=200, content_type='application/json', headers=H, body='{}')
    pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
    pg.route('https://api.production.atlas.dapperlabs.com/**', rapi)
    rjob = {'do': ['ranks'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}], 'tsRun': 'run-nba-classic-2026-10-20'}
    pg.goto('https://nbatopshot.com/fastbreak?league=nba#fbsync=' + base64.urlsafe_b64encode(json.dumps(rjob).encode()).decode().rstrip('='))
    pg.evaluate((docs / 'fb-lugares.js').read_text()); pg.evaluate("new Headers().set('authorization', 'Bearer x')")
    pg.wait_for_url('https://site.test/**', timeout=30000)
    rback = json.loads(base64.urlsafe_b64decode(pg.url.split('fbranks=')[1] + '=='))
    lbs = [bd.get('leaderboardId') for m, bd in rcalls if m == 'LeaderboardService/GetSubjectRank']
    print('T2 run acabada:', (rback.get('run') or {}).get('id'), rback.get('accs'), lbs, '· ok' if lbs == ['run:run-nba-classic-2026-10-20'] and rback['accs'][0]['rank'] == 7 else '· ERRO')
    ub = ((rback.get('use') or {}).get('days') or [{}])[0]
    print('T2 mais usados:', ub.get('n'), ub.get('p'), '· ok' if ub.get('n') == 1722 and ub.get('p') == {'nickeil alexander walker': 84.2} and ub.get('date') else '· ERRO')
    # (18 dez) «Mais usados» sozinho: rápido, sem a classificação (nem lugares nem lineups)
    rcalls.clear(); pg2 = b.new_page()
    pg2.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg2.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
    pg2.route('https://api.production.atlas.dapperlabs.com/**', rapi)
    ujob = {'do': ['use'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}], 'tsRun': 'run-nba-classic-2026-10-20'}
    pg2.goto('https://nbatopshot.com/fastbreak?league=nba#fbsync=' + base64.urlsafe_b64encode(json.dumps(ujob).encode()).decode().rstrip('='))
    pg2.evaluate((docs / 'fb-lugares.js').read_text()); pg2.evaluate("new Headers().set('authorization', 'Bearer x')")
    pg2.wait_for_url('https://site.test/**', timeout=30000)
    uback = json.loads(base64.urlsafe_b64decode(pg2.url.split('fbranks=')[1] + '=='))
    um_ = sorted(set(m for m, bd in rcalls))
    print('T2 só os mais usados:', um_, '· ok' if (uback.get('use') or {}).get('days') and 'LeaderboardService/GetSubjectRank' not in um_ and 'GameEngineService/GetContestStandings' not in um_ else '· ERRO')
    pg2.close()
    pg.close()
    # T2b: preços com a oferta mais alta (leitor v35): por jogador, [3 preços, 3 ofertas] da edição mais barata de cada
    # escalão; uma oferta que não seja abaixo do preço fica de fora
    pcalls = []
    def papi(r):
        m = r.request.url.split('atlas.v1.')[1]; bd = json.loads(r.request.post_data or '{}'); pcalls.append((m, bd)); H = {'access-control-allow-origin': '*'}
        if m == 'PlayerService/GetAllPlayers': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'players': [{'id': str(9000 + i), 'fullName': 'Jogador %d' % i} for i in range(60)] + [{'id': '203999', 'fullName': 'Nikola Jokić'}, {'id': '1629029', 'fullName': 'Luka Dončić'}]}))
        if m == 'EditionService/SearchEditions':
            t = (bd.get('tier') or [''])[0]; pid = (bd.get('playerId') or [''])[0]
            ed = {('203999', 'COMMON'): {'lowAskCents': '300', 'highestOfferCents': '200'}, ('203999', 'RARE'): {'lowAskCents': '2000', 'highestOfferCents': '1700'}, ('203999', 'LEGENDARY'): {'lowAskCents': '90000', 'highestOfferCents': '95000'},
                  ('1629029', 'COMMON'): {'lowAskCents': '500'}, ('1629029', 'RARE'): None}.get((pid, t), {'lowAskCents': '100'})
            return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'editions': [ed] if ed else []}))
        return r.fulfill(status=200, content_type='application/json', headers=H, body='{}')
    pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
    pg.route('https://api.production.atlas.dapperlabs.com/**', papi)
    pjob = {'do': ['px'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}], 'pl': [['jokic', 'Nikola Jokić'], ['luka', 'Luka Dončić'], ['zz', 'Ninguém Assim']]}
    pg.goto('https://nbatopshot.com/fastbreak#fbsync=' + base64.urlsafe_b64encode(json.dumps(pjob).encode()).decode().rstrip('='))
    pg.evaluate((docs / 'fb-lugares.js').read_text()); pg.evaluate("new Headers().set('authorization', 'Bearer x')")
    pg.wait_for_url('https://site.test/**', timeout=30000)
    pback = json.loads(base64.urlsafe_b64decode(pg.url.split('fbranks=')[1] + '=='))['px']
    print('T2b preços com ofertas:', pback.get('p'), 'sem:', pback.get('miss'), '· ok' if pback['p'].get('jokic') == [300, 2000, 90000, 200, 1700, None] and pback['p'].get('luka') == [500, None, 100, None, None, None] and pback.get('miss') == ['zz'] else '· ERRO')
    us = (docs / 'fb-lugares.user.js').read_text()
    print('T2b userscript: versão 60 e o mesmo código:', '· ok' if '// @version      60' in us and us.split('window.__fblUS = true;\n', 1)[1] == (docs / 'fb-lugares.js').read_text() else '· ERRO')
    pg.close()
    # T3: com a run 2 já a decorrer, o leitor lê a run do site (pelo 1.º dia), mesmo que o site tenha guardado a outra
    # run por engano; e com folga de dias quando o 1.º dia do site não é o mesmo do Top Shot
    R2 = {'id': 'run-nba-classic-2026-11-03', 'league': 'nba', 'mode': 'RUN_MODE_CLASSIC', 'leaderboardId': 'run:run-nba-classic-2026-11-03'}
    R1 = {'id': 'run-nba-classic-2026-10-20', 'league': 'nba', 'mode': 'RUN_MODE_CLASSIC', 'leaderboardId': 'run:run-nba-classic-2026-10-20'}
    t3 = []
    for act, extra in (([R2], {'tsRun': R2['id'], 'runStart': '2026-10-20'}), ([R2, R1], {'runStart': '2026-10-21'}), ([R2, R1], {'runStart': '2026-11-03'})):
        rcalls.clear()
        def rapi3(r, *_, act=act):
            m = r.request.url.split('atlas.v1.')[1]; bd = json.loads(r.request.post_data or '{}'); rcalls.append((m, bd))
            H = {'access-control-allow-origin': '*'}
            if m == 'GameEngineService/ListActiveRuns': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'runs': act}))
            if m == 'LeaderboardService/GetSubjectRank': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'found': True, 'entry': {'rank': '7', 'displayScore': '9', 'tiebreakerScore': '1'}, 'totalCount': '3000'}))
            return r.fulfill(status=200, content_type='application/json', headers=H, body='{}')
        pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
        pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
        pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
        pg.route('https://api.production.atlas.dapperlabs.com/**', rapi3)
        rjob = dict({'do': ['ranks'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}]}, **extra)
        pg.goto('https://nbatopshot.com/fastbreak?league=nba#fbsync=' + base64.urlsafe_b64encode(json.dumps(rjob).encode()).decode().rstrip('='))
        pg.evaluate((docs / 'fb-lugares.js').read_text()); pg.evaluate("new Headers().set('authorization', 'Bearer x')")
        pg.wait_for_url('https://site.test/**', timeout=30000)
        t3 += [bd.get('leaderboardId') for m, bd in rcalls if m == 'LeaderboardService/GetSubjectRank']
        pg.close()
    print('T3 run do site com outra ativa:', t3, '· ok' if t3 == ['run:run-nba-classic-2026-10-20', 'run:run-nba-classic-2026-10-20', 'run:run-nba-classic-2026-11-03'] else '· ERRO')
    # T3b: run nova: a lista das ativas ainda traz o Historic e o Pro que acabaram; o leitor apanha os novos pelo id
    def rapi3b(r, *_):
        m = r.request.url.split('atlas.v1.')[1]; bd = json.loads(r.request.post_data or '{}')
        H = {'access-control-allow-origin': '*'}
        old = [{'id': 'run-fb-historic-2026-10-20', 'league': 'simulation'}, {'id': 'run-nba-pro-2026-10-20', 'mode': 'RUN_MODE_PRO'}, {'id': 'run-nba-classic-2026-11-16', 'league': 'nba', 'mode': 'RUN_MODE_CLASSIC'}]
        if m == 'GameEngineService/ListActiveRuns': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'runs': old}))
        if m == 'GameEngineService/SearchContests' and bd.get('runId') in ('run-fb-historic-2026-11-16', 'run-nba-pro-2026-11-16', 'run-nba-classic-2026-11-16'):
            return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'contests': [{'id': bd['runId'] + '-d1', 'locksAt': '2026-11-17T23:00:00Z'}]}))
        return r.fulfill(status=200, content_type='application/json', headers=H, body='{}')
    pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    pg.clock.set_fixed_time('2026-11-16T18:00:00Z')
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
    pg.route('https://api.production.atlas.dapperlabs.com/**', rapi3b)
    rjob = {'do': ['run', 'hist'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}], 'hRun': 'run-fb-historic-2026-10-20'}
    pg.goto('https://nbatopshot.com/fastbreak?league=nba#fbsync=' + base64.urlsafe_b64encode(json.dumps(rjob).encode()).decode().rstrip('='))
    pg.evaluate((docs / 'fb-lugares.js').read_text()); pg.evaluate("new Headers().set('authorization', 'Bearer x')")
    pg.wait_for_url('https://site.test/**', timeout=30000)
    b3 = json.loads(base64.urlsafe_b64decode(pg.url.split('fbranks=')[1] + '=='))
    h3, p3 = ((b3.get('hist') or {}).get('run') or {}).get('id'), (b3.get('prorun') or {}).get('id')
    print('T3b Historic e Pro novos:', h3, p3, b3.get('histErr') or '', b3.get('proErr') or '', '· ok' if h3 == 'run-fb-historic-2026-11-16' and p3 == 'run-nba-pro-2026-11-16' else '· ERRO')
    pg.close()
    # os preços das lendas só vêm na leitura dos Preços (hpx); a do dia a dia (hist) fica sem eles
    def hist_read(do_, extra=None, at='2026-11-16T18:00:00Z'):
        pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
        pg.clock.set_fixed_time(at)
        pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
        pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
        pg.route('https://api.production.atlas.dapperlabs.com/**', rapi3b)
        jb = dict({'do': do_, 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}]}, **(extra or {}))
        pg.goto('https://nbatopshot.com/fastbreak?league=nba#fbsync=' + base64.urlsafe_b64encode(json.dumps(jb).encode()).decode().rstrip('='))
        pg.evaluate((docs / 'fb-lugares.js').read_text()); pg.evaluate("new Headers().set('authorization', 'Bearer x')")
        pg.wait_for_url('https://site.test/**', timeout=30000)
        o = json.loads(base64.urlsafe_b64decode(pg.url.split('fbranks=')[1] + '==')); pg.close(); return o.get('hist') or {}
    hd, hp = hist_read(['hist']), hist_read(['hpx'])
    print('T3c preços das lendas só nos Preços:', 'pxAt' in hd, 'pxAt' in hp, '· ok' if 'pxAt' not in hd and 'pxAt' in hp else '· ERRO')
    # (18 dez) os dias fechados que o site já tem (hKnown) não se leem outra vez
    hd2 = hist_read(['hist'], None, '2026-11-25T18:00:00Z')
    cl_ = [d_['id'] for d_ in hd2.get('days') or [] if not d_.get('open')]
    hk = hist_read(['hist'], {'hKnown': cl_}, '2026-11-25T18:00:00Z')
    sk_ = [d_['id'] for d_ in hk.get('days') or [] if d_.get('skip')]
    print('T3c dias já lidos saltados:', len(cl_), len(sk_), '· ok' if cl_ and sk_ == cl_ and len(hk.get('days') or []) == len(hd2.get('days') or []) else '· ERRO')
    # T4: sem sessão (a página do Fast Break já não põe autorização): o leitor começa sozinho e lê pela API pública
    t4 = []
    def rapi4(r):
        u = r.request.url; m = u.split('atlas.v1.')[1]; bd = json.loads(r.request.post_data or '{}'); H = {'access-control-allow-origin': '*'}
        t4.append(('/public/' in u, bool(r.request.headers.get('authorization')), m))
        if '/public/' not in u: return r.fulfill(status=401, headers=H, body='{}')
        if m == 'GameEngineService/ListActiveRuns': return r.fulfill(status=404, headers=H, body='{}')
        if m == 'LeaderboardService/GetSubjectRank': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'found': True, 'entry': {'rank': '12', 'displayScore': '8', 'tiebreakerScore': '1'}, 'totalCount': '3000'}))
        return r.fulfill(status=200, content_type='application/json', headers=H, body='{}')
    pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
    pg.route('https://api.production.atlas.dapperlabs.com/**', rapi4)
    rjob = {'do': ['ranks'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}], 'runStart': '2026-10-20'}
    pg.goto('https://nbatopshot.com/fastbreak?league=nba#fbsync=' + base64.urlsafe_b64encode(json.dumps(rjob).encode()).decode().rstrip('='))
    pg.evaluate((docs / 'fb-lugares.js').read_text())
    pg.wait_for_url('https://site.test/**', timeout=30000)
    rb4 = json.loads(base64.urlsafe_b64decode(pg.url.split('fbranks=')[1] + '=='))
    pg.close()
    print('T4 sem sessão (API pública):', len(t4), 'pedidos', rb4['accs'], '· ok' if t4 and all(p and not a for p, a, m in t4) and rb4['accs'][0].get('rank') == 12 and (rb4.get('run') or {}).get('id') == 'run-nba-classic-2026-10-20' else '· ERRO')
    # T5: ler a run nova (Admin → Run) sem a lista das runs ativas: acha-a pelo id com a data de início
    t5 = []
    def rapi5(r):
        u = r.request.url; m = u.split('atlas.v1.')[1]; bd = json.loads(r.request.post_data or '{}'); H = {'access-control-allow-origin': '*'}
        t5.append((m, bd.get('runId')))
        if m == 'GameEngineService/SearchContests' and bd.get('runId') == 'run-nba-classic-2026-11-03':
            return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'contests': [{'id': 'contest-run-nba-classic-2026-11-03-2026-11-0%d' % k, 'locksAt': '2026-11-0%dT23:00:00Z' % k} for k in (3, 4)]}))
        if m == 'GameEngineService/GetContest': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'contest': {'id': bd.get('contestId'), 'objectives': [{'statAbbreviation': 'PTS', 'target': 120}]}}))
        if m == 'GameEngineService/SearchContests' and bd.get('runId') == 'run-fb-historic-2026-11-03':
            return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'contests': [{'id': 'run-fb-historic-2026-11-03-d1', 'locksAt': '2026-11-05T23:00:00Z'}]}))
        if m == 'GameEngineService/SearchContests': return r.fulfill(status=200, content_type='application/json', headers=H, body='{"contests": []}')
        return r.fulfill(status=404, headers=H, body='{}')
    pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    pg.clock.set_fixed_time('2026-11-04T12:00:00Z')
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
    pg.route('https://api.production.atlas.dapperlabs.com/**', rapi5)
    rjob = {'do': ['run', 'hist'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}], 'hRun': 'run-fb-historic-2026-10-20'}
    pg.goto('https://nbatopshot.com/fastbreak?league=nba#fbsync=' + base64.urlsafe_b64encode(json.dumps(rjob).encode()).decode().rstrip('='))
    pg.evaluate((docs / 'fb-lugares.js').read_text())
    pg.wait_for_url('https://site.test/**', timeout=30000)
    rb5 = json.loads(base64.urlsafe_b64decode(pg.url.split('fbranks=')[1] + '=='))
    pg.close()
    rr5 = (rb5.get('runs') or [{}])[0]
    ob5 = [[o_.get('a'), o_.get('t')] for d_ in (rr5.get('days') or []) for o_ in d_.get('objs') or []]
    hr5 = ((rb5.get('hist') or {}).get('run') or {}).get('id')
    print('T5 run nova sem lista:', rr5.get('id'), len(rr5.get('days') or []), 'dias', ob5, '| Historic:', hr5, rb5.get('runErr') or '', rb5.get('histErr') or '', '· ok' if rr5.get('id') == 'run-nba-classic-2026-11-03' and len(rr5.get('days') or []) == 2 and ob5 == [['PTS', 120], ['PTS', 120]] and hr5 == 'run-fb-historic-2026-11-03' else '· ERRO')
    # T6 (11 dez): ler uma run do Historic que já acabou (job.hOld): os dias dela e o lugar de cada conta, sem a run atual
    t6 = []
    def rapi6(r):
        u = r.request.url; m = u.split('atlas.v1.')[1]; bd = json.loads(r.request.post_data or '{}'); H = {'access-control-allow-origin': '*'}
        t6.append((m, bd.get('runId') or bd.get('contestId')))
        if m == 'GameEngineService/SearchContests' and bd.get('runId') == 'run-fb-historic-2026-11-16-v2':
            return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'contests': [{'id': 'run-fb-historic-2026-11-16-v2-d%d' % k, 'locksAt': '2026-11-1%dT02:00:00Z' % (6 + k), 'leaderboardId': 'lb-%d' % k} for k in (1, 2)]}))
        if m == 'GameEngineService/GetContest': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'contest': {'id': bd.get('contestId')}}))
        if m == 'LeaderboardService/GetSubjectRank': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'found': True, 'entry': {'rank': 40 + int(bd['leaderboardId'][-1]), 'score': 200, 'tiebreakerScore': 1}}))
        # (17 dez) empates: a 1.ª página (100 linhas) é de outras contas com os mesmos pontos; a conta vem na 2.ª
        if m == 'GameEngineService/GetContestStandings' and bd.get('cursor'):
            if bd.get('cursor') != 'p2': return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'rows': [{'score': 200, 'flowAddress': 'outra%d' % k, 'lineup': []} for k in range(100)], 'hasMore': True, 'nextCursor': 'p2'}))
            return r.fulfill(status=200, content_type='application/json', headers=H, body=json.dumps({'rows': [{'score': 200, 'flowAddress': A_, 'lineup': [{'slotIndex': k, 'playerId': str(900 + k)} for k in range(5)]}], 'hasMore': False}))
        if m in ('GameEngineService/GetGameBoxScores', 'GameEngineService/GetPlayerSlots', 'GameEngineService/GetContestStandings'): return r.fulfill(status=200, content_type='application/json', headers=H, body='{}')
        return r.fulfill(status=404, headers=H, body='{}')
    pg = b.new_page(); pg.on('pageerror', lambda e: errors.append('PAGEERROR ' + str(e)))
    pg.clock.set_fixed_time('2026-12-11T12:00:00Z')
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg.route('https://site.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>site</html>'))
    pg.route('https://api.production.atlas.dapperlabs.com/**', rapi6)
    rjob = {'do': ['hold'], 'back': 'https://site.test/', 'accs': [{'a': A_, 'uid': 'u-eu', 'acc': 'main'}], 'hOld': {'id': 'run-fb-historic-2026-11-16-v2', 'name': 'HISTORIC - RUN 3 - 2026-27 SEASON'}}
    pg.goto('https://nbatopshot.com/fastbreak?league=nba#fbsync=' + base64.urlsafe_b64encode(json.dumps(rjob).encode()).decode().rstrip('='))
    pg.evaluate((docs / 'fb-lugares.js').read_text())
    pg.wait_for_url('https://site.test/**', timeout=30000)
    rb6 = json.loads(base64.urlsafe_b64decode(pg.url.split('fbranks=')[1] + '=='))
    pg.close()
    ho6 = rb6.get('histOld') or {}; rk6 = [((d_.get('mine') or {}).get(A_) or {}).get('rank') for d_ in ho6.get('days') or []]
    lu6 = [((d_.get('mine') or {}).get(A_) or {}).get('lu') for d_ in ho6.get('days') or []]
    print('T6 lineup com empates (2.ª página):', lu6, '· ok' if lu6 and all(l_ == ['900', '901', '902', '903', '904'] for l_ in lu6) else '· ERRO')
    print('T6 run do Historic que acabou:', (ho6.get('run') or {}).get('name'), rk6, rb6.get('histErr') or '', '· ok' if (ho6.get('run') or {}).get('id') == 'run-fb-historic-2026-11-16-v2' and rk6 == [41, 42] and not rb6.get('hist') and not any(m_ == 'GameEngineService/ListActiveRuns' for m_, _ in t6) else '· ERRO')
    # O: Jornada → modo Historic (dados lidos no Top Shot): equipa sugerida, tirar, procurar, carta, outro dia
    HISTJ = (root / 'test' / 'fixtures' / 'historic.json').read_text()
    dbo = seeded(); To = dbo['tables']; To['runs'][0]['fictitious'] = False
    To['members'].append({'user_id': 'u-eu', 'role': 'admin'}); To['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'smurfs': [{'id': 's1', 'topshot_username': 'terose'}]})
    # (17 dez) o Topxota já não usa a app: fora da rotação do Historic (o grupo continua «de 3»)
    To['members'].append({'user_id': 'u-tx', 'role': 'member'}); To['profiles'].append({'user_id': 'u-tx', 'display_name': 'Tx', 'topshot_username': 'Topxota'})
    To['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    To['chain_results'] = []; To['injuries'] = []
    pg = new_page(b, dbo)
    pg.add_init_script("try { localStorage.setItem('fb-hist', " + json.dumps(HISTJ) + "); localStorage.setItem('fb-jmode', 'classic'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # cabeçalho: sem escolha, o registo da conta com mais vitórias; ao escolher outra conta, o dessa
    h0 = pg.locator('#runMeta').inner_text().replace('\n', ' ')
    pg.locator('#tab-hoje button.acc-chip[data-acc="s1"]').first.click(); pg.wait_for_timeout(500)
    print('O cabeçalho segue a conta:', h0, '→', pg.locator('#runMeta').inner_text().replace('\n', ' '))
    pg.click('#t-grupo'); pg.wait_for_timeout(500); hg = pg.locator('#runMeta').inner_text().replace('\n', ' '); pg.click('#t-hoje'); pg.wait_for_timeout(500)
    print('O noutras abas, a melhor conta:', hg, '· ok' if hg == h0 else '· ERRO')
    pg.locator('#tab-hoje button.acc-chip[data-acc="main"]').first.click(); pg.wait_for_timeout(300)
    pg.select_option('#jmode', 'historic'); pg.wait_for_timeout(800)
    print('O historic:', ' · '.join(pg.locator('#tab-hoje .h-hero .nm').all_inner_texts()), '|', pg.locator('#tab-hoje .h-hero .gb').inner_text().replace('\n', ' '), '| dias:', pg.locator('#tab-hoje .day-strip .ds:not([disabled])').count(), 'de', pg.locator('#tab-hoje .day-strip .ds').count())
    pg.screenshot(path=str(shots / 'historic.png'), full_page=True)
    hp_ = pg.locator('#tab-hoje .h-hero .h-port').inner_text()
    print('O smurf e o grupo (uma equipa por conta):', pg.locator('#tab-hoje .h-accs').inner_text().replace('\n', ' '), '|', hp_, '· ok' if re.search(r'Equipa n\.º \d de 3 do grupo · alguém nos prémios: \d+%', hp_) else '· ERRO')
    t1 = pg.locator('#tab-hoje .h-hero .nm').all_inner_texts(); pg.click('#tab-hoje button[data-action="h-acc"] >> nth=1'); pg.wait_for_timeout(400)
    t2 = pg.locator('#tab-hoje .h-hero .nm').all_inner_texts(); pg.click('#tab-hoje button[data-action="h-acc"] >> nth=0'); pg.wait_for_timeout(400)
    print('O equipas diferentes:', len(set(t2) - set(t1)), 'lendas mudam', '· ok' if t2 and set(t2) != set(t1) else '· ERRO')
    pg.click('#tab-hoje .h-tabs button[data-v="lendas"]'); pg.wait_for_timeout(500)
    first = pg.locator('#tab-hoje .h-hero .nm').first.inner_text()
    pg.locator('#tab-hoje .h-hero button[data-action="h-card"]').first.click(); pg.wait_for_timeout(300)
    pg.click('#sheetPanel button[data-action="h-ban"]'); pg.wait_for_timeout(600)
    print('O tirar', first + ':', first not in pg.locator('#tab-hoje .h-hero .nm').all_inner_texts(), '· fora do dia:', pg.locator('#hList .h-ban .nm').all_inner_texts())
    pg.fill('#hSearch', 'drex'); pg.wait_for_timeout(300)
    print('O procurar drex:', pg.locator('#hList li[data-n]:visible .nm').all_inner_texts())
    pg.fill('#hSearch', ''); go_run(pg); pg.wait_for_timeout(400); pg.click('#t-hoje'); pg.wait_for_timeout(800)
    print('O modo fica guardado:', pg.locator('#jmode').input_value(), store(pg, 'localStorage.getItem("fb-jmode")'), '· tirado continua:', first not in pg.locator('#tab-hoje .h-hero .nm').all_inner_texts())
    pg.click('#tab-hoje button[data-action="h-reset"]'); pg.wait_for_timeout(500)
    pg.locator('#tab-hoje button[data-action="h-day"][data-id$="-d11"]').click(); pg.wait_for_timeout(800)
    print('O dia 11:', pg.locator('#tab-hoje .h-hero .eyebrow').inner_text(), '·', len(pg.locator('#tab-hoje .h-hero .nm').all_inner_texts()), 'lendas na equipa')
    print('O arquivo:', pg.locator('#tab-hoje .h-src').first.inner_text()[:160], '· linha curta:', pg.locator('#tab-hoje .h-hero .h-odds').inner_text())
    pg.click('#tab-hoje button[data-action="h-day"][data-id$="-d9"]'); pg.wait_for_timeout(600)
    print('O dia que acabou:', pg.locator('#tab-hoje .h-hero .hero-top').inner_text().replace('\n', ' '), '·', pg.locator('#tab-hoje .card h2').all_inner_texts())
    pg.select_option('#jmode', 'pro'); pg.wait_for_timeout(1200)
    print('O pro:', pg.locator('#runMeta').inner_text(), '·', pg.locator('#tab-hoje .card h2').all_inner_texts(), '· dias:', pg.locator('#tab-hoje .day-strip .ds').all_inner_texts())
    pg.select_option('#jmode', 'classic'); pg.wait_for_timeout(800)
    print('O volta ao Classic:', pg.locator('#tab-hoje .day-strip [data-action="hd"]').count() > 0)
    pg.close()
    # O3: desconto de colecionador por conta, pela carteira (cartas de lendas): Drexler Ultimate só na terose (−20%)
    colH = {'sets': {'Legends of the Paint': {'tier': 'Ultimate'}}, 'items': {}, 'players': {}, 'lg': {'clyde drexler': {'n': 'Clyde Drexler', 'c': {'s1': ['Legends of the Paint']}}}}
    dbo3 = seeded(); To3 = dbo3['tables']; To3['runs'][0]['fictitious'] = False
    To3['members'].append({'user_id': 'u-eu', 'role': 'admin'}); To3['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'smurfs': [{'id': 's1', 'topshot_username': 'terose'}], 'collection': colH})
    To3['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    To3['chain_results'] = []; To3['injuries'] = []
    pg = new_page(b, dbo3)
    # o leitor (com a carta) já recebe os RP com desconto: Drexler 87 → 70 no dia 10; o site não pode descontar outra vez
    H3 = json.loads(HISTJ)
    for d_ in H3['days']:
        if d_['id'].endswith('-d10'):
            for p_ in d_['players']:
                if p_[1] == 'Clyde Drexler': p_[3] = 70; p_[4] = 1
    # cartas marcadas à mão já não contam (só as da carteira de cada conta): uma marca antiga guardada fica sem efeito
    d10 = [d_ for d_ in H3['days'] if d_['id'].endswith('-d10')][0]; mk3 = [p_ for p_ in d10['players'] if p_[1] != 'Clyde Drexler'][0]
    pg.add_init_script("try { localStorage.setItem('fb-hist', " + json.dumps(json.dumps(H3)) + "); localStorage.setItem('fb-jmode', 'historic'); localStorage.setItem('fb-hdisc', " + json.dumps(json.dumps({mk3[0]: 10})) + "); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # o desconto vê-se na equipa sugerida de cada conta (e no separador «Lendas», mais abaixo)
    dxl = lambda: pg.locator('#tab-hoje .h-hero li').filter(has_text='Drexler')
    dx0 = dxl().first.locator('.ps').first.inner_text() if dxl().count() else ''; tm0 = pg.locator('#tab-hoje .h-hero .nm').all_inner_texts()
    pg.click('#tab-hoje button[data-action="h-acc"] >> nth=1'); pg.wait_for_timeout(600)
    dx1 = dxl().first.locator('.ps').first.inner_text() if dxl().count() else ''; tm1 = pg.locator('#tab-hoje .h-hero .nm').all_inner_texts()
    print('O3 desconto por conta:', dx0, '|', dx1, '|', tm1, '· ok' if (not dx0 or ('87 RP' in dx0 and '−' not in dx0)) and '70 RP −20%' in dx1 else '· ERRO')
    # entre as minhas contas, as equipas mudam pelo menos 3 lendas (25 nov)
    print('O3 as minhas contas mudam ≥3 lendas:', len(set(tm1) - set(tm0)), '· ok' if len(tm0) == 5 and len(tm1) == 5 and len(set(tm1) - set(tm0)) >= 3 else '· ERRO')
    pg.click('#tab-hoje button[data-action="h-acc"] >> nth=0'); pg.wait_for_timeout(600)  # volta à principal
    pg.click('#tab-hoje .h-tabs button[data-v="lendas"]'); pg.wait_for_timeout(500)
    dx0 = pg.locator('#hList li[data-n^="clyde drexler"] .ps').first.inner_text()
    pg.click('#tab-hoje button[data-action="h-acc"] >> nth=1'); pg.wait_for_timeout(600)
    dx1 = pg.locator('#hList li[data-n^="clyde drexler"] .ps').first.inner_text(); tm1 = pg.locator('#tab-hoje .h-hero .nm').all_inner_texts()
    print('O3 desconto por conta:', dx0, '|', dx1, '|', tm1, '· ok' if '87 RP' in dx0 and '−' not in dx0 and '70 RP −20%' in dx1 else '· ERRO')
    nm3 = re.sub(r'[^a-z ]', '', mk3[1].lower())
    mk1 = pg.locator('#hList li[data-n^="' + nm3 + '"] .ps').first.inner_text() if pg.locator('#hList li[data-n^="' + nm3 + '"]').count() else '?'
    pg.click('#tab-hoje button[data-action="h-acc"] >> nth=0'); pg.wait_for_timeout(600)
    mk0 = pg.locator('#hList li[data-n^="' + nm3 + '"] .ps').first.inner_text() if pg.locator('#hList li[data-n^="' + nm3 + '"]').count() else '?'
    print('O3 cartas à mão já não contam:', mk3[1], mk0, '|', mk1, '· ok' if '−10%' not in mk0 and '−10%' not in mk1 and mk0 != '?' and mk1 != '?' else '· ERRO')
    pg.locator('#hList li[data-n^="clyde drexler"]').first.click(); pg.wait_for_timeout(500)
    shx = pg.locator('#sheetPanel').inner_text()
    print('O3 ficha sem marcar à mão:', shx[:160].replace('\n', ' | '), '· ok' if pg.locator('#sheetPanel [data-action="h-disc"]').count() == 0 and 'Na carteira' in shx else '· ERRO')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.close()
    # O3b: ao ler a carteira, o custo de cada lenda em cada conta (a principal tem Michael Jordan; a smurf não)
    H3b = json.loads(HISTJ); jn = None
    for d_ in H3b['days']:
        for p_ in d_.get('players', []) + d_.get('lines', []):
            if jn is None and p_[1] != 'Clyde Drexler': jn = p_[1]
            if p_[1] == jn: p_[1] = 'Michael Jordan'
    dbo3b = seeded(); To3b = dbo3b['tables']; To3b['runs'][0]['fictitious'] = False
    To3b['members'].append({'user_id': 'u-eu', 'role': 'admin'}); To3b['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa', 'smurfs': [{'id': 's1', 'topshot_username': 'terose', 'flow_address': '0x0000000000000a01'}]})
    To3b['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    To3b['chain_results'] = []; To3b['injuries'] = []
    pg = new_page(b, dbo3b)
    pg.add_init_script("try { localStorage.setItem('fb-hist', " + json.dumps(json.dumps(H3b)) + "); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-plantel'); pg.wait_for_timeout(600)
    pg.click('#tab-plantel button[data-action="sub"][data-sub="colecao"]'); pg.wait_for_timeout(300)
    pg.click('#plSub button[data-action="wallet-sheet"]'); pg.wait_for_timeout(3500)
    # (2 dez) já não há a lista do custo de cada lenda (o João não a queria): só a contagem, na folha e no resumo
    lgc = pg.locator('#sheetPanel .note').filter(has_text='Lendas do Historic: custo')
    hd3b = pg.locator('#sheetPanel .small.muted').first.inner_text()
    print('O3b lendas ao ler a carteira:', hd3b[:160], '· ok' if lgc.count() == 0 and 'lenda' in hd3b else '· ERRO')
    pg.click('#sheetPanel button[data-action="wallet-apply"]'); pg.wait_for_timeout(1500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    lgl = pg.locator('#plSub .tier-legend .tl-lg')
    print('O3b lendas no resumo da coleção:', lgl.inner_text() if lgl.count() else '', '· ok' if lgl.count() and 'Lendas Historic' in lgl.inner_text() else '· ERRO')
    # (10 dez) as lendas também aparecem na lista: no filtro «Lendas do Historic» e ao procurar pelo nome
    pg.select_option('#colShowSel', 'lg'); pg.wait_for_timeout(300)
    lr3 = [' '.join(t.split()) for t in pg.locator('#colList li').all_inner_texts()]
    pg.select_option('#colShowSel', ''); pg.fill('#colSearch', 'jordan'); pg.wait_for_timeout(500)
    ls3 = [' '.join(t.split()) for t in pg.locator('#colList li').all_inner_texts()]
    print('O3b lendas na lista:', lr3[:3], '| procurar:', ls3[:2], '· ok' if lr3 and all('Lenda do Historic' in t and 'desconto' in t for t in lr3) and len(ls3) == 1 and 'Michael Jordan' in ls3[0] and 'Lenda do Historic' in ls3[0] else '· ERRO')
    if os.environ.get('FB_SHOTS_COL'):
        pg.fill('#colSearch', ''); pg.select_option('#colShowSel', 'lg'); pg.wait_for_timeout(400)
        for th in ['light', 'dark']:
            pg.emulate_media(color_scheme=th); pg.wait_for_timeout(300)
            c_ = pg.locator('#plSub .card:has(#colList)'); c_.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            c_.screenshot(path=os.environ['FB_SHOTS_COL'] + '/lendas-' + th + '.png')
        pg.emulate_media(color_scheme='light')
    pg.close()
    # C2: compras contam com o dia de hoje (antes dos jogos o lineup de hoje guardado não prende quem se compra agora)
    dbc = seeded(); Tc = dbc['tables']; Tc['runs'][0]['fictitious'] = False
    Tc['members'].append({'user_id': 'u-eu', 'role': 'member'})
    Tc['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    Tc['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 1, 'status': 'ok'} for pid in list(roster['players'])[:14]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    Tc['chain_results'] = []; Tc['injuries'] = []
    pg = new_page(b, dbc)
    pg.clock.set_fixed_time('2026-10-29T15:00:00Z')  # dia 10 de 11, antes dos jogos
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    hc = store(pg, '(__FAKE_DB.tables.user_runs[0].plan.hold || {}).ids || []')
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300)
    pg.click('#plSub button[data-action="buy-run"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=180000)
    br = [x.replace('\n', ' ') for x in pg.locator('#buyOut .buy-row').all_inner_texts()]
    print('C2 compras contam com hoje (lineup guardado: %s):' % hc, [x[:80] for x in br[:4]], '· ok' if any('dia 10' in x for x in br) else '· ERRO')
    pg.close()
    # C3: com smurf no fim da run (0 vitórias, 2 dias por jogar), as compras não falam de prémios que já não dão
    # (o motor baixa os patamares para haver um alvo; esses não são prémios a sério) nem trocam os de uma conta pelos da outra
    dbc3 = seeded(); Tc3 = dbc3['tables']; Tc3['runs'][0]['fictitious'] = False
    Tc3['members'].append({'user_id': 'u-eu', 'role': 'member'})
    Tc3['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'smurfs': [{'id': 's1', 'topshot_username': 'joao_smurf'}]})
    Tc3['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 1, 'status': 'ok'} for pid in list(roster['players'])[:14]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    Tc3['chain_results'] = []; Tc3['injuries'] = []
    pg = new_page(b, dbc3)
    pg.clock.set_fixed_time('2026-10-29T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300)
    pg.click('#plSub button[data-action="buy-run"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=180000); pg.wait_for_timeout(500)
    br3 = [x.replace('\n', ' ') for x in pg.locator('#buyOut .buy-row').all_inner_texts()]
    import re as _re
    big = [x[:70] for x in br3 if any(int(w) > 2 for w in _re.findall(r'(\d+) vitórias', x))]
    print('C3 prémios que já não dão:', len(br3), 'compras ·', big[:3], '· ok' if br3 and not big else '· ERRO')
    pg.close()
    # O2: Grupo → Classificação → Historic: o lugar de cada conta em cada dia, com prémio
    HO = json.loads(HISTJ); AE, AS, AR = 'e7fb03955ade55fa', '1111aaaa2222bbbb', '5555eeee6666ffff'
    for k_, d_ in enumerate(HO['days']):
        if not d_.get('lines'): continue
        lg = [str(l[0]) for l in d_['lines'][:5]]
        d_['mine'] = {AE: {'rank': 3 if k_ == 0 else 120, 'score': 250.5, 'lu': lg}, AR: {'rank': 30, 'score': 241, 'lu': lg[::-1]}}
        d_['no'] = [AS]
    dbo2 = seeded(); To2 = dbo2['tables']; To2['runs'][0]['fictitious'] = False
    To2['members'].append({'user_id': 'u-eu', 'role': 'admin'})
    To2['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0x' + AE, 'smurfs': [{'id': 's1', 'topshot_username': 'terose', 'flow_address': '0x' + AS}]})
    [x.update({'flow_address': '0x' + AR}) for x in To2['profiles'] if x['user_id'] == 'u-amigo']
    To2['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    To2['chain_results'] = []; To2['injuries'] = []
    # (10 dez) quem seguiu a sugestão: o Rui jogou as 5 que a app lhe sugeriu, eu 4 de 5 (sugestões guardadas no resumo)
    dq = [d_ for d_ in HO['days'] if d_.get('lines')][0]; lq = [str(l[0]) for l in dq['lines'][:6]]
    To2['summaries'] = [s_ for s_ in To2['summaries'] if s_['user_id'] != 'u-amigo'] + [{'user_id': 'u-amigo', 'run_id': 'run-1', 'wins': 1, 'losses': 0, 'updated_at': '2026-10-29T10:00:00Z', 'share': {'hsug': {dq['id']: {'main': lq[:5][::-1]}}}}]
    HSG = {dq['id']: {'at': '2026-10-21T10:00:00Z', 't': [lq[:4] + [lq[5]], lq[1:6]], 'a': ['main', 's1'], 'mean': 230}}
    pg = new_page(b, dbo2)
    pg.add_init_script("try { localStorage.setItem('fb-hist', " + json.dumps(json.dumps(HO)) + "); localStorage.setItem('fb-jmode', 'historic'); localStorage.setItem('fb-hsug', " + json.dumps(json.dumps(HSG)) + "); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(1000)
    hr = pg.locator('#tab-grupo .gc tbody tr:not(.tot) td.who2 b').all_inner_texts()
    c1 = pg.locator('#tab-grupo .gc tbody tr.me td.c').first.inner_text().replace('\n', ' ')
    print('O2 classificação do Historic:', hr, '· dia 1:', c1, '· ok' if hr == ['João', 'Rui'] and c1 == '3.º +$20' else '· ERRO')
    pg.click('#tab-grupo button[data-action="gc-mode"][data-v="classic"]'); pg.wait_for_timeout(500)
    print('O2 volta ao Classic:', pg.locator('#tab-grupo .card h2').first.inner_text().strip())
    pg.click('#t-hoje'); pg.wait_for_timeout(800)
    pg.click('#tab-hoje .day-strip button[data-action="h-day"][data-id="' + dq['id'] + '"]'); pg.wait_for_timeout(800)
    # (17 dez) o cartão «Quem seguiu a sugestão» saiu (o João pediu); as sugestões continuam a ser guardadas
    print('O2 sem «Quem seguiu»:', pg.locator('#tab-hoje .h-follow').count(), '· ok' if pg.locator('#tab-hoje .h-follow').count() == 0 else '· ERRO')
    pg.close()
    # O4: Classificação por runs: com a Run 2 a decorrer, o botão da Run 1 mostra o lugar final de cada conta e o
    # dinheiro ganho (prémio da run + prémios dos dias); no Historic, os dias da Run 1
    import datetime as _dt
    dbg = seeded(); Tg = dbg['tables']; Tg['runs'][0]['fictitious'] = False; Tg['runs'][0]['active'] = False
    sh = lambda d: (_dt.date.fromisoformat(d) + _dt.timedelta(days=14)).isoformat()
    Tg['runs'].append(dict(Tg['runs'][0], id='run-2', name='Run 2 · Classic', start_date=sh(Tg['runs'][0]['start_date']), end_date=sh(Tg['runs'][0]['end_date']), active=True, chain_run_id=None))
    Tg['run_days'] += [dict(d, run_id='run-2', date=sh(d['date']), games=[gm[:2] + [sh(gm[2][:10]) + gm[2][10:]] + gm[3:] for gm in d['games']]) for d in Tg['run_days'] if d['run_id'] == 'run-1']
    Tg['members'].append({'user_id': 'u-eu', 'role': 'admin'})
    Tg['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0x' + AE, 'smurfs': [{'id': 's1', 'topshot_username': 'terose', 'flow_address': '0x' + AS}]})
    [x.update({'flow_address': '0x' + AR}) for x in Tg['profiles'] if x['user_id'] == 'u-amigo']
    ros = {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}
    Tg['user_runs'] = [{'user_id': 'u-eu', 'run_id': r_, 'roster': ros, 'plan': {}, 'updated_at': '2026-11-03T10:00:00Z'} for r_ in ('run-1', 'run-2')]
    Tg['chain_results'] = []; Tg['injuries'] = []
    d0, d1_ = run['days'][0]['date'], run['days'][1]['date']
    rk1 = {'v': 1, 'at': '2026-11-01T10:00:00Z', 'run': {'id': 'run-nba-classic-2026-10-20'}, 'total': 3000, 'bands': [[1, 1, 200000, ''], [6, 10, 10000, ''], [11, 30, 5000, '']], 'cut': {},
           'accs': [{'a': AE, 'found': True, 'rank': 8, 'wins': 11}, {'a': AS, 'found': True, 'rank': 40, 'wins': 9}, {'a': AR, 'found': True, 'rank': 25, 'wins': 10}],
           'days': [{'id': 'c0', 'date': d0, 'final': True, 'accs': {AE: {'rank': 3, 'won': True, 'lu': [['1', 'shai gilgeous alexander']]}, AR: {'rank': 60, 'won': True}}}, {'id': 'c1', 'date': d1_, 'final': True, 'accs': {AS: {'rank': 9, 'won': True}}},
                    # (28 dez) um dia cujo concurso veio com a data de outro (como o 13.º da Run 5): acerta-se pela hora de fecho
                    {'id': 'c2', 'date': d0, 'locks': run['days'][2]['date'] + 'T23:30:00Z', 'final': True, 'accs': {AE: {'rank': 777, 'won': False}}}]}
    Tg['summaries'] = [s_ for s_ in Tg['summaries'] if s_['run_id'] != 'run-1'] + [{'user_id': 'u-eu', 'run_id': 'run-1', 'wins': 11, 'losses': 2, 'share': {'ranks': rk1, 'hist': HO}}]
    pg = new_page(b, dbg)
    pg.clock.set_fixed_time('2026-11-04T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(800)
    # sem escolha: a Run 2 ainda não tem lugares, por isso abre na Run 1 (com os dias todos, como a da run atual)
    runs4 = pg.locator('#gcRunSel option').all_inner_texts(); on4 = pg.locator('#gcRunSel').input_value()
    heads4 = pg.locator('#tab-grupo .gc thead th').all_inner_texts()
    rows4 = [' '.join(t.split()) for t in pg.locator('#tab-grupo .gc tbody tr').all_inner_texts()]
    pg.screenshot(path=str(shots / 'classif-run1.png'), full_page=True)
    pg.click('#tab-grupo .gc-day[data-date="' + d0 + '"]'); pg.wait_for_timeout(500)
    lus4 = pg.locator('#sheet h3').inner_text() if pg.locator('#sheet').is_visible() else ''
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#tab-grupo button[data-action="gc-mode"][data-v="historic"]'); pg.wait_for_timeout(800)
    h4 = pg.locator('#tab-grupo .gc tbody tr:not(.tot) td.who2 b').all_inner_texts()
    pg.emulate_media(color_scheme='dark'); pg.click('#tab-grupo button[data-action="gc-mode"][data-v="classic"]'); pg.wait_for_timeout(500)
    pg.screenshot(path=str(shots / 'classif-run1-escuro.png'), full_page=True)
    pg.select_option('#gcRunSel', 'run-2'); pg.wait_for_timeout(600)
    cur4 = pg.locator('#tab-grupo .card .small.muted').first.inner_text()
    print('O4 dia com a data de outro numa run terminada:', heads4[2:5], '· ok' if 'Dia 3' in ' '.join(heads4) and any('777.º' in r_ for r_ in rows4) else '· ERRO')
    print('O4 classificação por runs:', runs4, on4, '|', heads4[:4], '|', rows4[:1], rows4[-1:], '| lineups:', lus4, '| Historic:', h4, '| Run 2:', cur4[:40],
          '· ok' if runs4 == ['Run 2 · atual', 'Run 1'] and on4 == 'run-1' and heads4[:4] == ['Conta', 'Run', 'Dia 1 ›', 'Dia 2'] and rows4[0].startswith('João tu 8.º · 11 ✓ · $100 3.º +$50') and rows4[-1].endswith('$212') and lus4 == 'Lineups do dia 1' and h4 == ['João', 'Rui'] and ('Run 2' in cur4 or 'ainda não lidos' in cur4) else '· ERRO')
    pg.close()
    # O4c (3 dez, faltava a Run 3 do Historic): os resumos da Run 1 do Classic já trazem o Historic seguinte (publicados
    # depois de ele começar) e o da Run 1 está nos resumos da run atual: a Run 1 mostra o Historic que se jogou nesses dias
    dbq = json.loads(json.dumps(dbg)); Tq = dbq['tables']
    # (11 dez) e a run do Historic antes dessa, guardada à parte no resumo (histPrev) quando o Historic mudou de run
    HP = json.loads(json.dumps(HO)); HP['run'] = {'id': 'run-fb-historic-2026-10-06', 'name': 'HISTORIC - RUN 0 - 2026-27 SEASON'}; HP['at'] = '2026-10-19T09:00:00Z'
    for d_ in HP['days']:
        d_['id'] = d_['id'].replace('10-20', '10-06'); d_['locks'] = (_dt.datetime.fromisoformat(d_['locks'].replace('Z', '+00:00')) - _dt.timedelta(days=14)).isoformat().replace('+00:00', 'Z'); d_.pop('players', None); d_.pop('lines', None)
    HN = json.loads(json.dumps(HO)); HN['run'] = {'id': 'run-fb-historic-2026-11-02', 'name': 'HISTORIC - RUN 2 - 2026-27 SEASON'}; HN['at'] = '2026-11-04T09:00:00Z'
    for d_ in HN['days']:
        d_['id'] = d_['id'].replace('10-20', '11-02'); d_['locks'] = (_dt.datetime.fromisoformat(d_['locks'].replace('Z', '+00:00')) + _dt.timedelta(days=14)).isoformat().replace('+00:00', 'Z')
        if d_.get('mine'): d_['mine'] = {AE: {'rank': 77, 'score': 200, 'lu': []}}
    Tq['summaries'] = [s_ for s_ in Tq['summaries'] if s_['run_id'] != 'run-1'] + [{'user_id': 'u-eu', 'run_id': 'run-1', 'wins': 11, 'losses': 2, 'share': {'ranks': rk1, 'hist': HN}},
        {'user_id': 'u-amigo', 'run_id': 'run-2', 'wins': 1, 'losses': 0, 'share': {'hist': HO, 'histPrev': HP}}]
    pg = new_page(b, dbq); pg.clock.set_fixed_time('2026-11-04T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(800)
    # (11 dez) no Historic escolhe-se a run do Historic (não a do Classic): a atual (Run 2) e a que acabou (Run 1)
    pg.click('#tab-grupo button[data-action="gc-mode"][data-v="historic"]'); pg.wait_for_timeout(1200)
    hr4 = pg.locator('#gcHRunSel option').all_inner_texts(); cr4 = pg.locator('#tab-grupo .gc tbody tr.me td.c').first.inner_text().replace('\n', ' ') if pg.locator('#tab-grupo .gc tbody tr.me td.c').count() else ''
    pg.select_option('#gcHRunSel', HO['run']['id']); pg.wait_for_timeout(600)
    h4c = pg.locator('#tab-grupo .gc tbody tr:not(.tot) td.who2 b').all_inner_texts()
    c4c = pg.locator('#tab-grupo .gc tbody tr.me td.c').first.inner_text().replace('\n', ' ') if pg.locator('#tab-grupo .gc tbody tr.me td.c').count() else ''
    print('O4c runs do Historic:', hr4, cr4, '|', h4c, c4c, '· ok' if hr4 == ['Run 2 · atual', 'Run 1', 'Run 0'] and cr4.startswith('77.º') and h4c == ['João', 'Rui'] and c4c.startswith('3.º') else '· ERRO')
    pg.click('#tab-grupo button[data-action="gc-mode"][data-v="classic"]'); pg.wait_for_timeout(300)
    pg.close()
    # O4d (11 dez): a Run 3 do Historic (do arquivo) sem lugares do grupo: o admin tem «Ler a Run 3 no Top Shot»; o leitor
    # traz os lugares dela (histOld) e a tabela aparece (e fica no resumo, em histRuns)
    pg = new_page(b, dbq); pg.clock.set_fixed_time('2026-12-11T12:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(800)
    pg.click('#tab-grupo button[data-action="gc-mode"][data-v="historic"]'); pg.wait_for_timeout(1500)
    hr4d = pg.locator('#gcHRunSel option').all_inner_texts()
    pg.select_option('#gcHRunSel', 'run-fb-historic-2026-11-16-v2'); pg.wait_for_timeout(600)
    bt4d = pg.locator('#tab-grupo button[data-action="ranks-go"][data-do="hold"]'); nb4d = bt4d.count(); bl4d = bt4d.first.inner_text() if nb4d else ''
    A3 = json.load(open(docs / 'data' / 'historic' / 'run-fb-historic-2026-11-16-v2.json'))
    HO3 = {'v': 1, 'at': '2026-12-11T11:00:00Z', 'run': A3['run'], 'days': [{'id': d_['id'], 'locks': d_['locks'], 'bands': d_.get('bands'), 'entries': d_.get('entries'), 'mine': {AE: {'rank': 41 + k, 'score': 200}}} for k, d_ in enumerate(A3['days'][:3])]}
    back4d = {'v': 1, 'sv': 33, 'do': ['hold'], 'at': '2026-12-11T12:00:00Z', 'accs': [], 'histOld': HO3}
    pg.goto('about:blank'); pg.goto('https://site.test/#fbranks=' + base64.urlsafe_b64encode(json.dumps(back4d).encode()).decode().rstrip('=')); pg.wait_for_timeout(800)
    if pg.locator('#auEmail').is_visible(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(600)
    if pg.locator('#tab-grupo button[data-action="gc-mode"][data-v="historic"]').count(): pg.click('#tab-grupo button[data-action="gc-mode"][data-v="historic"]'); pg.wait_for_timeout(1500)
    pg.select_option('#gcHRunSel', 'run-fb-historic-2026-11-16-v2'); pg.wait_for_timeout(600)
    c4d = pg.locator('#tab-grupo .gc tbody tr.me td.c').first.inner_text().replace('\n', ' ') if pg.locator('#tab-grupo .gc tbody tr.me td.c').count() else ''
    pg.wait_for_timeout(2500); hs4d = store(pg, 'JSON.stringify(Object.keys((__FAKE_DB.tables.summaries.find(s => s.user_id === "u-eu" && s.run_id === "run-2") || {share: {}}).share.histRuns || {}))')
    print('O4d ler a Run 3 do Historic:', hr4d, '|', bl4d, '|', c4d, hs4d, '· ok' if hr4d[:3] == ['Run 4 · nova', 'Run 3 · nova', 'Run 2 · atual'] and bl4d == 'Ler a Run 3 no Top Shot' and c4d.startswith('41.º') and 'run-fb-historic-2026-11-16-v2' in (hs4d or '') else '· ERRO')
    pg.close()
    # O4b: a run acabou e a leitura nova já não traz os prémios da run (o Top Shot deixa de os mostrar): ficam os da
    # leitura anterior (aqui, a de outro membro do grupo)
    dbp = json.loads(json.dumps(dbg)); Tp = dbp['tables']
    rk_new = json.loads(json.dumps(rk1)); rk_new['at'] = '2026-11-03T10:00:00Z'; rk_new['bands'] = []; rk_new['qual'] = None
    Tp['summaries'] = [s_ for s_ in Tp['summaries'] if s_['run_id'] != 'run-1'] + [{'user_id': 'u-eu', 'run_id': 'run-1', 'wins': 11, 'losses': 2, 'share': {'ranks': rk_new, 'hist': HO}}, {'user_id': 'u-amigo', 'run_id': 'run-1', 'wins': 10, 'losses': 3, 'share': {'ranks': rk1}}]
    pg = new_page(b, dbp)
    pg.clock.set_fixed_time('2026-11-04T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(800)
    rows4b = [' '.join(t.split()) for t in pg.locator('#tab-grupo .gc tbody tr').all_inner_texts()]
    print('O4b prémios da run depois de acabar:', rows4b[:1], '· ok' if rows4b and rows4b[0].startswith('João tu 8.º · 11 ✓ · $100') else '· ERRO')
    # telemóvel: só a coluna das contas fica fixa e leva o lugar na run (a coluna da run some)
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(300)
    lx = "(() => { const td = document.querySelector('#tab-grupo .gc tbody tr td.who2'); return td.getBoundingClientRect().left; })()"
    x0 = pg.evaluate(lx); pg.evaluate("document.querySelector('#tab-grupo .gc-wrap').scrollLeft = 400"); pg.wait_for_timeout(300); x1 = pg.evaluate(lx)
    rrv = pg.evaluate("getComputedStyle(document.querySelector('#tab-grupo .gc tbody tr td.rr')).display")
    pg.locator('#tab-grupo .gc-wrap').screenshot(path=str(shots / 'classif-run-fixa.png'))
    print('O4b telemóvel: conta fixa ao deslizar, sem coluna da run:', round(x0), '→', round(x1), rrv, '· ok' if abs(x0 - x1) < 2 and rrv == 'none' else '· ERRO')
    # ecrã largo: as colunas da conta e da run ficam no sítio
    pg.set_viewport_size({'width': 800, 'height': 800}); pg.wait_for_timeout(300); pg.evaluate("document.querySelector('#tab-grupo .gc-wrap').scrollLeft = 0"); pg.wait_for_timeout(200)
    lr = "(() => { const td = document.querySelector('#tab-grupo .gc tbody tr td.rr'); return td.getBoundingClientRect().left; })()"
    x0 = pg.evaluate(lr); pg.evaluate("document.querySelector('#tab-grupo .gc-wrap').scrollLeft = 400"); pg.wait_for_timeout(300); x1 = pg.evaluate(lr)
    print('O4b coluna da run fixa ao deslizar (ecrã largo):', round(x0), '→', round(x1), '· ok' if abs(x0 - x1) < 2 and x0 > 100 else '· ERRO')
    # as frestas entre linhas das colunas fixas ficam tapadas (sem o verde dos dias por trás)
    sh4b = pg.evaluate("(() => { const c = getComputedStyle(document.querySelector('#tab-grupo .gc tbody tr td.rr'), '::before'); return c.top + ' ' + c.bottom + ' ' + c.backgroundColor })()")
    print('O4b frestas tapadas:', sh4b[:40], '· ok' if sh4b.startswith('-4px -4px') else '· ERRO')
    # no Historic a 2.ª coluna não é a da run: não fica fixa
    pg.click('#tab-grupo button[data-action="gc-mode"][data-v="historic"]'); pg.wait_for_timeout(600)
    hp = pg.evaluate("(() => { const t = document.querySelector('#tab-grupo .gc'); const c = t && t.querySelector('tbody tr td:nth-child(2)'); return [t ? t.className : '', c ? getComputedStyle(c).position : ''] })()")
    print('O4b Historic sem coluna fixa:', hp, '· ok' if hp[0] == 'gc' and hp[1] != 'sticky' else '· ERRO')
    pg.close()
    # O4c: ninguém guardou os prémios da run: ficam os da Classic de sempre (6.º–10.º = $100), sem pôr nada à mão
    dbq = json.loads(json.dumps(dbp)); rk_nb = json.loads(json.dumps(rk_new))
    dbq['tables']['summaries'] = [s_ for s_ in dbq['tables']['summaries'] if s_['run_id'] != 'run-1'] + [{'user_id': 'u-eu', 'run_id': 'run-1', 'wins': 11, 'losses': 2, 'share': {'ranks': rk_nb, 'hist': HO}}]
    pg = new_page(b, dbq)
    pg.clock.set_fixed_time('2026-11-04T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(800)
    btn4c = pg.locator('#tab-grupo button[data-action="run-bands"]').count()
    rows4c = [' '.join(t.split()) for t in pg.locator('#tab-grupo .gc tbody tr').all_inner_texts()]
    print('O4c prémios da run sem leitura:', btn4c, rows4c[:1], '· ok' if btn4c == 0 and rows4c and rows4c[0].startswith('João tu 8.º · 11 ✓ · $100') else '· ERRO')
    pg.close()
    # O5: run nova sem plantel: traz o da run anterior com os usos todos (os usos por run: os que sobraram + os gastos)
    dbc = json.loads(json.dumps(dbg)); Tc = dbc['tables']
    r1p = list(roster['players'])[:16]
    Tc['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 0 if k < 5 else 2, 'status': 'out' if k == 6 else 'ok', 'injIgnore': k == 7} for k, pid in enumerate(r1p)},
                        'plan': {'played': {run['days'][0]['date']: {'done': True, 'result': 'win', 'lineup': r1p[:5]}, run['days'][1]['date']: {'done': True, 'result': 'loss', 'lineup': r1p[:5]}}}, 'updated_at': '2026-11-01T10:00:00Z'}]
    pg = new_page(b, dbc)
    pg.clock.set_fixed_time('2026-11-04T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    t5 = pg.locator('#toast').inner_text()
    pg.wait_for_timeout(2500)
    ro5 = json.loads(store(pg, "(__FAKE_DB.tables.user_runs.find(u => u.run_id === 'run-2') || {}).roster || {}"))
    us5 = sorted(set((v['uses'], v['status'], 'injIgnore' in v) for v in ro5.values()))
    print('O5 plantel da run anterior:', len(ro5), us5, '|', t5, '· ok' if len(ro5) == 16 and us5 == [(2, 'ok', False)] and 'copiado' not in t5 else '· ERRO')
    pg.close()
    # O6: Admin → Run e prémios com a run nova lida no Top Shot: cria a Run 2 com os objetivos de cada dia e os
    # patamares de vitórias do Top Shot (5, 9, 12)
    dbn = seeded(); Tn = dbn['tables']; Tn['runs'][0]['fictitious'] = False
    Tn['members'].append({'user_id': 'u-eu', 'role': 'admin'}); Tn['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    Tn['user_runs'] = []; Tn['chain_results'] = []; Tn['injuries'] = []
    rr = {'id': 'run-nba-classic-2026-11-02', 'name': 'CLASSIC - RUN 2 - NBA 2026-27 SEASON', 'mode': 'RUN_MODE_CLASSIC', 'starts': '2026-11-02T12:00:00Z', 'ends': '2026-11-16T04:59:00Z', 'bands': [[1, 1, 50000, '']], 'qual': 50,
          'miles': [[5, '1 Around The World Pack'], [9, '1 Heroes & Rookies Pack'], [12, '1 The National 2026: Weekend Exclusive Pack']],
          'days': [{'id': 'contest-run-nba-classic-2026-11-02-2026-11-02', 'date': '2026-11-02', 'objs': [{'k': 'three_points_made', 'a': '3PM', 't': 20}, {'k': 'three_points_att', 'a': '3PA', 't': 40}]},
                   {'id': 'contest-run-nba-classic-2026-11-02-2026-11-04', 'date': '2026-11-04', 'objs': [{'k': 'points', 'a': 'PTS', 't': 125}]}]}
    back6 = {'v': 1, 'sv': 25, 'do': ['run'], 'at': '2026-11-02T17:00:00Z', 'accs': [], 'runs': [rr]}
    pg = new_page(b, dbn)
    pg.clock.set_fixed_time('2026-11-02T17:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    pg.goto('about:blank'); pg.goto('https://site.test/#fbranks=' + base64.urlsafe_b64encode(json.dumps(back6).encode()).decode().rstrip('=')); pg.wait_for_timeout(800)
    if pg.locator('#auEmail').is_visible(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_timeout(3500)
    sh6 = pg.locator('#sheet').inner_text().replace('\n', ' | ') if pg.locator('#sheet').is_visible() else ''
    pg.click('#sheet button[data-action="run-apply"]'); pg.wait_for_timeout(3000)
    r6 = json.loads(store(pg, "__FAKE_DB.tables.runs.find(r => r.start_date === '2026-11-02') || null"))
    d6 = json.loads(store(pg, "__FAKE_DB.tables.run_days.filter(d => d.date >= '2026-11-02').map(d => [d.date, d.objectives])"))
    print('O6 run nova criada:', (r6 or {}).get('name'), [z['wins'] for z in (r6 or {}).get('prizes', [])], d6, '|', sh6[:160],
          '· ok' if r6 and [z['wins'] for z in r6['prizes']] == [5, 9, 12] and r6['name'] == 'Run 2 · Classic' and d6 and d6[0][1] == [{'stat': 'fg3', 'target': 20}, {'stat': 'fg3a', 'target': 40}] else '· ERRO')
    pg.close()
    # O6d: um dia do Top Shot sem data no id e com a mesma data de outro: fica no dia a seguir (antes perdia-se um dia)
    rr2 = json.loads(json.dumps(rr)); rr2['days'] = [rr['days'][0], {'id': 'contest-sem-data', 'locks': '2026-11-03T00:00:00Z', 'date': '2026-11-02', 'objs': [{'k': 'points', 'a': 'PTS', 't': 111}]}, rr['days'][1]]
    back6d = dict(back6, runs=[rr2])
    pg = new_page(b, json.loads(json.dumps(dbn)))
    pg.clock.set_fixed_time('2026-11-02T17:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    pg.goto('about:blank'); pg.goto('https://site.test/#fbranks=' + base64.urlsafe_b64encode(json.dumps(back6d).encode()).decode().rstrip('=')); pg.wait_for_timeout(800)
    if pg.locator('#auEmail').is_visible(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_timeout(3500)
    sh6d = pg.locator('#sheet').inner_text().replace('\n', ' | ') if pg.locator('#sheet').is_visible() else ''
    pg.click('#sheet button[data-action="run-apply"]'); pg.wait_for_timeout(3000)
    d6d = json.loads(store(pg, "__FAKE_DB.tables.run_days.filter(d => d.date >= '2026-11-02').map(d => [d.date, d.objectives])"))
    print('O6d dia com a data de outro:', d6d, '|', sh6d[:200], '· ok' if [x[0] for x in d6d] == ['2026-11-02', '2026-11-03', '2026-11-04'] and d6d[1][1] == [{'stat': 'pts', 'target': 111}] and 'dia a seguir com jogos' in sh6d else '· ERRO')
    pg.close()
    # O6b: a run já está no site com os patamares da run anterior (11, 12, 13): o "Run e prémios" troca-os pelos packs (5, 9, 12)
    dbn2 = json.loads(json.dumps(dbn)); Tn2 = dbn2['tables']
    Tn2['runs'].append({'id': 'run-2', 'name': 'Run 2 · Classic', 'mode': 'classic', 'start_date': '2026-11-02', 'end_date': '2026-11-15', 'prizes': [{'wins': 11, 'value': 7}, {'wins': 12, 'value': 28}, {'wins': 13, 'value': 365}], 'active': True, 'fictitious': False})
    Tn2['runs'][0]['active'] = False
    pg = new_page(b, dbn2)
    pg.clock.set_fixed_time('2026-11-04T17:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    pg.goto('about:blank'); pg.goto('https://site.test/#fbranks=' + base64.urlsafe_b64encode(json.dumps(back6).encode()).decode().rstrip('=')); pg.wait_for_timeout(800)
    if pg.locator('#auEmail').is_visible(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_timeout(3500)
    sh6b = pg.locator('#sheet').inner_text().replace('\n', ' | ') if pg.locator('#sheet').is_visible() else ''
    pg.click('#sheet button[data-action="run-apply"]'); pg.wait_for_timeout(3000)
    r6b = json.loads(store(pg, "__FAKE_DB.tables.runs.find(r => r.id === 'run-2')"))
    print('O6b patamares da run no site:', [(z['wins'], z['value']) for z in r6b['prizes']], '· ok' if [z['wins'] for z in r6b['prizes']] == [5, 9, 12] and [z['value'] for z in r6b['prizes']] == [7, 28, 365] and '11V · 12V · 13V → 5V · 9V · 12V' in sh6b else '· ERRO ' + sh6b[:300])
    pg.close()
    # O6c: a leitura de todos os dias (lugares) traz os packs da run: o admin fica com os patamares acertados sozinho
    dbn3 = json.loads(json.dumps(dbn2))
    back7 = {'v': 1, 'sv': 28, 'do': ['ranks'], 'at': '2026-11-04T17:00:00Z', 'run': {'id': 'run-nba-classic-2026-11-02'}, 'bands': [], 'miles': [[5, 'a'], [9, 'b'], [12, 'c']], 'accs': [{'a': 'e7fb03955ade55fa', 'found': True, 'rank': 50, 'wins': 2}], 'days': [], 'cut': {}}
    pg = new_page(b, dbn3)
    pg.clock.set_fixed_time('2026-11-04T17:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    pg.goto('about:blank'); pg.goto('https://site.test/#fbranks=' + base64.urlsafe_b64encode(json.dumps(back7).encode()).decode().rstrip('=')); pg.wait_for_timeout(800)
    if pg.locator('#auEmail').is_visible(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_timeout(4000)
    r6c = json.loads(store(pg, "__FAKE_DB.tables.runs.find(r => r.id === 'run-2')"))
    print('O6c patamares pela leitura diária:', [z['wins'] for z in r6c['prizes']], '· ok' if [z['wins'] for z in r6c['prizes']] == [5, 9, 12] else '· ERRO')
    pg.close()
    # O7: Pro a sério (lido no Top Shot): cada dia com os objetivos do Pro e a regra de cartas (sets e escalões, ou emblemas)
    pid7 = list(roster['players'])[0]
    # dia 2 com emblema (Top Shot Debut): conta a carta cuja edição traz o emblema (leitura das Cartas, leitor v31+)
    teams7b = set(t for g in run['days'][1]['games'] for t in g[:2])
    pb7 = next(p for p in list(roster['players'])[1:] if roster['players'][p].get('team') in teams7b)
    pc7 = next(p for p in list(roster['players'])[1:] if roster['players'][p].get('team') in teams7b and p != pb7)
    dp = seeded(); Tp = dp['tables']; Tp['runs'][0]['fictitious'] = False
    Tp['members'].append({'user_id': 'u-eu', 'role': 'admin'})
    col7 = {'sets': {'Metallic Gold LE': {'tier': 'Rare'}, 'Base Set': {'tier': 'Common'}}, 'items': {'f1': {'p': pid7, 's': 'Metallic Gold LE', 'a': 'main', 'n': 12, 'm': 99}, 'f2': {'p': pb7, 's': 'Base Set', 'a': 'main', 'n': 5, 'm': 9999}, 'f3': {'p': pc7, 's': 'Base Set', 'a': 'main', 'n': 7, 'm': 9999}}, 'players': {}}
    Tp['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'collection': col7})
    Tp['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    Tp['chain_results'] = []; Tp['injuries'] = []
    pr7 = {'at': '2026-10-19T10:00:00Z', 'id': 'run-nba-pro-2026-10-20', 'days': [
        {'id': 'p1', 'date': run['days'][0]['date'], 'objs': [{'k': 'points', 'a': 'PTS', 't': 80}], 'req': {'sets': [['5', 'Metallic Gold LE', []]], 'badges': [], 'all': False}},
        {'id': 'p2', 'date': run['days'][1]['date'], 'objs': [{'k': 'assists', 'a': 'AST', 't': 30}, {'k': 'steals', 'a': 'STL', 't': 4}], 'req': {'sets': [], 'badges': [['top-shot-debut', 'Top Shot Debut']], 'all': False}}]}
    # sem o Pro lido: nada de regras inventadas, só o aviso de que falta ler
    pg = new_page(b, dp)
    pg.add_init_script("try { localStorage.removeItem('fb-prorun'); localStorage.setItem('fb-jmode', 'pro'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-19T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    t0 = pg.locator('#tab-hoje').inner_text()
    print('O7 Pro por ler:', ' '.join(t0.split())[:120], '· ok' if 'ainda não foi lido' in t0 and 'nsaio' not in t0 and 'Metallic Gold LE' not in t0 else '· ERRO')
    pg.close()
    # lido noutro browser com o site ainda noutra run: a leitura vem do resumo dessa run (30 nov)
    import copy as _cp
    dpo = _cp.deepcopy(dp); dpo['tables']['summaries'] = list(dpo['tables'].get('summaries') or []) + [{'user_id': 'u-eu', 'run_id': 'run-velha', 'wins': 0, 'losses': 0, 'updated_at': '2026-10-19T11:00:00Z', 'share': {'prorun': pr7}}]
    pg = new_page(b, dpo)
    pg.add_init_script("try { localStorage.removeItem('fb-prorun'); localStorage.setItem('fb-jmode', 'pro'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-19T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    t0b = pg.locator('#tab-hoje').inner_text()
    print('O7 Pro lido noutra run (outro browser):', ' '.join(t0b.split())[:120], '· ok' if 'ainda não foi lido' not in t0b and 'Metallic Gold LE' in t0b else '· ERRO')
    pg.close()
    pg = new_page(b, dp)
    ed7 = {'at': '2026-10-19T10:00:00Z', 'p': {pid7: [['Metallic Gold LE', '', 'MOMENT_TIER_RARE', 3000, None, None, None, None, None, 4000, []]],
            pb7: [['Base Set', '', 'MOMENT_TIER_COMMON', 200, None, None, None, None, None, 300, ['rookie-year', 'top-shot-debut']]],
            pc7: [['Base Set', '', 'MOMENT_TIER_COMMON', 200, None, None, None, None, None, 300, ['rookie-mint']]]}}
    pg.add_init_script("try { localStorage.setItem('fb-prorun', " + json.dumps(json.dumps(pr7)) + "); localStorage.setItem('fb-ed', " + json.dumps(json.dumps(ed7)) + "); localStorage.setItem('fb-jmode', 'pro'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-19T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.wait_for_timeout(1500)
    e1 = pg.locator('#tab-hoje .day-hero').first.inner_text().replace('\n', ' | ')
    base1 = pg.locator('#tab-hoje .card').filter(has=pg.locator('h2', has_text='Equipa')).inner_text().replace('\n', ' | ')
    pg.screenshot(path=str(shots / 'pro-real.png'), full_page=True)
    pg.click('#tab-hoje button[data-action="pro-day"][data-date="' + run['days'][1]['date'] + '"]'); pg.wait_for_timeout(1200)
    e2 = pg.locator('#tab-hoje .day-hero').first.inner_text().replace('\n', ' | ')
    base2 = pg.locator('#tab-hoje .card').filter(has=pg.locator('h2', has_text='Equipa')).inner_text().replace('\n', ' | ')
    pg.screenshot(path=str(shots / 'pro-emblema.png'), full_page=True)
    nb7, nc7 = roster['players'][pb7]['name'], roster['players'][pc7]['name']
    print('O7 Pro a sério:', e1[:120], '|', base1[:120], '|', e2[:160], '|', base2[:160], '· ok' if 'Pro · Dia 1 · 80 PTS' in e1 and 'Metallic Gold LE' in e1 and 'ensaio' not in e1 and roster['players'][pid7]['name'].split()[-1] in base1 and '30 AST + 4 STL' in e2 and 'emblema Top Shot Debut' in e2 and 'Cartas (ASP)' not in e2 and nb7 in base2 and nc7 not in base2 else '· ERRO')
    pg.close()

    # O13: Pro com equipa (como o lineup do Classic): as tuas cartas que contam (uma numa conta extra: "manda para a
    # principal"), as que podes comprar com o preço desse dia (leitor v32), o total a gastar e o "Quem entra?"
    d1 = run['days'][0]['date']; teams13 = set(t for g in run['days'][0]['games'] for t in g[:2])
    on13 = [p for p in roster['players'] if roster['players'][p].get('team') in teams13]
    pA13, pB13, pC13 = on13[0], on13[1], on13[2]; buy13 = on13[3:9]
    d13 = seeded(); T13 = d13['tables']; T13['runs'][0]['fictitious'] = False
    T13['members'].append({'user_id': 'u-eu', 'role': 'admin'})
    col13 = {'sets': {'Metallic Gold LE': {'tier': 'Rare'}, 'Base Set': {'tier': 'Common'}}, 'items': {'f1': {'p': pA13, 's': 'Metallic Gold LE', 'a': 'main', 'n': 12, 'm': 99}, 'f2': {'p': pB13, 's': 'Metallic Gold LE', 'a': 's1', 'n': 40, 'm': 99}, 'f3': {'p': pC13, 's': 'Base Set', 'a': 'main', 'n': 5, 'm': 9999}, 'f4': {'p': buy13[0], 's': 'Throwdowns', 'a': 'main', 'n': 77, 'm': 99}}, 'players': {}}
    T13['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'smurfs': [{'id': 's1', 'topshot_username': 'terose'}], 'collection': col13})
    T13['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T13['chain_results'] = []; T13['injuries'] = []
    pr13 = {'at': '2026-10-19T10:00:00Z', 'id': 'run-nba-pro-2026-10-20', 'days': [{'id': 'p1', 'date': d1, 'objs': [{'k': 'points', 'a': 'PTS', 't': 120}], 'req': {'sets': [['5', 'Metallic Gold LE', []]], 'badges': [], 'all': False}}]}
    # uma leitura mais recente do Pro de outra pessoa, mas de outra run (datas que não batem): não pode esconder a boa
    T13['summaries'] = [x for x in T13['summaries'] if x['user_id'] != 'u-rui'] + [{'user_id': 'u-rui', 'run_id': 'run-1', 'wins': 0, 'losses': 0, 'share': {'prorun': {'at': '2026-10-19T13:00:00Z', 'id': 'run-nba-pro-2025-01-01', 'days': [{'id': 'x1', 'date': '2025-01-02', 'objs': [], 'req': {'sets': [['9', 'Holo Icon', []]], 'badges': [], 'all': False}}]}}}]
    px13 = {'at': '2026-10-19T12:00:00Z', 'days': [d1], 'p': {pid: {'d' + d1: [600 + 450 * k, 'RARE', 'Metallic Gold LE', 2000 + 300 * k], 'mgle': [9999, 'RARE', 'Metallic Gold LE', 1]} for k, pid in enumerate(buy13)}}
    # troca rápida: um Rare teu (Throwdowns, não conta) de quem tens de comprar, com oferta de $4,50
    ed13 = {'at': '2026-10-19T10:00:00Z', 'p': {buy13[0]: [['Throwdowns', '', 'MOMENT_TIER_RARE', 800, None, None, None, None, None, 1500, [], 450]]}}
    pg = new_page(b, d13)
    pg.add_init_script("try { localStorage.setItem('fb-prorun', " + json.dumps(json.dumps(pr13)) + "); localStorage.setItem('fb-pro', " + json.dumps(json.dumps(px13)) + "); localStorage.setItem('fb-ed', " + json.dumps(json.dumps(ed13)) + "); localStorage.setItem('fb-jmode', 'pro'); localStorage.removeItem('fb-prolu'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-19T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.wait_for_timeout(1500)
    teamc = pg.locator('#tab-hoje .card').filter(has=pg.locator('h2', has_text='Equipa'))
    t0 = ' '.join(teamc.inner_text().split()); h0 = ' '.join(pg.locator('#tab-hoje .day-hero').first.inner_text().split())
    pg.screenshot(path=str(shots / 'pro-equipa.png'), full_page=True)
    pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(300); teamc.screenshot(path=str(shots / 'pro-equipa-escuro.png')); pg.emulate_media(color_scheme='light')
    nA13, nB13 = roster['players'][pA13]['name'], roster['players'][pB13]['name']
    # a carta de quem já tens (numa conta extra) e a de quem compras: low ask e ASP; daí, Trocar
    pg.locator('#tab-hoje button[data-action="pro-slot"][data-id="' + pB13 + '"]').click(); pg.wait_for_timeout(500)
    cB = ' '.join(pg.locator('#sheetPanel').inner_text().split()); pg.locator('#sheetPanel').screenshot(path=str(shots / 'pro-carta-tua.png')); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.locator('#tab-hoje button[data-action="pro-slot"][data-id="' + buy13[0] + '"]').click(); pg.wait_for_timeout(500)
    cX = ' '.join(pg.locator('#sheetPanel').inner_text().split()); pg.locator('#sheetPanel').screenshot(path=str(shots / 'pro-carta-compra.png')); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.locator('#tab-hoje button[data-action="pro-slot"]').first.click(); pg.wait_for_timeout(400)
    pg.locator('#sheetPanel button[data-action="pro-pick"]').click(); pg.wait_for_timeout(500)
    pk = ' '.join(pg.locator('#sheetPanel').inner_text().split())
    pg.locator('#sheetPanel').screenshot(path=str(shots / 'pro-quem-entra.png'))
    pg.locator('#sheetPanel button[data-action="pro-pick-f"][data-v="own"]').click(); pg.wait_for_timeout(400)
    own = [' '.join(t.split()) for t in pg.locator('#sheetPanel #luCand li[data-n]').all_inner_texts()]
    pg.locator('#sheetPanel button[data-action="pro-pick-f"][data-v="all"]').click(); pg.wait_for_timeout(400)
    pg.locator('#sheetPanel #luCand button[data-action="pro-fill"]').first.click(); pg.wait_for_timeout(800)
    t1 = ' '.join(teamc.inner_text().split()); h1 = ' '.join(pg.locator('#tab-hoje .day-hero').first.inner_text().split())
    # Mudar o lineup (como no Classic): × tira, "Adicionar jogador" abre o Quem entra? (com o low ask) e volta à folha
    pg.locator('#tab-hoje .day-hero button[data-action="pro-lu"]').click(); pg.wait_for_timeout(500)
    lu0 = ' '.join(pg.locator('#sheetPanel').inner_text().split())
    pg.locator('#sheetPanel button[data-action="pro-out"]').first.click(); pg.wait_for_timeout(500)
    luA = ' '.join(pg.locator('#sheetPanel').inner_text().split()); pg.locator('#sheetPanel').screenshot(path=str(shots / 'pro-mudar.png'))
    pg.locator('#sheetPanel button[data-action="pro-pick"]').first.click(); pg.wait_for_timeout(500)
    pk2 = ' '.join(pg.locator('#sheetPanel').inner_text().split()); pg.locator('#sheetPanel').screenshot(path=str(shots / 'pro-quem-entra.png'))
    # preço ao lado do nome (verde) e as stats esperadas dos objetivos à direita
    pq2 = pg.locator('#sheetPanel .pq-px:not(.own)').first.inner_text() if pg.locator('#sheetPanel .pq-px:not(.own)').count() else ''
    st2 = pg.locator('#sheetPanel .pq-st .u').count()
    pg.locator('#sheetPanel #luCand button[data-action="pro-fill"]').first.click(); pg.wait_for_timeout(600)
    luB = ' '.join(pg.locator('#sheetPanel').inner_text().split())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # Sugestões (como no Classic): barata, equilibrada e a melhor, com a vitória e o custo; "Usar esta" muda a equipa
    pg.locator('#tab-hoje .day-hero button[data-action="pro-opts"]').click(); pg.wait_for_timeout(800)
    op = ' '.join(pg.locator('#sheetPanel').inner_text().split()); pg.locator('#sheetPanel').screenshot(path=str(shots / 'pro-sugestoes.png'))
    nOpt = pg.locator('#sheetPanel .pro-tiles .top-tile').count()
    pg.locator('#sheetPanel button[data-action="pro-opt"][data-k="top"]').click(); pg.wait_for_timeout(500)
    if pg.locator('#sheetPanel button[data-action="pro-use"][data-k="top"]').count(): pg.locator('#sheetPanel button[data-action="pro-use"][data-k="top"]').click(); pg.wait_for_timeout(600)
    h2 = ' '.join(pg.locator('#tab-hoje .day-hero').first.inner_text().split())
    okOpt = nOpt == 3 and 'barata' in op.lower() and 'equilibrada' in op.lower() and 'a melhor' in op.lower() and 'Custa $' in op and 'custa' in h2.lower() and 'Usar a equilibrada' in op
    print('O13 sugestões:', nOpt, 'Usar a equilibrada' in op, op[-200:], '|', h2[:160], '· ok' if okOpt else '· ERRO')
    own13 = ' '.join(pg.locator('#tab-hoje').inner_text().split())
    okOwn = 'O que já tens para o dia 1' in own13 and 'Metallic Gold LE' in own13 and ('na sugestão' in own13 or 'útil' in own13) and 'úteis' in own13
    print('O13 o que tens no dia:', okOwn)
    okLu = okOwn and okOpt and 'Lineup do dia 1' in lu0 and 'Adicionar jogador' in luA and 'saiu' in luA and 'manter' in luA and pq2.startswith('$') and st2 > 0 and 'Lineup do dia 1' in luB and 'Voltar à sugestão' in luB
    ok13 = 'ensaio' not in h0 and 'A tua que conta' in cB and 'terose' in cB and '#40 de 99' in cB and 'manda esta carta' in cB and 'ASP' not in cB and 'A que compras' in cX and 'low ask' in cX and 'ASP' not in cX and 'Troca rápida' in cX and 'pagas $1,73' in cX and 'ou troca a tua Throwdowns: +$1,73' in t0.replace('\xa0', ' ') and 'a sugestão custa $36' in h0.lower() and 'com trocas $31,73' in h0 and 'a tua equipa custa $51' in h1.lower() and h1 != h0 and '$' in t0 and nA13 in t0 and 'Quem entra?' in pk and 'Só contam cartas de Metallic Gold LE' in pk and all('tens' in x for x in own) and 'a tua escolha' in t1 and t1 != t0 and \
        ((nB13 in t0 and 'está em' in t0 and 'Manda para a principal' in t0) or (nB13 not in t0)) and okLu
    print('O13 lineup:', lu0[:120], '|', luA[:160], '|', pk2[:200], '|', luB[:120])
    print('O13 placar:', h0[:200], '|', h1[:200])
    print('O13 Pro com equipa:', t0[:300], '|', cB[:200], '|', cX[:200], '|', pk[:200], '|', own[:3], '|', t1[:160], '· ok' if ok13 else '· ERRO')
    pg.close()
    # O13b: os dias do Pro já passados aparecem na faixa e mostram a equipa escolhida no site (sem mudar)
    pg = new_page(b, d13)
    pg.add_init_script("try { localStorage.setItem('fb-prorun', " + json.dumps(json.dumps(pr13)) + "); localStorage.setItem('fb-jmode', 'pro'); localStorage.setItem('fb-prolu', " + json.dumps(json.dumps({d1: [pA13, pB13]})) + "); } catch (e) {}")
    pg.clock.set_fixed_time(run['days'][1]['date'] + 'T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.wait_for_timeout(1000)
    npast = pg.locator('#tab-hoje .day-strip .ds.past').count()
    pg.click('#tab-hoje button[data-action="pro-day"][data-date="' + d1 + '"]'); pg.wait_for_timeout(600)
    pc = ' '.join(pg.locator('#tab-hoje .card').filter(has=pg.locator('h2', has_text='Equipa')).inner_text().split())
    hb = pg.locator('#tab-hoje .day-hero button[data-action="pro-lu"]').count()
    print('O13b Pro dias passados:', npast, pc[:160], '· ok' if npast >= 1 and 'dia fechado' in pc and nA13 in pc and nB13 in pc and hb == 0 else '· ERRO')
    pg.close()
    # O14: Grupo → Classificação → Pro: lido com os lugares (só a conta principal); lugar na run e em cada dia, com o prémio
    d14 = seeded(); T14 = d14['tables']; T14['runs'][0]['fictitious'] = False
    T14['members'].append({'user_id': 'u-eu', 'role': 'admin'})
    T14['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa'})
    T14['chain_results'] = []; T14['injuries'] = []
    pk14 = {'at': '2026-10-21T10:00:00Z', 'run': {'id': 'run-nba-pro-2026-10-20', 'name': 'Pro Run 1'}, 'bands': [[1, 1, 50000], [2, 200, 1000]], 'qual': None, 'total': 3100,
            'accs': [{'a': 'e7fb03955ade55fa', 'found': True, 'rank': 150, 'wins': 2}],
            'days': [{'id': 'p1', 'date': run['days'][0]['date'], 'final': True, 'total': 900, 'bands': [[1, 1, 15000], [2, 100, 500]], 'accs': {'e7fb03955ade55fa': {'rank': 40, 'score': 1000120, 'won': True}}, 'no': []},
                     {'id': 'p2', 'date': run['days'][1]['date'], 'final': True, 'total': 880, 'bands': [[1, 1, 15000], [2, 100, 500]], 'accs': {'e7fb03955ade55fa': {'rank': 300, 'score': 90, 'won': False}}, 'no': []}]}
    pg = new_page(b, d14)
    pg.add_init_script("try { localStorage.setItem('fb-proranks', " + json.dumps(json.dumps(pk14)) + "); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-21T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-grupo'); pg.wait_for_timeout(800)
    pg.click('#tab-grupo button[data-action="gc-mode"][data-v="pro"]'); pg.wait_for_timeout(600)
    g14 = ' '.join(pg.locator('#tab-grupo').inner_text().split())
    pg.locator('#tab-grupo .card').filter(has=pg.locator('h2', has_text='Classificação do Pro')).screenshot(path=str(shots / 'pro-classificacao.png'))
    ok14 = 'Classificação do Pro' in g14 and '150.º' in g14 and '$10' in g14 and '40.º' in g14 and '+$5' in g14 and '300.º' in g14 and 'só as contas principais' in g14
    print('O14 classificação do Pro:', g14[:300], '· ok' if ok14 else '· ERRO')
    pg.close()
    # O15: com 5 cadeados no lineup e mais um de quem não joga nesse dia (o caso do Anthony Davis), trocar um continua a dar:
    # o cadeado de quem não joga não conta para os 5 e sai
    d0 = run['days'][0]['date']; teams15 = set(t for g in run['days'][0]['games'] for t in g[:2])
    ros15 = list(roster['players'])[:16]; on15 = [p for p in ros15 if roster['players'][p].get('team') in teams15]; off15 = [p for p in ros15 if roster['players'][p].get('team') not in teams15]
    d15 = seeded(); T15 = d15['tables']; T15['runs'][0]['fictitious'] = False
    T15['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T15['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    T15['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in ros15}, 'plan': {'locks': {d0: on15[:5] + off15[:1]}}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T15['chain_results'] = []; T15['injuries'] = []
    pg = new_page(b, d15)
    pg.clock.set_fixed_time('2026-10-20T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    lu_idle = "() => { const b = document.getElementById('luBody'); return b && !b.classList.contains('busy') && !document.getElementById('luProg'); }"
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(300)
    gone15 = pg.locator('#luBody .lu-row button[data-action="lu-ban"]').first.get_attribute('data-id')
    pg.locator('#luBody .lu-row button[data-action="lu-ban"]').first.click(); pg.wait_for_timeout(400)
    pg.click('#luBody button[data-action="lu-pick"]'); pg.wait_for_timeout(400)
    # (6 dez) a barra do Safari a encolher (altura visível menor) sem teclado não corta a folha; com a procura com o foco, sim
    vv_ = '''(h) => { Object.defineProperty(window.visualViewport, 'height', { configurable: true, get: () => h }); window.visualViewport.dispatchEvent(new Event('resize')); return document.getElementById('sheet').classList.contains('kb'); }'''
    pg.evaluate('document.activeElement && document.activeElement.blur()')
    kb_no = pg.evaluate(vv_, 600)
    kb_yes = None
    if pg.locator('#luSearch').count():
        pg.focus('#luSearch'); kb_yes = pg.evaluate(vv_, 500); pg.evaluate('document.activeElement.blur()')
    kb_off = pg.evaluate(vv_, 844)
    print('O15 folha sem teclado não encolhe:', kb_no, kb_yes, kb_off, '· ok' if kb_no is False and kb_yes in (True, None) and kb_off is False else '· ERRO')
    who15 = pg.locator('#sheetPanel button[data-action="lu-fill"]:not([disabled])').first.get_attribute('data-id')
    pg.locator('#sheetPanel button[data-action="lu-fill"]:not([disabled])').first.click(); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(1200)
    lk15 = pg.evaluate('__FAKE_DB.tables.user_runs[0].plan.locks')[d0]
    # a mudança fica no histórico do dia com o efeito na run (como nas trocas que o site propõe)
    ev15 = (pg.evaluate('__FAKE_DB.tables.user_runs[0].plan.lhist') or {}).get(d0, [])
    last15 = ev15[-1] if ev15 else {}
    pg.click('#sheetPanel .sheet-bar [data-action="close-sheet"]'); pg.wait_for_timeout(400)
    hl15 = pg.locator('#tab-hoje .hold-line').inner_text() if pg.locator('#tab-hoje .hold-line').count() else ''
    print('O15 histórico:', last15.get('k'), last15.get('g'), '|', hl15.replace('\n', ' '))
    # × num jogador com cadeado: o cadeado sai logo; "manter" volta a pô-lo; fechar sem escolher tira-o do dia (o plano põe outro)
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(300)
    x15 = [i for i in pg.evaluate('__FAKE_DB.tables.user_runs[0].plan.locks')[d0] if pg.locator('#luBody .lu-row button[data-action="lu-ban"][data-id="' + i + '"]').count()][0]
    pg.locator('#luBody .lu-row button[data-action="lu-ban"][data-id="' + x15 + '"]').click(); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(800)
    lkA = pg.evaluate('__FAKE_DB.tables.user_runs[0].plan.locks')[d0]
    pg.locator('#luBody button[data-action="lu-undo"][data-id="' + x15 + '"]').first.click(); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(800)
    lkB = pg.evaluate('__FAKE_DB.tables.user_runs[0].plan.locks')[d0]
    pg.locator('#luBody .lu-row button[data-action="lu-ban"][data-id="' + x15 + '"]').click(); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(800)
    pg.click('#sheetPanel .sheet-bar [data-action="close-sheet"]'); pg.wait_for_timeout(2500)
    pl15 = pg.evaluate('__FAKE_DB.tables.user_runs[0].plan'); lineup15 = lineup_card(pg).locator('button[data-action="player"]').evaluate_all('els => els.map(e => e.dataset.id)')
    okX = x15 not in lkA and x15 in lkB and x15 not in pl15['locks'][d0] and x15 in pl15['bans'][d0] and x15 not in lineup15 and len(lineup15) == 5
    print('O15 × com cadeado:', x15, '· solto:', x15 not in lkA, '· manter volta o cadeado:', x15 in lkB, '· fechar tira-o:', x15 in pl15['bans'][d0], x15 not in lineup15, len(lineup15), '· ok' if okX else '· ERRO')
    ok15 = okX and who15 in lk15 and gone15 not in lk15 and off15[0] not in lk15 and len(lk15) == 5 and last15.get('k') == 'mine' and last15.get('g') is not None and 'run ' in hl15
    print('O15 cadeado de quem não joga não bloqueia:', gone15, '→', who15, lk15, '· ok' if ok15 else '· ERRO')
    pg.close()
    # O16: Historic → "Vale a pena comprar?": pelos dias jogados, quantos pontos a mais dava o desconto da carta de cada
    # lenda, em quantos dias punha no top 40 (a pontuação ficou 2 pontos abaixo do 40.º) e o preço da carta (leitor v34)
    H16 = json.loads(HISTJ); A16 = 'e7fb03955ade55fa'; lg16 = set()
    for d_ in H16['days']:
        if not d_.get('lines') or not d_.get('top'): continue
        cut = d_['top'][min(39, len(d_['top']) - 1)]
        d_['mine'] = {A16: {'rank': 45, 'score': cut - 2, 'lu': [str(l[0]) for l in d_['lines'][:5]]}}
        for r_ in d_.get('rp', []): lg16.add(str(r_[0]))
    # preços em dois formatos: número (leitor v34 e v38+) e [preço, oferta] (v35–37, deu $NaN)
    H16['px'] = {pid: [[150, 120], [800, None], 4000, None] for pid in list(lg16)}; H16['pxAt'] = '2026-10-29T12:00:00Z'
    d16 = seeded(); T16 = d16['tables']; T16['runs'][0]['fictitious'] = False
    T16['members'].append({'user_id': 'u-eu', 'role': 'admin'})
    T16['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0x' + A16})
    T16['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T16['chain_results'] = []; T16['injuries'] = []
    pg = new_page(b, d16)
    # arquivo com uma run anterior (os mesmos dias com outro id e sem pontuação tua): entram nas contas
    R16 = {'v': 1, 'run': {'id': 'run-fb-historic-2026-09-01'}, 'rubric': H16.get('rubric'), 'budget': H16.get('budget'), 'keys': H16.get('keys'),
           'days': [dict({k: v for k, v in d_.items() if k != 'mine'}, id=d_['id'].replace('run-', 'old-')) for d_ in H16['days'] if d_.get('lines') and d_.get('top')]}
    pg.route('**/data/historic/index.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'runs': [{'id': 'old', 'file': 'old.json'}]})))
    pg.route('**/data/historic/old.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(R16)))
    # (o cartão das lendas fechado de antes neste aparelho: o separador «Lendas» tem de mostrar a lista na mesma)
    pg.add_init_script("try { localStorage.setItem('fb-hist', " + json.dumps(json.dumps(H16)) + "); localStorage.setItem('fb-jmode', 'historic'); localStorage.setItem('fb-cmin', '[\"h-lendas\"]'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.wait_for_timeout(1500)
    # separadores: Equipa (outras equipas nunca com mais pontos que a sugerida, numa só conta), Lendas, Comprar
    nt16 = pg.locator('#tab-hoje .h-tabs button[data-action="h-tab"]').count()
    hero16 = float(pg.locator('#tab-hoje .h-hero .gb-n').inner_text().replace(',', '.') or 0)
    alt16 = [float(t.split()[0].replace(',', '.')) for t in pg.locator('#tab-hoje .h-alt .pn b').all_inner_texts()]
    pg.locator('#tab-hoje .h-tabs button[data-v="equipa"]').screenshot(path=str(shots / 'historic-tabs.png')) if nt16 else None
    pg.locator('#tab-hoje').screenshot(path=str(shots / 'historic-equipa.png'))
    # iPhone: um campo dentro do Historic fica com o foco e o toque não o tira (o clique em JS também não);
    # o separador «Lendas» tem de abrir na mesma
    pg.evaluate("""() => { const s = document.createElement('select'); s.id = 'fakeSel'; s.innerHTML = '<option>a</option>'; document.querySelector('#tab-hoje').appendChild(s); s.focus();
      document.querySelector('#tab-hoje .h-tabs button[data-v="lendas"]').click(); }"""); pg.wait_for_timeout(800)
    lend16 = pg.locator('#tab-hoje #hList li[data-n]:visible').count()
    pg.locator('#tab-hoje').screenshot(path=str(shots / 'historic-lendas.png'))
    pg.click('#tab-hoje .h-tabs button[data-v="comprar"]'); pg.wait_for_timeout(4000)
    nb16 = pg.locator('#tab-hoje .h-buy-intro').count()
    hb16 = ' '.join(pg.locator('#tab-hoje').inner_text().split())
    pg.locator('#tab-hoje').screenshot(path=str(shots / 'historic-comprar.png'))
    # lista curta (no máximo 8) e o filtro de preço
    rows16 = pg.locator('#tab-hoje .hb-list .hb-opt').count(); ch16 = pg.locator('#tab-hoje .h-buy-max button').count()
    if ch16: pg.click('#tab-hoje .h-buy-max button[data-v="25"]'); pg.wait_for_timeout(500)
    pr25 = [float(x.replace('$', '').replace(',', '.')) for x in pg.locator('#tab-hoje .hb-list .hb-p').all_inner_texts()]
    ok25 = all(x <= 25 for x in pr25) and (pr25 or pg.locator('#tab-hoje .note.info').count())
    if ch16: pg.click('#tab-hoje .h-buy-max button[data-v="0"]'); pg.wait_for_timeout(500)
    # no iPhone o botão não fica com o foco: com o campo de procura focado, «Lendas»/«Comprar» têm de mudar na mesma
    pg.click('#tab-hoje .h-tabs button[data-v="lendas"]'); pg.wait_for_timeout(500)
    pg.evaluate("() => { const f = document.getElementById('hSearch'); if (f) f.focus(); const b = document.querySelector('#tab-hoje .h-tabs button[data-v=\\'comprar\\']'); if (b) b.click(); }"); pg.wait_for_timeout(800)
    foc16 = pg.locator('#tab-hoje .h-buy-intro').count() == 1
    pg.click('#tab-hoje .h-tabs button[data-v="comprar"]'); pg.wait_for_timeout(500)
    ok16 = nt16 == 3 and all(x <= hero16 + 0.5 for x in alt16) and lend16 >= 1 and nb16 == 1 and 'dias jogados' in hb16 and ('pts em' in hb16 or 'Nenhuma carta mudava' in hb16) and rows16 <= 8 and ch16 == 5 and ok25 and foc16
    hb16 = str([nt16, hero16, alt16, lend16, rows16, ch16, pr25, foc16]) + ' ' + hb16[hb16.find('As cartas'):][:300]
    print('O16 Historic vale a pena comprar:', nb16, hb16[:400], '· ok' if ok16 else '· ERRO')
    print('O16 preços sem NaN:', '· ok' if 'NaN' not in pg.locator('#tab-hoje').inner_text() and '$1,50' in pg.locator('#tab-hoje').inner_text() else '· ERRO')
    pg.close()
    # O16b: longe do top 40 (60 pts abaixo do 40.º em todos os dias): sem verdes, e a nota diz porquê
    H16b = json.loads(HISTJ)
    for d_ in H16b['days']:
        if not d_.get('lines') or not d_.get('top'): continue
        cut = d_['top'][min(39, len(d_['top']) - 1)]
        d_['mine'] = {A16: {'rank': 300, 'score': cut - 60, 'lu': [str(l[0]) for l in d_['lines'][:5]]}}
    H16b['px'] = H16['px']; H16b['pxAt'] = H16['pxAt']
    pg = new_page(b, d16)
    pg.route('**/data/historic/index.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'runs': []})))
    pg.add_init_script("try { localStorage.setItem('fb-hist', " + json.dumps(json.dumps(H16b)) + "); localStorage.setItem('fb-jmode', 'historic'); localStorage.setItem('fb-htab', 'comprar'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.wait_for_timeout(3000)
    why16 = ' '.join(pg.locator('#tab-hoje .h-buy-why').all_inner_texts()); ng16 = pg.locator('#tab-hoje .hb-opt .c-good').count()
    print('O16b sem verdes, a nota diz porquê:', ng16, why16, '· ok' if ng16 == 0 and 'ficou a 6' in why16 and 'o desconto dava +' in why16 else '· ERRO')
    pg.close()
    # O16c: já tens a Common de todas as lendas (lidas da carteira): nenhuma Common é sugerida; e o preço máximo escrito à mão
    nm16 = {}
    for d_ in H16['days']:
        for l in d_.get('lines') or []: nm16[str(l[0])] = l[1]
    import unicodedata
    nk16 = lambda s: re.sub(r"[.'’`]", '', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')).strip()  # como o norm() do site (tira o apóstrofo de Amar'e)
    T16['profiles'][-1]['collection'] = {'sets': {'Base': {'tier': 'Common'}}, 'lg': {nk16(n): {'c': {'main': ['Base']}} for n in nm16.values()}}
    T16['profiles'][-1]['smurfs'] = [{'id': 's1', 'topshot_username': 'terose'}]
    pg = new_page(b, d16)
    pg.route('**/data/historic/index.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'runs': [{'id': 'old', 'file': 'old.json'}]})))
    pg.route('**/data/historic/old.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(R16)))
    pg.add_init_script("try { localStorage.setItem('fb-hist', " + json.dumps(json.dumps(H16)) + "); localStorage.setItem('fb-jmode', 'historic'); localStorage.setItem('fb-htab', 'comprar'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.wait_for_timeout(3000)
    pills16 = pg.locator('#tab-hoje .hb-list .pill').all_inner_texts()
    pg.fill('#hMaxIn', '10'); pg.press('#hMaxIn', 'Enter'); pg.wait_for_timeout(800)
    pr10 = [float(x.replace('$', '').replace(',', '.')) for x in pg.locator('#tab-hoje .hb-list .hb-p').all_inner_texts()]
    print('O16c com as Common na carteira:', pills16, '· até $10:', pr10[:4], '· ok' if pills16 and not any('Common' in p for p in pills16) and pr10 and all(x <= 10 for x in pr10) else '· ERRO')
    # por conta: na terose (sem cartas) volta a haver Common, com a nota de que a principal já a tem
    pg.fill('#hMaxIn', ''); pg.press('#hMaxIn', 'Enter'); pg.wait_for_timeout(500)
    pg.click('#tab-hoje button[data-action="h-acc"] >> nth=1'); pg.wait_for_timeout(3000)
    pills16s = pg.locator('#tab-hoje .hb-list .pill').all_inner_texts(); hbs16 = pg.locator('#tab-hoje .hb-list').inner_text() if pg.locator('#tab-hoje .hb-list').count() else ''
    intro16 = pg.locator('#tab-hoje .h-buy-intro').inner_text()
    print('O16c por conta (terose):', pills16s[:3], intro16[:40], '· ok' if any('Common' in p for p in pills16s) and 'tem Common' in hbs16 and 'terose' in intro16.lower() else '· ERRO')
    pg.close()
    # O17: com smurf, pôr na principal quem a carta já põe a jogar na terose nessa noite: dá (aviso amarelo), a terose
    # larga-o e o plano põe-lhe outro; e quem não jogou esta época (sem lesão nem odds) fica fora do plano
    d17 = seeded(); T17 = d17['tables']; T17['runs'][0]['fictitious'] = False
    T17['members'].append({'user_id': 'u-eu', 'role': 'member'})
    ids17 = list(roster['players'])
    col17 = {'sets': {'Metallic Gold LE': {'tier': 'Rare'}}, 'items': {'c%d' % k: {'p': pid, 's': 'Metallic Gold LE', 'a': 'main' if k % 2 else 's1', 'n': 5 + k, 'm': 9999} for k, pid in enumerate(ids17)}, 'players': {pid: {'owners': {'main' if k % 2 else 's1': 1}} for k, pid in enumerate(ids17)}}
    T17['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'smurfs': [{'id': 's1', 'topshot_username': 'terose'}], 'collection': col17})
    T17['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in ids17}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T17['chain_results'] = []; T17['injuries'] = []
    # catálogo grande, com a época a meio: 320 jogadores com jogos; o 1.º do plantel sem jogos, sem lesão nem odds
    T17['nba_players'] += [{'id': 'f%d' % k, 'name': 'Filler %d' % k, 'team': 'BOS', 'avg': {'pts': 1, 'reb': 1, 'ast': 1, 'fg3': 0, 'stl': 0, 'blk': 0, 'min': 5, 'form': {'n10': 1, 'n5': 1, 'l10': {}, 'l5': {}, 'last': '2026-10-14', 'games': []}}, 'gp': 1, 'updated_at': '2026-10-15T09:20:00Z'} for k in range(320)]
    ret17 = ids17[0]
    for p_ in T17['nba_players']:
        if p_['id'] == ret17: p_['avg'] = {k: v for k, v in p_['avg'].items() if k != 'form'}
    for r_ in T17['odds_days']: r_['players'].pop(ret17, None)
    pg = new_page(b, d17)
    pg.clock.set_fixed_time('2026-10-20T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(15000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    lu_idle17 = "() => { const b = document.getElementById('luBody'); return b && !b.classList.contains('busy') && !document.getElementById('luProg'); }"
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle17, timeout=90000); pg.wait_for_timeout(500)
    inLu17 = pg.locator('#luBody .lu-row button[data-action="lu-ban"]').evaluate_all('bs => bs.map(b => b.dataset.id)')
    rowX = pg.locator('#luBody .lu-row').filter(has_text='⚠ joga na')
    nX = rowX.count()
    who17 = rowX.first.locator('button[data-action="lu-add"]').get_attribute('data-id') if nX else None
    dis17 = rowX.first.locator('button[data-action="lu-add"]').is_disabled() if nX else None
    pg.screenshot(path=str(shots / 'lineup-outra-conta.png'))
    if nX and not dis17:
        # solta um para haver lugar (com 5 fixados não dá) e põe-no
        rowX.first.locator('button[data-action="lu-add"]').click(); pg.wait_for_timeout(300); pg.wait_for_function(lu_idle17, timeout=90000); pg.wait_for_timeout(2500)
    toast17 = ' '.join(pg.locator('.toast').all_inner_texts())
    lk17 = json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.locks') or 'null') or {}
    pg.keyboard.press('Escape'); pg.wait_for_timeout(4000)
    sm17 = json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.smurfs') or 'null') or {}
    ts17 = ((sm17.get('s1') or {}).get('hold') or {}).get('ids') or []
    # o histórico do lineup só mostra as trocas da conta em que estás
    hh17 = []
    if pg.locator('#tab-hoje .hold-line').count():
        pg.click('#tab-hoje .hold-line'); pg.wait_for_timeout(500); hh17 = pg.locator('#sheetPanel .card .list-head h2').all_inner_texts(); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    print('O17 histórico só desta conta:', hh17, '· ok' if hh17 and all('terose' not in x.lower() for x in hh17) else '· ERRO')
    ok17 = nX >= 1 and dis17 is False and who17 in (lk17.get(run['days'][0]['date']) or []) and who17 not in ts17 and len(ts17) >= 3 and 'terose joga com outro' in toast17 and ret17 not in inLu17
    print('O17 pôr quem joga na outra conta:', nX, who17, dis17, lk17, ts17, toast17[:160], '· retirado fora:', ret17 not in inLu17, '· ok' if ok17 else '· ERRO')
    pg.close()
    # O17c (11 dez): a principal não joga hoje (dia sem jogar) e tinha uma foto do lineup de antes: na terose ninguém
    # aparece como «joga na gandapanasco» (o lineup que a app seguia para ela não conta)
    d17c = json.loads(json.dumps(d17)); dd17 = run['days'][0]['date']
    d17c['tables']['user_runs'][0]['plan'] = {'off': {dd17: True}, 'proj': {dd17: {'lineup': ids17[1:11:2], 'at': '2026-10-20T14:00:00Z'}}}
    pg = new_page(b, d17c); pg.clock.set_fixed_time('2026-10-20T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(15000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#tab-hoje button[data-action="acc"][data-acc="s1"]'); pg.wait_for_timeout(3000)
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle17, timeout=90000); pg.wait_for_timeout(500)
    nX17c = pg.locator('#luBody .lu-row').filter(has_text='⚠ joga na').count(); nR17c = pg.locator('#luBody .lu-row').count()
    print('O17c conta sem jogar hoje não prende ninguém:', nX17c, 'de', nR17c, '· ok' if nX17c == 0 and nR17c > 5 else '· ERRO')
    pg.close()
    # O17b: sem usos na conta (já jogou 2 vezes) — variante do O17, pôr na principal quem a carta já põe a jogar na terose nessa noite: dá (aviso amarelo), a terose
    # larga-o e o plano põe-lhe outro; e quem não jogou esta época (sem lesão nem odds) fica fora do plano
    d17b = seeded(); T17b = d17b['tables']; T17b['runs'][0]['fictitious'] = False
    T17b['members'].append({'user_id': 'u-eu', 'role': 'member'})
    ids17 = list(roster['players'])
    col17 = {'sets': {'Metallic Gold LE': {'tier': 'Rare'}}, 'items': {'c%d' % k: {'p': pid, 's': 'Metallic Gold LE', 'a': 'main' if k % 2 else 's1', 'n': 5 + k, 'm': 9999} for k, pid in enumerate(ids17)}, 'players': {pid: {'owners': {'main' if k % 2 else 's1': 1}} for k, pid in enumerate(ids17)}}
    T17b['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'smurfs': [{'id': 's1', 'topshot_username': 'terose'}], 'collection': col17})
    T17b['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in ids17}, 'plan': {'played': {'2026-10-10': {'done': True, 'lineup': ['lebron']}, '2026-10-12': {'done': True, 'lineup': ['lebron']}}}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T17b['chain_results'] = []; T17b['injuries'] = []
    # catálogo grande, com a época a meio: 320 jogadores com jogos; o 1.º do plantel sem jogos, sem lesão nem odds
    T17b['nba_players'] += [{'id': 'f%d' % k, 'name': 'Filler %d' % k, 'team': 'BOS', 'avg': {'pts': 1, 'reb': 1, 'ast': 1, 'fg3': 0, 'stl': 0, 'blk': 0, 'min': 5, 'form': {'n10': 1, 'n5': 1, 'l10': {}, 'l5': {}, 'last': '2026-10-14', 'games': []}}, 'gp': 1, 'updated_at': '2026-10-15T09:20:00Z'} for k in range(320)]
    ret17 = ids17[0]
    for p_ in T17b['nba_players']:
        if p_['id'] == ret17: p_['avg'] = {k: v for k, v in p_['avg'].items() if k != 'form'}
    for r_ in T17b['odds_days']: r_['players'].pop(ret17, None)
    pg = new_page(b, d17b)
    pg.clock.set_fixed_time('2026-10-20T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(15000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    lu_idle17 = "() => { const b = document.getElementById('luBody'); return b && !b.classList.contains('busy') && !document.getElementById('luProg'); }"
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle17, timeout=90000); pg.wait_for_timeout(500)
    inLu17 = pg.locator('#luBody .lu-row button[data-action="lu-ban"]').evaluate_all('bs => bs.map(b => b.dataset.id)')
    t17b = ' '.join(pg.locator('#luBody .lu-row').filter(has_text='LeBron').all_inner_texts()).replace('\n', ' ')
    ok17b = 'sem usos nesta conta' in t17b and ('jogou nos dias' in t17b or 'jogou 2 vezes' in t17b) and '⚠ joga na' not in t17b  # linha curta: usos · jogou nos dias · joga no dia · aviso
    print('O17b sem usos, a mensagem diz porquê:', t17b[:220], '· ok' if ok17b else '· ERRO')
    # tirar dois deste dia (×) e repô-los de uma vez no fim da lista
    for _ in range(2):
        pg.locator('#luBody .lu-row button[data-action="lu-excl"]').first.click(); pg.wait_for_timeout(300); pg.wait_for_function(lu_idle17, timeout=90000); pg.wait_for_timeout(600)
    nb17 = len((json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.bans') or 'null') or {}).get(run['days'][0]['date']) or [])
    lbl17 = pg.locator('#luBody button[data-action="lu-unban-all"]').inner_text() if pg.locator('#luBody button[data-action="lu-unban-all"]').count() else ''
    pg.locator('#luBody button[data-action="lu-unban-all"]').scroll_into_view_if_needed(); pg.screenshot(path=str(shots / 'repor-todos.png'))
    pg.click('#luBody button[data-action="lu-unban-all"]'); pg.wait_for_timeout(300); pg.wait_for_function(lu_idle17, timeout=90000); pg.wait_for_timeout(1500)
    na17 = len((json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.bans') or 'null') or {}).get(run['days'][0]['date']) or [])
    print('O17b repor todos:', nb17, lbl17, '→', na17, '· ok' if nb17 == 2 and 'Repor todos (2)' in lbl17 and na17 == 0 else '· ERRO')
    pg.close()
    # O18: sobem com as baixas — o SGA está fora hoje; o Chet faz bem mais pontos nos jogos sem ele
    d18 = seeded(); T18 = d18['tables']; T18['runs'][0]['fictitious'] = False
    T18['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T18['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    T18['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T18['chain_results'] = []
    T18['injuries'] = [{'id': 'sga', 'name': 'Shai Gilgeous-Alexander', 'team': 'OKC', 'status': 'out', 'label': 'Out', 'detail': 'Knee', 'comment': '', 'return_date': None, 'updated_at': '2026-10-20T14:30:00Z'}]
    for p_ in T18['nba_players']:
        if p_['id'] == 'chet':
            a_ = p_['avg']; p_['avg'] = dict(a_, sem={'sga': [5, 34, round(a_['pts'] + 7, 1), a_.get('reb', 8), a_.get('ast', 2), 1, 1, 2, 9, 18, 2]})
    pg = new_page(b, d18)
    pg.clock.set_fixed_time('2026-10-20T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(6000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    fs18 = ' '.join(pg.locator('#tab-hoje .fold-s').all_inner_texts())
    if pg.locator('#tab-hoje .fold.shut button[data-k="lesoes"]').count(): pg.click('#tab-hoje button[data-k="lesoes"]'); pg.wait_for_timeout(400)
    sec18 = pg.locator('#tab-hoje .inj-sec').filter(has_text='Sobem com as baixas')
    t18 = ' '.join(sec18.all_inner_texts()).replace('\n', ' ')
    if sec18.count(): sec18.first.scroll_into_view_if_needed(); sec18.first.screenshot(path=str(shots / 'sobem-baixas.png'))
    ok18 = 'sobe com baixas' in fs18 and 'Holmgren' in t18 and 'sem o Gilgeous-Alexander' in t18 and '+7,0 PTS' in t18 and 'tens · 2 usos' in t18
    print('O18 sobem com as baixas:', fs18[:120], '|', t18[:200], '· ok' if ok18 else '· ERRO')
    pg.close()
    # O8: link especial #ler (automatização dos Atalhos às 7:00): o admin abre o site e a leitura de todos os dias começa sozinha
    d8 = seeded(); T8 = d8['tables']; T8['runs'][0]['fictitious'] = False
    T8['members'].append({'user_id': 'u-eu', 'role': 'admin'}); T8['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa'})
    T8['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T8['chain_results'] = []; T8['injuries'] = []
    pg = new_page(b, d8)
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    pg.clock.set_fixed_time('2026-10-21T07:00:00Z')
    pg.goto('https://site.test/#ler'); pg.wait_for_timeout(500)
    if pg.locator('#auEmail').is_visible(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_url('https://nbatopshot.com/**', timeout=20000)
    j8 = json.loads(base64.urlsafe_b64decode((pg.evaluate('window.name').split(':', 1)[1] + '===')).decode())
    print('O8 leitura automática #ler:', j8.get('do'), len(j8.get('accs') or []), '· ok' if j8.get('do') == ['ranks', 'picks', 'lu', 'hist'] and j8.get('accs') else '· ERRO')
    pg.close()
    # O9: jogar para (Ajustes → Preferências, uma linha por conta): "5V" na principal muda o plano dela e fica guardado
    d9 = seeded(); T9 = d9['tables']; T9['runs'][0]['fictitious'] = False
    T9['runs'][0]['prizes'] = [{'wins': 5, 'value': 7, 'label': 'pack'}, {'wins': 9, 'value': 28, 'label': 'pack'}, {'wins': 11, 'value': 365, 'label': 'pack'}]
    T9['members'].append({'user_id': 'u-eu', 'role': 'member'}); T9['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'smurfs': [{'id': 's1', 'topshot_username': 'terose'}]})
    T9['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T9['chain_results'] = []; T9['injuries'] = []
    pg = new_page(b, d9)
    pg.clock.set_fixed_time('2026-10-19T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    go_aj(pg); pg.wait_for_timeout(300); go_sub(pg, 'ajustes', 'prefs'); pg.wait_for_timeout(500)
    rows9 = [' '.join(t.split()) for t in pg.locator('#tab-ajustes .goal-acc').all_inner_texts()]
    pg.click('#tab-ajustes .goal-acc button[data-acc="main"][data-v="5"]'); pg.wait_for_timeout(1500)
    pg.click('#tab-ajustes .goal-acc button[data-acc="s1"][data-v="max"]'); pg.wait_for_timeout(1500)
    on9 = pg.locator('#tab-ajustes .goal-acc button[aria-pressed="true"]').all_inner_texts()
    card9 = pg.locator('#tab-ajustes .card').filter(has=pg.locator('h2', has_text='Jogar para'))
    card9.screenshot(path=str(shots / 'jogar-ajustes.png'))
    pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(300); card9.screenshot(path=str(shots / 'jogar-ajustes-escuro.png')); pg.emulate_media(color_scheme='light')
    go_run(pg); pg.wait_for_timeout(1500)
    a1 = pg.locator('#tab-run .run-board .aro-col').count(); gl = pg.locator('#tab-run .run-board .goal-line').inner_text() if pg.locator('#tab-run .run-board .goal-line').count() else ''
    pg.wait_for_timeout(2500)
    g9 = json.loads(store(pg, "((__FAKE_DB.tables.user_runs.find(u => u.run_id === 'run-1') || {}).plan || {})"))
    print('O9 jogar para:', rows9, on9, a1, gl, g9.get('goal'), ((g9.get('smurfs') or {}).get('s1') or {}).get('goal'),
          '· ok' if rows9 == ['gandapanasco Prémios da run Classificação 5V 9V 11V', 'terose Prémios da run Classificação 5V 9V 11V'] and on9 == ['5V', 'Classificação'] and a1 == 1 and '5 vitórias' in gl and g9.get('goal') == 5 and g9['smurfs']['s1']['goal'] == 'max' else '· ERRO')
    pg.close()
    # O10: Vender → Poupar com filtros: por defeito só a mesma raridade ou acima e usos pelo ASP com folga; "Raridade
    # mais baixa" deixa trocar um Rare por um Common que dê os mesmos usos (pelo ASP com folga); "Subir de raridade"
    # mostra trocas para uma raridade acima sem pagar mais
    pA, pB = list(roster['players'])[0], list(roster['players'])[1]
    d10 = seeded(); T10 = d10['tables']; T10['runs'][0]['fictitious'] = False
    T10['members'].append({'user_id': 'u-eu', 'role': 'member'})
    col10 = {'sets': {}, 'items': {'f1': {'p': pA, 's': 'Throwdowns', 'a': 'main', 'n': 529, 'm': 99}, 'f2': {'p': pB, 's': 'Base Set', 'a': 'main', 'n': 61, 'm': 9999}}, 'players': {}, 'accounts': {'main': {'moments': 2}}, 'read_at': '2026-10-19T10:00:00Z'}
    T10['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'collection': col10})
    T10['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T10['chain_results'] = []; T10['injuries'] = []
    # raridades como o Top Shot as escreve ("MOMENT_TIER_RARE"); o Rare à venda tem ASP baixo ($15): os 2 usos vêm da raridade
    ed10 = {'at': '2026-10-19T10:00:00Z', 'p': {pA: [['Throwdowns', '', 'MOMENT_TIER_RARE', 800, None, None, None, None, None, 1200, [], 1000]], pB: [['Base Set', '', 'MOMENT_TIER_COMMON', 200, None, None, None, None, None, 300]]},
            'mk': {pA: [[2, 500, 'MOMENT_TIER_RARE', 1500, 'Metallic Gold LE', ''], [2, 150, 'MOMENT_TIER_COMMON', 1200, 'Hustle', ''], [2, 100, 'MOMENT_TIER_COMMON', 2500, 'Clamps', '']], pB: [[4, 250, 'MOMENT_TIER_LEGENDARY', 4000, 'Holo Icon', '']]}}
    pg = new_page(b, d10)
    pg.add_init_script("try { localStorage.setItem('fb-ed', " + json.dumps(json.dumps(ed10)) + "); localStorage.removeItem('fb-sellf'); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-19T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-mercado'); pg.wait_for_timeout(400); pg.click('#tab-mercado button[data-action="sub"][data-sub="vender"]'); pg.wait_for_timeout(600)
    pg.select_option('#sellTabSel', 'poupar'); pg.wait_for_timeout(500)
    rd = lambda: [' '.join(t.split()) for t in pg.locator('#sellList .sell-row').all_inner_texts()]
    r0 = rd()
    f0 = pg.locator('#tab-mercado .sell-fbar').inner_text()
    # a oferta mais alta (vende-se já): na linha e na folha da troca
    pg.locator('#sellList .sell-row').first.click(); pg.wait_for_timeout(400); sw10 = ' '.join(pg.locator('#sheetPanel').inner_text().split()); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#tab-mercado button[data-action="sell-fsheet"]'); pg.wait_for_timeout(400)
    pg.locator('#sheetPanel').screenshot(path=str(shots / 'vender-filtros-folha.png'))
    pg.click('#sheetPanel input[data-sellf="down"]'); pg.wait_for_timeout(400); r1 = rd()
    pg.click('#sheetPanel input[data-sellf="up"]'); pg.wait_for_timeout(400); r2 = rd()
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300); f2 = pg.locator('#tab-mercado .sell-fbar').inner_text()
    pg.locator('#tab-mercado .card').first.screenshot(path=str(shots / 'vender-filtros.png'))
    # Vendas rápidas: conta com a oferta mais alta (vendes já); na folha, o que poupavas se esperasses e quanto custa vender já
    pg.click('#tab-mercado button[data-action="sell-fsheet"]'); pg.wait_for_timeout(300)
    pg.click('#sheetPanel input[data-sellf="down"]'); pg.click('#sheetPanel input[data-sellf="up"]'); pg.click('#sheetPanel input[data-sellf="fast"]'); pg.wait_for_timeout(400)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    r3 = rd(); f3 = pg.locator('#tab-mercado .sell-fbar').inner_text()
    pg.locator('#tab-mercado .card').first.screenshot(path=str(shots / 'vender-rapidas.png'))
    pg.locator('#sellList .sell-row').first.click(); pg.wait_for_timeout(400); sw3 = ' '.join(pg.locator('#sheetPanel').inner_text().split())
    pg.locator('#sheetPanel').screenshot(path=str(shots / 'vender-rapidas-folha.png')); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.select_option('#sellTabSel', 'naousadas'); pg.wait_for_timeout(400); f4 = 'Vendas rápidas' if pg.locator('#sellPxSel').input_value() == 'fast' and pg.locator('#tab-mercado .sell-fbar').count() == 0 else ''
    ok3 = len(r3) == 1 and 'Vendes já por $10' in r3[0] and '+$4,50' in r3[0] and 'Vendas rápidas' in f3 and 'Vendes já a tua (oferta mais alta)' in sw3 and 'Se esperares (low ask) $12' in sw3 and 'Vender já custa-te −$1,90' in sw3 and 'Vendas rápidas' in f4
    print('O10 vendas rápidas:', r3, '|', sw3[-260:], '· ok' if ok3 else '· ERRO')
    pg.evaluate("localStorage.removeItem('fb-sellf')")
    nA, nB = roster['players'][pA]['name'], roster['players'][pB]['name']
    ok10 = '(já: $10)' in r0[0] and 'Oferta mais alta (vendes já) $10' in sw10 and 'oferta já $10' in sw10 and 'Mesma raridade ou acima' in f0 and 'com subidas' in f2 and len(r0) == 1 and '$5' in r0[0] and len(r1) == 1 and 'Common' in r1[0] and '$1' in r1[0] and len(r2) == 2 and any('Sobe para Legendary' in x for x in r2)
    print('O10 vender com filtros:', r0, '|', r1, '|', r2, '· ok' if ok10 else '· ERRO')
    pg.close()

    # O12: Vender → Repetidas por raridade e só as que o plano não usa: Rare + 2 Commons → 1 Common a mais; 2 Rares + Common
    # → 1 Rare a mais (e vem primeiro: as mais raras primeiro). Só com uma conta (9 dez): os usos são os da melhor carta,
    # por isso a Common ao lado do Rare também está a mais (2 cartas a mais cada); com smurfs um Rare e um Common não
    d12 = seeded(); T12 = d12['tables']; T12['runs'][0]['fictitious'] = False
    T12['members'].append({'user_id': 'u-eu', 'role': 'member'})
    col12 = {'sets': {}, 'items': {'f1': {'p': pA, 's': 'Throwdowns', 'a': 'main', 'n': 529, 'm': 99}, 'f2': {'p': pA, 's': 'Base Set', 'a': 'main', 'n': 61, 'm': 9999}, 'f3': {'p': pA, 's': 'Base Set', 'a': 'main', 'n': 62, 'm': 9999},
                                     'f4': {'p': pB, 's': 'Throwdowns', 'a': 'main', 'n': 12, 'm': 99}, 'f6': {'p': pB, 's': 'Throwdowns', 'a': 'main', 'n': 13, 'm': 99}, 'f5': {'p': pB, 's': 'Base Set', 'a': 'main', 'n': 7, 'm': 9999}}, 'players': {}, 'accounts': {'main': {'moments': 6}}, 'read_at': '2026-10-19T10:00:00Z'}
    T12['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'collection': col12})
    T12['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {'played': {run['days'][0]['date']: {'done': True, 'result': 'win', 'lineup': [pA, pB]}}}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T12['chain_results'] = []; T12['injuries'] = []
    ed12 = {'at': '2026-10-19T10:00:00Z', 'p': {pA: [['Throwdowns', '', 'MOMENT_TIER_RARE', 800, None, None, None, None, None, 1200, []], ['Base Set', '', 'MOMENT_TIER_COMMON', 200, None, None, None, None, None, 300, [], 200]],
            pB: [['Throwdowns', '', 'MOMENT_TIER_RARE', 800, None, None, None, None, None, 1500, []], ['Base Set', '', 'MOMENT_TIER_COMMON', 200, None, None, None, None, None, 250, []]]}}
    pg = new_page(b, d12)
    pg.add_init_script("try { localStorage.setItem('fb-ed', " + json.dumps(json.dumps(ed12)) + "); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-21T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-mercado'); pg.wait_for_timeout(400); pg.click('#tab-mercado button[data-action="sub"][data-sub="vender"]'); pg.wait_for_timeout(600)
    pg.select_option('#sellTabSel', 'repetidas'); pg.wait_for_timeout(500)
    r12 = [' '.join(t.split()) for t in pg.locator('#sellList .sell-row').all_inner_texts()]
    sh12 = ''; tg12 = []
    if len(r12) > 1: pg.locator('#sellList .sell-row').nth(1).click(); pg.wait_for_timeout(400); sh12 = ' '.join(pg.locator('#sheetPanel').inner_text().split()); tg12 = pg.locator('#sheetPanel .sell-card .badge').all_inner_texts()
    nA12, nB12 = roster['players'][pA]['name'], roster['players'][pB]['name']
    ok12 = 'oferta já $4' in r12[1] and len(r12) == 2 and nB12 in r12[0] and nA12 in r12[1] and all('2 cartas a mais' in x for x in r12) and sorted(tg12) == ['a mais', 'a mais', 'fica']
    print('O12 repetidas por raridade:', r12, '|', tg12, '· ok' if ok12 else '· ERRO')
    pg.close()
    # O11: na Jornada, a ficha de um jogador do lineup tem "Cartas": as cartas que tens dele, em que noites cada conta o
    # usa e "Ver se compensa um 2.º Moment"
    d11 = seeded(); T11 = d11['tables']; T11['runs'][0]['fictitious'] = False
    T11['members'].append({'user_id': 'u-eu', 'role': 'member'})
    ids11 = list(roster['players'])[:16]
    col11 = {'sets': {'Metallic Gold LE': {'tier': 'Rare'}}, 'items': {'g%d' % k: {'p': pid, 's': 'Metallic Gold LE', 'a': 'main', 'n': 10 + k, 'm': 99} for k, pid in enumerate(ids11)}, 'players': {pid: {'ids': ['g%d' % k], 'tierUses': 2} for k, pid in enumerate(ids11)}, 'read_at': '2026-10-19T10:00:00Z'}
    T11['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'collection': col11, 'smurfs': [{'id': 's1', 'topshot_username': 'terose'}]})
    T11['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in ids11}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T11['chain_results'] = []; T11['injuries'] = []
    pg = new_page(b, d11)
    pg.clock.set_fixed_time('2026-10-19T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.locator('#tab-hoje [data-action="player"]').first.click(); pg.wait_for_timeout(800)
    tabs11 = pg.locator('#sheetPanel .ptabs button').all_inner_texts()
    pg.click('#sheetPanel .ptabs button[data-v="cartas"]'); pg.wait_for_timeout(300)
    c11 = pg.locator('#sheetPanel [data-ptab="cartas"]').inner_text().replace('\n', ' | ')
    pg.locator('#sheetPanel').screenshot(path=str(shots / 'ficha-cartas.png'))
    print('O11 cartas na ficha da Jornada:', tabs11, c11[:200], '· ok' if 'Cartas' in tabs11 and 'Metallic Gold LE' in c11 and 'Moment' in c11 else '· ERRO')
    pg.close()
    # K3: Classificação do grupo mal os jogos acabam: o Rui não abriu a app, mas partilhou o lineup do dia 2 (principal e
    # smurf): o resultado sai das fichas da ESPN, mais claro (por confirmar); a smurf tem a sua linha
    dbk = k_db(plan2, {pid: 1 for pid in lu1}); Tk = dbk['tables']
    if not any(m['user_id'] == 'u-rui' for m in Tk['members']): Tk['members'].append({'user_id': 'u-rui', 'role': 'member'})
    Tk['profiles'] = [x for x in Tk['profiles'] if x['user_id'] != 'u-rui'] + [{'user_id': 'u-rui', 'display_name': 'Rui', 'topshot_username': 'rui_ts', 'flow_address': '0x00000000000000c1', 'smurfs': [{'id': 's9', 'topshot_username': 'rui_smurf', 'flow_address': '0x00000000000000c2'}]}]
    Tk['runs'][0]['chain_run_id'] = 'c1'
    [m.update({'role': 'admin'}) for m in Tk['members'] if m['user_id'] == 'u-eu']  # só quem gere o grupo lê lugares e preços
    Tk['summaries'] = [{'user_id': 'u-rui', 'run_id': 'run-1', 'wins': 0, 'losses': 1, 'expected': 4.2, 'prize_probs': [], 'days': {d1: 'loss'}, 'next_p': 0.5, 'updated_at': '2026-10-21T22:00:00Z',
                        'share': {'accs': {'main': {'days': {d1: 'loss'}, 'lu': {d2: lu2}}, 's9': {'label': 'rui_smurf', 'wins': 0, 'losses': 0, 'expected': 3.1, 'prize_probs': [], 'days': {}, 'next_p': 0.4, 'lu': {d2: ['jokic', 'mitchell', 'ant', 'luka', 'curry']}}}}}]
    Tk['chain_results'] = [{'user_id': 'u-rui', 'account': 's9', 'game_id': 'g1', 'chain_run_id': 'c1', 'date': d1, 'points': 101, 'win': False, 'lineup': ['Jalen Brunson']}]
    calls = []
    pg = new_page(b, dbk)
    pg.route('https://site.api.espn.com/**', k_route({'GSW': [ath('Stephen Curry', 30, '7-14')], 'LAL': [ath('Luka Dončić', 33, '5-11')], 'MIN': [ath('Anthony Edwards', 27, '4-9')], 'CLE': [ath('Donovan Mitchell', 25, '2-6')], 'DEN': [ath('Nikola Jokić', 26, '1-2')]}, calls))
    pg.clock.set_fixed_time('2026-10-22T08:30:00Z')
    import base64 as _b64
    ranks_k3 = {'v': 1, 'at': '2026-10-22T08:00:00Z', 'run': {'id': 'run-nba-classic-2026-10-20', 'name': 'CLASSIC - RUN 1'}, 'total': 2601, 'cut': {'50': 2, '250': 2},
                'accs': [{'a': '00000000000000c2', 'found': True, 'rank': 12, 'wins': 2, 'user': 'rui_smurf'}, {'a': '00000000000000c1', 'found': True, 'rank': 574, 'wins': 1, 'user': 'rui_real'}],
                'bands': [[1, 1, 200000, ''], [11, 30, 5000, ''], [151, 250, 200, '']], 'qual': 50,
                'days': [{'id': 'c-d2', 'date': d2, 'final': True, 'total': 2343, 'accs': {'00000000000000c1': {'rank': 26, 'won': True}, '00000000000000c2': {'rank': 80, 'won': False}}, 'asked': ['00000000000000c1', '00000000000000c2']}], 'px': {'at': '2026-10-22T07:30:00Z', 'p': {**{'x%d' % i: [100, None, None] for i in range(60)}, **{p_['id']: [100, (700 + 10 * i_) if i_ % 2 else None, None] for i_, p_ in enumerate(Tk['nba_players'])}, 'curry': [250, 1890, None]}, 'u': {**{'x%d' % i: [100, 300, 900 if i % 3 else None, None] for i in range(30)}, **{p_['id']: [100, 600, 1500, None] for p_ in Tk['nba_players']}}, 'miss': ['brunson']}}
    pg.goto('https://site.test/#fbranks=' + _b64.urlsafe_b64encode(json.dumps(ranks_k3).encode()).decode().rstrip('=')); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_function('() => ((__FAKE_DB.tables.user_runs[0].plan.played || {})["%s"] || {}).done' % d2, timeout=15000); pg.wait_for_timeout(500)
    pg.click('#t-grupo'); pg.wait_for_timeout(1500)
    rows_k3 = [x.replace('\n', ' | ') for x in pg.locator('#tab-grupo .gc tbody tr').all_inner_texts()]
    print('K3 lugares:', pg.locator('#tab-grupo').inner_text().replace('\n', ' | ')[:700])
    # nomes para copiar: o que o Top Shot dá pela carteira manda (✓); se o perfil diz outro, avisa
    nm_k3 = [x.replace('\n', ' ') for x in pg.locator('#tab-grupo .ts-names .ts-name').all_inner_texts()]
    if nm_k3: pg.locator('#tab-grupo .card').filter(has_text='Nomes no Top Shot').screenshot(path=str(shots / 'nomes-confirmados.png'))
    print('K3 nomes confirmados:', nm_k3, '· ok' if any('rui_real' in x and '✓' in x and 'no perfil: rui_ts' in x for x in nm_k3) and any('rui_smurf' in x and '✓' in x and 'perfil' not in x for x in nm_k3) else '· ERRO')
    print('K3 classificação:', ' // '.join(r[:90] for r in rows_k3), '· células ganhas:', pg.locator('#tab-grupo .gc td.c.w').count())
    print('K3 o meu resumo:', store(pg, '(() => { const x = __FAKE_DB.tables.summaries.find(r => r.user_id === "u-eu"); return x ? { days: x.days, accs: x.share && x.share.accs && Object.fromEntries(Object.entries(x.share.accs).map(([k, v]) => [k, { days: v.days, lu: v.lu }])) } : null; })()'))
    pg.screenshot(path=str(shots / 'grupo-smurfs.png'), full_page=True)
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200); pg.screenshot(path=str(shots / 'grupo-grelha.png'), full_page=True); print('K3 largura grelha:', width(pg))
    pg.locator('#tab-grupo .gc tr[data-acc="s9"]').click(); pg.wait_for_timeout(300)
    print('K3 folha da smurf:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:260])
    # preços lidos no Top Shot (vêm com os lugares): ficha do jogador e resumo publicado
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    pg.click('#t-plantel'); pg.wait_for_timeout(500)
    pg.select_option('#plFilt', 'todos'); pg.wait_for_timeout(300)  # (2 dez) por defeito só quem tem peso no dia
    pg.locator('#plBody .pl-card').filter(has_text='Curry').first.click(); pg.wait_for_timeout(500)
    print('K3 mercado Curry (Top Shot):', pg.locator('#sheetPanel .mkt-box').inner_text().replace('\n', ' | ') if pg.locator('#sheetPanel .mkt-box').count() else '-')
    print('K3 preços publicados:', store(pg, '(() => { const x = __FAKE_DB.tables.summaries.find(r => r.user_id === "u-eu"); return x && x.share && x.share.px ? x.share.px.p : null; })()'))
    tables_k3 = pg.evaluate('JSON.stringify(__FAKE_DB.tables)')
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    # com preços lidos (≥50 jogadores): as compras só sugerem quem tem um Rare à venda, e mostram o preço
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg.wait_for_timeout(300)
    pg.click('#tab-mercado button[data-action="buy-run"]'); pg.wait_for_selector('#buyOut .buy-row, #buyOut .note', timeout=30000); pg.wait_for_timeout(300)
    print('K3 compras com preços:', pg.locator('#buyOut').inner_text().replace('\n', ' | ')[:420])
    # quem ainda não tens leva «Novo»; com os preços pelos usos (leitor v39) aparece o escalão de 3 usos
    # um jogador que já tens, num escalão acima: «1.º Rare · +1 uso»
    up1 = [x for x in pg.locator('#buyOut .badge.nth').all_inner_texts()]
    print('K3 compras: etiquetas dos teus:', up1[:4])
    print('K3 compras: Novo e 3 usos:', pg.locator('#buyOut .badge.new').count(), pg.locator('#buyUsesSel option[value="3"]').count(), '· ok' if pg.locator('#buyOut .badge.new').count() > 0 and pg.locator('#buyUsesSel option[value="3"]').count() == 1 else '· ERRO')
    # compras por valor: cada linha com escalão, preço e o que rende por dólar; a ordem é a desses números
    import re as _re
    _num = lambda t: float(_re.search(r'(\d+(?:,\d+)?)', t).group(1).replace(',', '.')) if t and _re.search(r'\d', t) else None
    buy_rows = lambda: pg.evaluate('''() => [...document.querySelectorAll('#buyOut .card:not(.buy-cart) .buy-row')].map(r => ({ nm: (r.querySelector('.nm') || {}).textContent, tier: (r.querySelector('.tpill') || {}).textContent, ask: (r.querySelector('.mkt b') || {}).textContent || '', per: (r.querySelector('.buy-per') || {}).textContent || '', up: ((r.querySelector('.bg') || {}).textContent.match(/▲\s*([\d,]+)/) || [])[1] || '' }))''')
    R1 = buy_rows(); pers = [_num(x['per']) for x in R1 if x['per']]
    print('K3 compras por valor:', [(x['nm'], x['tier'], x['ask'], x['per']) for x in R1][:3], '| ok:', len(R1) >= 3 and all((x['tier'] in ('Common', 'Rare', 'All-Star', 'Legendary') or x['tier'].startswith('Common · ')) and x['ask'].startswith('$') for x in R1) and len(pers) >= 2 and pers == sorted(pers, reverse=True) and pg.locator('#buyUsesSel').input_value() == '0' or ('ERRO', R1))
    # (5 dez, o Cedric Coward) com 2 usos, o mais barato aqui é uma Common que os ganha pelo ASP ($6 contra Rare a partir de $7):
    # diz «Common · Starter», não «Rare»
    st_ = [x for x in R1 if x['tier'] == 'Common · Starter']
    print('K3 Common com 2 usos pelo ASP:', [(x['nm'], x['tier'], x['ask']) for x in st_][:2], '· ok' if all(x['ask'] == '$6' for x in st_) and not any(x['tier'] == 'Rare' and x['ask'] == '$6' for x in R1) else '· ERRO')  # na lista «Qualquer» pode não haver nenhum; o filtro abaixo testa-o a sério
    # (5 dez) no filtro do escalão: «Rare» só Rares; «Common · Starter (2 usos)» só as Common com 2 usos pelo ASP
    opts_ = pg.locator('#buyUsesSel option').all_inner_texts()
    pg.select_option('#buyUsesSel', '2s'); pg.wait_for_timeout(200); pg.click('#tab-mercado button[data-action="buy-run"]'); pg.wait_for_selector('#buyOut .buy-row, #buyOut .note', timeout=30000); pg.wait_for_timeout(300)
    Rs_ = buy_rows()
    pg.select_option('#buyUsesSel', '2'); pg.wait_for_timeout(200); pg.click('#tab-mercado button[data-action="buy-run"]'); pg.wait_for_selector('#buyOut .buy-row, #buyOut .note', timeout=30000); pg.wait_for_timeout(300)
    Rr_ = buy_rows()
    print('K3 filtro Starter / Rare:', opts_, [(x['tier'], x['ask']) for x in Rs_][:2], [(x['tier'], x['ask']) for x in Rr_][:2],
          '· ok' if 'Common · Starter (2 usos)' in opts_ and Rs_ and all(x['tier'] == 'Common · Starter' for x in Rs_) and Rr_ and all(x['tier'] == 'Rare' and _num(x['ask']) >= 7 for x in Rr_) else '· ERRO')
    pg.select_option('#buyUsesSel', '0'); pg.wait_for_timeout(200); pg.click('#tab-mercado button[data-action="buy-run"]'); pg.wait_for_selector('#buyOut .buy-row, #buyOut .note', timeout=30000); pg.wait_for_timeout(300)
    # "Mais ganho": a lista pede-se outra vez e vem por ordem do que a run sobe
    pg.select_option('#buySortSel', 'gain'); pg.wait_for_timeout(300)
    cleared = pg.locator('#buyOut .buy-row').count() == 0
    pg.click('#tab-mercado button[data-action="buy-run"]'); pg.wait_for_selector('#buyOut .buy-row, #buyOut .note', timeout=30000); pg.wait_for_timeout(300)
    R2 = buy_rows(); ups = [_num(x['up']) for x in R2 if x['up']]
    print('K3 compras por ganho:', [(x['nm'], x['tier'], x['up']) for x in R2][:3], '| ok:', cleared and len(ups) >= 2 and ups == sorted(ups, reverse=True) and 'por dólar' not in pg.locator('#buyOut .buy-intro').inner_text() or ('ERRO', cleared, R2))
    # carrinho: com um valor para gastar, o conjunto que cabe nele e o que a run ganha com todos juntos
    pg.select_option('#buySortSel', 'value'); pg.wait_for_timeout(200)
    pg.fill('#buyBudget', '5'); pg.click('#tab-mercado button[data-action="buy-run"]'); pg.wait_for_selector('#buyOut .buy-cart', timeout=60000); pg.wait_for_timeout(300)
    cart = pg.evaluate('''() => { const c = document.querySelector('#buyOut .buy-cart'); return { head: c.querySelector('.list-head').textContent, gain: (c.querySelector('.cart-gain') || {}).textContent || '', items: [...c.querySelectorAll('.cart-row')].map(r => [r.querySelector('.nm').textContent, r.querySelector('.tpill').textContent, r.querySelector('b.num').textContent]) }; }''')
    spent = sum(_num(x[2]) for x in cart['items'])
    rest = [_num(x['ask']) for x in buy_rows()]
    print('K3 carrinho com $5:', cart['head'], '|', cart['items'], '|', cart['gain'][:90], '| ok:', 'Com $5' in cart['head'] and 1 <= len(cart['items']) <= 4 and spent <= 5.001 and len(set(x[0] for x in cart['items'])) == len(cart['items']) and '→' in cart['gain'] and all(a is not None and a <= 5.001 for a in rest) or ('ERRO', spent, rest))
    pg.locator('#buyOut .cart-row').first.click(); pg.wait_for_timeout(500)
    print('K3 carrinho → ficha da compra:', pg.locator('#sheetTitle').inner_text(), '| ok:', pg.locator('#sheetPanel button[data-action="buy-player"]').count() == 1 and cart['items'][0][0] in pg.locator('#sheetPanel').inner_text() or 'ERRO')
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    pg.screenshot(path=str(shots / 'compras-carrinho.png'), full_page=True)
    pg.fill('#buyBudget', ''); pg.wait_for_timeout(100)
    pg.route('https://nbatopshot.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>ts</body></html>'))
    go_aj(pg); pg.wait_for_timeout(300); go_sub(pg, 'ajustes', 'admin'); pg.wait_for_timeout(400); pg.click('#tab-ajustes button[data-action="ranks-go"][data-do^="px"]'); pg.wait_for_url('https://nbatopshot.com/**', timeout=5000)
    job = json.loads(_b64.urlsafe_b64decode((pg.evaluate('window.name').split(':', 1)[1] + '===')).decode())
    print('K3 pedido ao Top Shot:', len(job['accs']), 'contas ·', len(job.get('pl') or []), 'jogadores para preços · 1.º:', (job.get('pl') or [None])[0])
    # a app do ecrã principal (ou outro aparelho) não tem o que o Safari guardou: os preços e lugares vêm do meu resumo
    # e não se perdem quando ela publica o resumo dela
    db2 = dict(dbk); db2['tables'] = json.loads(tables_k3)
    [m.update({'role': 'member'}) for m in db2['tables']['members'] if m['user_id'] == 'u-eu']
    pg2 = new_page(b, db2); pg2.route('https://site.api.espn.com/**', lambda r: r.fulfill(status=404, body='')); pg2.clock.set_fixed_time('2026-10-22T08:40:00Z')
    pg2.goto('https://site.test/'); pg2.wait_for_timeout(500)
    pg2.fill('#auEmail', 'eu@x.pt'); pg2.fill('#auPass', 'segredo1'); pg2.click('#auSubmit'); pg2.wait_for_timeout(4000)
    print('K3 outro aparelho: preços no resumo:', store(pg2, '(() => { const x = __FAKE_DB.tables.summaries.find(r => r.user_id === "u-eu"); return !!(x && x.share && x.share.px && x.share.px.p.curry); })()'), '· lugares no resumo:', store(pg2, '(() => { const x = __FAKE_DB.tables.summaries.find(r => r.user_id === "u-eu"); return !!(x && x.share && x.share.ranks); })()'), '· guardados aqui:', pg2.evaluate("!!localStorage.getItem('fb-px')"))
    pg2.click('#t-grupo'); pg2.wait_for_timeout(800)
    print('K3 membro sem o botão dos lugares:', pg2.locator('button[data-action="ranks-go"]').count() == 0)
    pg2.close()
    # O lineup mantido de hoje não anda às voltas. Aqui o plano guarda quase todos para outros dias e hoje fica com
    # um só jogador; noutro aparelho, o cálculo com esse lineup mantido enchia-o, a verificação voltava ao de um, e os
    # dois trocavam sem parar (cada volta gravava o plano e crescia o histórico do dia).
    d3k = run['days'][2]['date']
    for seedLoop in (False, True):
        db4 = dict(dbk); db4['tables'] = json.loads(tables_k3); pl4 = db4['tables']['user_runs'][0]['plan']
        # (28 dez) o cenário é «hoje só um jogador mantido»: fica posto aqui (o plano já não tem de chegar lá sozinho)
        if not (pl4.get('hold') or {}).get('ids'): pl4['hold'] = {'d': d3k, 'ids': ['lebron']}; pl4.setdefault('lhist', {})[d3k] = [{'t': '2026-10-22T08:30:00.000Z', 'k': 'start', 'ids': ['lebron']}]
        hold0 = list((pl4.get('hold') or {}).get('ids') or [])
        if seedLoop:  # chega já com as voltas que o erro deixou: o histórico fica limpo e o lineup pára
            five = ['maxey', 'cade', 'sga', 'lebron', 'brunson']; E_ = lambda k, ids: {'t': '2026-10-22T08:35:00.000Z', 'k': k, 'ids': ids, 'outs': [], 'ins': [], 'prev': [], 'why': []}
            pl4['lhist'] = {d3k: [{'t': '2026-10-22T08:30:00.000Z', 'k': 'start', 'ids': hold0}] + [E_('out', five), E_('upd', hold0)] * 6 + [E_('out', five)]}; pl4['hold'] = {'d': d3k, 'ids': five}
        pg4 = new_page(b, db4); pg4.route('https://site.api.espn.com/**', lambda r: r.fulfill(status=404, body='')); pg4.clock.set_fixed_time('2026-10-22T08:40:00Z')
        pg4.goto('https://site.test/'); pg4.wait_for_timeout(500)
        pg4.fill('#auEmail', 'eu@x.pt'); pg4.fill('#auPass', 'segredo1'); pg4.click('#auSubmit'); pg4.wait_for_timeout(8000)
        lh = lambda: json.loads(store(pg4, '((__FAKE_DB.tables.user_runs[0].plan.lhist || {})["%s"] || []).map(e => e.k + ":" + (e.ids || []).length)' % d3k))
        h1 = lh(); hold1 = store(pg4, '(__FAKE_DB.tables.user_runs[0].plan.hold || {}).ids'); pg4.wait_for_timeout(6000); h2 = lh(); hold2 = store(pg4, '(__FAKE_DB.tables.user_runs[0].plan.hold || {}).ids')
        print('K3 lineup mantido sem voltas' + (' (chega com voltas)' if seedLoop else '') + ': à chegada', len(pl4['hold']['ids']), 'jogador(es) · histórico', h1, '→', h2, '· mantido', hold1, '· ok' if len(h2) <= 4 and h1 == h2 and hold1 == hold2 else '· ERRO')
        pg4.close()
    # custo real: com as ofertas lidas (leitor v35), um Rare que se revende quase ao preço custa pouco e passa à frente
    # dos Common sem oferta; a linha mostra o custo real e a ordem é a do "por dólar" desse custo
    db3 = dict(dbk); db3['tables'] = json.loads(tables_k3)
    P3 = next(x for x in db3['tables']['summaries'] if x['user_id'] == 'u-eu')['share']['px']['p']
    for pid_ in list(P3): c_ = P3[pid_][:3]; P3[pid_] = c_ + [None, round(c_[1] * 0.97) if c_[1] else None, None]
    pg3 = new_page(b, db3); pg3.route('https://site.api.espn.com/**', lambda r: r.fulfill(status=404, body='')); pg3.clock.set_fixed_time('2026-10-22T08:40:00Z')
    pg3.goto('https://site.test/'); pg3.wait_for_timeout(500)
    pg3.fill('#auEmail', 'eu@x.pt'); pg3.fill('#auPass', 'segredo1'); pg3.click('#auSubmit'); pg3.wait_for_timeout(4000)
    pg3.click('#t-mercado'); pg3.wait_for_timeout(300); pg3.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]'); pg3.wait_for_timeout(300)
    pg3.click('#tab-mercado button[data-action="buy-run"]'); pg3.wait_for_selector('#buyOut .buy-row, #buyOut .note', timeout=40000); pg3.wait_for_timeout(300)
    R3 = pg3.evaluate('''() => [...document.querySelectorAll('#buyOut .card:not(.buy-cart) .buy-row')].map(r => ({ nm: (r.querySelector('.nm') || {}).textContent, ask: (r.querySelector('.mkt b') || {}).textContent || '', per: (r.querySelector('.buy-per') || {}).textContent || '' }))''')
    pers3 = [_num(x['per']) for x in R3 if x['per']]
    # o grupo não revende: a lista conta o preço (sem "custo real"); a oferta só aparece na ficha da compra
    print('K3 com ofertas lidas:', [(x['nm'], x['ask'], x['per']) for x in R3][:3], '| ok:', len(R3) >= 2 and 'custo real' not in pg3.locator('#buyOut').inner_text() and pers3 == sorted(pers3, reverse=True) and 'leitor para a v35' not in pg3.locator('#plSub').inner_text() or ('ERRO', R3))
    pg3.locator('#buyOut .card:not(.buy-cart) .buy-row').first.click(); pg3.wait_for_timeout(500)
    tiles = pg3.locator('#sheetPanel .bd-tiles').inner_text()
    print('K3 oferta na ficha da compra:', tiles.replace('\n', ' | ')[-80:], '| ok:', 'custo real' not in tiles or 'ERRO')
    pg3.click('#sheetPanel button[data-action="close-sheet"]'); pg3.wait_for_timeout(200)
    pg3.screenshot(path=str(shots / 'compras-custo-real.png'), full_page=True)
    pg3.close()
    pg.close()

    # ---------- L: Mudar o lineup antes dos jogos (fixar, tirar e pôr um a um, com o que muda face à sugestão) ----------
    db = seeded(); T = db['tables']
    T['runs'][0]['fictitious'] = False
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T['chain_results'] = []; T['injuries'] = []
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-20T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    lu_idle = "() => { const b = document.getElementById('luBody'); return b && !b.classList.contains('busy') && !document.getElementById('luProg'); }"
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(300)
    print('L mudar (abrir):', pg.locator('#luBody .lu-kv').inner_text().replace('\n', ' | '), '· no lineup:', pg.locator('#luBody .lu-row button[data-action="lu-ban"]').count(), '· para pôr:', pg.locator('#luBody button[data-action="lu-add"]').count())
    who = pg.locator('#luBody button[data-action="lu-add"]:not([disabled])').first.get_attribute('data-id')
    pg.locator('#luBody button[data-action="lu-add"]:not([disabled])').first.click(); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(1200)
    print('L pôr', who + ':', pg.locator('#luBody .lu-kv').inner_text().replace('\n', ' | '), '·', ' / '.join(pg.locator('#luBody .note').all_inner_texts())[:120], '· fixados:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.locks'))
    print('L muda noutros dias:', pg.locator('#luBody .card').filter(has_text='Muda noutros dias').count())
    gone = pg.locator('#luBody .lu-row button[data-action="lu-ban"]').first.get_attribute('data-id')
    pg.locator('#luBody .lu-row button[data-action="lu-ban"]').first.click(); pg.wait_for_timeout(400)
    print('L tirar', gone, '(lugar livre):', pg.locator('#luBody .lu-gap').inner_text().replace('\n', ' | '), '· tirados (ainda nada):', store(pg, '__FAKE_DB.tables.user_runs[0].plan.bans'), '·', pg.locator('#luBody .note.info').first.inner_text()[:80])
    pg.locator('#sheetPanel').screenshot(path=str(shots / 'mudar-livre.png'))
    pg.click('#luBody button[data-action="lu-pick"]'); pg.wait_for_timeout(400)
    pg.screenshot(path=str(shots / 'mudar-quem-entra.png'))
    print('L quem entra:', pg.locator('#sheetPanel h3').first.inner_text(), '·', pg.locator('#sheetPanel .small.muted').first.inner_text(), '·', ' / '.join(x.replace('\n', ' ')[:60] for x in pg.locator('#sheetPanel button[data-action="lu-fill"]').all_inner_texts()[:3]), '· ‹', pg.locator('#sheetPanel .sheet-bar [data-action="sheet-back"]').count())
    who2 = pg.locator('#sheetPanel button[data-action="lu-fill"]:not([disabled])').first.get_attribute('data-id')
    pg.locator('#sheetPanel button[data-action="lu-fill"]:not([disabled])').first.click(); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(1200)
    print('L entra', who2, 'no lugar de', gone + ':', store(pg, '{l: __FAKE_DB.tables.user_runs[0].plan.locks, b: __FAKE_DB.tables.user_runs[0].plan.bans}'), '·', pg.locator('#luBody .lu-kv').inner_text().replace('\n', ' | '), '· lugares livres:', pg.locator('#luBody .lu-gap').count())
    pg.click('#sheetPanel .sheet-bar [data-action="close-sheet"]'); pg.wait_for_timeout(500)
    print('L jornada depois:', ' / '.join(lineup_card(pg).locator('.row .nm').all_inner_texts()), '· com', who, ':', any(who in (x or '') for x in lineup_card(pg).locator('button[data-action="player"]').evaluate_all('els => els.map(e => e.dataset.id)')))
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle, timeout=60000)
    pg.click('#sheetPanel button[data-action="lu-reset"]'); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(1200)
    print('L voltar à sugestão:', store(pg, '{l: __FAKE_DB.tables.user_runs[0].plan.locks, b: __FAKE_DB.tables.user_runs[0].plan.bans}'), '· botão:', pg.locator('#tab-hoje button[data-action="opcoes"]').inner_text())
    pg.click('#sheetPanel .sheet-bar [data-action="close-sheet"]'); pg.wait_for_timeout(400)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(400)
    print('L seta → dia seguinte:', pg.locator('#tab-hoje .ds[aria-pressed="true"]').inner_text().replace('\n', ' '), '·', pg.locator('.hero .eyebrow').inner_text())
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(400)
    print('L seta ← volta:', pg.locator('#tab-hoje .ds[aria-pressed="true"]').inner_text().replace('\n', ' '))
    print('L fotos no lineup:', lineup_card(pg).locator('.face').count(), '· motor noutro fio:', pg.evaluate('window.FB_WORKER || "não usado"'))
    print('L largura:', width(pg))
    # tirar um cadeado não muda o lineup desse dia
    ids_now = lambda: lineup_card(pg).locator('button[data-action="player"]').evaluate_all('els => els.map(e => e.dataset.id)')
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(300)
    w3 = pg.locator('#luBody button[data-action="lu-add"]:not([disabled])').first.get_attribute('data-id')
    pg.locator('#luBody button[data-action="lu-add"]:not([disabled])').first.click(); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(1200)
    pg.click('#sheetPanel .sheet-bar [data-action="close-sheet"]'); pg.wait_for_timeout(500)
    before = ids_now()
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(300)
    pg.click('#luBody button[data-action="lu-lock"][data-id="' + w3 + '"]'); pg.wait_for_timeout(200); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(1200)
    pg.click('#sheetPanel .sheet-bar [data-action="close-sheet"]'); pg.wait_for_timeout(500)
    after = ids_now(); kp = json.loads(store(pg, '{l: __FAKE_DB.tables.user_runs[0].plan.locks, k: __FAKE_DB.tables.user_runs[0].plan.keep}'))
    nt = pg.locator('#tab-hoje .note').filter(has_text='Lineup mantido')
    print('L tirar o cadeado de', w3 + ':', before, '→', after, '·', kp, '· aviso:', nt.count(), '· ok' if sorted(before) == sorted(after) and w3 in after and nt.count() else '· ERRO')
    pg.click('#tab-hoje button[data-action="keep-clear"]'); pg.wait_for_timeout(1500)
    print('L deixar o plano escolher:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.keep'), '· aviso:', pg.locator('#tab-hoje .note').filter(has_text='Lineup mantido').count())
    pg.close()

    # ---------- M: nunca mais dias fixados do que usos ----------
    db = seeded(); T = db['tables']
    T['runs'][0]['fictitious'] = False
    T['members'].append({'user_id': 'u-eu', 'role': 'member'})
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    ids16 = list(roster['players'])[:16]
    plays = lambda pid, d: any(roster['players'][pid]['team'] in g[:2] for g in d['games'])
    pm = next(pid for pid in ids16 if plays(pid, run['days'][0]) and sum(plays(pid, d) for d in run['days'][1:]) >= 2)
    later = [d['date'] for d in run['days'][1:] if plays(pm, d)]
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 1 if pid == pm else 2, 'status': 'ok'} for pid in ids16}, 'plan': {'locks': {later[0]: [pm], later[1]: [pm]}}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T['chain_results'] = []; T['injuries'] = []
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-20T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(2500)
    nt = pg.locator('#tab-hoje .note').filter(has_text='mais dias do que os usos')
    print('M aviso (1 uso, 2 dias fixados):', nt.inner_text().replace('\n', ' ')[:200] if nt.count() else 'ERRO sem aviso', '· velho aviso:', pg.locator('#tab-hoje .note').filter(has_text='Fixados mais vezes').count())
    pg.click('#tab-hoje button[data-action="locks-fix"]'); pg.wait_for_timeout(1500)
    lk = json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.locks'))
    print('M tirar cadeados a mais:', lk, '· ok' if lk.get(later[0]) == [pm] and not lk.get(later[1]) else '· ERRO')
    lu_idle = "() => { const b = document.getElementById('luBody'); return b && !b.classList.contains('busy') && !document.getElementById('luProg'); }"
    pg.click('#tab-hoje button[data-action="lu-edit"]'); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(300)
    if pg.locator('#luBody button[data-action="lu-all"]').count(): pg.click('#luBody button[data-action="lu-all"]'); pg.wait_for_timeout(300)
    add = pg.locator('#luBody button[data-action="lu-add"][data-id="' + pm + '"]')
    if add.count():
        add.click(); pg.wait_for_timeout(300); toastx = pg.locator('#toast').inner_text(); pg.wait_for_function(lu_idle, timeout=60000); pg.wait_for_timeout(1500)
        lk = json.loads(store(pg, '__FAKE_DB.tables.user_runs[0].plan.locks')); d1 = run['days'][0]['date']
        print('M fixar no dia 1 (sem usos para mais):', lk, '·', toastx, '· ok' if lk.get(d1) == [pm] and not lk.get(later[0]) and not lk.get(later[1]) else '· ERRO')
    else: print('M fixar no dia 1: ERRO sem botão para', pm)
    pg.click('#sheetPanel .sheet-bar [data-action="close-sheet"]'); pg.wait_for_timeout(400)
    print('M aviso depois:', pg.locator('#tab-hoje .note').filter(has_text='mais dias do que os usos').count())
    pg.close()

    # ---------- I: dias de combinação (3PM e 3PA), usos pelo melhor Moment, vistas do plantel e sugestões de compra ----------
    db = seeded(); T = db['tables']
    T['runs'][0]['fictitious'] = False
    seed = json.loads((root / 'data' / 'seed' / 'runs' / 'run-1-classic-2026-27.json').read_text())
    for i, d in enumerate(T['run_days']): d['objectives'] = seed['days'][i]['objectives']
    T['members'].append({'user_id': 'u-eu', 'role': 'admin'})
    sets = {'Base Set': {'n': 30, 'auto': 'Common', 'how': 'set'}, 'Metallic Gold LE': {'n': 4, 'auto': 'Rare', 'how': 'set'}, 'Holo Icon': {'n': 1, 'auto': 'Legendary', 'how': 'tiragem', 'med': 49}}
    pids = list(roster['players'])
    def cp(pid, by): return {'name': roster['players'][pid]['name'], 'moments': sum(by.values()), 'owners': {'main': sum(by.values())}, 'sets': list(by), 'bySet': by, 'uses': sum(by.values())}
    cplayers = {pid: cp(pid, {'Base Set': 1}) for pid in pids}
    cplayers['jokic'] = cp('jokic', {'Metallic Gold LE': 1, 'Base Set': 3})  # regra antiga: 5 usos; certo: 2
    cplayers['sga'] = cp('sga', {'Holo Icon': 1, 'Base Set': 1})
    col = {'read_at': '2026-10-19T10:00:00Z', 'accounts': {'main': {'moments': 40, 'listed': 0}}, 'sets': sets, 'players': cplayers, 'outside': []}
    T['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco', 'flow_address': '0xe7fb03955ade55fa', 'collection': col})
    ro = {pid: {'uses': 1, 'tierUses': 1, 'status': 'ok'} for pid in pids[:18]}  # os outros 10 são candidatos a compra
    ro['jokic'] = {'uses': 5, 'tierUses': 5, 'status': 'ok'}; ro['sga'] = {'uses': 4, 'tierUses': 5, 'status': 'ok'}
    T['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': ro, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    T['chain_results'] = []; T['injuries'] = []
    later = [o for o in T['odds_days'] if o['date'] == '2026-10-21']; T['odds_days'] = [o for o in T['odds_days'] if o['date'] != '2026-10-21']  # as odds de hoje chegam com o site aberto
    # o mesmo jogador com dois nomes: "Steph Curry" no catálogo (sem jogos) e um "Steph Curry" posto à mão no plantel
    T['nba_players'].append({'id': 'steph-curry', 'name': 'Steph Curry', 'team': 'GSW', 'avg': None, 'gp': 0, 'updated_at': '2026-10-15T09:20:00Z'})
    ro['x-steph-curry'] = {'uses': 2, 'status': 'ok', 'name': 'Steph Curry', 'team': 'GSW'}
    T['user_runs'][0]['plan'] = {'locks': {'2026-10-23': ['x-steph-curry']}}
    # um amigo com o plano partilhado e jogadores fixados
    T['profiles'][0]['share_plan'] = True
    T['summaries'][0]['share'] = {'roster': {'sga': [2, 2, 1], 'curry': [1, 1, 1], 'giannis': [1, 1, 1]}, 'use': {}, 'lineups': {'2026-10-21': ['curry', 'giannis', 'edwards']}, 'locks': {'2026-10-21': ['curry', 'edwards']}}
    pg = new_page(b, db)
    pg.clock.set_fixed_time('2026-10-21T15:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    pg.click('#tab-hoje button[data-action="sub"][data-sub="porque"]'); pg.wait_for_timeout(300)
    print('I odds antes:', pg.locator('#tab-hoje .basis-line').first.inner_text().replace('\n', ' ')[:90])
    pg.evaluate('(rows) => { rows.forEach(r => { r.updated_at = "2026-10-21T15:05:00Z"; __FAKE_DB.tables.odds_days.push(r); }); document.dispatchEvent(new Event("visibilitychange")); }', later)
    pg.wait_for_timeout(1500)
    print('I odds ao voltar ao site:', pg.locator('#tab-hoje .basis-line').first.inner_text().replace('\n', ' ')[:90], '· aviso:', pg.locator('#toast').inner_text())
    pg.click('#tab-hoje button[data-action="sub"][data-sub="lineup"]'); pg.wait_for_timeout(300)
    print('I repetido junto:', store(pg, '{curry: __FAKE_DB.tables.user_runs[0].roster.curry, x: __FAKE_DB.tables.user_runs[0].roster["x-steph-curry"] || null, locks: __FAKE_DB.tables.user_runs[0].plan.locks}'), '· aviso:', pg.locator('#toast').inner_text())
    print('I usos pelo melhor Moment:', store(pg, '{jokic: __FAKE_DB.tables.user_runs[0].roster.jokic, sga: __FAKE_DB.tables.user_runs[0].roster.sga}'))
    print('I hero:', pg.locator('.hero').inner_text().replace('\n', ' | ')[:300])
    lu = lineup_card(pg)
    print('I lineup (valores):', ' // '.join(x.replace('\n', ' ') for x in lu.locator('.pv').all_inner_texts()[:3]))
    pg.screenshot(path=str(shots / 'combo-hoje.png'), full_page=True)
    print('I largura hoje:', width(pg))
    lu.locator('button[data-action="player"]').first.click(); pg.wait_for_timeout(400)
    print('I ficha (esperado):', pg.locator('#sheetPanel .kv').first.inner_text().replace('\n', ' ')[:120], '· bases:', pg.locator('#sheetPanel .basis h2').all_inner_texts())
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    pg.click('#tab-hoje button[data-action="sub"][data-sub="comparar"]'); pg.wait_for_timeout(400)
    print('I comparar (estatísticas):', pg.locator('#tab-hoje button[data-action="cmp-obj"]').all_inner_texts())
    pg.locator('#tab-hoje button[data-action="cmp-obj"]').nth(1).click(); pg.wait_for_timeout(300)
    print('I comparar 3PA:', pg.locator('#tab-hoje .cmp tbody tr').first.inner_text().replace('\n', ' ')[:120])
    # fixar quem o plano não põe hoje: primeiro mostra o que custa
    pg.locator('#tab-hoje .cmp tbody tr:not(.inl)').first.click(); pg.wait_for_timeout(400)
    who = pg.locator('#sheetPanel h3').inner_text()
    pg.click('#sheetPanel button[data-action="lock"]'); pg.wait_for_function("() => !document.getElementById('choiceProg')", timeout=60000); pg.wait_for_timeout(200)
    print('I fixar', who + ':', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:500])
    pg.screenshot(path=str(shots / 'fixar-aviso.png'), full_page=True)
    pg.click('#sheetPanel button[data-action="lock-yes"]'); pg.wait_for_timeout(1500)
    print('I fixado:', store(pg, '__FAKE_DB.tables.user_runs[0].plan.locks'))
    pg.click('#tab-hoje button[data-action="sub"][data-sub="lineup"]'); pg.wait_for_timeout(200)
    # plantel: lista, plano por dia e valor por dia
    pg.click('#t-plantel'); pg.wait_for_timeout(500); pg.click('#tab-plantel button[data-action="sub"][data-sub="plantel"]'); pg.wait_for_timeout(500)
    print('I plantel (lista):', ' // '.join(x.replace('\n', ' ')[:140] for x in pg.locator('#plBody .pl-card').all_inner_texts()[:3]))
    print('I filtros:', ' | '.join(pg.locator('#plFilt option').all_inner_texts()))
    pg.screenshot(path=str(shots / 'plantel-lista.png'), full_page=True)
    print('I largura lista:', width(pg))
    pg.select_option('#plFilt', 'peso'); pg.wait_for_timeout(300)
    print('I com peso no dia:', ' // '.join(x.replace('\n', ' ')[:90] for x in pg.locator('#plBody .pl-card').all_inner_texts()[:3]))
    pg.select_option('#plFilt', 'todos'); pg.wait_for_timeout(300)
    # (2 dez) o menu do dia: escolhido outro dia, os do lineup desse dia aparecem primeiro com «no lineup» e o valor desse dia
    dv = pg.locator('#plDay option').nth(1).get_attribute('value') if pg.locator('#plDay option').count() > 1 else None
    if dv:
        pg.select_option('#plDay', dv); pg.wait_for_timeout(400)
        dn = pg.locator('#plDay option:checked').inner_text()
        tops = pg.locator('#plBody .pl-card').all_inner_texts()[:6]
        nlu = sum(1 for x in tops if 'no lineup' in x)
        first = tops[0] if tops else ''
        print('I dia escolhido:', dn, '· no lineup nos primeiros:', nlu, '·', ' '.join(first.split())[:90], '· ok' if nlu >= 1 and 'no lineup' in first and dn.split(' (')[0] in first else '· ERRO')
        pg.select_option('#plFilt', 'lineup'); pg.wait_for_timeout(300)
        nl = pg.locator('#plBody .pl-card').count()
        print('I só o lineup do dia:', nl, '· ok' if 1 <= nl <= 5 else '· ERRO')
        pg.screenshot(path=str(shots / 'plantel-dia.png'), full_page=True)
        pg.select_option('#plFilt', 'todos'); pg.select_option('#plDay', pg.locator('#plDay option').first.get_attribute('value')); pg.wait_for_timeout(300)
    else: print('I dia escolhido: sem dias · ERRO')
    # «Tabela» (2 dez, pedido do Pedro): todos os nomes e a % do alvo de cada dia; a escolha fica guardada
    plview(pg, 'valor'); pg.wait_for_timeout(400)
    nt, nv = pg.locator('#plBody .hm-grid .mx-row:not(.head)').count(), pg.locator('#plBody .hm-grid .hv').count()
    pg.screenshot(path=str(shots / 'plantel-tabela.png'), full_page=True)
    sv = store(pg, 'JSON.parse(localStorage.getItem("fb-plv")).mode')
    print('I tabela:', nt, 'jogadores ·', nv, 'percentagens · guardado:', sv, '· ok' if nt >= 10 and nv > nt and sv == '"valor"' else '· ERRO')
    nc0_ = pg.locator('#plBody .hd-win, #plBody .hd-loss, #plBody .hd-p').count()
    print('I tabela simples sem cores nos dias:', nc0_, '· ok' if nc0_ == 0 else '· ERRO')
    pg.click('#plBody .pl-hide'); pg.wait_for_timeout(300)  # dias passados escondidos: ligar «Resultados» volta a mostrá-los
    plview(pg, 'feito'); pg.wait_for_timeout(300)  # (15 dez) com «Resultados» ligado tem de dar para voltar à lista
    nc1_ = pg.locator('#plBody .hd-win, #plBody .hd-loss, #plBody .hd-p').count()
    print('I Resultados com cores nos dias:', nc1_, '· ok' if nc1_ > 0 else '· ERRO')
    print('I resultados mostra os dias passados:', store(pg, 'JSON.parse(localStorage.getItem("fb-plv")).hidePast'), '· ok' if store(pg, 'JSON.parse(localStorage.getItem("fb-plv")).hidePast') == 'false' else '· ERRO')
    pg.click('#plView button[data-v="plano"]'); pg.wait_for_timeout(400)
    print('I volta à lista:', pg.locator('#plBody .pl-card').count(), '· ok' if pg.locator('#plBody .pl-card').count() and not pg.locator('#plBody .hm-grid').count() else '· ERRO')
    # bolinhas do plano pela força no dia (30 nov): mais escuro = pesa mais; sem os números de usos no topo
    nums = pg.evaluate("() => [...document.querySelectorAll('#plBody .pl-days i.s-on, #plBody .pl-days i.s-g')].filter(i => /^\\d+$/.test(i.textContent)).length")
    print('I números do peso em cada dia:', nums, '· ok' if nums > 0 else '· ERRO')
    wl = pg.evaluate("() => ['w1', 'w2', 'w3'].map(c => document.querySelectorAll('#plBody .pl-days .s-on.' + c + ', #plBody .pl-days .s-g.' + c).length)")
    kpi = pg.locator('#plSub .kv').filter(has_text='Restantes').count()
    print('I bolinhas pelo peso no dia (fraco/médio/forte):', wl, '· sem números de usos no topo:', kpi == 0, '· ok' if sum(wl) > 0 and len([x for x in wl if x]) >= 2 and kpi == 0 else '· ERRO')
    pg.screenshot(path=str(shots / 'plantel-plano.png'), full_page=True)
    pg.locator('#plBody .pl-card').filter(has_text='Jokić').click(); pg.wait_for_timeout(300)
    print('I ficha Jokić:', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:260])
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    # sugestões de compra: em Hoje e no topo de Comprar
    pg.click('#t-mercado'); pg.wait_for_timeout(300); pg.click('#tab-mercado button[data-action="sub"][data-sub="comprar"]')
    pg.wait_for_function("() => { const c = [...document.querySelectorAll('#plSub .card')].find(x => /Os Rare que mais compensam/.test(x.textContent)); return c && !/A refazer a run/.test(c.textContent); }", timeout=120000)
    print('I comprar (sugestões):', pg.locator('#plSub .card').first.inner_text().replace('\n', ' | ')[:400])
    pg.screenshot(path=str(shots / 'comprar-sugestoes.png'), full_page=True)
    pg.locator('#plSub button[data-action="buy-detail"]').first.click(); pg.wait_for_timeout(500)
    print('I abrir sugestão (folha):', pg.locator('#sheetPanel').inner_text().replace('\n', ' | ')[:260])
    pg.screenshot(path=str(shots / 'compra-detalhe.png'))
    pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    pg.select_option('#buyModeSel', 'more'); pg.wait_for_timeout(200)
    pg.select_option('#buyUsesSel', '1'); pg.wait_for_timeout(200)
    pg.click('#plSub button[data-action="buy-run"]'); pg.wait_for_timeout(300); pg.wait_for_selector('#buyProg', state='detached', timeout=90000)
    print('I reforçar com Common:', pg.locator('#buyOut').inner_text().replace('\n', ' | ')[:240])
    pg.click('#t-hoje'); pg.wait_for_timeout(500)
    buy = pg.locator('#tab-hoje .card').filter(has_text='Melhores compras')
    print('I melhores compras (Jornada):', buy.inner_text().replace('\n', ' | ')[:200] if buy.count() else 'nenhuma', '· cartões de compra na Jornada:', pg.locator('#tab-hoje .card').filter(has_text='mais compensam').count())
    pg.click('#t-plantel'); pg.wait_for_timeout(300); pg.click('#tab-plantel button[data-action="sub"][data-sub="plantel"]'); pg.wait_for_timeout(400)
    print('I botão Adicionar no plantel (saiu):', pg.locator('#plSub .toolbar button[data-action="add-player"]').count())
    pg.click('#t-grupo'); pg.wait_for_timeout(400); pg.click('#tab-grupo button[data-action="sub"][data-sub="lineups"]'); pg.wait_for_timeout(500)
    print('I grupo lineups:', pg.locator('#tab-grupo .card').first.inner_text().replace('\n', ' | ')[:240])
    pg.screenshot(path=str(shots / 'grupo-lineups.png'), full_page=True)
    # admin: os dois objetivos do dia 2 ficam ao mudar o alvo do segundo
    go_aj(pg); pg.wait_for_timeout(300); go_sub(pg, 'ajustes', 'admin'); pg.wait_for_timeout(500)
    print('I admin:', pg.locator('#tab-ajustes .card').first.inner_text().replace('\n', ' | ')[:200])
    pg.screenshot(path=str(shots / 'admin-combo.png'), full_page=True)
    # muda a língua para inglês em Ajustes → Preferências (a página recarrega com o app.en.js)
    go_sub(pg, 'ajustes', 'prefs'); pg.wait_for_timeout(300)
    pg.click('#tab-ajustes button[data-action="lang"][data-v="en"]'); pg.wait_for_timeout(2500)
    print('J entrada em inglês:', pg.locator('#gate').inner_text().replace('\n', ' | ')[:140] if pg.locator('#auEmail').count() else 'sessão mantida')
    if pg.locator('#auEmail').count():  # a base falsa recomeça ao recarregar (no site a sessão fica guardada)
        pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    print('J inglês:', pg.evaluate('document.documentElement.lang'), '·', pg.locator('#t-hoje').inner_text(), '/', pg.locator('#t-plantel').inner_text(), '/', pg.locator('#meBtn').inner_text())
    import re as _re
    PT = _re.compile(r'[ãçõê]|\b(não|jogador|jogadores|plano|vitória|vitórias|dias|hoje|usos|uso|está|são|ainda|já|com|sem|mais|menos|tens|teu|tua|conta|contas|jogo|jogos|lesão|lesões|forma|prémio|prémios|carteira|plantel|coleção|ajustes|grupo|amigos|ver|ler)\b', _re.I)
    def pt_left(where):
        txt = pg.evaluate('document.body.innerText')
        bad = sorted(set(m.group(0) for m in PT.finditer(txt)))
        if bad:
            lines = [l for l in txt.split('\n') if PT.search(l)][:6]
            print('J português em', where + ':', bad, '·', ' | '.join(l[:90] for l in lines))
        return bad
    left = []
    for tab, subs in [('hoje', ['lineup', 'porque', 'comparar']), ('run', ['premios', 'dias', 'analise', 'historico']), ('plantel', ['plantel', 'forma', 'lesoes', 'colecao']), ('mercado', ['comprar', 'vender', 'packs']), ('grupo', ['classif', 'lineups', 'emprestimos']), ('ajustes', ['perfil', 'prefs', 'admin', 'dados'])]:
        (go_aj(pg) if tab == 'ajustes' else go_run(pg) if tab == 'run' else pg.click('#t-' + tab)); pg.wait_for_timeout(400)
        for sub in subs:
            if tab in ('run', 'ajustes'): go_sub(pg, tab, sub); pg.wait_for_timeout(700)  # pela página "Tu" (sem separadores)
            else:
                loc = pg.locator('#tab-' + tab + ' button[data-action="sub"][data-sub="' + sub + '"]')
                if not loc.count(): continue
                loc.first.click(); pg.wait_for_timeout(700 if sub != 'comprar' else 2500)
            left += pt_left(tab + '/' + sub)
            pg.screenshot(path=str(shots / ('en-' + tab + '-' + sub + '.png')), full_page=True)
    pg.click('#t-plantel'); pg.wait_for_timeout(300); pg.click('#tab-plantel button[data-action="sub"][data-sub="plantel"]'); pg.wait_for_timeout(400)
    left += pt_left('plantel')
    pg.locator('#plBody .pl-card').first.click(); pg.wait_for_timeout(400); left += pt_left('ficha do plantel'); pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    pg.click('#t-hoje'); pg.wait_for_timeout(300); pg.click('#tab-hoje button[data-action="sub"][data-sub="lineup"]'); pg.wait_for_timeout(400)
    pg.locator('#tab-hoje button[data-action="player"]').first.click(); pg.wait_for_timeout(400); left += pt_left('ficha do jogador')
    pg.screenshot(path=str(shots / 'en-ficha.png'), full_page=True); pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    pg.locator('#tab-hoje .hero button[data-action="opcoes"]').click(); wait_opcoes(pg); left += pt_left('opções'); pg.screenshot(path=str(shots / 'en-opcoes.png'), full_page=True); pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    pg.locator('#tab-hoje button[data-action="help"]').first.click(); pg.wait_for_timeout(300); left += pt_left('ajuda'); pg.click('#sheetPanel button[data-action="close-sheet"]'); pg.wait_for_timeout(200)
    print('J restos em português:', sorted(set(left)) or 'nenhum', '· largura', width(pg))
    go_aj(pg); pg.wait_for_timeout(300); go_sub(pg, 'ajustes', 'prefs'); pg.wait_for_timeout(300)
    pg.click('#tab-ajustes button[data-action="lang"][data-v="pt"]'); pg.wait_for_timeout(2500)
    if pg.locator('#auEmail').count(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    print('J de volta ao português:', pg.evaluate('document.documentElement.lang'), '·', pg.locator('#t-hoje').inner_text())
    pg.close()

    # P (30 nov): a aba Packs (lida pelo leitor) e o perfil com a run em resumo (a aba Run saiu da barra)
    PK = {'v': 1, 'at': '2026-10-29T12:00:00Z', 'n': 2, 'list': [
        {'t': 'Pack Barato', 'price': 900, 'avail': 0, 'la': 1000, 'n': 3, 'ev': 400, 'tot': 5000, 'left': 1200, 'asp': 950, 'listed': 40, 'slots': 3, 'evSlots': 3, 'pR': 0.9, 'pL': 0.2, 'top': []},
        {'t': 'Pack Bom', 'img': 'https://site.test/icon-180.png', 'price': 1500, 'avail': 30, 'la': 2500, 'n': 5, 'ev': 3200, 'tot': 10000, 'left': 2500, 'asp': 2100, 'listed': 12, 'slots': 5, 'evSlots': 5, 'pR': 0.45, 'pL': 0.02, 'byT0': {'common': 2866, 'fandom': 15, 'rare': 115, 'legendary': 4}, 'byT': {'common': 2632, 'fandom': 15, 'rare': 106, 'legendary': 4},
         'top': [['LeBron James', 'Metallic Gold', 'MOMENT_TIER_LEGENDARY', 45000, 52000, 25, 7, 400]]}]}
    dP = seeded(); dP['tables']['members'].append({'user_id': 'u-eu', 'role': 'admin'}); dP['tables']['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'}); dP['tables']['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]; pg = new_page(b, dP)
    # (3 dez) mais um pack WNBA, para o filtro do tipo (NBA / Rookies / WNBA / Lendas)
    PK3 = dict(PK, list=PK['list'] + [{'t': 'WNBA Rookie Pack', 'price': 1100, 'avail': 10, 'n': 3, 'ev': 110, 'tot': 2000, 'left': 900, 'listed': 2, 'slots': 3, 'evSlots': 3, 'pR': 0.3, 'pL': 0.01, 'top': [['Caitlin Clark', 'WNBA Rookie Debut', 'MOMENT_TIER_RARE', 900, 950, 50, 20, 30]]}])
    pg.add_init_script("try { localStorage.setItem('fb-packs', " + json.dumps(json.dumps(PK3)) + "); } catch (e) {}")
    pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    tabs = [t for t in pg.locator('.tabbar .tab:visible').all_inner_texts()]
    note = ' '.join(pg.locator('#tab-hoje .pk-note').inner_text().split()) if pg.locator('#tab-hoje .pk-note').count() else ''
    pg.click('#tab-hoje .pk-note'); pg.wait_for_timeout(600)
    names = pg.locator('#tab-mercado .pk-card .pk-h b').all_inner_texts(); tags = pg.locator('#tab-mercado .pk-card .tag').all_inner_texts()
    good = pg.locator('#tab-mercado .note.info').inner_text() if pg.locator('#tab-mercado .note.info').count() else ''
    pg.locator('#tab-mercado .pk-card').first.click(); pg.wait_for_timeout(400)  # a ficha abre numa folha
    more = ' '.join(pg.locator('#sheetPanel').inner_text().split())
    pg.screenshot(path=str(shots / 'packs-ficha.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(shots / 'packs.png'), full_page=True)
    # filtros juntos e ordem: só os que valem a pena; mais Legendary primeiro; até $10
    pg.select_option('#pkSort', 'lendario'); pg.wait_for_timeout(300); o1 = pg.locator('#tab-mercado .pk-card .pk-h b').all_inner_texts()
    # o tipo é uma lista com caixas (3 dez): várias ao mesmo tempo; fica aberta enquanto se escolhe
    cb = lambda k: pg.locator('#tab-mercado .pk-dd input[data-pkcat="%s"]' % k)
    pk_names = lambda: pg.locator('#tab-mercado .pk-card .pk-h b').all_inner_texts()
    pg.click('#tab-mercado .pk-dd-s'); pg.wait_for_timeout(200)
    cb('nba').check(); pg.wait_for_timeout(300); o2 = pk_names()
    dd_open = pg.locator('#tab-mercado .pk-dd[open]').count()
    cb('wnba').check(); pg.wait_for_timeout(300); o2nw = pk_names(); lab2 = pg.locator('#tab-mercado .pk-dd-s').inner_text()
    cb('nba').uncheck(); pg.wait_for_timeout(300); o2w = pk_names()
    cb('wnba').uncheck(); pg.wait_for_timeout(300); cb('rookies').check(); pg.wait_for_timeout(300); o2r = pk_names()
    pg.click('#tab-mercado [data-action="pk-cats-all"]'); pg.wait_for_timeout(300)
    pg.click('#tab-mercado .pk-head h2'); pg.wait_for_timeout(200); dd_closed = pg.locator('#tab-mercado .pk-dd[open]').count() == 0
    print('P tipo com caixas:', o2nw, lab2, '· aberta:', dd_open, '· fecha ao tocar fora:', dd_closed, '· ok' if sorted(o2nw) == ['Pack Barato', 'Pack Bom', 'WNBA Rookie Pack'] and lab2 == 'NBA, WNBA' and dd_open == 1 and dd_closed else '· ERRO')
    pg.select_option('#pkSort', 'raro'); pg.wait_for_timeout(300); o2c = pk_names()
    pg.select_option('#pkSort', 'lucro'); pg.wait_for_timeout(300); o2l = pk_names()
    pg.select_option('#pkSort', 'lendario'); pg.fill('#pkMax', '10'); pg.locator('#pkMax').evaluate("e => e.dispatchEvent(new Event('change', { bubbles: true }))"); pg.wait_for_timeout(300); o3 = pg.locator('#tab-mercado .pk-card .pk-h b').all_inner_texts()
    pg.locator('#tab-mercado .pk-card').first.click(); pg.wait_for_timeout(400); oddsP = ' '.join(pg.locator('#sheetPanel').inner_text().split()); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.fill('#pkMax', ''); pg.locator('#pkMax').evaluate("e => e.dispatchEvent(new Event('change', { bubbles: true }))"); pg.select_option('#pkSort', 'valor'); pg.wait_for_timeout(300)
    print('P tipo de pack:', o2, o2w, o2r, '· mais lucro:', o2l, '· sem «Mostrar»:', pg.locator('#pkShow').count(), '· ok' if o2 == ['Pack Barato', 'Pack Bom'] and o2w == ['WNBA Rookie Pack'] and o2r == [] and o2l[0] == 'Pack Bom' and pg.locator('#pkShow').count() == 0 and pg.locator('#pkCat').count() == 0 else '· ERRO')
    okF = o1 == ['Pack Barato', 'Pack Bom', 'WNBA Rookie Pack'] and o3 == ['Pack Barato'] and 'Rare ou melhor 90%' in oddsP and 'Legendary 20%' in oddsP
    print('P filtros dos packs:', o1, o2, o3, '·', oddsP[:120], '· ok' if okF else '· ERRO')
    okP = 'RARE' in more and '106 de 115' in more and tabs == ['Jornada', 'Jogadores', 'Mercado', 'Grupo'] and 'Pack Bom' in note and 'Pack Barato' not in note and names == ['Pack Bom', 'Pack Barato', 'WNBA Rookie Pack'] and tags[:2] == ['+113%', '−60%'] and '1 pack vale muito a pena' in good and 'LeBron James' in more and 'por abrir' in more
    print('P packs (Jogadores → Packs, aviso na Jornada):', tabs, '·', note, '·', names, tags, '·', good[:80], '·', more[:160], '· ok' if okP else '· ERRO')
    pg.click('#meBtn'); pg.wait_for_timeout(400)
    sh = ' '.join(pg.locator('#tab-me').inner_text().split())
    pg.screenshot(path=str(shots / 'perfil.png'))
    pg.click('#tab-me button[data-action="goto"][data-tab="run"][data-sub="dias"]'); pg.wait_for_timeout(500)
    back = pg.locator('#tab-run .me-back').inner_text() if pg.locator('#tab-run .me-back').count() else ''
    pg.screenshot(path=str(shots / 'perfil-dias.png'))
    pg.click('#tab-run .me-back button'); pg.wait_for_timeout(400)
    okM = pg.locator('#tab-me .me-tile').count() >= 6 and 'Prémios e vitórias' in sh and 'Preferências' in sh and 'Dias' in back and 'Tu' in back and pg.locator('#tab-me').is_visible() and pg.locator('#meBtn').get_attribute('aria-current') == 'page'
    print('P perfil com a run:', sh[:160], '· volta:', back, '· ok' if okM else '· ERRO')
    pg.close()

    # Pz (30 nov): o leitor manda resultados grandes comprimidos (#fbranksz=, gzip): o site abre-os
    import gzip as _gz
    dZ = seeded(); TZ = dZ['tables']; TZ['members'].append({'user_id': 'u-eu', 'role': 'admin'}); TZ['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    zb = base64.urlsafe_b64encode(_gz.compress(json.dumps({'v': 1, 'sv': 25, 'do': ['pk'], 'at': '2026-10-29T13:00:00Z', 'accs': [], 'packs': PK}).encode())).decode().rstrip('=')
    pg = new_page(b, dZ); pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3000)
    pg.goto('about:blank'); pg.goto('https://site.test/#fbranksz=' + zb); pg.wait_for_timeout(800)
    if pg.locator('#auEmail').is_visible(): pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit')
    pg.wait_for_timeout(4000)
    nz = pg.evaluate("(() => { try { return (JSON.parse(localStorage.getItem('fb-packs') || 'null') || {list: []}).list.length; } catch (e) { return -1; } })()")
    print('Pz leitura comprimida:', nz, '· ok' if nz == 2 else '· ERRO')
    pg.close()

    # P2 (30 nov): os packs lidos pelo admin ficam na tabela packs_reads; um membro vê-os em Mercado → Packs (sem o
    # botão de ler) e a lista mostra 50 de cada vez
    big = dict(PK, list=[dict(PK['list'][0], id='p%d' % k, t='Pack %03d' % k) for k in range(60)])
    d2 = seeded(); T2 = d2['tables']; T2['members'].append({'user_id': 'u-eu', 'role': 'member'}); T2['profiles'].append({'user_id': 'u-eu', 'display_name': 'Rui', 'topshot_username': 'rui'})
    T2['packs_reads'] = [{'id': 'nba', 'doc': big, 'updated_at': '2026-10-29T12:00:00Z'}]
    pg = new_page(b, d2); pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(3500)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#t-mercado'); pg.wait_for_timeout(400); pg.click('#tab-mercado button[data-action="sub"][data-sub="packs"]'); pg.wait_for_timeout(2000)
    n1 = pg.locator('#tab-mercado .pk-card').count(); rb = pg.locator('#tab-mercado button[data-action="ranks-go"]').count()
    pg.click('#tab-mercado button[data-action="pk-more"]'); pg.wait_for_timeout(500); n2 = pg.locator('#tab-mercado .pk-card').count()
    print('P2 packs do grupo (membro):', n1, '→', n2, '· botão de ler:', rb, '· ok' if n1 == 50 and n2 == 60 and rb == 0 else '· ERRO')
    pg.close()

    # Q (30 nov): NBA Cup com "TBD": o plano conta com os cenários de quem passa e guarda Moments para o dia; quem tem
    # a certeza marca a equipa (fica no plano) e desmarca com outro toque
    dQ = seeded(); TQ = dQ['tables']; TQ['members'].append({'user_id': 'u-eu', 'role': 'admin'}); TQ['profiles'].append({'user_id': 'u-eu', 'display_name': 'João', 'topshot_username': 'gandapanasco'})
    TQ['user_runs'] = [{'user_id': 'u-eu', 'run_id': 'run-1', 'roster': {pid: {'uses': 2, 'status': 'ok'} for pid in list(roster['players'])[:16]}, 'plan': {}, 'updated_at': '2026-10-15T10:00:00Z'}]
    lastQ = TQ['run_days'][-1]
    lastQ['date'] = '2026-12-08'; lastQ['games'] = [['TBD', 'TBD', '2026-12-09T00:30:00Z', 'espn:401999901'], ['TBD', 'TBD', '2026-12-09T03:00:00Z', 'espn:401999902']]
    lastQ['objectives'] = [{'stat': 'pts', 'target': 60}]
    pg = new_page(b, dQ); pg.clock.set_fixed_time('2026-10-29T14:00:00Z')
    pg.goto('https://site.test/'); pg.wait_for_timeout(500)
    pg.fill('#auEmail', 'eu@x.pt'); pg.fill('#auPass', 'segredo1'); pg.click('#auSubmit'); pg.wait_for_timeout(4000)
    if pg.locator('#sheet').is_visible(): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#tab-hoje button[data-action="hd"][data-date="2026-12-08"]'); pg.wait_for_timeout(2500)
    card = ' '.join(pg.locator('#tab-hoje .cup-card').inner_text().split()) if pg.locator('#tab-hoje .cup-card').count() else ''
    nsc = pg.locator('#tab-hoje .cup-card .cup-sr').count()
    pg.locator('#tab-hoje .cup-card').screenshot(path=str(shots / 'cup-cenarios.png'))
    # «de certeza»: um toque marca, outro desmarca
    alt = pg.locator('#tab-hoje .cup-card .cup-m').first.locator('.cup-t').first; tq = alt.get_attribute('data-t'); alt.click(); pg.wait_for_timeout(3000)
    on1 = pg.locator('#tab-hoje .cup-card .cup-t.on').all_inner_texts()
    saved = pg.evaluate("JSON.stringify((__FAKE_DB.tables.user_runs.find(x => x.user_id === 'u-eu') || {}).plan.cup || null)")
    card1 = ' '.join(pg.locator('#tab-hoje .cup-card').inner_text().split())
    pg.locator('#tab-hoje .cup-card .cup-t.on').first.click(); pg.wait_for_timeout(3000)
    on2 = pg.locator('#tab-hoje .cup-card .cup-t.on').count()
    pills = pg.locator('#tab-hoje .pill.duv').all_inner_texts()
    logos = pg.locator('#tab-hoje .cup-card .cup-t .tlogo').count()
    okQ = '4 dez' in card and 'meias · dia 11' in card and '8 dez' not in card and 'sex' not in card and ':00' not in card and logos >= 16 and 'Guardados' in card and nsc >= 2 and len(on1) == 1 and '✓' in on1[0] and tq in saved and on2 == 0 and 'Cup' in pills
    print('Q NBA Cup com cenários:', card[:260], '· cenários', nsc, '· certeza', on1, saved, '· depois', on2, '· ok' if okQ else '· ERRO')
    pg.close()
    b.close()

print('erros:', errors or 'nenhum')
