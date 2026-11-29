"""Treina um modelo por estatística e compara-o com o motor atual nos jogos mais recentes (que o modelo não viu).

Uso: python3 ml/treinar.py   (precisa do ml/tabela.csv.gz: corre antes python3 ml/tabela.py)
Escreve o resumo no ecrã e acrescenta-o a ml/RESULTADOS.md.

O modelo: árvores de decisão em conjunto (gradient boosting do scikit-learn), com perda Poisson (contagens ≥ 0).
Recebe as colunas de colunas.py e também o que o motor atual previa (assim só tem de aprender as correções).
"""
import sys
from datetime import date

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_poisson_deviance

import colunas
from dados import AQUI, STATS

# os jogos a partir daqui ficam de fora do treino e servem só para medir (as últimas ~3 semanas)
TESTE_DESDE = pd.Timestamp('2026-11-08')
ENTRADAS = colunas.NOMES + ['motor']


def modelo():
    # árvores pequenas e muitos jogos por folha: com poucos dados, um modelo "solto" decora ruído e fica pior que o
    # motor (testado a 29 nov: folhas de 80 jogos −0,5%; de 400 jogos +1,8%)
    return HistGradientBoostingRegressor(loss='poisson', learning_rate=0.03, max_iter=300, max_leaf_nodes=15,
                                         min_samples_leaf=400, l2_regularization=5.0, random_state=1)


def main():
    t = pd.read_csv(AQUI / 'tabela.csv.gz', parse_dates=['data'])
    t = t[t.real.notna() & t.motor.notna()]
    treino, teste = t[t.data < TESTE_DESDE], t[t.data >= TESTE_DESDE].copy()
    teste['ml'] = np.nan
    imp = {}
    for s in STATS:
        a, b = treino[treino.stat == s], teste.stat == s
        m = modelo().fit(a[ENTRADAS], a.real)
        teste.loc[b, 'ml'] = m.predict(teste.loc[b, ENTRADAS])
    # medidas: erro médio absoluto (quanto falha, em unidades da estatística) e desvio de Poisson (como o MAE, mas
    # justo para contagens; é o que o modelo minimiza). Melhoria = quanto o modelo novo erra menos que o motor.
    linhas = []
    for s in STATS:
        x = teste[teste.stat == s]
        mae_m, mae_n = (x.real - x.motor).abs().mean(), (x.real - x.ml).abs().mean()
        dev_m = mean_poisson_deviance(x.real, x.motor.clip(lower=0.05))
        dev_n = mean_poisson_deviance(x.real, x.ml.clip(lower=0.05))
        linhas.append((s, len(x) // len(set(x.h)), mae_m, mae_n, dev_m, dev_n))
    por_h = []
    for h, x in teste.groupby('h'):
        dm = np.mean([mean_poisson_deviance(y.real, y.motor.clip(lower=.05)) / y.real.mean() for _, y in x.groupby('stat')])
        dn = np.mean([mean_poisson_deviance(y.real, y.ml.clip(lower=.05)) / y.real.mean() for _, y in x.groupby('stat')])
        por_h.append((h, dm, dn))
    out = ['## ' + str(date.today()) + ' · treino até ' + str((TESTE_DESDE - pd.Timedelta(days=1)).date()) + ', teste desde ' + str(TESTE_DESDE.date()),
           '', 'Colunas: ' + ', '.join(ENTRADAS), '',
           '| Estatística | Jogos no teste | Erro médio motor | Erro médio modelo | Desvio motor | Desvio modelo | Melhoria |',
           '|---|---|---|---|---|---|---|']
    for s, n, mm, mn, dm, dn in linhas:
        out.append(f'| {s} | {n} | {mm:.3f} | {mn:.3f} | {dm:.4f} | {dn:.4f} | {(1 - dn / dm) * 100:+.1f}% |')
    out += ['', '| Antecedência | Melhoria média (desvio) |', '|---|---|']
    for h, dm, dn in por_h:
        out.append(f'| {h} dia(s) | {(1 - dn / dm) * 100:+.1f}% |')
    txt = '\n'.join(out) + '\n'
    print(txt)
    if '--sem-guardar' not in sys.argv:
        with open(AQUI / 'RESULTADOS.md', 'a') as f:
            f.write('\n' + txt)
    teste.to_csv(AQUI / 'previsoes-teste.csv.gz', index=False)
    # para o teste de decisão (node ml/decisao.cjs): {data|jogador|estatística|h: [motor, modelo]}
    import gzip, json
    ids = [p[0] for p in json.load(gzip.open(AQUI / 'dados.json.gz'))['players']]
    out = {f'{r.data.date()}|{ids[r.p]}|{r.stat}|{r.h}': [round(r.motor, 3), round(r.ml, 3)] for r in teste.itertuples()}
    json.dump(out, open(AQUI / 'previsoes-teste.json', 'w'))


if __name__ == '__main__':
    main()
