"""Experiência: e se o modelo soubesse quem vai faltar ao jogo (lesões)?

Uso: python3 ml/ausentes.py   (precisa do ml/tabela.csv.gz; ~40 min). Acrescenta o resultado a RESULTADOS.md.

Ainda não temos o histórico do relatório de lesões, mas temos quem não jogou: para cada jogo, os minutos por jogo dos
habituais (20+ min nos últimos jogos) que ficaram de fora, na equipa do jogador e na do adversário. No treino usa-se o
que aconteceu mesmo; no site viria do relatório de lesões (quem está "Out"). Por isso isto é o máximo que as lesões
podem dar: o relatório não acerta em todas as baixas (decisões de última hora, descansos).
"""
from datetime import date

import numpy as np
import pandas as pd

from dados import AQUI, STATS, carregar, equipas
from treinar import ENTRADAS, dev, ler, prever

DESDE = '2024-10-01'


def main():
    t = ler()
    jogos, _ = carregar()
    eq = equipas(jogos)
    falta = {}
    for team, e in eq.items():
        for d, f in zip(e['date'], e['faltas']):
            falta[(team, pd.Timestamp(d))] = f
    info = jogos.set_index(['p', 'date'])[['team', 'opp']]
    ti = info.reindex(list(zip(t.p, t.data)))
    t['colegas_fora_hoje'] = [falta.get((a, d), np.nan) for a, d in zip(ti.team, t.data)]
    t['adversario_fora_hoje'] = [falta.get((a, d), np.nan) for a, d in zip(ti.opp, t.data)]
    res = {}
    for nome, cols in [('como agora', ENTRADAS),
                       ('+ colegas que faltam no jogo', ENTRADAS + ['colegas_fora_hoje']),
                       ('+ colegas e adversários que faltam', ENTRADAS + ['colegas_fora_hoje', 'adversario_fora_hoje'])]:
        P = prever(t, cols, freq='Q', desde=DESDE, falar=False)
        res[nome] = {(s, h): 1 - dev(x.real, x.ml) / dev(x.real, x.motor) for (s, h), x in P.groupby(['stat', 'h'])}
        print(nome, f'{np.mean(list(res[nome].values())) * 100:+.2f}%', flush=True)
    linhas = ['## ' + str(date.today()) + ' · quem falta ao jogo (o máximo que as lesões podem dar; de trimestre a trimestre, desde out 2024)', '',
              '| Modelo | Melhoria média | 1 dia antes | 7 dias | 13 dias | ' + ' | '.join(STATS) + ' |', '|---|---|---|---|---|' + '---|' * len(STATS)]
    for nome, r in res.items():
        por_h = {h: np.mean([v for (s, hh), v in r.items() if hh == h]) * 100 for h in (1, 7, 13)}
        por_s = {s: np.mean([v for (ss, hh), v in r.items() if ss == s]) * 100 for s in STATS}
        linhas.append(f'| {nome} | {np.mean(list(r.values())) * 100:+.2f}% | {por_h[1]:+.1f} | {por_h[7]:+.1f} | {por_h[13]:+.1f} | ' + ' | '.join(f'{por_s[s]:+.1f}' for s in STATS) + ' |')
    txt = '\n'.join(linhas) + '\n'
    print(txt)
    with open(AQUI / 'RESULTADOS.md', 'a') as f:
        f.write('\n' + txt)


if __name__ == '__main__':
    main()
