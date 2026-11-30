"""Treina um modelo por estatística e compara-o com o motor atual em jogos que o modelo não viu.

Uso: python3 ml/treinar.py   (precisa do ml/tabela.csv.gz: corre antes python3 ml/tabela.py)
Escreve o resumo no ecrã e acrescenta-o a ml/RESULTADOS.md (com --sem-guardar, só no ecrã).

Como se mede ("de mês a mês", walk-forward): para cada mês de teste, o modelo treina só com os jogos de ANTES desse
mês e prevê os jogos desse mês. Assim testa-se em muitas épocas e nunca se usa o futuro para prever o passado.

O modelo: árvores de decisão em conjunto (gradient boosting, HistGradientBoostingRegressor do scikit-learn), com perda
Poisson (contagens ≥ 0). Recebe as colunas de colunas.py e também o que o motor atual previa (só tem de aprender as
correções às médias).
"""
import gzip
import json
import sys
from datetime import date

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_poisson_deviance

import colunas
from dados import AQUI, STATS

ENTRADAS = colunas.NOMES + ['motor']
# precisa de pelo menos isto de jogos antes do mês de teste para treinar (≈ uma época)
MIN_TREINO = 150_000


def modelo():
    # árvores pequenas e muitos jogos por folha: com poucos dados, um modelo "solto" decora ruído e fica pior que o
    # motor (testado a 29 nov: folhas de 80 jogos −0,5%; de 400 jogos +1,8%)
    return HistGradientBoostingRegressor(loss='poisson', learning_rate=0.03, max_iter=300, max_leaf_nodes=15,
                                         min_samples_leaf=400, l2_regularization=5.0, random_state=1)


def dev(y, p):
    return mean_poisson_deviance(y, np.clip(p, 0.05, None))


def tabela_melhorias(x, por):
    """Melhoria média do desvio (modelo vs motor) por grupo (época, antecedência…), igual peso a cada estatística."""
    out = []
    for k, g in x.groupby(por):
        r = [1 - dev(y.real, y.ml) / dev(y.real, y.motor) for _, y in g.groupby('stat')]
        out.append((k, len(g) // 12, np.mean(r) * 100))
    return out


def ler():
    t = pd.read_csv(AQUI / 'tabela.csv.gz', parse_dates=['data'])
    t = t[t.real.notna() & t.motor.notna()]
    t['mes_teste'] = t.data.dt.to_period('M')  # (a coluna 'mes' é do modelo)
    return t


def prever(t, entradas=ENTRADAS, freq='M', desde=None, falar=True):
    """De período a período (freq 'M' = mês, 'Q' = trimestre): treina com o que veio antes e prevê esse período."""
    per = t.data.dt.to_period(freq)
    prev = []
    for q in sorted(per.unique()):
        if desde is not None and q.end_time < pd.Timestamp(desde):
            continue
        treino, teste = t[t.data < q.start_time], t[per == q].copy()
        if len(treino) < MIN_TREINO or not len(teste):
            continue
        for s in STATS:
            a, b = treino[treino.stat == s], teste.stat == s
            teste.loc[b, 'ml'] = modelo().fit(a[entradas], a.real).predict(teste.loc[b, entradas])
        prev.append(teste)
        if falar:
            print('  ', q, '·', len(teste) // 12, 'previsões', flush=True)
    return pd.concat(prev)


def main():
    t = ler()
    P = prever(t)
    out = ['## ' + str(date.today()) + ' · de mês a mês, ' + str(P.mes_teste.min()) + ' a ' + str(P.mes_teste.max()) + ' (' + str(P.data.nunique()) + ' dias de jogos)',
           '', 'Colunas: ' + ', '.join(ENTRADAS), '',
           '| Estatística | Previsões | Erro médio motor | Erro médio modelo | Desvio motor | Desvio modelo | Melhoria |',
           '|---|---|---|---|---|---|---|']
    for s in STATS:
        x = P[P.stat == s]
        dm, dn = dev(x.real, x.motor), dev(x.real, x.ml)
        out.append(f'| {s} | {len(x)} | {(x.real - x.motor).abs().mean():.3f} | {(x.real - x.ml).abs().mean():.3f} | {dm:.4f} | {dn:.4f} | {(1 - dn / dm) * 100:+.1f}% |')
    out += ['', '| Época | Previsões por estatística | Melhoria média |', '|---|---|---|']
    out += [f'| {e - 1}-{str(e)[2:]} | {n} | {m:+.1f}% |' for e, n, m in tabela_melhorias(P, 'epoca')]
    out += ['', '| Antecedência | Previsões por estatística | Melhoria média |', '|---|---|---|']
    out += [f'| {h} dia(s) | {n} | {m:+.1f}% |' for h, n, m in tabela_melhorias(P, 'h')]
    txt = '\n'.join(out) + '\n'
    print(txt)
    if '--sem-guardar' not in sys.argv:
        with open(AQUI / 'RESULTADOS.md', 'a') as f:
            f.write('\n' + txt)
    # para o teste de decisão (node ml/decisao.cjs): {data|jogador|estatística|h: [motor, modelo]}
    ids = [p[0] for p in json.load(gzip.open(AQUI / 'dados.json.gz'))['players']]
    out = {f'{r.data.date()}|{ids[r.p]}|{r.stat}|{r.h}': [round(r.motor, 3), round(r.ml, 3)] for r in P.itertuples()}
    json.dump(out, open(AQUI / 'previsoes-teste.json', 'w'))


if __name__ == '__main__':
    main()
