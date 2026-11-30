"""Experiência: prever primeiro os minutos e dar essa previsão ao modelo de cada estatística.

Uso: python3 ml/minutos.py   (precisa do ml/tabela.csv.gz; ~40 min). Acrescenta o resultado a RESULTADOS.md.

1.º passo: um modelo só para os minutos (as mesmas colunas), de trimestre a trimestre, sempre treinado com o que veio
antes. 2.º passo: o modelo de cada estatística recebe também `minutos_previstos`. Compara-se com o modelo de agora nos
mesmos trimestres (desde out 2024).
"""
from datetime import date

import numpy as np
import pandas as pd

from dados import AQUI, STATS, carregar
from treinar import ENTRADAS, dev, ler, modelo, prever

DESDE = '2024-10-01'


def main():
    t = ler()
    jogos, _ = carregar()
    mins = jogos.set_index(['p', 'date'])['min']
    base = t[t.stat == 'pts'][['p', 'data', 'h'] + ENTRADAS].copy()
    base['real_min'] = mins.reindex(list(zip(base.p, base.data))).to_numpy()
    base = base[base.real_min.notna()]
    per = base.data.dt.to_period('Q')
    out = []
    for q in sorted(per.unique()):
        treino, teste = base[base.data < q.start_time], base[per == q].copy()
        if len(treino) < 30_000 or not len(teste):
            continue
        teste['minutos_previstos'] = modelo().fit(treino[ENTRADAS], treino.real_min).predict(teste[ENTRADAS])
        out.append(teste[['p', 'data', 'h', 'minutos_previstos', 'real_min']])
        print('  minutos', q, flush=True)
    M = pd.concat(out)
    e_m = (M.real_min - M.minutos_previstos).abs().mean()
    e_b = (M.real_min - t[t.stat == 'pts'].set_index(['p', 'data', 'h']).minutos_5.reindex(list(zip(M.p, M.data, M.h))).to_numpy()).abs().mean()
    print(f'erro dos minutos: modelo {e_m:.2f} · média dos últimos 5 {e_b:.2f}', flush=True)
    t = t.merge(M[['p', 'data', 'h', 'minutos_previstos']], on=['p', 'data', 'h'], how='left')
    res = {}
    for nome, cols in [('como agora', ENTRADAS), ('+ minutos previstos', ENTRADAS + ['minutos_previstos'])]:
        P = prever(t, cols, freq='Q', desde=DESDE, falar=False)
        res[nome] = {s: 1 - dev(x.real, x.ml) / dev(x.real, x.motor) for s, x in P.groupby('stat')}
        print(nome, f'{np.mean(list(res[nome].values())) * 100:+.2f}%', flush=True)
    linhas = ['## ' + str(date.today()) + ' · minutos primeiro (de trimestre a trimestre, desde out 2024)', '',
              f'Erro médio dos minutos: modelo {e_m:.2f} min · média dos últimos 5 jogos {e_b:.2f} min.', '',
              '| Modelo | Melhoria média | ' + ' | '.join(STATS) + ' |', '|---|---|' + '---|' * len(STATS)]
    for nome, r in res.items():
        linhas.append(f'| {nome} | {np.mean(list(r.values())) * 100:+.2f}% | ' + ' | '.join(f'{r[s] * 100:+.1f}' for s in STATS) + ' |')
    txt = '\n'.join(linhas) + '\n'
    print(txt)
    with open(AQUI / 'RESULTADOS.md', 'a') as f:
        f.write('\n' + txt)


if __name__ == '__main__':
    main()
