"""Monta a tabela de treino: uma linha por (jogo de um jogador, estatística, antecedência h), com as colunas de
`colunas.py`, o que o motor atual previa (só médias, sem odds) e o que saiu mesmo.

Uso: python3 ml/tabela.py            → refaz ml/tabela.csv.gz toda (~45 min)
     python3 ml/tabela.py --juntar   → só acrescenta os jogos novos à tabela que já existe (~5 min)
Com --juntar, refazem-se também os 3 últimos dias (por se algum jogo tiver chegado atrasado). As linhas antigas não
mudam (cada uma só usa o que se sabia antes desse jogo); quando se mexe nas colunas, refaz-se a tabela toda.
"""
from types import SimpleNamespace

import numpy as np
import pandas as pd

import colunas
from dados import AQUI, STATS, calendario, carregar, equipas

# com quantos dias de antecedência se prevê (1 = véspera, 7 = meio da run, 13 = início da run)
ANTECEDENCIAS = [1, 7, 13]
# entram os jogos de todas as épocas menos a 1.ª (que só serve de "época passada" para a seguinte)

# o motor atual (docs/core.js + scripts/lib.mjs), só com médias: época passada a pesar PRIOR_K jogos, forma pelos pesos
# de cada estatística e o adversário com a parte medida. É a referência que o modelo novo tem de bater.
PRIOR_K = {'pts': 5, 'fgm': 5, 'fga': 3, 'fg3a': 3, 'ast': 6, 'reb': 9, 'fg3': 7, 'ftm': 9, 'fta': 9, 'stl': 20, 'blk': 19, 'tov': 11}
FORMA = {'pts': (.25, .12), 'reb': (.08, .12), 'ast': (.2, .15), 'fg3': (.15, .05), 'stl': (.04, .03), 'blk': (.05, .04), 'tov': (.07, .05),
         'fgm': (.2, .1), 'fga': (.25, .2), 'fg3a': (.25, .2), 'ftm': (.15, .1), 'fta': (.15, .1)}
ADV = {'pts': .65, 'reb': .5, 'ast': .5, 'fg3': .3, 'stl': .4, 'blk': .3, 'tov': .4, 'fgm': .65, 'fga': .5, 'fg3a': .4, 'ftm': .5, 'fta': .5}


def motor_atual(ctx):
    s = ctx.stat
    c, gp = colunas.media(ctx.epoca, s), len(ctx.epoca)
    pa, npv = colunas.media(ctx.passada, s), len(ctx.passada)
    if npv < 5:
        pa = None
    if c is None and pa is None:
        return None
    k = max(max(0, 10 - gp), min(1, npv / 20) * PRIOR_K[s]) if pa is not None else 0
    wc, wp = (gp if c is not None else 0), (k if pa is not None else 0)
    se = (wc * (c or 0) + wp * (pa or 0)) / (wc + wp)
    v = se
    l10, l5 = colunas.media(ctx.antes, s, 10), colunas.media(ctx.antes, s, 5)
    if l10 is not None:
        v += FORMA[s][0] * min(1, min(10, len(ctx.antes)) / 10) * (l10 - se)
    if l5 is not None:
        v += FORMA[s][1] * min(1, min(5, len(ctx.antes)) / 5) * (l5 - se)
    a, l = ctx.adv.get(s), ctx.liga.get(s)
    if a and l:
        v *= min(1.12, max(0.88, 1 + ADV[s] * (a / l - 1)))
    return max(0.0, v)


class Fatia:
    """Os jogos de um jogador entre duas posições: f['pts'] dá a lista dos pontos, len(f) o n.º de jogos."""
    def __init__(self, arr, a, b):
        self.arr, self.a, self.b = arr, a, b
    def __getitem__(self, k):
        return self.arr[k][self.a:self.b]
    def __len__(self):
        return self.b - self.a


def concedido(jogos):
    """Por equipa e jogo: o que o adversário fez contra ela (o que concedeu)."""
    tot = jogos.groupby(['eid', 'team', 'date'])[STATS].sum().reset_index()
    out = tot.merge(tot, on=['eid', 'date'], suffixes=('', '_adv'))
    out = out[out.team != out.team_adv]
    out = out[['team', 'date'] + [s + '_adv' for s in STATS]].rename(columns={s + '_adv': s for s in STATS})
    return {t: g.sort_values('date').reset_index(drop=True) for t, g in out.groupby('team')}


