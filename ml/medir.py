"""Mede o modelo nas previsões que fez mesmo (não num teste no passado): cada manhã a tarefa guarda o que o motor e o
modelo previam (ramo ml-historico, pasta previsoes/); aqui compara-se com o que os jogadores fizeram.

Uso:
    git fetch origin ml-historico && git worktree add /tmp/hist origin/ml-historico
    python3 ml/medir.py /tmp/hist          (precisa de ml/dados.json.gz atualizado, ver README)
Com --runs, só os dias das runs (os que interessam ao plano).
"""
import gzip
import json
import sys
from pathlib import Path

import pandas as pd

from dados import AQUI, STATS, carregar
from treinar import dev


def main():
    pasta = Path(sys.argv[1]) / 'previsoes'
    jogos, D = carregar()
    ids = {p[0]: i for i, p in enumerate(D['players'])}
    linhas = []
    for f in sorted(pasta.glob('*.json.gz')):
        x = json.load(gzip.open(f))
        linhas += [l + [f.name.split('.')[0]] for l in x['linhas']]
    if not linhas:
        sys.exit('ainda sem previsões guardadas em ' + str(pasta))
    P = pd.DataFrame(linhas, columns=['jogador', 'data', 'h', 'stat', 'motor', 'modelo', 'feito'])
    P['p'] = P.jogador.map(ids)
    P['data'] = pd.to_datetime(P.data)
    if '--runs' in sys.argv:
        dias = {d['date'] for d in D.get('days', []) if d.get('date')}
        P = P[P.data.dt.strftime('%Y-%m-%d').isin(dias)]
    real = jogos.set_index(['p', 'date'])[STATS]
    P = P.join(real, on=['p', 'data'], how='inner')  # só quem jogou mesmo
    P['real'] = [getattr(r, r.stat) for r in P.itertuples()]
    P = P[P.real.notna()]
    print('previsões guardadas de', P.feito.min(), 'a', P.feito.max(), '·', P.data.nunique(), 'dias de jogos ·', len(P) // 12, 'jogos de jogadores')
    print('\n| Estatística | Previsões | Desvio motor | Desvio modelo | Melhoria |\n|---|---|---|---|---|')
    melh = []
    for s in STATS:
        x = P[P.stat == s]
        if len(x) < 50:
            continue
        dm, dn = dev(x.real, x.motor), dev(x.real, x.modelo)
        melh.append(1 - dn / dm)
        print(f'| {s} | {len(x)} | {dm:.4f} | {dn:.4f} | {(1 - dn / dm) * 100:+.1f}% |')
    print(f'\nMelhoria média: {sum(melh) / len(melh) * 100:+.1f}%')
    print('\n| Antecedência | Melhoria média |\n|---|---|')
    for h0, h1 in [(1, 1), (2, 4), (5, 9), (10, 14)]:
        x = P[(P.h >= h0) & (P.h <= h1)]
        r = [1 - dev(y.real, y.modelo) / dev(y.real, y.motor) for _, y in x.groupby('stat') if len(y) >= 50]
        if r:
            print(f'| {h0}–{h1} dias | {sum(r) / len(r) * 100:+.1f}% |')


if __name__ == '__main__':
    main()
