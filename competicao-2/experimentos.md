# Registro de experimentos

**Reprodução na S005.** As cinco métricas por fold, a RMSPE OOF e as previsões de C2-E001 e C2-E002 coincidiram exatamente com a S004 no novo ambiente do projeto. Os identificadores, as partições e os resultados históricos foram preservados. [Verificação da reprodução](../registros/sessoes/2026-12-11-S005.md#reprodução-da-s004)

## S004 · Primeira comparação · 11/12/2026

Sessão [S004](../registros/sessoes/2026-12-11-S004.md). Execução local em CPU, com um thread de BLAS/OpenMP e sem busca de hiperparâmetros. O tempo por modelo mede ajuste e previsão nos cinco folds. O log inclui tempo total e memória de pico do processo.

- **Comando.** `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 ~/.local/share/pipx/venvs/marker-pdf/bin/python -B scripts/baselines.py 2`.
- **Ambiente.** python 3.12.3, numpy 2.4.4, scipy 1.17.1, scikit-learn 1.8.0.
- **Versão do treino.** SHA-256 `4b3445829ab751c6f2354cfda45aec8b39543d6c388935fa81b818f780e8c57b`.
- **Partições.** Cinco folds congelados, semente 20261211. SHA-256 `7e54b6bf0b969a22a565a56063604334877207d0e306f4d2212bb30a4c77a9a2`. [Índices](results/baselines/particoes.json)
- **Versão do código.** baselines.py `5e44e22cf19ac284f57179b8ea64d836b755e5e3de19aac80f4f38e91ba0a04d` · dados.py `d28065c29278a9ef2fcdbfb15af3537e37ec75a7f22d2f062a3e3c750ab4a188`.
- **Artefatos comuns.** [Protocolo e atributos](baselines.md) · [Métricas brutas](results/baselines/metricas.json) · [Log](../registros/logs/2026-12-11-S004/baselines-2.log).

### C2-E001 · DummyRegressor(strategy=mean, peso proporcional a 1/preco²)

- **Hipótese.** Medir a referência constante que minimiza o erro relativo quadrático dentro do treino de cada fold.
- **Atributos e transformações.** Atributos ignorados pelo estimador.
- **RMSPE por fold.** 0.989080 · 0.988949 · 14.850480 · 0.989172 · 0.988931. Média 3.761323, DP amostral 6.199028, OOF 6.931803.
- **Interpretação.** A constante ajustada é sensível a valores-alvo pequenos por construção. O fold com preço mínimo 750 na validação tem RMSPE 14,85048.
- **Tempo de ajuste + inferência.** 0.005 s.
- **Artefato.** [Previsões OOF](results/baselines/C2-E001-oof.csv)

### C2-E002 · Ridge(alpha=1, solver=lsqr) no log do preço

- **Hipótese.** Verificar se a informação tabular e uma transformação logarítmica simples do preço superam o preditor constante.
- **Atributos e transformações.** Atributos listados nas métricas brutas. Imputação e codificação ajustadas no pipeline de cada fold.
- **RMSPE por fold.** 0.300837 · 0.443886 · 8.006531 · 0.479750 · 0.342518. Média 1.914705, DP amostral 3.406211, OOF 3.724167.
- **Interpretação.** Superou C2-E001 em todos os folds. O maior erro concentra 99,65% do erro quadrático relativo no fold 3. Manter o valor e pedir confirmação de unidade antes de avaliar alternativas.
- **Tempo de ajuste + inferência.** 0.193 s.
- **Artefato.** [Previsões OOF](results/baselines/C2-E002-oof.csv)
