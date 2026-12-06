"""Previsões do modelo para os jogos dos próximos dias, para o site (docs/data/ml.json).

Uso (é o que a tarefa "Modelo (ML): previsões" faz todos os dias):
    python3 ml/tabela.py && python3 ml/prever.py docs/data/ml.json
Precisa de ml/dados.json.gz com o calendário dos próximos dias (`sched`, da tarefa de dados) e de ml/tabela.csv.gz.

Teste no passado: python3 ml/prever.py /tmp/ml.json --corte 2026-11-10 → treina só com o que se sabia até esse dia,
prevê os jogos dos 14 dias seguintes (com o calendário real) e diz se erra menos do que o motor nesses jogos.

O que sai, por dia e jogador: um fator por estatística = previsão do modelo ÷ previsão do motor (só médias). O site
multiplica as médias por esse fator nos dias que ainda não têm odds (como no teste de decisão, ml/decisao.cjs).
"""
import json
import re
import sys
from datetime import datetime, timezone
from types import SimpleNamespace

import numpy as np
import pandas as pd

import colunas
import tabela
from dados import AQUI, STATS, calendario, carregar, equipas
from treinar import ENTRADAS, dev, modelo

DIAS = 14              # quantos dias à frente
LIMITES = (0.5, 2.0)   # o fator nunca sai disto (como no teste de decisão)


def argumento(nome):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else None


def jogos_futuros(jogos, D, corte, teste):
    """[(data, casa, fora)] dos dias depois do corte; no teste, os jogos que houve mesmo."""
    if teste:
        x = jogos[(jogos.date > corte) & (jogos.date <= corte + pd.Timedelta(days=DIAS))]
        x = x[x.home == 1][['date', 'team', 'opp']].drop_duplicates()
        return [(r.date, r.team, r.opp) for r in x.itertuples()]
    out = []
    for d, casa, fora in D.get('sched') or []:
        d = pd.Timestamp(d)
        if corte < d <= corte + pd.Timedelta(days=DIAS):
            out.append((d, casa, fora))
    return out


def juntar_futuro(cal, eq, futuros, fora=None):
    """Põe os jogos que aí vêm no calendário e nos jogos de cada equipa (sem resultado), para as colunas de descanso e
    viagem saberem o jogo anterior de cada equipa. fora(equipa, data) = {jogador: minutos} dos habituais que vão faltar."""
    por_eq = {}
    for d, casa, visit in futuros:
        por_eq.setdefault(casa, []).append((d, visit, 1))
        por_eq.setdefault(visit, []).append((d, casa, 0))
    for t, js in por_eq.items():
        js.sort()
        cal.setdefault(t, set()).update(d for d, _, _ in js)
        e = eq.get(t)
        if e is None:
            continue
        n = len(js)
        e['date'] = np.concatenate([e['date'], np.array([d for d, _, _ in js], dtype='datetime64[ns]')])
        e['opp'] = list(e['opp']) + [o for _, o, _ in js]
        e['home'] = list(e['home']) + [h for _, _, h in js]
        for k in ('pf', 'pa', 'faltas'):
            e[k] = np.concatenate([e[k], np.full(n, np.nan)])
        e['jogadores'] = list(e['jogadores']) + [set()] * n
        e['ausentes'] = list(e['ausentes']) + [(fora(t, d) if fora else {}) for d, _, _ in js]


def chave(nome):
    """O id do catálogo a partir do nome (como playerKey em scripts/lib.mjs)."""
    import re
    import unicodedata
    x = unicodedata.normalize('NFD', str(nome or ''))
    x = ''.join(c for c in x if not unicodedata.combining(c)).lower()
    x = re.sub(r"[.'’`]", '', x).replace('-', ' ')
    x = re.sub(r'\b(jr|sr|ii|iii|iv)\b', '', x)
    return re.sub(r'\s+', ' ', x).strip().replace(' ', '-')


def fora_pelo_relatorio(jogos, D, caminho):
    """Habituais (20+ min nos últimos 10 jogos da equipa) que estão "Out" (ou em dúvida séria) no relatório da ESPN."""
    import gzip as gz
    try:
        R = json.load(gz.open(caminho) if str(caminho).endswith('.gz') else open(caminho))
    except Exception as e:
        print('relatório de lesões: não deu para ler (' + str(e)[:80] + '); sem baixas', flush=True)
        return None
    ids = {p[0]: i for i, p in enumerate(D['players'])}
    out = set()
    for team in R.get('injuries') or []:
        for x in team.get('injuries') or []:
            a = x.get('athlete') or {}
            fs = (((x.get('details') or {}).get('fantasyStatus')) or {}).get('description') or ''
            st = ' '.join([str(x.get('status') or ''), str((x.get('type') or {}).get('name') or ''), fs])
            if re.search(r'\bout\b|_OUT\b|doubt|susp|\bOFS\b', st, re.I):
                i = ids.get(chave(a.get('displayName') or ' '.join(filter(None, [a.get('firstName'), a.get('lastName')]))))
                if i is not None:
                    out.add(i)
    hab = {}
    for t, g in jogos.groupby('team'):
        ult = g.drop_duplicates('eid').sort_values('date').eid.tail(10)
        x = g[g.eid.isin(set(ult))].groupby('p')['min'].sum() / max(1, len(ult))
        hab[t] = {p: float(m) for p, m in x.items() if m >= 20}
    print('relatório de lesões:', len(out), 'jogadores de fora;', sum(1 for t in hab for p in hab[t] if p in out), 'são habituais', flush=True)
    return lambda t, d: {p: m for p, m in hab.get(t, {}).items() if p in out}


