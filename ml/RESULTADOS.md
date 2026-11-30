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

## 2026-11-29 · de mês a mês, 2023-12 a 2026-11 (503 dias de jogos)

Colunas: media_epoca, media_passada, jogos_epoca, jogos_passada, media_5, media_10, minutos_5, minutos_epoca, por_minuto_epoca, dias_sem_jogar, casa, jogou_ontem, adversario_jogou_ontem, jogos_ultimos_7_dias, adversario_concede, adversario_ritmo, antecedencia, motor

| Estatística | Previsões | Erro médio motor | Erro médio modelo | Desvio motor | Desvio modelo | Melhoria |
|---|---|---|---|---|---|---|
| pts | 219900 | 4.759 | 4.756 | 4.0891 | 3.9187 | +4.2% |
| reb | 219900 | 1.957 | 1.957 | 1.7237 | 1.6647 | +3.4% |
| ast | 219900 | 1.379 | 1.387 | 1.4826 | 1.4425 | +2.7% |
| fg3 | 219900 | 0.904 | 0.916 | 1.2278 | 1.2094 | +1.5% |
| fg3a | 219900 | 1.545 | 1.552 | 1.3543 | 1.3207 | +2.5% |
| fgm | 219900 | 1.827 | 1.825 | 1.6382 | 1.5721 | +4.0% |
| fga | 219900 | 2.912 | 2.900 | 1.9906 | 1.8951 | +4.8% |
| ftm | 219900 | 1.348 | 1.359 | 1.9777 | 1.9405 | +1.9% |
| fta | 219900 | 1.630 | 1.642 | 2.3081 | 2.2597 | +2.1% |
| stl | 219900 | 0.718 | 0.723 | 1.1723 | 1.1518 | +1.7% |
| blk | 219900 | 0.527 | 0.541 | 0.9570 | 0.9515 | +0.6% |
| tov | 219900 | 0.910 | 0.910 | 1.2157 | 1.1855 | +2.5% |

| Época | Previsões por estatística | Melhoria média |
|---|---|---|
| 2023-24 | 50247 | +0.9% |
| 2024-25 | 72033 | +2.8% |
| 2025-26 | 79177 | +3.2% |
| 2026-27 | 18443 | +4.3% |

| Antecedência | Previsões por estatística | Melhoria média |
|---|---|---|
| 1 dia(s) | 73780 | +2.2% |
| 7 dia(s) | 73297 | +2.7% |
| 13 dia(s) | 72823 | +3.1% |

### Dias ganhos (node ml/decisao.cjs) · 37 dias das runs desde 20 out · 300 plantéis por dia · previsões de mês a mês

| Quem escolhe o lineup | Alvos reais | Alvos 0,97 × top 5 |
|---|---|---|
| Motor atual (só médias) | 29,8% (dizia 34,2%) | 38,9% (dizia 42,3%) |
| Modelo novo, 1 dia antes | 30,7% (+0,9% ± 0,4) · dizia 31,1% | 39,7% (+0,8% ± 0,5) |
| Modelo novo, 7 dias antes | 30,5% (+0,7% ± 0,4) · dizia 30,0% | 39,8% (+0,9% ± 0,5) |
| Modelo novo, 13 dias antes | 30,4% (+0,6% ± 0,4) · dizia 28,6% | 39,8% (+0,9% ± 0,6) |

**Leitura (29 nov, 5 épocas):**
- Com 97 744 jogos (5 épocas, ESPN) e teste de mês a mês desde dez 2023, o modelo erra menos que o motor em **todas** as
  12 estatísticas (desvio −0,6% a −4,8%) e em **todas** as épocas testadas; melhora com mais dados (2023-24 +0,9%,
  2024-25 +2,8%, 2025-26 +3,2%, 2026-27 +4,3%) e mais quanto maior a antecedência (1 dia +2,2%, 13 dias +3,1%).
- O erro médio absoluto quase não muda: o ganho está em acertar melhor os casos pequenos e grandes (o desvio de Poisson).
- Nos dias das nossas runs escolhe lineups que ganham +0,6% a +0,9% mais vezes (≈ 2 vezes o ±).
- As probabilidades ficaram **mais certas** que as do motor: com 7 dias, diz 30,0% e ganha 30,5% (o motor diz 34%
  e ganha 30%, por cima).
