"""Quanto ajuda cada grupo de colunas novas: treina com e sem cada grupo e compara (de trimestre a trimestre, desde
o fim de 2024, para ser mais rápido que o treinar.py). Uso: python3 ml/importancia.py [--grupos]  (demora ~1 hora; com --grupos, ~2 horas)
Escreve o resultado no ecrã e acrescenta-o a ml/RESULTADOS.md.
"""
import sys
from datetime import date

import numpy as np

import colunas
from dados import AQUI, STATS
from treinar import dev, ler, prever

ANTIGAS = ['media_epoca', 'media_passada', 'jogos_epoca', 'jogos_passada', 'media_5', 'media_10', 'minutos_5', 'minutos_epoca',
           'por_minuto_epoca', 'dias_sem_jogar', 'casa', 'jogou_ontem', 'adversario_jogou_ontem', 'jogos_ultimos_7_dias',
           'adversario_concede', 'adversario_ritmo', 'antecedencia', 'motor']


def melhoria(P):
    return np.mean([1 - dev(y.real, y.ml) / dev(y.real, y.motor) for _, y in P.groupby('stat')]) * 100


def main():
    t = ler()
    variantes = [('as de antes (17 colunas + motor)', ANTIGAS)]
    if '--grupos' in sys.argv:  # cada grupo à parte (mais 3 treinos; sem isto, só as de antes contra todas)
        variantes += [('+ ' + g, ANTIGAS + cols) for g, cols in colunas.GRUPOS.items()]
    variantes += [('todas', colunas.NOMES + ['motor'])]
    res = []
    for nome, cols in variantes:
        P = prever(t, cols, freq='Q', desde='2024-10-01', falar=False)
        res.append((nome, len(cols), melhoria(P), {s: 1 - dev(y.real, y.ml) / dev(y.real, y.motor) for s, y in P.groupby('stat')}))
        print(f'{nome:40s} {res[-1][2]:+.2f}%', flush=True)
    out = ['## ' + str(date.today()) + ' · quanto ajuda cada grupo de colunas (de trimestre a trimestre, desde out 2024)', '',
           '| Colunas | N.º | Melhoria média | ' + ' | '.join(STATS) + ' |', '|---|---|---|' + '---|' * len(STATS)]
    for nome, n, m, por in res:
        out.append(f'| {nome} | {n} | {m:+.2f}% | ' + ' | '.join(f'{por[s] * 100:+.1f}' for s in STATS) + ' |')
    txt = '\n'.join(out) + '\n'
    print(txt)
    with open(AQUI / 'RESULTADOS.md', 'a') as f:
        f.write('\n' + txt)


if __name__ == '__main__':
    main()