def linhas_futuras(jogos, D, corte, futuros, fora=None):
    """Uma linha por (jogador, jogo que aí vem, estatística), com as mesmas colunas da tabela de treino."""
    cal, conc, eq = calendario(jogos), tabela.concedido(jogos), equipas(jogos)
    juntar_futuro(cal, eq, futuros, fora)

    def adv_de(team):
        g = conc.get(team)
        g = g[g.date <= corte].tail(10) if g is not None else None
        return {s: float(g[s].mean()) for s in STATS} if g is not None and len(g) >= 5 else {}
    advs = {t: adv_de(t) for t in conc}
    xs = [x for x in advs.values() if x]
    liga = {s: float(np.mean([x[s] for x in xs])) for s in STATS} if xs else {}

    por_eq = {}
    for d, casa, visit in futuros:
        por_eq.setdefault(casa, []).append((d, visit, 1))
        por_eq.setdefault(visit, []).append((d, casa, 0))
    epoca = int(jogos.season.max())
    # a equipa de cada jogador é a do catálogo (apanha as trocas); no teste, a do último jogo antes do corte
    equipa_cat = {i: p[2] for i, p in enumerate(D['players'])}
    linhas = []
    for p, g in jogos.groupby('p'):
        g = g.reset_index(drop=True)
        if not (g.season == epoca).any():
            continue  # sem jogos nesta época: fora da rotação, lesão longa ou retirado
        team = g.team.iloc[-1] if '--corte' in sys.argv else (equipa_cat.get(p) or g.team.iloc[-1])
        if team not in por_eq:
            continue
        arr = {c: g[c].to_numpy(dtype=float) for c in STATS + ['min']}
        arr['date'] = g['date'].to_numpy()
        seas = g['season'].to_numpy()
        n = len(g)
        ep0 = int(np.searchsorted(seas, epoca, side='left'))
        pa0 = int(np.searchsorted(seas, epoca - 1, side='left'))
        for d, opp, casa in por_eq[team]:
            h = max(1, (d - corte).days)
            jogo = SimpleNamespace(date=d, team=team, opp=opp, home=casa, season=epoca, nome=g.nome.iloc[0])
            ctx = SimpleNamespace(jogo=jogo, antes=tabela.Fatia(arr, 0, n), epoca=tabela.Fatia(arr, ep0, n), passada=tabela.Fatia(arr, pa0, ep0),
                                  corte=corte, cal=cal, adv=advs.get(opp, {}), liga=liga, h=h, eq=eq)
            for s in STATS:
                ctx.stat = s
                base = tabela.motor_atual(ctx)
                if base is None:
                    continue
                linha = {'p': p, 'data': d, 'h': h, 'stat': s, 'motor': base}
                for f, nm in zip(colunas.COLUNAS, colunas.NOMES):
                    linha[nm] = f(ctx)
                linhas.append(linha)
    return pd.DataFrame(linhas)