- A ESPN só dá os jogos de quem está hoje no catálogo: os retirados faltam nas épocas antigas.

## 2026-11-30 · o modelo no site (ml/prever.py), testado no passado

`python3 ml/prever.py /tmp/ml.json --corte 2026-11-12`: treina só com o que se sabia até 12 nov (36 colunas + motor),
prevê os jogos dos 14 dias seguintes como o site os vai receber (calendário, viagens e descanso dos jogos que aí vêm,
equipa atual de cada jogador) e compara com o que aconteceu (2 056 jogos de jogadores):

| Estatística | pts | reb | ast | fg3 | fg3a | fgm | fga | ftm | fta | stl | blk | tov |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Melhoria do desvio | +2,4% | +3,0% | +2,7% | +1,7% | +3,9% | +2,6% | +3,0% | +2,4% | +2,7% | +3,1% | +0,9% | +3,0% |

Melhor que o motor nas 12. Na tarefa diária (1.ª vez a 30 nov), a guarda (treino até há 4 semanas, medido nessas 4
semanas) deu +3,8% de média (de +1,8% nos desarmes a +7,0% nos lançamentos tentados); sem melhoria, a tarefa não
publica e o site fica com as médias.

## 2026-11-30 · quanto ajuda cada grupo de colunas (de trimestre a trimestre, desde out 2024)

| Colunas | N.º | Melhoria média | pts | reb | ast | fg3 | fg3a | fgm | fga | ftm | fta | stl | blk | tov |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| as de antes (17 colunas + motor) | 18 | +2.94% | +4.5 | +3.7 | +2.9 | +1.9 | +3.0 | +4.3 | +5.2 | +2.1 | +2.3 | +2.0 | +0.6 | +2.7 |
| + viagem e cansaço | 29 | +2.89% | +4.4 | +3.6 | +3.0 | +1.9 | +3.0 | +4.3 | +5.0 | +2.0 | +2.2 | +2.1 | +0.6 | +2.7 |
| + o jogo | 22 | +2.96% | +4.6 | +3.7 | +3.0 | +1.9 | +3.0 | +4.4 | +5.4 | +2.0 | +2.2 | +2.0 | +0.6 | +2.7 |
| + colegas e minutos | 22 | +3.14% | +4.7 | +4.0 | +3.2 | +2.0 | +3.4 | +4.6 | +5.7 | +2.2 | +2.3 | +2.1 | +0.6 | +2.9 |
| todas | 37 | +3.12% | +4.7 | +3.9 | +3.1 | +2.0 | +3.4 | +4.6 | +5.7 | +2.0 | +2.2 | +2.1 | +0.7 | +2.9 |

**Leitura (30 nov):** das colunas novas, só o grupo **colegas e minutos** (colegas em falta no último jogo, tendência
dos minutos, jogos desde uma paragem, irregularidade) ajuda: +2,94% → +3,14%, melhor em quase todas as estatísticas.
Viagens (km, fusos, jogos seguidos fora, outra conferência, altitude) e o jogo (diferença de força, ritmo, mês) não
mexem: o calendário já entra pelas colunas antigas (jogou ontem, jogos nos últimos 7 dias) e o resto é ruído.
Ficam no modelo as 17 de antes + as 4 dos colegas (21 + motor); as outras ficam em `colunas.py` (POR_TESTAR).

## 2026-11-30 · de mês a mês, 2023-12 a 2026-11 (501 dias de jogos)

Colunas: media_epoca, media_passada, jogos_epoca, jogos_passada, media_5, media_10, minutos_5, minutos_epoca, por_minuto_epoca, dias_sem_jogar, casa, jogou_ontem, adversario_jogou_ontem, jogos_ultimos_7_dias, adversario_concede, adversario_ritmo, antecedencia, colegas_em_falta, tendencia_minutos, jogos_desde_paragem, irregularidade, motor

