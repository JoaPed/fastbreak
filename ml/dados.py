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
# equipas que não são da NBA (jogo das estrelas, etc.)
FORA = {'STARS', 'STRIPES', 'WORLD', ''}


def carregar(caminho=AQUI / 'dados.json.gz'):
    """Devolve (jogos, extra): jogos = DataFrame com um jogo de jogador por linha; extra = o resto do ficheiro."""
    D = json.load(gzip.open(caminho))
    jogos = pd.DataFrame(D['games'], columns=D['keys'])
    jogos = jogos[~jogos.team.isin(FORA) & ~jogos.opp.isin(FORA)].copy()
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