def montar(desde=None):
    """Faz a tabela em paralelo (um bocado de jogadores por processador); com `desde`, só os jogos depois desse dia."""
    from multiprocessing import Pool, cpu_count
    jogos, _ = carregar()
    ps = sorted((jogos[jogos.date > desde] if desde is not None else jogos).p.unique())
    # muitos bocados pequenos (e um processo novo por bocado): de uma vez só, cada processo ficava sem memória
    del jogos
    nb = 24 if desde is None else cpu_count()
    partes = [(ps[i::nb], desde) for i in range(nb)]
    with Pool(cpu_count(), maxtasksperchild=1) as pool:
        out = []
        for i, t in enumerate(pool.imap_unordered(_montar_parte, partes)):
            num = t.select_dtypes('float64').columns
            t[num] = t[num].astype('float32')
            out.append(t)
            print('  bocado', i + 1, 'de', len(partes), flush=True)
        return pd.concat(out, ignore_index=True)


def _montar_parte(args):
    ps, desde = args
    jogos, _ = carregar()
    cal = calendario(jogos)
    conc = concedido(jogos)
    eq = equipas(jogos)
    primeira = jogos.season.min()
    jogos = jogos[jogos.p.isin(set(ps))]
    cache_adv, cache_liga = {}, {}

    def adv_de(team, corte):
        k = (team, corte)
        if k not in cache_adv:
            g = conc.get(team)
            g = g[g.date <= corte].tail(10) if g is not None else None
            cache_adv[k] = {s: float(g[s].mean()) for s in STATS} if g is not None and len(g) >= 5 else {}
        return cache_adv[k]

    def liga_de(corte):
        if corte not in cache_liga:
            xs = [adv_de(t, corte) for t in conc]
            xs = [x for x in xs if x]
            cache_liga[corte] = {s: float(np.mean([x[s] for x in xs])) for s in STATS} if xs else {}
        return cache_liga[corte]

    linhas = []
    for p, g in jogos.groupby('p'):
        g = g.reset_index(drop=True)
        arr = {c: g[c].to_numpy(dtype=float) for c in STATS + ['min']}
        arr['date'] = g['date'].to_numpy()
        seas = g['season'].to_numpy()
        datas = g['date']
        for i, jogo in g.iterrows():
            if jogo.season == primeira or (desde is not None and jogo.date <= desde):
                continue
            for h in ANTECEDENCIAS:
                corte = jogo.date - pd.Timedelta(days=h)
                n = int(np.searchsorted(arr['date'], np.datetime64(corte), side='right'))  # jogos até ao corte
                ep0 = int(np.searchsorted(seas[:n], jogo.season, side='left'))            # 1.º jogo desta época
                pa0 = int(np.searchsorted(seas[:n], jogo.season - 1, side='left'))
                ctx = SimpleNamespace(jogo=jogo, antes=Fatia(arr, 0, n), epoca=Fatia(arr, ep0, n), passada=Fatia(arr, pa0, ep0),
                                      corte=corte, cal=cal, adv=adv_de(jogo.opp, corte), liga=liga_de(corte), h=h, eq=eq)
                if n == 0:
                    continue
                for s in STATS:
                    ctx.stat = s
                    base = motor_atual(ctx)
                    if base is None:
                        continue
                    linha = {'p': p, 'nome': jogo.nome, 'data': jogo.date, 'epoca': jogo.season, 'h': h, 'stat': s, 'real': jogo[s], 'motor': base}
                    for f, nm in zip(colunas.COLUNAS, colunas.NOMES):
                        linha[nm] = f(ctx)
                    linhas.append(linha)
    return pd.DataFrame(linhas)


if __name__ == '__main__':
    import sys
    destino = AQUI / 'tabela.csv.gz'
    if '--juntar' in sys.argv and destino.exists():
        velha = pd.read_csv(destino, parse_dates=['data'])
        desde = velha.data.max() - pd.Timedelta(days=3)
        print('a juntar os jogos depois de', desde.date(), flush=True)
        nova = montar(desde)
        velha = velha[velha.data <= desde]
        if list(nova.columns) != list(velha.columns) and len(nova):
            sys.exit('as colunas mudaram: corre sem --juntar para refazer a tabela toda')
        t = pd.concat([velha, nova], ignore_index=True)
    else:
        t = montar()
    t.to_csv(destino, index=False)
    print('tabela:', len(t), 'linhas ·', t.data.min().date(), '→', t.data.max().date(), '· colunas:', ', '.join(colunas.NOMES))