| Estatística | Previsões | Erro médio motor | Erro médio modelo | Desvio motor | Desvio modelo | Melhoria |
|---|---|---|---|---|---|---|
| pts | 219696 | 4.748 | 4.739 | 4.0747 | 3.8933 | +4.5% |
| reb | 219696 | 1.955 | 1.952 | 1.7213 | 1.6563 | +3.8% |
| ast | 219696 | 1.378 | 1.384 | 1.4803 | 1.4375 | +2.9% |
| fg3 | 219696 | 0.903 | 0.914 | 1.2265 | 1.2054 | +1.7% |
| fg3a | 219696 | 1.542 | 1.546 | 1.3515 | 1.3123 | +2.9% |
| fgm | 219696 | 1.823 | 1.819 | 1.6339 | 1.5626 | +4.4% |
| fga | 219696 | 2.904 | 2.886 | 1.9809 | 1.8769 | +5.3% |
| ftm | 219696 | 1.346 | 1.357 | 1.9713 | 1.9341 | +1.9% |
| fta | 219696 | 1.627 | 1.639 | 2.3006 | 2.2528 | +2.1% |
| stl | 219696 | 0.718 | 0.723 | 1.1720 | 1.1508 | +1.8% |
| blk | 219696 | 0.527 | 0.541 | 0.9568 | 0.9517 | +0.5% |
| tov | 219696 | 0.909 | 0.909 | 1.2142 | 1.1822 | +2.6% |

| Época | Previsões por estatística | Melhoria média |
|---|---|---|
| 2023-24 | 50175 | +1.3% |
| 2024-25 | 71901 | +2.9% |
| 2025-26 | 79177 | +3.4% |
| 2026-27 | 18443 | +4.3% |

| Antecedência | Previsões por estatística | Melhoria média |
|---|---|---|
| 1 dia(s) | 73712 | +2.6% |
| 7 dia(s) | 73229 | +2.8% |
| 13 dia(s) | 72755 | +3.2% |

### Dias ganhos (node ml/decisao.cjs) · 37 dias das runs desde 20 out · 300 plantéis por dia · 21 colunas + motor

| Quem escolhe o lineup | Alvos reais | Alvos 0,97 × top 5 |
|---|---|---|
| Motor atual (só médias) | 29,8% (dizia 34,2%) | 38,9% (dizia 42,3%) |
| Modelo, 1 dia antes | 30,7% (+0,9% ± 0,4) · dizia 31,0% | 39,6% (+0,7% ± 0,5) |
| Modelo, 7 dias antes | 30,2% (+0,4% ± 0,3) · dizia 29,8% | 39,6% (+0,7% ± 0,4) |
| Modelo, 13 dias antes | 30,1% (+0,3% ± 0,5) · dizia 28,4% | 39,6% (+0,7% ± 0,7) |

**Leitura (30 nov):** com as 4 colunas dos colegas, o erro desce mais do que com as 17 (pontos +4,5% em vez de +4,2%;
todas as épocas e antecedências melhores) e nos dias das runs continua a ganhar mais vezes que o motor, com
probabilidades muito mais certas (diz ~30% e ganha ~30%; o motor diz 34% e ganha 30%). Decisão: **o site passa a
usá-lo nos dias sem odds** (tarefa diária "Modelo (ML) - previsões"; pode desligar-se nas Preferências).

## 2026-11-30 · teste de apostas (só no papel)

Fonte: odds guardadas no site (consenso + margem de 4,5%), previsões de 1 dia antes. 4447 linhas com resultado, 38 dias (2026-10-20 a 2026-11-28).

As casas diziam "mais" em 48.0% e saiu 46.3%.

| Limiar do valor esperado | Apostas (modelo) | Acertou | ROI modelo | Apostas (motor) | ROI motor |
|---|---|---|---|---|---|
| ≥ 0% | 3545 | 54% | +3.3% ± 1.6 | 3560 | +1.9% ± 1.6 |
| ≥ 3% | 2935 | 54% | +3.8% ± 1.8 | 3053 | +3.1% ± 1.8 |
| ≥ 5% | 2596 | 54% | +4.4% ± 1.9 | 2702 | +3.7% ± 1.9 |
| ≥ 10% | 1808 | 54% | +6.3% ± 2.3 | 1987 | +4.9% ± 2.2 |
| ≥ 15% | 1244 | 54% | +8.4% ± 2.9 | 1405 | +5.7% ± 2.7 |

Com o modelo e limiar de 5%, por mercado e lado:

