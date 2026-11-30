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
  ctx.eq        — os jogos de cada equipa por ordem ({equipa: {'date', 'opp', 'home', 'pf', 'pa', 'faltas'}}; ver dados.py)
"""
import numpy as np
import pandas as pd

from cidades import EQUIPAS, km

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



# ---------- ajudas para as colunas de viagem e de equipa ----------
def _idx(ctx, equipa, ate, incluir=False):
    """Posição do último jogo da equipa antes do dia `ate` (ou até esse dia, com incluir=True); -1 se nenhum."""
    e = ctx.eq.get(equipa)
    if not e:
        return -1
    return int(np.searchsorted(e['date'], np.datetime64(ate), side='right' if incluir else 'left')) - 1

def _local(equipa, adversario, casa):
    """Onde é o jogo: no pavilhão de quem joga em casa."""
    return equipa if casa else adversario

def _descanso(ctx, equipa):
    """Dias de descanso da equipa antes deste jogo (0 = jogou ontem); 7 no máximo."""
    i = _idx(ctx, equipa, ctx.jogo.date)
    if i < 0:
        return None
    return min(7, (ctx.jogo.date - pd.Timestamp(ctx.eq[equipa]['date'][i])).days - 1)

def _forca(ctx, equipa, n=10):
    """Pontos marcados menos sofridos por jogo nos últimos n jogos até ao corte (quão boa está a equipa)."""
    e, i = ctx.eq.get(equipa), _idx(ctx, equipa, ctx.corte, incluir=True)
    if not e or i < 4:
        return None
    a = max(0, i - n + 1)
    return float(np.nanmean(e['pf'][a:i + 1] - e['pa'][a:i + 1]))

def _ritmo(ctx, equipa, n=10):
    """Pontos marcados + sofridos por jogo nos últimos n jogos até ao corte (jogos rápidos ou lentos)."""
    e, i = ctx.eq.get(equipa), _idx(ctx, equipa, ctx.corte, incluir=True)
    if not e or i < 4:
        return None
    a = max(0, i - n + 1)
    return float(np.nanmean(e['pf'][a:i + 1] + e['pa'][a:i + 1]))


# ---------- viagem e cansaço (sai do calendário, que se sabe com antecedência) ----------
def col_descanso(ctx):
    """Dias de descanso da equipa antes do jogo (0 = jogou ontem)."""
    return _descanso(ctx, ctx.jogo.team)

def col_descanso_adversario(ctx):
    """Dias de descanso do adversário."""
    return _descanso(ctx, ctx.jogo.opp)

def col_diferenca_descanso(ctx):
    """Descanso da equipa menos o do adversário (positivo = chega mais fresca)."""
    a, b = _descanso(ctx, ctx.jogo.team), _descanso(ctx, ctx.jogo.opp)
    return a - b if a is not None and b is not None else None

def col_tres_em_quatro(ctx):
    """1 se é o 3.º jogo em 4 dias."""
    d = ctx.jogo.date
    return int(sum(1 for x in ctx.cal.get(ctx.jogo.team, ()) if d - 3 * UM_DIA <= x < d) >= 2)

def col_quatro_em_seis(ctx):
    """1 se é o 4.º jogo em 6 dias."""
    d = ctx.jogo.date
    return int(sum(1 for x in ctx.cal.get(ctx.jogo.team, ()) if d - 5 * UM_DIA <= x < d) >= 3)

def col_km_viagem(ctx):
    """Km desde o local do jogo anterior da equipa até ao deste."""
    t, i = ctx.jogo.team, _idx(ctx, ctx.jogo.team, ctx.jogo.date)
    if i < 0:
        return None
    e = ctx.eq[t]
    return km(_local(t, e['opp'][i], e['home'][i]), _local(t, ctx.jogo.opp, ctx.jogo.home))

def col_fusos_viagem(ctx):
    """Fusos horários do jogo anterior para este (+ = para Este, perde horas de sono)."""
    t, i = ctx.jogo.team, _idx(ctx, ctx.jogo.team, ctx.jogo.date)
    if i < 0:
        return None
    e = ctx.eq[t]
    return EQUIPAS[_local(t, ctx.jogo.opp, ctx.jogo.home)][2] - EQUIPAS[_local(t, e['opp'][i], e['home'][i])][2]

def col_fusos_de_casa(ctx):
    """Fusos entre a casa da equipa e o local do jogo (+ = joga a Este de casa)."""
    t = ctx.jogo.team
    return EQUIPAS[_local(t, ctx.jogo.opp, ctx.jogo.home)][2] - EQUIPAS[t][2]

def col_jogo_na_viagem(ctx):
    """N.º do jogo seguido fora de casa (0 = em casa, 1 = 1.º fora, 4 = 4.º fora seguido)."""
    if ctx.jogo.home == 1:
        return 0
    t, i, n = ctx.jogo.team, _idx(ctx, ctx.jogo.team, ctx.jogo.date), 1
    while i >= 0 and ctx.eq[t]['home'][i] == 0:
        n, i = n + 1, i - 1
    return n

def col_outra_conferencia(ctx):
    """1 se o adversário é da outra conferência (viagens longas)."""
    return int(EQUIPAS[ctx.jogo.team][3] != EQUIPAS[ctx.jogo.opp][3])

def col_altitude(ctx):
    """Altitude do pavilhão em metros (Denver 1600, Utah 1300)."""
    return EQUIPAS[_local(ctx.jogo.team, ctx.jogo.opp, ctx.jogo.home)][4]


# ---------- o jogo ----------
def col_diferenca_forca(ctx):
    """Quanto a equipa é melhor que o adversário (pontos por jogo, últimos 10): muito grande = jogo desequilibrado."""
    a, b = _forca(ctx, ctx.jogo.team), _forca(ctx, ctx.jogo.opp)
    return a - b if a is not None and b is not None else None

def col_desequilibrio(ctx):
    """O tamanho da diferença (sem sinal): jogos desequilibrados dão menos minutos às estrelas no fim."""
    x = col_diferenca_forca(ctx)
    return abs(x) if x is not None else None

def col_ritmo_jogo(ctx):
    """Ritmo das duas equipas juntas (média dos pontos marcados + sofridos de cada uma)."""
    a, b = _ritmo(ctx, ctx.jogo.team), _ritmo(ctx, ctx.jogo.opp)
    return (a + b) / 2 if a is not None and b is not None else None

def col_mes(ctx):
    """Mês do jogo (10 = outubro … 4 = abril): no fim da época há quem descanse ou perca de propósito."""
    return ctx.jogo.date.month


# ---------- o jogador e os colegas ----------
def col_colegas_em_falta(ctx):
    """Minutos por jogo dos colegas habituais que não jogaram no último jogo da equipa até ao corte."""
    t, i = ctx.jogo.team, _idx(ctx, ctx.jogo.team, ctx.corte, incluir=True)
    return float(ctx.eq[t]['faltas'][i]) if i >= 0 else None

def col_colegas_fora_hoje(ctx):
    """Minutos por jogo dos colegas habituais que vão faltar a ESTE jogo (lesões). Com 1 dia de antecedência, todos os
    que faltam (no site: os "Out" do relatório de lesões dessa manhã); com mais, só os que já faltavam no último jogo
    até ao corte e continuam de fora (lesões que já se sabem)."""
    t = ctx.jogo.team
    e = ctx.eq.get(t)
    if not e:
        return None
    d = np.datetime64(ctx.jogo.date)
    i = int(np.searchsorted(e['date'], d))
    if i >= len(e['date']) or e['date'][i] != d:
        return None
    aus = e['ausentes'][i]
    if ctx.h > 1:
        j = _idx(ctx, t, ctx.corte, incluir=True)
        antes = e['ausentes'][j] if 0 <= j < i else {}
        aus = {p: m for p, m in aus.items() if p in antes}
    return float(sum(aus.values()))

def col_tendencia_minutos(ctx):
    """Minutos dos últimos 3 jogos a dividir pelos da época (> 1 = está a jogar mais)."""
    a, b = media(ctx.antes, 'min', 3), media(ctx.epoca, 'min')
    return a / b if a and b else None

def col_jogos_desde_paragem(ctx):
    """Jogos desde que voltou de uma paragem de 10+ dias (10 no máximo)."""
    d = ctx.antes['date']
    n = 0
    for k in range(len(d) - 1, 0, -1):
        if (d[k] - d[k - 1]) / np.timedelta64(1, 'D') >= 10 or n >= 10:
            break
        n += 1
    return min(10, n + 1) if len(d) else None

def col_irregularidade(ctx):
    """Quanto varia: desvio padrão dos últimos 10 jogos a dividir pela média."""
    x = ctx.antes[ctx.stat][-10:]
    x = x[~np.isnan(x)]
    return float(x.std() / x.mean()) if len(x) >= 3 and x.mean() > 0 else None


COLUNAS = [
    col_media_epoca, col_media_passada, col_jogos_epoca, col_jogos_passada, col_media_5, col_media_10,
    col_minutos_5, col_minutos_epoca, col_por_minuto_epoca, col_dias_sem_jogar,
    col_casa, col_jogou_ontem, col_adversario_jogou_ontem, col_jogos_ultimos_7_dias,
    col_adversario_concede, col_adversario_ritmo, col_antecedencia,
    # novas (29 nov): o jogador e os colegas — o único grupo que ajudou (+2,94% → +3,14%; ver RESULTADOS.md)
    col_colegas_em_falta, col_tendencia_minutos, col_jogos_desde_paragem, col_irregularidade,
    # 30 nov: quem falta a este jogo (+3,14% → +5,02% com quem faltou mesmo)
    col_colegas_fora_hoje,
]
# testadas a 30 nov e postas de parte (não ajudaram: viagem e cansaço +2,89%, o jogo +2,96%, contra +2,94% sem elas).
# Para voltar a testar: junta-as à lista COLUNAS e corre tabela.py e importancia.py --grupos.
POR_TESTAR = [
    col_descanso, col_descanso_adversario, col_diferenca_descanso, col_tres_em_quatro, col_quatro_em_seis,
    col_km_viagem, col_fusos_viagem, col_fusos_de_casa, col_jogo_na_viagem, col_outra_conferencia, col_altitude,
    col_diferenca_forca, col_desequilibrio, col_ritmo_jogo, col_mes,
]
# grupos (para medir quanto ajuda cada um: python3 ml/importancia.py)
GRUPOS = {
    'viagem e cansaço': ['descanso', 'descanso_adversario', 'diferenca_descanso', 'tres_em_quatro', 'quatro_em_seis', 'km_viagem',
                         'fusos_viagem', 'fusos_de_casa', 'jogo_na_viagem', 'outra_conferencia', 'altitude'],
    'o jogo': ['diferenca_forca', 'desequilibrio', 'ritmo_jogo', 'mes'],
    'colegas e minutos': ['colegas_em_falta', 'tendencia_minutos', 'jogos_desde_paragem', 'irregularidade'],
}
NOMES = [f.__name__[4:] for f in COLUNAS]
