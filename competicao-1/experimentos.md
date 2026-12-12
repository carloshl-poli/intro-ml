# Registro de experimentos

**Reprodução na S005.** As cinco métricas por fold, a Accuracy OOF e as previsões de C1-E001 e C1-E002 coincidiram exatamente com a S004 no novo ambiente do projeto. Os identificadores, as partições e os resultados históricos foram preservados. [Verificação da reprodução](../registros/sessoes/2026-12-11-S005.md#reprodução-da-s004)

## S004 · Primeira comparação · 11/12/2026

Sessão [S004](../registros/sessoes/2026-12-11-S004.md). Execução local em CPU, com um thread de BLAS/OpenMP e sem busca de hiperparâmetros. O tempo por modelo mede ajuste e previsão nos cinco folds. O log inclui tempo total e memória de pico do processo.

- **Comando.** `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 ~/.local/share/pipx/venvs/marker-pdf/bin/python -B scripts/baselines.py 1`.
- **Ambiente.** python 3.12.3, numpy 2.4.4, scipy 1.17.1, scikit-learn 1.8.0.
- **Versão do treino.** SHA-256 `883349f6415e1e5f89550de5c78694a05642857d8488cd249397e34b153fbbe0`.
- **Partições.** Cinco folds congelados, semente 20261211. SHA-256 `c5bab0deb746e81c9429cd5628e2c8a62d0d4c60697ec7526467ba87cae08a3c`. [Índices](results/baselines/particoes.json)
- **Versão do código.** baselines.py `5e44e22cf19ac284f57179b8ea64d836b755e5e3de19aac80f4f38e91ba0a04d` · dados.py `d28065c29278a9ef2fcdbfb15af3537e37ec75a7f22d2f062a3e3c750ab4a188`.
- **Artefatos comuns.** [Protocolo e atributos](baselines.md) · [Métricas brutas](results/baselines/metricas.json) · [Log](../registros/logs/2026-12-11-S004/baselines-1.log).

### C1-E001 · DummyClassifier(strategy=most_frequent)

- **Hipótese.** Estabelecer a acurácia que pode ser obtida conhecendo somente a classe mais frequente no treino do fold.
- **Atributos e transformações.** Atributos ignorados pelo estimador.
- **Accuracy por fold.** 0.500000 · 0.500000 · 0.500000 · 0.500000 · 0.500000. Média 0.500000, DP amostral 0.000000, OOF 0.500000.
- **Interpretação.** O equilíbrio das classes se repetiu em todas as validações. Usar 0,50 como referência.
- **Tempo de ajuste + inferência.** 0.033 s.
- **Artefato.** [Previsões OOF](results/baselines/C1-E001-oof.csv)

### C1-E002 · LogisticRegression(C=1, solver=lbfgs, max_iter=1000)

- **Hipótese.** Medir se os atributos disponíveis, após a exclusão de demografia direta, geografia, constantes e redundância conhecida, superam uma previsão constante.
- **Atributos e transformações.** Atributos listados nas métricas brutas. Imputação e codificação ajustadas no pipeline de cada fold.
- **Accuracy por fold.** 0.556250 · 0.558250 · 0.564000 · 0.557500 · 0.568000. Média 0.560800, DP amostral 0.005004, OOF 0.560800.
- **Interpretação.** Ganho de 0,0608 OOF sobre C1-E001, com ganho em todos os folds. Manter como comparador para as próximas ablações.
- **Tempo de ajuste + inferência.** 1.146 s.
- **Artefato.** [Previsões OOF](results/baselines/C1-E002-oof.csv)
