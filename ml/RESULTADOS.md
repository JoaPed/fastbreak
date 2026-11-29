# Resultados

Cada vez que se corre `python3 ml/treinar.py` acrescenta-se aqui o resumo (o mais recente em baixo).

## 2026-11-29 · treino até 2026-11-07, teste desde 2026-11-08

Colunas: media_epoca, media_passada, jogos_epoca, jogos_passada, media_5, media_10, minutos_5, minutos_epoca, por_minuto_epoca, dias_sem_jogar, casa, jogou_ontem, adversario_jogou_ontem, jogos_ultimos_7_dias, adversario_concede, adversario_ritmo, antecedencia, motor

| Estatística | Jogos no teste | Erro médio motor | Erro médio modelo | Desvio motor | Desvio modelo | Melhoria |
|---|---|---|---|---|---|---|
| pts | 3214 | 4.580 | 4.534 | 4.0134 | 3.9625 | +1.3% |
| reb | 3214 | 1.900 | 1.883 | 1.7029 | 1.6500 | +3.1% |
| ast | 3214 | 1.339 | 1.334 | 1.4717 | 1.4464 | +1.7% |
| fg3 | 3214 | 0.904 | 0.908 | 1.2484 | 1.2640 | -1.2% |
| fg3a | 3214 | 1.510 | 1.505 | 1.3410 | 1.3169 | +1.8% |
| fgm | 3214 | 1.745 | 1.727 | 1.6028 | 1.5769 | +1.6% |
| fga | 3214 | 2.734 | 2.717 | 1.8914 | 1.8288 | +3.3% |
| ftm | 3214 | 1.319 | 1.314 | 1.9411 | 1.9023 | +2.0% |
| fta | 3214 | 1.599 | 1.596 | 2.2470 | 2.2004 | +2.1% |
| stl | 3214 | 0.702 | 0.693 | 1.1506 | 1.1275 | +2.0% |
| blk | 3214 | 0.492 | 0.501 | 0.8935 | 0.8821 | +1.3% |
| tov | 3214 | 0.909 | 0.899 | 1.2127 | 1.1815 | +2.6% |

| Antecedência | Melhoria média (desvio) |
|---|---|
| 1 dia(s) | +0.9% |
| 7 dia(s) | +1.4% |
| 13 dia(s) | +2.6% |

### Dias ganhos (node ml/decisao.cjs) · 20 dias das runs desde 8 nov · 400 plantéis por dia

| Quem escolhe o lineup | Alvos reais | Alvos 0,97 × top 5 |
|---|---|---|
| Motor atual (só médias) | 31,8% | 41,4% |
| Modelo novo, 1 dia antes | 33,1% (+1,4% ± 0,7) | 42,4% (+1,0% ± 0,7) |
| Modelo novo, 7 dias antes | 33,0% (+1,2% ± 0,7) | 42,6% (+1,2% ± 0,9) |
| Modelo novo, 13 dias antes | 33,1% (+1,3% ± 0,7) | 41,4% (+0,0% ± 0,9) |

**Leitura (29 nov):**
- O modelo erra menos que o motor em 11 das 12 estatísticas (≈ 2%; só os triplos pioram) e escolhe lineups que
  ganham ~1% mais vezes. É pouco e com só 20 dias de teste ainda pode ser sorte (a diferença é ~2 vezes o ±).
- Atenção: o modelo **diz** probabilidades mais baixas do que acontece (28% contra 33% reais). Para entrar no
  site teria de ser acertado primeiro, senão a app ia mostrar vitórias abaixo do real.
- Um modelo "solto" (folhas pequenas) ficou **pior** que o motor (−0,5%): com estes dados o que funciona é um modelo
  muito regularizado, que só corrige um pouco as médias.
- Com odds o motor continua melhor do que qualquer um destes (odds ≈ +3% de dias ganhos): isto só conta para os
  dias ainda sem odds.

**Próximos passos:** voltar a medir com mais semanas de jogos; acertar a escala (calibração); testar as colunas das
ideias (colegas lesionados, linhas do jogo).
