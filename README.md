# Histórico do modelo (ML)

Escrito todas as manhãs pela tarefa "Modelo (ML) - previsões" (`.github/workflows/ml.yml` no `main`).

- `lesoes/AAAA-MM-DD.json.gz` — o relatório de lesões da ESPN dessa manhã (tal como vem), para um dia treinar o modelo com quem vai faltar.
- `previsoes/AAAA-MM-DD.json.gz` — o que o motor (só médias) e o modelo previam para cada jogador, jogo e estatística dos 14 dias seguintes. `ml/medir.py` compara com o que aconteceu.