def main():
    destino = sys.argv[1]
    corte_teste = argumento('--corte')
    jogos, D = carregar()
    corte = pd.Timestamp(corte_teste) if corte_teste else jogos.date.max()  # o último dia com jogos conhecidos
    completos = jogos
    jogos = jogos[jogos.date <= corte]
    futuros = jogos_futuros(completos, D, corte, bool(corte_teste))
    print('corte:', corte.date(), '·', len(futuros), 'jogos nos', DIAS, 'dias seguintes', flush=True)
    if corte_teste:  # no teste: quem faltou mesmo a cada jogo (como se o relatório acertasse em tudo)
        eqc = equipas(completos)
        def fora(t, d):
            e = eqc.get(t)
            if not e:
                return {}
            i = int(np.searchsorted(e['date'], np.datetime64(d)))
            return e['ausentes'][i] if i < len(e['date']) and e['date'][i] == np.datetime64(d) else {}
    else:
        fora = fora_pelo_relatorio(jogos, D, argumento('--lesoes')) if argumento('--lesoes') else None
    F = linhas_futuras(jogos, D, corte, futuros, fora)
    print('linhas a prever:', len(F), flush=True)

    t = pd.read_csv(AQUI / 'tabela.csv.gz', parse_dates=['data'])
    t = t[t.real.notna() & t.motor.notna() & (t.data <= corte)]
    # guarda: antes de publicar, o modelo treinado até há 4 semanas tem de errar menos que o motor nessas 4 semanas
    # (se não, não escreve o ficheiro e o site fica com as médias)
    ini = corte - pd.Timedelta(days=28)
    melh = []
    for s in ([] if corte_teste else STATS):  # no teste no passado mede-se no fim, com os jogos que houve
        a, b = t[(t.stat == s) & (t.data < ini)], t[(t.stat == s) & (t.data >= ini)]
        if len(b) < 500:
            continue
        p = modelo().fit(a[ENTRADAS], a.real).predict(b[ENTRADAS])
        melh.append(1 - dev(b.real, p) / dev(b.real, b.motor))
        print(f'  guarda {s:5} {melh[-1] * 100:+.1f}%', flush=True)
    if melh and np.mean(melh) <= 0:
        print('guarda: o modelo não ganhou ao motor nas últimas 4 semanas (%+.1f%%); não escrevo previsões' % (np.mean(melh) * 100))
        sys.exit(1)
    print('guarda: melhoria média nas últimas 4 semanas %+.1f%%' % (np.mean(melh) * 100 if melh else 0), flush=True)
    F['ml'] = np.nan
    for s in STATS:
        a, b = t[t.stat == s], F.stat == s
        if b.any():
            F.loc[b, 'ml'] = modelo().fit(a[ENTRADAS], a.real).predict(F.loc[b, ENTRADAS])
        print('  treinado:', s, flush=True)
    F['f'] = (F.ml / F.motor.clip(lower=0.05)).clip(*LIMITES)

    ids = [p[0] for p in D['players']]
    dias = {}
    for r in F.itertuples():
        x = dias.setdefault(str(r.data.date()), {}).setdefault(ids[r.p], [1.0] * len(STATS))
        x[STATS.index(r.stat)] = round(float(r.f), 3)
    out = {'at': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'corte': str(corte.date()), 'guarda': round(float(np.mean(melh)) * 100, 1) if melh else None, 'lesoes': fora is not None, 'stats': STATS, 'dias': dias}
    json.dump(out, open(destino, 'w'), separators=(',', ':'))
    # (6 dez) as médias do modelo (não o fator) dos 2 primeiros dias, para a tarefa das odds ver se as apostas da
    # dobradinha e do x10 têm o valor que as casas dizem (ficheiro à parte: o site não o carrega)
    from pathlib import Path
    prox = sorted(dias)[:2]
    mu = {}
    for r in F.itertuples():
        dd = str(r.data.date())
        if dd in prox and r.ml == r.ml:
            x = mu.setdefault(dd, {}).setdefault(ids[r.p], [None] * len(STATS))
            x[STATS.index(r.stat)] = round(float(r.ml), 3)
    json.dump({'at': out['at'], 'stats': STATS, 'dias': mu}, open(Path(destino).with_name('ml-medias.json'), 'w'), separators=(',', ':'))
    hist = argumento('--historico')
    if hist:  # para medir depois nas runs reais (ml/medir.py): o que o motor e o modelo previam, jogo a jogo
        import gzip
        from pathlib import Path
        d = Path(hist) / 'previsoes'
        d.mkdir(parents=True, exist_ok=True)
        linhas = [[ids[r.p], str(r.data.date()), int(r.h), r.stat, round(float(r.motor), 3), round(float(r.ml), 3)] for r in F.itertuples()]
        with gzip.open(d / (str((corte + pd.Timedelta(days=1)).date()) + '.json.gz'), 'wt') as f:
            json.dump({'corte': str(corte.date()), 'colunas': ['jogador', 'data', 'h', 'stat', 'motor', 'modelo'], 'linhas': linhas}, f, separators=(',', ':'))
    print('escrito:', destino, '·', len(dias), 'dias ·', sum(len(x) for x in dias.values()), 'jogadores-dia')

    if corte_teste:  # medir: os jogos que houve mesmo depois do corte
        real = completos[completos.date > corte].set_index(['p', 'date'])
        F = F.join(real[STATS], on=['p', 'data'], how='inner')
        F['real'] = [getattr(r, r.stat) for r in F.itertuples()]
        F = F[F.real.notna()]
        print('\nteste: jogos que houve mesmo depois do corte')
        for s in STATS:
            x = F[F.stat == s]
            dm, dn = dev(x.real, x.motor), dev(x.real, x.ml)
            print(f'  {s:5} {len(x):6} desvio motor {dm:.4f} · modelo {dn:.4f} · melhoria {(1 - dn / dm) * 100:+.1f}%')


if __name__ == '__main__':
    main()
