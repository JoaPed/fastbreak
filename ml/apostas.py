"""Teste de apostas (só no papel, sem dinheiro): onde é que o modelo discorda das casas e se isso daria lucro (ROI).

Uso:
    python3 ml/apostas.py                  → nos dias de odds já guardados (previsões do treinar.py, 1 dia antes)
    python3 ml/apostas.py --historico DIR  → com as previsões e as odds de cada manhã (ramo ml-historico; o que
                                             teria sido possível apostar mesmo, com o melhor preço de cada casa)

Como se decide: para cada linha (ex.: Jokić mais de 11,5 ressaltos), o modelo dá uma probabilidade (média do modelo e
dispersão do motor). Valor esperado = probabilidade × odd − 1. Aposta-se 1 unidade quando passa do limiar (3%, 5%…).
ROI = lucro ÷ total apostado. O ± é o erro da medida: só conta se o ROI for bem maior que ele.

Cuidado: as odds guardadas até 30 nov são o consenso das casas sem a margem; aqui junta-se uma margem de 4,5% (a
normal de −110/−110). Com o histórico (desde 30 nov) usa-se o preço real da melhor casa. O modelo não sabe de lesões
nem notícias do próprio dia, e as casas sabem: uma "vantagem" grande é muitas vezes informação que falta ao modelo.
"""
import glob
import gzip
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as st

from dados import AQUI, STATS, carregar

K = {'pts': 3.0, 'reb': 1.4, 'ast': 1.3, 'fg3': 1.2, 'stl': 1.1, 'blk': 1.1, 'tov': 1.05,
     'fgm': 1.25, 'fga': 1.45, 'ftm': 2.0, 'fta': 2.0, 'fg3a': 1.6}
MARGEM = float(__import__('os').environ.get('MARGEM', 0.045))  # margem das casas (−110/−110 = 4,5%)
LIMIARES = [0.0, 0.03, 0.05, 0.10, 0.15]


def dec(am):
    am = float(am)
    return 1 + (am / 100 if am > 0 else 100 / -am)


def p_mais(mu, k, linha):
    """P(estatística > linha) com média mu e variância k × mu (binomial negativa; Poisson se k ≤ 1)."""
    n = int(np.floor(linha)) + 1  # precisa de pelo menos n
    if mu <= 0:
        return 0.0
    if k <= 1.0001:
        return float(st.poisson.sf(n - 1, mu))
    r = mu / (k - 1)
    return float(st.nbinom.sf(n - 1, r, r / (r + mu)))


def linhas_consenso(D, prev):
    """Apostas possíveis com as odds guardadas no site (consenso sem margem → junta-se a margem normal)."""
    out = []
    for d, v in D['odds'].items():
        for pid, x in v.items():
            if pid.startswith('_') or not isinstance(x, dict):
                continue
            for s, o in x.items():
                if s not in K or not isinstance(o, dict) or o.get('line') is None or o.get('over') is None:
                    continue
                po = 1 / dec(o['over'])
                pu = 1 - po
                m = prev.get((d, pid, s))
                if m is None:
                    continue
                out.append((d, pid, s, float(o['line']), 1 / (po + MARGEM / 2), 1 / (pu + MARGEM / 2), m[0], m[1], int(o.get('books') or 0)))
    return out


def linhas_historico(pasta, D):
    """Com o histórico de cada manhã: previsões guardadas e o melhor preço de cada lado entre as casas."""
    prev = {}
    for f in sorted(glob.glob(str(Path(pasta) / 'previsoes' / '*.json.gz'))):
        for j, d, h, s, mo, ml in json.load(gzip.open(f))['linhas']:
            if (d, j, s) not in prev or h < prev[(d, j, s)][2]:
                prev[(d, j, s)] = (mo, ml, h)
    # odds por casa: {data: {jogador: {stat: {casa: [linha, prob. do mais sem margem, preço mais, preço menos]}}}}
    # (a manhã seguinte tem a última leitura do dia; fica a de cada data no ficheiro mais recente)
    books = {}
    for f in sorted(glob.glob(str(Path(pasta) / 'odds' / '*.json.gz'))):
        books.update(json.load(gzip.open(f)).get('books') or {})
    out = []
    for d, por in books.items():
        for pid, xs in (por or {}).items():
            for s, casas in (xs or {}).items():
                m = prev.get((d, pid, s))
                cs = [c for c in (casas or {}).values() if isinstance(c, list) and len(c) >= 4 and c[2] and c[3]]
                if s not in K or m is None or not cs:
                    continue
                ls = [c[0] for c in cs]
                L = max(set(ls), key=ls.count)  # a linha mais comum; o melhor preço de cada lado nessa linha
                ov, un = [dec(c[2]) for c in cs if c[0] == L], [dec(c[3]) for c in cs if c[0] == L]
                out.append((d, pid, s, float(L), max(ov), max(un), m[0], m[1], len(ov)))
    return out


