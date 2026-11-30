"""Experiência: prever a dispersão de cada jogador (quanto varia de jogo para jogo), não só a média.

Uso: python3 ml/dispersao.py   (precisa do ml/tabela.csv.gz e do ml/previsoes-teste.json do treinar.py; ~20 min)

Hoje o motor usa variância = k × média, com k da estatística (pontos 3,0…) puxado para a regularidade de cada jogador
na época passada (kOf em docs/core.js). Aqui, um segundo modelo aprende o erro ao quadrado do modelo da média
((real − previsão)²) com as mesmas colunas. Compara-se nos mesmos jogos (de trimestre a trimestre, desde out 2024):
- NLL (quanto a distribuição prevista "acerta" no que aconteceu; menor é melhor)
- cobertura: em quantos jogos o real ficou a menos de 1 desvio-padrão da previsão (devia ser ~68%)
"""
import json
from datetime import date

import numpy as np
import pandas as pd

from dados import AQUI, STATS, carregar
from treinar import ENTRADAS, ler, modelo

# k do motor por estatística (docs/core.js)
K = {'pts': 3.0, 'reb': 1.4, 'ast': 1.3, 'fg3': 1.2, 'stl': 1.1, 'blk': 1.1, 'tov': 1.05,
     'fgm': 1.25, 'fga': 1.45, 'ftm': 2.0, 'fta': 2.0, 'fg3a': 1.6}
DESDE = pd.Timestamp('2024-10-01')


def k_motor(jogos):
    """kOf do motor: variância ÷ média de cada jogador na época passada, puxada para o k da estatística."""
    out = {}
    for (p, e), g in jogos.groupby(['p', 'season']):
        n = len(g)
        for s in STATS:
            x = g[s].dropna()
            m = x.mean()
            if n >= 15 and m > 0:
                out[(p, e + 1, s)] = min(2 * K[s], max(0.6 * K[s], (n * x.var() / m + 20 * K[s]) / (n + 20)))
    return out


def nll(y, mu, var):
    var = np.clip(var, 0.05, None)
    return 0.5 * (np.log(var) + (y - mu) ** 2 / var)


def main():
    t = ler()
    jogos, D = carregar()
    ids = {p[0]: i for i, p in enumerate(D['players'])}
    prev = json.load(open(AQUI / 'previsoes-teste.json'))
    k = pd.DataFrame([(pd.Timestamp(a), ids.get(int(b) if b.isdigit() else b, ids.get(b)), c, int(d), v[1]) for (a, b, c, d), v in
                      ((key.split('|'), v) for key, v in prev.items())], columns=['data', 'p', 'stat', 'h', 'ml'])
    t = t.merge(k, on=['data', 'p', 'stat', 'h'])
    km = k_motor(jogos)
    t['k_motor'] = [km.get((r.p, r.epoca, r.stat), K[r.stat]) for r in t[['p', 'epoca', 'stat']].itertuples()]
    t['r2'] = (t.real - t.ml) ** 2
    cols = ENTRADAS + ['ml', 'k_motor']
    per = t.data.dt.to_period('Q')
    out = []
    for q in sorted(per.unique()):
        if q.end_time < DESDE:
            continue
        treino, teste = t[t.data < q.start_time], t[per == q].copy()
        for s in STATS:
            a, b = treino[treino.stat == s], teste.stat == s
            teste.loc[b, 'var_ml'] = modelo().fit(a[cols], a.r2).predict(teste.loc[b, cols])
        out.append(teste)
        print('  ', q, flush=True)
    P = pd.concat(out)
    P['var_k'] = P.stat.map(K) * P.ml
    P['var_motor'] = P.k_motor * P.ml
    linhas = ['## ' + str(date.today()) + ' · dispersão de cada jogador (de trimestre a trimestre, desde out 2024)', '',
              '| Estatística | NLL k fixo | NLL motor (kOf) | NLL modelo | Melhoria vs motor | Cobertura 1 dp motor | modelo |',
              '|---|---|---|---|---|---|---|']
    tot = []
    for s in STATS:
        x = P[P.stat == s]
        a, b, c = (nll(x.real, x.ml, x[v]).mean() for v in ('var_k', 'var_motor', 'var_ml'))
        cov = lambda v: ((x.real - x.ml).abs() <= np.sqrt(x[v].clip(lower=0.05))).mean() * 100
        tot.append(b - c)
        linhas.append(f'| {s} | {a:.4f} | {b:.4f} | {c:.4f} | {b - c:+.4f} | {cov("var_motor"):.0f}% | {cov("var_ml"):.0f}% |')
    linhas.append('')
    linhas.append(f'NLL média: o modelo da dispersão fica {np.mean(tot):+.4f} melhor que o motor por jogo (positivo = melhor).')
    txt = '\n'.join(linhas) + '\n'
    print(txt)
    with open(AQUI / 'RESULTADOS.md', 'a') as f:
        f.write('\n' + txt)


if __name__ == '__main__':
    main()