| Mercado | Lado | Apostas | Acertou | ROI |
|---|---|---|---|---|
| ast | mais | 181 | 50% | +4.4% ± 7.9 |
| ast | menos | 252 | 54% | +3.4% ± 6.1 |
| blk | mais | 22 | 64% | +45.4% ± 25.7 |
| blk | menos | 94 | 76% | +20.8% ± 7.4 |
| fg3 | mais | 131 | 51% | +11.6% ± 9.9 |
| fg3 | menos | 226 | 58% | +8.8% ± 6.3 |
| fg3a | menos | 60 | 47% | +1.0% ± 11.7 |
| fga | menos | 42 | 43% | -10.8% ± 14.4 |
| fgm | menos | 44 | 61% | +19.7% ± 14.0 |
| pts | mais | 371 | 50% | -2.4% ± 5.1 |
| pts | menos | 562 | 53% | +1.1% ± 4.0 |
| reb | mais | 198 | 48% | +1.0% ± 7.5 |
| reb | menos | 330 | 53% | -0.1% ± 5.2 |
| stl | mais | 22 | 77% | +80.9% ± 24.5 |
| stl | menos | 48 | 58% | +5.4% ± 13.6 |

As maiores "vantagens" do modelo (para ver se são notícias que lhe faltavam):

- 2026-11-27 Andrew Wiggins fg3 mais 0.5 · modelo 1.4 · valor +118% · fez 1
- 2026-11-20 Tre Jones stl mais 0.5 · modelo 1.1 · valor +116% · fez 1
- 2026-11-27 Derrick Jones Jr. fg3 mais 0.5 · modelo 1.4 · valor +110% · fez 1
- 2026-11-25 Jabari Walker ast mais 0.5 · modelo 1.3 · valor +109% · fez 1
- 2026-11-20 Jamison Battle ast menos 1.5 · modelo 0.8 · valor +108% · fez 0
- 2026-11-20 Bilal Coulibaly stl mais 0.5 · modelo 1.2 · valor +99% · fez 2
- 2026-11-27 Bobby Portis fg3 mais 0.5 · modelo 1.3 · valor +95% · fez 1
- 2026-11-18 John Collins blk mais 0.5 · modelo 1.0 · valor +93% · fez 1

## 2026-11-30 · minutos primeiro (de trimestre a trimestre, desde out 2024)

Erro médio dos minutos: modelo 5.24 min · média dos últimos 5 jogos 5.49 min.

| Modelo | Melhoria média | pts | reb | ast | fg3 | fg3a | fgm | fga | ftm | fta | stl | blk | tov |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| como agora | +3.14% | +4.7 | +4.0 | +3.2 | +2.0 | +3.4 | +4.6 | +5.7 | +2.2 | +2.3 | +2.1 | +0.6 | +2.9 |
| + minutos previstos | +2.91% | +4.3 | +3.7 | +3.1 | +1.9 | +3.3 | +4.1 | +5.0 | +2.1 | +2.4 | +1.9 | +0.3 | +2.8 |

## 2026-11-30 · dispersão de cada jogador (de trimestre a trimestre, desde out 2024)

| Estatística | NLL k fixo | NLL motor (kOf) | NLL modelo | Melhoria vs motor | Cobertura 1 dp motor | modelo |
|---|---|---|---|---|---|---|
| pts | 2.2902 | 2.2810 | 2.2663 | +0.0147 | 66% | 71% |
| reb | 1.3863 | 1.3800 | 1.3709 | +0.0090 | 67% | 71% |
| ast | 1.0092 | 1.0098 | 1.0054 | +0.0044 | 71% | 73% |
| fg3 | 0.5387 | 0.5411 | 0.5443 | -0.0032 | 74% | 76% |
| fg3a | 1.0866 | 1.0761 | 1.0813 | -0.0052 | 74% | 73% |
| fgm | 1.3185 | 1.3145 | 1.3020 | +0.0125 | 67% | 71% |
| fga | 1.8119 | 1.8004 | 1.7749 | +0.0255 | 66% | 71% |
| ftm | 0.9744 | 0.9792 | 0.9795 | -0.0004 | 79% | 79% |
| fta | 1.1755 | 1.1758 | 1.1714 | +0.0044 | 76% | 78% |
| stl | 0.4000 | 0.4027 | 0.4009 | +0.0018 | 78% | 79% |
| blk | 0.0512 | 0.0527 | 0.0515 | +0.0013 | 83% | 84% |
| tov | 0.6052 | 0.6085 | 0.6048 | +0.0037 | 73% | 74% |

