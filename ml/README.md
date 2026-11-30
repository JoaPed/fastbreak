# Modelo de previsão (machine learning) — experiência

**Pergunta:** para os dias da run que ainda não têm odds (de 2 a 13 dias à frente), um modelo de machine learning
prevê melhor o que cada jogador vai fazer do que as médias do motor atual? E isso dá mais dias ganhos?

Desde 30 nov 2026 **o site usa-o** nos dias que ainda não têm odds (ver "No site", em baixo). Pode desligar-se em
Ajustes → Preferências → "Previsão dos dias sem odds" → Só médias.

## Como funciona (4 passos)

```
dados.json.gz  →  tabela.py  →  treinar.py  →  decisao.cjs
 (jogos reais)    (colunas)     (modelo e        (mais dias
                                 erro)            ganhos?)
```

1. **Dados** (`dados.py`). Os jogos de cada jogador em duas épocas (ESPN), vindos da tarefa do GitHub
   "Dados para medir o motor". Para os ter:
   ```
   git fetch origin dados-motor && git show origin/dados-motor:dados.json.gz > ml/dados.json.gz
   ```
2. **Tabela** (`tabela.py`). Para cada jogo de cada jogador, cada estatística (pontos, ressaltos…) e cada
   antecedência (1, 7 e 13 dias antes), calcula as **colunas**: o que se sabia nesse momento. Também guarda o que o
   **motor atual** previa (só médias) e o que **saiu mesmo**. Demora ~5 minutos.
   ```
   python3 ml/tabela.py
   ```
3. **Treino** (`treinar.py`). Um modelo por estatística (árvores de decisão em conjunto, *gradient boosting*).
   Treina com os jogos até 7 nov e mede com os de 8 nov em diante, que o modelo nunca viu. Acrescenta o resumo a
   `RESULTADOS.md`.
   ```
   python3 ml/treinar.py
   ```
4. **Decisão** (`decisao.cjs`). A medida que interessa: nos dias reais das nossas runs, com plantéis ao acaso, quem
   escolhe melhores lineups (que ganham mais vezes), o motor atual ou o modelo novo?
   ```
   node ml/decisao.cjs            # alvos 0,97 × os 5 melhores do plantel
   MODE=real node ml/decisao.cjs  # os alvos reais de cada dia
   ```

## No site (todos os dias, sem deixar o site lento)

```
tarefa "Modelo (ML) - previsões" (GitHub, 07:41 UTC, ~15 min)  site
 backtest-data.mjs → tabela.py → prever.py → docs/data/ml.json → motor (docs/core.js)
 (jogos + calendário)  (treino)   (próximos 14 dias)
```

- O treino e as previsões correm na tarefa do GitHub (~15 min por dia; a tabela de treino fica guardada e só se juntam os jogos novos), nunca no telemóvel.
- `prever.py` treina com tudo o que já se jogou e prevê os jogos dos próximos 14 dias. Para cada jogador, dia e
  estatística escreve um **fator** = previsão do modelo ÷ previsão do motor (só médias), entre 0,5 e 2.
- O site lê esse ficheiro pequeno e multiplica as médias pelo fator, nos dias sem linha das odds. Com odds, mandam
  as odds (medido: são melhores). O resto do motor (lesões, colegas, usos, otimizador) fica igual.
- Previsões com mais de 4 dias não contam (se a tarefa parar, o site volta às médias sozinho).
- Testar no passado: `python3 ml/prever.py /tmp/ml.json --corte 2026-11-10` (treina só até esse dia e compara com
  o que aconteceu nos 14 dias seguintes).

## Histórico e medir nas runs reais

Cada manhã a tarefa guarda no ramo `ml-historico` o relatório de lesões da ESPN (`lesoes/`) e o que o motor e o
modelo previam para os 14 dias seguintes (`previsoes/`). Para ver se o modelo está mesmo a ganhar:
```
git fetch origin ml-historico && git worktree add /tmp/hist origin/ml-historico
python3 ml/medir.py /tmp/hist          # com --runs, só os dias das runs
```
Guarda também as odds lidas (`odds/`: o consenso e o preço de cada casa), para as picks e para o teste de apostas:
```
python3 ml/apostas.py                   # nos dias de odds já guardados no site
python3 ml/apostas.py --historico /tmp/hist   # com o preço real da melhor casa, desde 30 nov
```
As lesões guardadas servem, daqui a umas semanas, para treinar o modelo com quem vai faltar.

