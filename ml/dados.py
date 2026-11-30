"""Carrega os dados do ficheiro `dados.json.gz` (tarefa "Dados para medir o motor") numa tabela de jogos.

Cada linha é um jogo de um jogador: data, equipa, adversário, casa/fora e as estatísticas desse jogo.
Também prepara o calendário de cada equipa (para saber, por exemplo, se jogou na véspera).
"""
import gzip
import json
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).parent
# as estatísticas que o modelo aprende a prever (as dos objetivos do Fast Break que a ESPN dá jogo a jogo)
STATS = ['pts', 'reb', 'ast', 'fg3', 'fg3a', 'fgm', 'fga', 'ftm', 'fta', 'stl', 'blk', 'tov']
from cidades import EQUIPAS


def carregar(caminho=AQUI / 'dados.json.gz'):
    """Devolve (jogos, extra): jogos = DataFrame com um jogo de jogador por linha; extra = o resto do ficheiro."""
    D = json.load(gzip.open(caminho))
    jogos = pd.DataFrame(D['games'], columns=D['keys'])
    # só jogos entre equipas da NBA (fora o jogo das estrelas e afins)
    jogos = jogos[jogos.team.isin(EQUIPAS) & jogos.opp.isin(EQUIPAS)].copy()
    jogos['date'] = pd.to_datetime(jogos['date'])
    # nome de cada jogador (para os exemplos)
    nomes = {i: p[1] for i, p in enumerate(D['players'])}
    jogos['nome'] = jogos['p'].map(nomes)
    jogos = jogos.sort_values(['p', 'date']).reset_index(drop=True)
    return jogos, D


def calendario(jogos):
    """Datas em que cada equipa jogou (para jogou ontem, dias de descanso, jogos nos últimos dias)."""
    cal = jogos[['team', 'date']].drop_duplicates().sort_values(['team', 'date'])
    return {t: set(g.date) for t, g in cal.groupby('team')}


def equipas(jogos):
    """Por equipa, os jogos por ordem: data, adversário, casa, pontos marcados e sofridos e `faltas` = minutos por
    jogo dos habituais (≥ 20 min nos 10 jogos antes) que não jogaram nesse jogo (estrela de fora → mais para os outros)."""
    import numpy as np
    out = {}
    for t, g in jogos.groupby('team'):
        por_jogo = g.groupby(['date', 'eid'])
        linhas = []
        for (d, eid), x in sorted(por_jogo, key=lambda k: k[0][0]):
            linhas.append({'date': d, 'opp': x.opp.iloc[0], 'home': int(x.home.iloc[0]), 'pf': x.pts.sum(), 'min': dict(zip(x.p, x['min']))})
        sofridos = jogos[jogos.opp == t].groupby('eid').pts.sum()
        eids = [e for (_, e), _ in sorted(por_jogo, key=lambda k: k[0][0])]
        faltas, ausentes = [], []  # ausentes = {jogador: minutos por jogo} dos habituais que faltaram
        for i, l in enumerate(linhas):
            ant = linhas[max(0, i - 10):i]
            tot = {}
            for a in ant:
                for p, m in a['min'].items():
                    tot[p] = tot.get(p, 0) + (m or 0)
            hab = {p: m / len(ant) for p, m in tot.items()} if ant else {}
            faltas.append(sum(m for p, m in hab.items() if m >= 20 and p not in l['min']))
            ausentes.append({p: m for p, m in hab.items() if m >= 20 and p not in l['min']})
        out[t] = {
            'date': np.array([l['date'] for l in linhas], dtype='datetime64[ns]'),
            'opp': [l['opp'] for l in linhas], 'home': [l['home'] for l in linhas],
            'pf': np.array([l['pf'] for l in linhas], dtype=float),
            'pa': np.array([sofridos.get(e, np.nan) for e in eids], dtype=float),
            'faltas': np.array(faltas, dtype=float),
            'jogadores': [set(l['min']) for l in linhas],
            'ausentes': ausentes,
        }
    return out