NLL média: o modelo da dispersão fica +0.0057 melhor que o motor por jogo (positivo = melhor).

**Leitura (30 nov):**
- **Minutos primeiro:** o modelo dos minutos acerta mais que a média dos últimos 5 (erro 5,2 contra 5,5 min), mas dá-lo
  ao modelo das estatísticas **piora** (+3,14% → +2,91%): o modelo já tira os minutos das mesmas colunas e a previsão
  de minutos só junta ruído. Posto de parte.
- **Dispersão por jogador:** um pouco melhor nos pontos, ressaltos e lançamentos (o motor dá um intervalo um pouco
  estreito demais: 66% dos jogos dentro de 1 desvio-padrão, devia ser 68%), igual ou pior nos triplos e lances livres.
  Ganho pequeno (NLL −0,6% nos pontos); fica por agora a do motor (kOf). Voltar a ver com as lesões.
- **Jogadores que se influenciam:** correlação dos erros entre colegas no mesmo jogo 0,00–0,05 e entre adversários
  0,01–0,03 (340 mil pares, 1 dia antes). Quase independentes: não compensa mexer no motor.

## 2026-11-30 · medianas contra médias, motor e modelo (1 dia antes, desde out 2024)

Melhoria do desvio contra o motor (média das 12 estatísticas): média da época −4,4% · mediana da época −43,5% ·
média dos últimos 10 −5,9% · mediana dos últimos 10 −40,1% · **modelo +2,5%**. A mediana só ganha no erro absoluto
das estatísticas raras (desarmes 0,43 contra 0,52), porque prevê muitas vezes 0 e isso costuma acertar; mas falha a
probabilidade dos jogos grandes. Para um objetivo do Fast Break (soma de 5 jogadores ≥ alvo) o que se soma são as
médias, não as medianas. Fica o modelo.

## 2026-11-30 · quem falta ao jogo (o máximo que as lesões podem dar; de trimestre a trimestre, desde out 2024)

| Modelo | Melhoria média | 1 dia antes | 7 dias | 13 dias | pts | reb | ast | fg3 | fg3a | fgm | fga | ftm | fta | stl | blk | tov |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| como agora | +3.14% | +3.0 | +3.1 | +3.3 | +4.7 | +4.0 | +3.1 | +2.0 | +3.4 | +4.6 | +5.7 | +2.1 | +2.3 | +2.1 | +0.6 | +2.9 |
| + colegas que faltam no jogo | +5.02% | +4.9 | +5.0 | +5.1 | +7.8 | +6.2 | +5.0 | +3.1 | +6.0 | +7.4 | +10.6 | +3.0 | +3.3 | +2.7 | +1.0 | +4.2 |
| + colegas e adversários que faltam | +5.02% | +4.9 | +5.0 | +5.1 | +7.8 | +6.1 | +5.0 | +3.1 | +6.0 | +7.4 | +10.6 | +2.9 | +3.3 | +2.7 | +1.0 | +4.2 |

**Leitura (30 nov):** saber quem falta ao jogo é a coluna que mais ajuda até agora: +3,14% → +5,02%, em todas as
estatísticas (pontos +4,7 → +7,8; lançamentos tentados +5,7 → +10,6) e em todas as antecedências. Quem falta no
adversário não junta nada. É o máximo (usa quem faltou mesmo); no site viria do relatório de lesões. Atenção: o motor do
site já sobe os colegas de quem está "Out" (mateBoost), por isso parte deste ganho o site já tem; ao ligar isto ao
modelo é preciso não contar duas vezes.

## 2026-11-30 · de mês a mês, 2023-12 a 2026-11 (501 dias de jogos)

Colunas: media_epoca, media_passada, jogos_epoca, jogos_passada, media_5, media_10, minutos_5, minutos_epoca, por_minuto_epoca, dias_sem_jogar, casa, jogou_ontem, adversario_jogou_ontem, jogos_ultimos_7_dias, adversario_concede, adversario_ritmo, antecedencia, colegas_em_falta, tendencia_minutos, jogos_desde_paragem, irregularidade, colegas_fora_hoje, motor