def main():
    jogos, D = carregar()
    nome = {p[0]: p[1] for p in D['players']}
    ids = [p[0] for p in D['players']]
    real = {(str(r.date.date()), ids[r.p]): r for r in jogos[jogos.date >= '2026-10-01'].itertuples()}
    hist = sys.argv[sys.argv.index('--historico') + 1] if '--historico' in sys.argv else None
    if hist:
        L = linhas_historico(hist, D)
        fonte = 'histórico de cada manhã (melhor preço real entre as casas)'
    else:
        prev = {}
        for k, v in json.load(open(AQUI / 'previsoes-teste.json')).items():
            d, pid, s, h = k.split('|')
            if h == '1':
                prev[(d, pid, s)] = v
        L = linhas_consenso(D, prev)
        fonte = 'odds guardadas no site (consenso + margem de 4,5%), previsões de 1 dia antes'
    A = pd.DataFrame(L, columns=['data', 'jogador', 'stat', 'linha', 'odd_mais', 'odd_menos', 'motor', 'modelo', 'casas'])
    A['real'] = [getattr(real[(d, j)], s) if (d, j) in real else np.nan for d, j, s in zip(A.data, A.jogador, A.stat)]
    A = A[A.real.notna()]  # quem não jogou: aposta anulada
    if not len(A):
        sys.exit('sem linhas com resultado')
    linhas = ['## ' + str(date.today()) + ' · teste de apostas (só no papel)', '',
              f'Fonte: {fonte}. {len(A)} linhas com resultado, {A.data.nunique()} dias ({A.data.min()} a {A.data.max()}).', '']
    # as próprias casas: a linha "mais" saiu na proporção que diziam?
    A['p_casa'] = (1 / A.odd_mais) / (1 / A.odd_mais + 1 / A.odd_menos)
    A['saiu_mais'] = (A.real > A.linha).astype(float)
    linhas.append(f'As casas diziam "mais" em {A.p_casa.mean() * 100:.1f}% e saiu {A.saiu_mais.mean() * 100:.1f}%.')
    linhas.append('')
    tabs = {}
    for quem in ('modelo', 'motor'):
        A['p_' + quem] = [p_mais(m, K[s], l) for m, s, l in zip(A[quem], A.stat, A.linha)]
        ev_m, ev_u = A['p_' + quem] * A.odd_mais - 1, (1 - A['p_' + quem]) * A.odd_menos - 1
        A['lado_' + quem] = np.where(ev_m >= ev_u, 'mais', 'menos')
        A['ev_' + quem] = np.maximum(ev_m, ev_u)
        ganho = np.where(A['lado_' + quem] == 'mais', np.where(A.real > A.linha, A.odd_mais - 1, -1.0), np.where(A.real < A.linha, A.odd_menos - 1, -1.0))
        A['lucro_' + quem] = np.where(A.real == A.linha, 0.0, ganho)  # linha certa (inteira) = devolvida
        tabs[quem] = A
    linhas += ['| Limiar do valor esperado | Apostas (modelo) | Acertou | ROI modelo | Apostas (motor) | ROI motor |', '|---|---|---|---|---|---|']
    for lim in LIMIARES:
        c = []
        for quem in ('modelo', 'motor'):
            x = A[A['ev_' + quem] >= lim]
            n = len(x)
            roi = x['lucro_' + quem].mean() * 100 if n else 0
            err = x['lucro_' + quem].std() / np.sqrt(n) * 100 if n > 1 else 0
            ac = (x['lucro_' + quem] > 0).mean() * 100 if n else 0
            c.append((n, ac, roi, err))
        linhas.append(f'| ≥ {lim * 100:.0f}% | {c[0][0]} | {c[0][1]:.0f}% | {c[0][2]:+.1f}% ± {c[0][3]:.1f} | {c[1][0]} | {c[1][2]:+.1f}% ± {c[1][3]:.1f} |')
    linhas += ['', 'Com o modelo e limiar de 5%, por mercado e lado:', '', '| Mercado | Lado | Apostas | Acertou | ROI |', '|---|---|---|---|---|']
    x = A[A.ev_modelo >= 0.05]
    for (s, lado), g in x.groupby(['stat', 'lado_modelo']):
        if len(g) >= 10:
            linhas.append(f'| {s} | {lado} | {len(g)} | {(g.lucro_modelo > 0).mean() * 100:.0f}% | {g.lucro_modelo.mean() * 100:+.1f}% ± {g.lucro_modelo.std() / np.sqrt(len(g)) * 100:.1f} |')
    # por odd do lado apostado (favorito < 2,0 < azarão)
    x = x.assign(odd=np.where(x.lado_modelo == 'mais', x.odd_mais, x.odd_menos), p=np.where(x.lado_modelo == 'mais', x.p_modelo, 1 - x.p_modelo))
    linhas += ['', 'Com o modelo e limiar de 5%, por odd (decimal) do lado apostado:', '', '| Odd | Apostas | Acertou | ROI |', '|---|---|---|---|']
    for a, b in [(1, 1.6), (1.6, 1.8), (1.8, 2.0), (2.0, 2.3), (2.3, 3.0), (3.0, 99)]:
        g = x[(x.odd >= a) & (x.odd < b)]
        if len(g) >= 10:
            linhas.append(f'| {a:.1f}–{b:.1f} | {len(g)} | {(g.lucro_modelo > 0).mean() * 100:.0f}% | {g.lucro_modelo.mean() * 100:+.1f}% ± {g.lucro_modelo.std() / np.sqrt(len(g)) * 100:.1f} |'.replace('–99.0', '+'))
    # tamanho das apostas: banca de 100 unidades, dia a dia (as apostas do mesmo dia com a banca do início do dia)
    linhas += ['', 'Tamanho das apostas (banca inicial 100, limiar 5%, máximo 5% da banca por aposta e 25% por dia):', '',
               '| Regra | Apostado | Lucro | ROI | Banca no fim | Pior queda |', '|---|---|---|---|---|---|']
    kelly = ((x.p * x.odd - 1) / (x.odd - 1)).clip(lower=0)
    regras = {'1 unidade fixa': lambda b, r, k: 1.0,
              '0,25% da banca': lambda b, r, k: 0.0025 * b,
              '1% da banca': lambda b, r, k: 0.01 * b,
              'Kelly ÷ 4': lambda b, r, k: min(0.05, k / 4) * b,
              'Kelly ÷ 2': lambda b, r, k: min(0.05, k / 2) * b,
              'Kelly inteiro': lambda b, r, k: min(0.05, k) * b}
    x = x.assign(kelly=kelly).sort_values('data')
    for nome_r, f in regras.items():
        banca, topo, queda, total = 100.0, 100.0, 0.0, 0.0
        for d, g in x.groupby('data'):
            b0, ganho = banca, 0.0
            sts = [max(0.0, f(b0, r, r.kelly)) for r in g.itertuples()]
            esc = min(1.0, 0.25 * b0 / sum(sts)) if sum(sts) > 0 else 1.0  # nunca mais de 25% da banca num dia
            for r, st_ in zip(g.itertuples(), sts):
                st_ *= esc
                total += st_
                ganho += st_ * r.lucro_modelo
            banca += ganho
            topo = max(topo, banca)
            queda = max(queda, (topo - banca) / topo)
        linhas.append(f'| {nome_r} | {total:.0f} | {banca - 100:+.1f} | {(banca - 100) / total * 100:+.1f}% | {banca:.1f} | −{queda * 100:.0f}% |')
    # poucas apostas por dia: só as N de mais valor (1 unidade cada)
    linhas += ['', 'Só as N apostas de mais valor de cada dia (1 unidade cada):', '',
               '| Por dia | Filtro | Apostas | Acertou | ROI | Lucro | Dias a ganhar |', '|---|---|---|---|---|---|---|']
    filtros = {'todas as odds': lambda y: y.odd > 0,
               'odd 1,5–3,0': lambda y: (y.odd >= 1.5) & (y.odd <= 3.0),
               'sem desarmes e roubos': lambda y: ~y.stat.isin(['blk', 'stl']),
               'valor até 25% (o resto é quase sempre notícia)': lambda y: y.ev_modelo <= 0.25}
    for n in (1, 3, 5, 10):
        for fn, f in filtros.items():
            y = x[f(x)].sort_values('ev_modelo', ascending=False).groupby('data').head(n)
            if len(y) < 10:
                continue
            dia = y.groupby('data').lucro_modelo.sum()
            linhas.append(f'| {n} | {fn} | {len(y)} | {(y.lucro_modelo > 0).mean() * 100:.0f}% | {y.lucro_modelo.mean() * 100:+.1f}% ± {y.lucro_modelo.std() / np.sqrt(len(y)) * 100:.1f} | {y.lucro_modelo.sum():+.1f} | {(dia > 0).sum()}/{len(dia)} |')
    top = x.sort_values('ev_modelo', ascending=False).head(8)
    linhas += ['', 'As maiores "vantagens" do modelo (para ver se são notícias que lhe faltavam):', '']
    for r in top.itertuples():
        linhas.append(f'- {r.data} {nome.get(r.jogador, r.jogador)} {r.stat} {r.lado_modelo} {r.linha} · modelo {r.modelo:.1f} · valor {r.ev_modelo * 100:+.0f}% · fez {r.real:.0f}')
    txt = '\n'.join(linhas) + '\n'
    print(txt)
    if '--guardar' in sys.argv:
        with open(AQUI / 'RESULTADOS.md', 'a') as f:
            f.write('\n' + txt)


if __name__ == '__main__':
    main()
