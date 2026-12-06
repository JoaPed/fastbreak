"""Modelo dos jogos (quem ganha e por quanto), para a dobradinha: dá uma segunda opinião nas apostas de quem ganha
(moneyline) e de handicap (spread), como o modelo dos jogadores faz nas linhas deles (pedido do João, 6 dez).

Uso (tarefa "Modelo (ML) - previsões", depois do prever.py):
    python3 equipas.py ../docs/data/ml-medias.json [--lesoes lesoes.json.gz] [--avaliar]

Como funciona:
- Força de cada equipa no dia do jogo: regressão (ridge) da diferença de pontos de todos os jogos ANTES desse dia,
  com os jogos recentes a pesarem mais (meia-vida de MEIA_VIDA dias) — margem ≈ casa + força(casa) − força(fora).
- Por cima, uma regressão linear com o que se sabe no dia: essa previsão, minutos dos habituais que faltam a cada
  equipa, jogou na véspera (cada equipa). Treino com as épocas antes; o erro (desvio) dá a incerteza σ.
- Hipótese de ganhar = Φ(margem / σ); de cobrir um handicap h = Φ((margem + h) / σ).
- Guarda: só escreve se, nas últimas 4 semanas, errar menos (log loss de quem ganha) do que só a vantagem de casa.
Escreve em ml-medias.json a chave `jogos`: {data: {"FORA@CASA": {"casa", "fora", "m": margem da casa, "s": σ}}}.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from dados import carregar

MEIA_VIDA = 45.0    # dias: um jogo de há 45 dias pesa metade de um de ontem
JANELA = 400        # dias para trás que contam para a força
LAMBDA = 8.0        # ridge: puxa as forças para 0 quando há poucos jogos
DIAS = 3            # quantos dias à frente se prevê (a dobradinha só precisa de hoje e amanhã; 3 dá folga)


def argumento(nome):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else None


def jogos_equipas(jogos):
    """Um jogo por linha: data, casa, fora, margem da casa (pela ESPN) e minutos dos habituais que faltaram."""
    from dados import equipas
    casa = jogos[(jogos.home == 1) & jogos['diff'].notna()].drop_duplicates('eid')[['eid', 'date', 'team', 'opp', 'diff']]
    casa = casa.rename(columns={'team': 'casa', 'opp': 'fora', 'diff': 'margem'}).sort_values('date').reset_index(drop=True)
    eq = equipas(jogos)
    def faltas(t, d):
        e = eq.get(t)
        if not e:
            return 0.0
        i = int(np.searchsorted(e['date'], np.datetime64(d)))
        return float(e['faltas'][i]) if i < len(e['date']) and e['date'][i] == np.datetime64(d) else 0.0
    cal = {t: set(pd.to_datetime(e['date'])) for t, e in eq.items()}
    casa['f_casa'] = [faltas(r.casa, r.date) for r in casa.itertuples()]
    casa['f_fora'] = [faltas(r.fora, r.date) for r in casa.itertuples()]
    casa['b2b_casa'] = [int((r.date - pd.Timedelta(days=1)) in cal.get(r.casa, ())) for r in casa.itertuples()]
    casa['b2b_fora'] = [int((r.date - pd.Timedelta(days=1)) in cal.get(r.fora, ())) for r in casa.itertuples()]
    return casa, cal


def forcas(G, dia):
    """Forças das equipas (e a vantagem de casa) com os jogos antes de `dia`. Devolve (dict equipa → força, casa)."""
    x = G[(G.date < dia) & (G.date >= dia - pd.Timedelta(days=JANELA))]
    if len(x) < 30:
        return {}, 2.5
    eqs = sorted(set(x.casa) | set(x.fora))
    ix = {t: i for i, t in enumerate(eqs)}
    n = len(eqs)
    A = np.zeros((len(x), n + 1))
    A[np.arange(len(x)), [ix[t] for t in x.casa]] = 1
    A[np.arange(len(x)), [ix[t] for t in x.fora]] = -1
    A[:, n] = 1  # vantagem de casa
    idade = (dia - x.date).dt.days.values.astype(float)
    w = 0.5 ** (idade / MEIA_VIDA)
    y = x.margem.values.astype(float)
    Wa = A * w[:, None]
    R = LAMBDA * np.eye(n + 1)
    R[n, n] = 1e-3  # a vantagem de casa não se puxa para 0
    b = np.linalg.solve(A.T @ Wa + R, Wa.T @ y)
    return {t: float(b[ix[t]]) for t in eqs}, float(b[n])


def colunas(G):
    """Para cada jogo: a previsão das forças (casa + força casa − força fora) com o que se sabia antes desse dia."""
    prev = np.full(len(G), np.nan)
    for dia, idx in G.groupby('date').groups.items():
        F, hca = forcas(G, dia)
        if not F:
            continue
        for i in idx:
            r = G.loc[i]
            prev[G.index.get_loc(i)] = hca + F.get(r.casa, 0.0) - F.get(r.fora, 0.0)
    G = G.copy()
    G['prev'] = prev
    return G


XS = ['prev', 'f_casa', 'f_fora', 'b2b_casa', 'b2b_fora']


def ajustar(T):
    X = np.column_stack([np.ones(len(T))] + [T[c].values.astype(float) for c in XS])
    beta, *_ = np.linalg.lstsq(X, T.margem.values.astype(float), rcond=None)
    res = T.margem.values - X @ beta
    return beta, float(np.std(res))


def prever_linhas(beta, T):
    X = np.column_stack([np.ones(len(T))] + [T[c].values.astype(float) for c in XS])
    return X @ beta


def phi(z):
    return 0.5 * (1 + np.vectorize(math.erf)(np.asarray(z) / math.sqrt(2)))


def logloss(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def avaliar(G, semanas=4):
    """Treina com o que havia antes de cada uma das últimas `semanas` semanas e mede nessa semana."""
    fim = G.date.max()
    ll_m, ll_b, ll_f, acc, n = [], [], [], [], 0
    for k in range(semanas, 0, -1):
        a, b = fim - pd.Timedelta(days=7 * k), fim - pd.Timedelta(days=7 * (k - 1))
        T = G[(G.date < a) & G.prev.notna()]
        V = G[(G.date >= a) & (G.date < b) & G.prev.notna()]
        if len(T) < 300 or not len(V):
            continue
        beta, s = ajustar(T)
        m = prever_linhas(beta, V)
        y = (V.margem.values > 0).astype(float)
        ll_m.append(logloss(phi(m / s), y) * len(V))
        ll_f.append(logloss(phi(V.prev.values / s), y) * len(V))          # só as forças
        ll_b.append(logloss(np.full(len(V), float((T.margem > 0).mean())), y) * len(V))  # só a vantagem de casa
        acc.append(float(((m > 0) == (y > 0)).sum()))
        n += len(V)
    if not n:
        return None
    return {'jogos': n, 'modelo': sum(ll_m) / n, 'forcas': sum(ll_f) / n, 'casa': sum(ll_b) / n, 'acerta': sum(acc) / n}


def main():
    destino = Path(sys.argv[1])
    jogos, D = carregar()
    G, cal = jogos_equipas(jogos)
    G = colunas(G)
    print('jogos com previsão das forças:', int(G.prev.notna().sum()), 'de', len(G), flush=True)
    av = avaliar(G)
    if av:
        print('últimas 4 semanas (%d jogos): log loss modelo %.4f · só forças %.4f · só casa %.4f · acerta quem ganha %.1f%%'
              % (av['jogos'], av['modelo'], av['forcas'], av['casa'], av['acerta'] * 100), flush=True)
    if '--avaliar' in sys.argv:
        return
    if not av or min(av['modelo'], av['forcas']) >= av['casa']:
        print('guarda: o modelo dos jogos não ganhou à vantagem de casa; não escrevo', flush=True)
        return
    beta, s = ajustar(G[G.prev.notna()])
    print('coeficientes:', dict(zip(['const'] + XS, np.round(beta, 3))), '· σ = %.2f' % s, flush=True)
    # 6 dez: nas últimas 4 semanas, só as forças erraram menos do que a regressão por cima (0,635 vs 0,645): fica a que
    # errar menos (com as forças, margem = previsão das forças)
    so_forcas = av['forcas'] < av['modelo']
    if so_forcas:
        beta = np.array([0.0, 1.0] + [0.0] * (len(XS) - 1))
        print('fica só com as forças (erram menos nas últimas 4 semanas)', flush=True)
    # jogos que aí vêm (calendário da ESPN) e quem falta pelo relatório de lesões
    hoje = jogos.date.max()
    fora = None
    if argumento('--lesoes'):
        from prever import fora_pelo_relatorio
        fora = fora_pelo_relatorio(jogos, D, argumento('--lesoes'))
    F, hca = forcas(G, hoje + pd.Timedelta(days=1))
    out = {}
    for d, c, f in D.get('sched') or []:
        dd = pd.Timestamp(d)
        if not (hoje < dd <= hoje + pd.Timedelta(days=DIAS)) or c not in F or f not in F:
            continue
        linha = {'prev': hca + F[c] - F[f],
                 'f_casa': sum((fora(c, dd) or {}).values()) if fora else 0.0,
                 'f_fora': sum((fora(f, dd) or {}).values()) if fora else 0.0,
                 'b2b_casa': int((dd - pd.Timedelta(days=1)) in cal.get(c, ())),
                 'b2b_fora': int((dd - pd.Timedelta(days=1)) in cal.get(f, ()))}
        m = float(prever_linhas(beta, pd.DataFrame([linha]))[0])
        out.setdefault(str(dd.date()), {})[f + '@' + c] = {'casa': c, 'fora': f, 'm': round(m, 2), 's': round(s, 2)}
    try:
        M = json.load(open(destino))
    except Exception:
        M = {}
    M['jogos'] = out
    M['jogos_guarda'] = av
    json.dump(M, open(destino, 'w'), separators=(',', ':'))
    print('escrito:', destino, '·', sum(len(v) for v in out.values()), 'jogos em', len(out), 'dias', flush=True)


if __name__ == '__main__':
    main()