| Estatística | Previsões | Erro médio motor | Erro médio modelo | Desvio motor | Desvio modelo | Melhoria |
|---|---|---|---|---|---|---|
| pts | 219696 | 4.748 | 4.717 | 4.0747 | 3.8530 | +5.4% |
| reb | 219696 | 1.955 | 1.946 | 1.7213 | 1.6437 | +4.5% |
| ast | 219696 | 1.378 | 1.381 | 1.4803 | 1.4283 | +3.5% |
| fg3 | 219696 | 0.903 | 0.913 | 1.2265 | 1.2013 | +2.1% |
| fg3a | 219696 | 1.542 | 1.541 | 1.3515 | 1.3022 | +3.6% |
| fgm | 219696 | 1.823 | 1.812 | 1.6339 | 1.5478 | +5.3% |
| fga | 219696 | 2.904 | 2.864 | 1.9809 | 1.8446 | +6.9% |
| ftm | 219696 | 1.346 | 1.355 | 1.9713 | 1.9287 | +2.2% |
| fta | 219696 | 1.627 | 1.637 | 2.3006 | 2.2463 | +2.4% |
| stl | 219696 | 0.718 | 0.723 | 1.1720 | 1.1487 | +2.0% |
| blk | 219696 | 0.527 | 0.541 | 0.9568 | 0.9504 | +0.7% |
| tov | 219696 | 0.909 | 0.907 | 1.2142 | 1.1771 | +3.1% |

| Época | Previsões por estatística | Melhoria média |
|---|---|---|
| 2023-24 | 50175 | +1.8% |
| 2024-25 | 71901 | +3.6% |
| 2025-26 | 79177 | +4.1% |
| 2026-27 | 18443 | +4.6% |

| Antecedência | Previsões por estatística | Melhoria média |
|---|---|---|
| 1 dia(s) | 73712 | +4.3% |
| 7 dia(s) | 73229 | +2.9% |
| 13 dia(s) | 72755 | +3.2% |

### Dias ganhos com a coluna das lesões (37 dias das runs, 300 plantéis por dia)

| Variante | Alvos reais | Alvos 0,97 × top 5 |
|---|---|---|
| Motor atual (com a subida pelos colegas) | 29,8% | 38,9% |
| Modelo de agora, 1 dia | 30,7% (+0,9% ± 0,4) | 39,6% (+0,7% ± 0,5) |
| **Modelo com lesões, 1 dia, motor com a subida** | **31,4% (+1,6% ± 0,6)** | **39,8% (+0,9% ± 0,6)** |
| Modelo com lesões, 1 dia, sem a subida do motor | 30,3% (+0,5% ± 0,4) | 39,0% (+0,1% ± 0,5) |
| Modelo com lesões, 7 dias, sem a subida do motor | 29,2% (−0,6% ± 0,5) | 38,1% (−0,8% ± 0,6) |

**Leitura (30 nov):** com as lesões o modelo ganha mais dias (+1,6% contra +0,9% do modelo de agora). Ao contrário do
que se pensava, tirar a subida do motor pelos colegas lesionados **piora**: as duas juntas ganham mais (o fator do
modelo é sobre o motor sem essa subida, e a subida do motor é por jogador e por quem falta, mais fina). Fica: modelo
com a coluna das lesões e o motor como está.

## 2026-11-30 · modelo desligado em algumas estatísticas (37 dias das runs, 300 plantéis por dia)

`VARS` com `v[7]` = estatísticas em que fica a média do motor. FT e perdas de bola nunca aparecem nos objetivos.

| Variante | Alvos reais, 1 dia | 7 dias | Alvos 0,97 × top 5, 1 dia | 7 dias |
|---|---|---|---|---|
| Motor (só médias) | 29,8% | 29,8% | 38,9% | 38,9% |
| Modelo em todas | +1,56% ± 0,56 | +0,51% ± 0,33 | +0,90% ± 0,55 | +0,67% ± 0,43 |
| Sem desarmes | +1,60% | +0,58% | +0,91% | +0,66% |
| Sem desarmes e roubos | +1,49% | +0,50% | +0,86% | +0,70% |
| Sem desarmes, roubos e triplos | +1,21% | +0,42% | +0,92% | +0,64% |
| Sem triplos (certos e tentados) | +1,10% | — | +0,32% | — |

**Leitura:** desligar não ganha nada que se veja (sem desarmes +0,04%, muito abaixo do ±); desligar os triplos
**perde** (−0,5%). Fica o modelo em todas as estatísticas.