## As colunas (o que o modelo sabe)

Estão todas em **`colunas.py`**, uma função por coluna, com uma linha a explicar. A regra: só pode usar o que já
se sabia **h dias antes** do jogo. O calendário (quem joga quando) já se sabe com antecedência; as estatísticas, só
até ao dia do corte.

| Coluna | O que é |
|---|---|
| `media_epoca`, `media_passada` | média desta época e da época passada |
| `jogos_epoca`, `jogos_passada` | quantos jogos (com poucos, a média vale pouco) |
| `media_5`, `media_10` | forma: últimos 5 e 10 jogos |
| `minutos_5`, `minutos_epoca` | minutos por jogo (o papel do jogador) |
| `por_minuto_epoca` | quanto faz por minuto |
| `dias_sem_jogar` | dias desde o último jogo (lesão, fora da rotação) |
| `casa` | joga em casa |
| `jogou_ontem`, `adversario_jogou_ontem` | jogos seguidos (2.º de dois dias) |
| `jogos_ultimos_7_dias` | carga da equipa |
| `adversario_concede` | o que o adversário concede nesta estatística ÷ média da liga |
| `adversario_ritmo` | pontos que o adversário concede ÷ média da liga |
| `antecedencia` | com quantos dias de antecedência se prevê |
| `colegas_em_falta` | minutos por jogo dos habituais que faltaram no último jogo da equipa |
| `tendencia_minutos` | minutos dos últimos 3 jogos ÷ os da época |
| `jogos_desde_paragem` | jogos desde que voltou de uma paragem de 10+ dias |
| `irregularidade` | quanto varia nos últimos 10 jogos |
| `colegas_fora_hoje` | minutos por jogo dos habituais que vão faltar a este jogo (no site: os "Out" do relatório de lesões; com mais de 1 dia, só os que já faltavam) |
| `motor` | o que o motor atual previa (assim o modelo só aprende as correções) |

### Acrescentar uma coluna (exemplo)

1. Em `colunas.py`, escreve a função:
   ```python
   def col_tres_jogos_em_quatro_dias(ctx):
       """1 se a equipa joga o 3.º jogo em 4 dias."""
       d = ctx.jogo.date
       return int(sum(1 for x in ctx.cal.get(ctx.jogo.team, ()) if d - 3 * UM_DIA <= x < d) >= 2)
   ```
2. Junta-a à lista `COLUNAS` no fim do ficheiro.
3. Corre outra vez `tabela.py`, `treinar.py` e `decisao.cjs` e compara com o resultado anterior em `RESULTADOS.md`.

### Ideias de colunas por testar
- colegas de equipa lesionados (quem falta sobe os outros): precisa do histórico de lesões, que ainda não guardamos;
- diferença de pontos esperada no jogo (jogos desequilibrados → menos minutos para as estrelas): precisa das
  linhas do jogo das casas;
- jogos no Natal ou na NBA Cup.
- já testadas e postas de parte (30 nov, não ajudaram): viagens, fusos, altitude, outra conferência, descanso,
  diferença de força e ritmo do jogo, mês (em `colunas.py`, lista `POR_TESTAR`).

## Medidas

- **Erro médio**: quanto falha, em média, nas unidades da estatística (ex.: 4,5 pontos).
- **Desvio** (de Poisson): parecido, mas justo para contagens pequenas (roubos, desarmes). É o que o modelo tenta
  baixar. "Melhoria" = quanto menos erra do que o motor.
- **Dias ganhos** (`decisao.cjs`): a percentagem de vezes que o lineup escolhido cumpriu os objetivos. A diferença
  vem com ± (o erro da medida): só conta se for bem maior que esse ±.

## O que já se viu

Ver `RESULTADOS.md` (o mais recente em baixo).
