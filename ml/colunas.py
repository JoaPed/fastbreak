"""As colunas (o que o modelo sabe de cada jogo antes de ele acontecer).

Regra de ouro: cada coluna só pode usar o que já se sabia `h` dias antes do jogo (h = antecedência do plano:
1 = véspera, 13 = início da run). Os jogos até ao dia `corte` (= data do jogo − h) contam; os depois, não.
O calendário (quem joga quando, casa/fora, jogos seguidos) já se sabe com meses de antecedência, por isso pode usar-se.

Para acrescentar uma coluna: escreve uma função `def col_nome(ctx):` que devolve um número (ou None) e junta-a à
lista COLUNAS no fim. Depois corre `python3 ml/treinar.py` e vê se o erro desce. `ctx` tem:
  ctx.jogo      — o jogo a prever (date, team, opp, home…; sem as estatísticas, claro)
  ctx.antes     — os jogos deste jogador até ao corte (cada estatística é uma lista de números: ctx.antes['pts'])
  ctx.epoca     — os mesmos, só desta época
  ctx.passada   — os jogos da época passada
  ctx.corte     — o último dia que se conhece
  ctx.cal       — calendário: {equipa: set(datas em que jogou ou vai jogar)}
  ctx.adv       — o que o adversário concedeu por jogo nos últimos 10 jogos até ao corte ({estatística: número})
  ctx.liga      — a média da liga do mesmo
  ctx.h         — a antecedência em dias
  ctx.stat      — a estatística que se está a prever (pts, reb…)
"""
import numpy as np
import pandas as pd

UM_DIA = pd.Timedelta(days=1)


def media(f, s, n=None):
    """Média da estatística s nos últimos n jogos da fatia f (todos se n=None); None se não há jogos."""
    x = f[s]
    if n:
        x = x[-n:]
    x = x[~np.isnan(x)]
    return float(x.mean()) if len(x) else None


# ---------- o jogador ----------
def col_media_epoca(ctx):
    """Média desta época na estatística a prever."""
    return media(ctx.epoca, ctx.stat)

def col_media_passada(ctx):
    """Média da época passada."""
    return media(ctx.passada, ctx.stat)

def col_jogos_epoca(ctx):
    """Quantos jogos já fez esta época (com poucos, a média desta época vale pouco)."""
    return len(ctx.epoca)

def col_jogos_passada(ctx):
    """Quantos jogos fez na época passada."""
    return len(ctx.passada)

def col_media_5(ctx):
    """Forma: média dos últimos 5 jogos."""
    return media(ctx.antes, ctx.stat, 5)

def col_media_10(ctx):
    """Forma: média dos últimos 10 jogos."""
    return media(ctx.antes, ctx.stat, 10)

def col_minutos_5(ctx):
    """Minutos por jogo nos últimos 5 (o papel do jogador agora)."""
    return media(ctx.antes, 'min', 5)

def col_minutos_epoca(ctx):
    """Minutos por jogo nesta época."""
    return media(ctx.epoca, 'min')

def col_por_minuto_epoca(ctx):
    """Quanto faz por minuto nesta época (separa o talento dos minutos)."""
    m, x = ctx.epoca['min'], ctx.epoca[ctx.stat]
    ok = ~np.isnan(x)
    return float(x[ok].sum() / m[ok].sum()) if m[ok].sum() > 0 else None

def col_dias_sem_jogar(ctx):
    """Dias desde o último jogo dele até ao corte (lesão ou fora da rotação, se forem muitos)."""
    d = ctx.antes['date']
    return (ctx.corte - pd.Timestamp(d[-1])).days if len(d) else None


# ---------- o jogo ----------
def col_casa(ctx):
    """1 = joga em casa, 0 = fora."""
    return int(ctx.jogo.home == 1)

def col_jogou_ontem(ctx):
    """1 se a equipa jogou na véspera (2.º de dois jogos seguidos)."""
    return int((ctx.jogo.date - UM_DIA) in ctx.cal.get(ctx.jogo.team, ()))

def col_adversario_jogou_ontem(ctx):
    """1 se o adversário jogou na véspera (chega mais cansado)."""
    return int((ctx.jogo.date - UM_DIA) in ctx.cal.get(ctx.jogo.opp, ()))

def col_jogos_ultimos_7_dias(ctx):
    """Jogos da equipa nos 7 dias antes (carga)."""
    d = ctx.jogo.date
    return sum(1 for x in ctx.cal.get(ctx.jogo.team, ()) if d - 7 * UM_DIA <= x < d)

def col_adversario_concede(ctx):
    """O que o adversário concede nesta estatística a dividir pela média da liga (1,1 = concede 10% mais)."""
    a, l = ctx.adv.get(ctx.stat), ctx.liga.get(ctx.stat)
    return a / l if a and l else None

def col_adversario_ritmo(ctx):
    """Pontos que o adversário concede por jogo a dividir pela média da liga (jogos rápidos = mais de tudo)."""
    a, l = ctx.adv.get('pts'), ctx.liga.get('pts')
    return a / l if a and l else None

def col_antecedencia(ctx):
    """Com quantos dias de antecedência se está a prever (1 a 13)."""
    return ctx.h


COLUNAS = [
    col_media_epoca, col_media_passada, col_jogos_epoca, col_jogos_passada, col_media_5, col_media_10,
    col_minutos_5, col_minutos_epoca, col_por_minuto_epoca, col_dias_sem_jogar,
    col_casa, col_jogou_ontem, col_adversario_jogou_ontem, col_jogos_ultimos_7_dias,
    col_adversario_concede, col_adversario_ritmo, col_antecedencia,
]
NOMES = [f.__name__[4:] for f in COLUNAS]
