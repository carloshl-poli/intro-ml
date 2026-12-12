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

## S006 · Sensibilidade por bairro · 11/12/2026

Dois modelos de referência com os mesmos atributos e hiperparâmetros da S004, agora em cinco folds determinísticos de `GroupKFold` por bairro normalizado, sem embaralhamento. Os folds principais foram preservados. O uso desta partição avalia transferência a rótulos de bairro ausentes no treino. Nenhuma coluna da tabela geográfica da S006 foi usada.

- **Comando.** `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/s006.py 2`.
- **Ambiente.** Python 3.12.3, NumPy 2.4.4, SciPy 1.17.1 e scikit-learn 1.8.0. Hashes de código, treino e partições estão nas métricas.
- **Artefatos comuns.** [Sessão S006](../registros/sessoes/2026-12-11-S006.md) · [Relatório](sensibilidade-s006.md) · [Métricas e hash](results/s006/metricas.json) · [Partição](results/s006/particoes-por-bairro.json) · [Log](../registros/logs/2026-12-11-S006/imoveis.log)

### C2-E003 · Dummy ponderado por preço

- **Hipótese e configuração.** Verificar a sensibilidade do preditor constante da S004. `DummyRegressor(strategy="mean")`, com pesos proporcionais a `1/preco²` no treino de cada fold.
- **Resultado.** RMSPE por fold 0,991643 · 0,989179 · 0,987499 · 0,987595 · 17,261447. Média 4,243473, DP 7,277269 e OOF 7,062091. A RMSPE OOF de C2-E001 era 6,931803 nos folds principais.
- **Interpretação.** O preço 750 foi avaliado no fold 5 e domina o erro nesse fold. Manter a validação agrupada por bairro como sensibilidade.
- **Orçamento e artefato.** 0,004 s de ajuste mais inferência em CPU. [OOF](results/s006/C2-E003-oof.csv)

### C2-E004 · Ridge log

- **Hipótese e configuração.** Medir o efeito de bairros ausentes no treino sobre a baseline convencional. Ridge com alvo em log, `alpha=1` e solver `lsqr`. Mantidos os atributos de C2-E002, imputação e escala de numéricos e flags, one-hot para categorias e inversão exponencial para a RMSPE.
- **Resultado.** RMSPE por fold 0,359963 · 0,312824 · 0,425957 · 0,361794 · 11,768499. Média 2,645807, DP 5,099898 e OOF 4,786830, contra 3,724167 de C2-E002 nos folds principais.
- **Interpretação.** Superou o Dummy nos cinco folds. Isolando o erro do preço 750 na análise diagnóstica, os protocolos têm RMSPE OOF de 0,419179 e 0,417554. A métrica oficial permanece com todos os registros.
- **Orçamento e artefato.** 0,157 s de ajuste mais inferência em CPU. [OOF](results/s006/C2-E004-oof.csv)

## S008 · Piloto de renda e infraestrutura · 11/12/2026

A hipótese comum é que os atributos censitários acrescentem sinal aos dados dos anúncios. O painel principal usa as partições congeladas de C2-E002 e sua OOF arquivada. O painel auxiliar usa cinco folds determinísticos de GroupKFold por código de bairro, com C2-E008 como referência. Para pendentes, o agrupador auxiliar usa o rótulo normalizado.

- **Comando.** `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/piloto_censo_s008.py`.
- **Ambiente.** Python 3.12.3, NumPy 2.4.4, SciPy 1.17.1 e scikit-learn 1.8.0.
- **Modelo e preparo.** C2-E002 com alvo em log e inversão antes da RMSPE, `alpha=1`, solver LSQR. Variantes com colunas novas no mesmo bloco de imputação pela mediana e escala ajustado dentro dos folds.
- **Versões, protocolo e artefatos.** [Métricas e hashes](results/s008/metricas.json) · [Partição auxiliar](results/s008/particoes-por-codigo-ibge.json) · [Relatório](piloto-censo-s008.md) · [Sessão S008](../registros/sessoes/2026-12-11-S008.md) · [Log](../registros/logs/2026-12-11-S008/piloto.log)

### C2-E005 · Ridge log + renda · folds principais

- **RMSPE por fold.** 0.301035 · 0.441610 · 7.872679 · 0.473479 · 0.339122. Média 1.885585, DP 3.347639, OOF 3.662194.
- **Comparação pareada.** Delta OOF -0.061974. Delta diagnóstico isolando o erro de 750 -0.003406.
- **Orçamento e saída.** 0.154 s de ajuste e inferência em CPU. [OOF](results/s008/C2-E005-oof.csv)

### C2-E006 · Ridge log + infraestrutura · folds principais

- **RMSPE por fold.** 0.301124 · 0.441996 · 7.892458 · 0.476849 · 0.336262. Média 1.889738, DP 3.356406, OOF 3.671358.
- **Comparação pareada.** Delta OOF -0.052809. Delta diagnóstico isolando o erro de 750 -0.002586.
- **Orçamento e saída.** 0.177 s de ajuste e inferência em CPU. [OOF](results/s008/C2-E006-oof.csv)

### C2-E007 · Ridge log + renda e infraestrutura · folds principais

- **RMSPE por fold.** 0.300862 · 0.441208 · 7.882203 · 0.476737 · 0.338459. Média 1.887894, DP 3.351695, OOF 3.666647.
- **Comparação pareada.** Delta OOF -0.057520. Delta diagnóstico isolando o erro de 750 -0.002669.
- **Orçamento e saída.** 0.177 s de ajuste e inferência em CPU. [OOF](results/s008/C2-E007-oof.csv)

### C2-E008 · Ridge log sem dados externos · folds auxiliares

- **RMSPE por fold.** 0.358863 · 11.649507 · 0.467136 · 0.347941 · 0.405331. Média 2.645756, DP 5.033469, OOF 4.703438.
- **Comparação pareada.** Delta OOF +0.000000. Delta diagnóstico isolando o erro de 750 +0.000000.
- **Orçamento e saída.** 0.145 s de ajuste e inferência em CPU. [OOF](results/s008/C2-E008-oof.csv)

### C2-E009 · Ridge log + renda · folds auxiliares

- **RMSPE por fold.** 0.346462 · 10.461815 · 0.462233 · 0.339737 · 0.410252. Média 2.404100, DP 4.504679, OOF 4.226335.
- **Comparação pareada.** Delta OOF -0.477103. Delta diagnóstico isolando o erro de 750 -0.013011.
- **Orçamento e saída.** 0.192 s de ajuste e inferência em CPU. [OOF](results/s008/C2-E009-oof.csv)

### C2-E010 · Ridge log + infraestrutura · folds auxiliares

- **RMSPE por fold.** 0.347680 · 10.484030 · 0.470584 · 0.332645 · 0.414632. Média 2.409914, DP 4.513905, OOF 4.235409.
- **Comparação pareada.** Delta OOF -0.468029. Delta diagnóstico isolando o erro de 750 -0.011552.
- **Orçamento e saída.** 0.203 s de ajuste e inferência em CPU. [OOF](results/s008/C2-E010-oof.csv)

### C2-E011 · Ridge log + renda e infraestrutura · folds auxiliares

- **RMSPE por fold.** 0.347089 · 10.210213 · 0.449522 · 0.342396 · 0.397881. Média 2.349420, DP 4.394533, OOF 4.125031.
- **Comparação pareada.** Delta OOF -0.578407. Delta diagnóstico isolando o erro de 750 -0.018556.
- **Orçamento e saída.** 0.193 s de ajuste e inferência em CPU. [OOF](results/s008/C2-E011-oof.csv)

A renda isolada teve a menor RMSPE no painel principal e os dois blocos juntos no painel auxiliar. As conclusões seguem exploratórias pela cronologia desconhecida dos anúncios e pela influência do preço 750.

## S009 · Retorno à baseline nos anúncios sem chave · 11/12/2026

**Hipótese.** Para anúncios com geografia ausente, utilizar a previsão da referência original do mesmo fold pode reduzir o erro do modelo enriquecido. A hipótese foi formulada após os resultados da S008 e avaliada nos mesmos OOF, sem retreinamento.

- **Comando e ambiente.** `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/retorno_baseline_s009.py`. Python 3.12.3, NumPy 2.4.4, SciPy 1.17.1 e scikit-learn 1.8.0.
- **Regra.** Usar o Ridge com os atributos originais para os 28 anúncios sem `CD_BAIRRO` validado e preservar a OOF enriquecida nos demais. Os dois painéis mantêm seus próprios folds congelados. [Relatório](retorno-baseline-s009.md) · [Métricas, hashes e OOF](results/s009/metricas.json) · [Sessão S009](../registros/sessoes/2026-12-11-S009.md)

### C2-E012 · Renda e retorno à baseline nos folds principais

C2-E005 para chaves válidas e C2-E002 para ausentes. RMSPE por fold: 0,301052 · 0,441611 · 7,872677 · 0,473181 · 0,339147. RMSPE OOF 3,662186, frente a 3,662194 de C2-E005 e 3,724167 de C2-E002. RMSPE 0,377879 no subgrupo sem chave. Ajuste de modelos dispensado, com apenas recomposição de OOF. [Previsões](results/s009/C2-E012-oof.csv)

### C2-E013 · Renda, infraestrutura e retorno nos folds auxiliares

C2-E011 para chaves válidas e C2-E008 para ausentes. RMSPE por fold: 0,347089 · 10,210212 · 0,449522 · 0,334378 · 0,397777. RMSPE OOF 4,124923, frente a 4,125031 de C2-E011 e 4,703438 de C2-E008. RMSPE 0,463225 no subgrupo sem chave. Ajuste de modelos dispensado, com apenas recomposição de OOF. [Previsões](results/s009/C2-E013-oof.csv)

## S010 · Boosting com atributos originais · 11/12/2026

- **Hipótese.** Um modelo de árvores captura relações não lineares entre área, tipo e bairro e pode melhorar a previsão sem recorrer ao Censo.
- **Configuração comum.** HistGradientBoostingRegressor com alvo em log, taxa 0,05, 150 iterações, até 15 folhas, 20 amostras por folha, L2 1, semente 20261211 e sem parada antecipada. Mesmos 18 atributos, codificação, imputação e escala do Ridge, com saída densa do pré-processador. RMSPE em escala original. Nenhuma busca de hiperparâmetros.
- **Comando e ambiente.** `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/boosting_imoveis_s010.py`. Python 3.12.3, NumPy 2.4.4, SciPy 1.17.1 e scikit-learn 1.8.0. [Parâmetros, partições e hashes](results/s010/metricas.json) · [Relatório](boosting-s010.md) · [Sessão S010](../registros/sessoes/2026-12-11-S010.md)

### C2-E014 · Folds principais da S004

RMSPE por fold 0,247530 · 0,285637 · 9,284959 · 0,263827 · 0,262254. Média 2,068841, DP 4,033955 e OOF 4,305593, ante 3,724167 de C2-E002. O erro no alvo 750 desfavorece o boosting no OOF completo. O Ridge permanece como referência principal. Tempo de ajuste e previsão em CPU 2,110 s. [OOF](results/s010/C2-E014-oof.csv)

### C2-E015 · Folds auxiliares por código de bairro da S008

RMSPE por fold 0,277181 · 11,286367 · 0,244395 · 0,268029 · 0,272385. Média 2,469671, DP 4,928699 e OOF 4,550374, ante 4,703438 de C2-E008. Melhorou os cinco folds do painel de transferência. Tempo de ajuste e previsão em CPU 1,880 s. [OOF](results/s010/C2-E015-oof.csv)

## S011 · Ablação do texto `diferenciais` · 11/12/2026, 22h43–22h44, UTC−03

- **Hipótese.** O texto pode acrescentar informação além dos dez indicadores de amenidades. Comparei indicadores, TF-IDF e a combinação, mantendo as demais covariáveis e os cinco folds de cada painel arquivado.
- **Configuração.** Ridge com `alpha=1` e `solver=lsqr` no log do preço, com métrica RMSPE na escala original. TF-IDF ajustado dentro de cada fold, com unigramas e bigramas, minúsculas, remoção de acentos Unicode, frequência documental mínima de 5, frequência sublinear e norma L2. Partições congeladas e ajustes determinísticos. As referências de indicadores são C2-E002 e C2-E008, recuperadas por OOF nos mesmos folds.
- **Comando e ambiente.** `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/texto_imoveis_s011.py`. Python 3.12.3, NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0 e uma thread por biblioteca numérica. Sem busca de hiperparâmetros. [Configuração, hashes e métricas](results/s011/metricas.json) · [Relatório](texto-s011.md) · [Sessão S011](../registros/sessoes/2026-12-11-S011.md)

| Experimento | Painel e variante | RMSPE F1–F5 | Média ± DP | RMSPE OOF e delta frente à referência | Tempo |
| --- | --- | --- | ---: | ---: | ---: |
| [C2-E016](results/s011/C2-E016-oof.csv) | Principal, TF-IDF | 0,30129 · 0,43639 · 7,91905 · 0,46077 · 0,34399 | 1,89230 ± 3,36969 | 3,68321 (−0,04096) | 0,214 s |
| [C2-E017](results/s011/C2-E017-oof.csv) | Principal, TF-IDF e indicadores | 0,30131 · 0,43201 · 7,91399 · 0,46168 · 0,34387 | 1,89057 ± 3,36782 | 3,68080 (−0,04337) | 0,260 s |
| [C2-E018](results/s011/C2-E018-oof.csv) | Auxiliar, TF-IDF | 0,35864 · 11,53496 · 0,44811 · 0,34559 · 0,38849 | 2,61516 ± 4,98648 | 4,65689 (−0,04655) | 0,209 s |
| [C2-E019](results/s011/C2-E019-oof.csv) | Auxiliar, TF-IDF e indicadores | 0,35960 · 11,52970 · 0,44716 · 0,34648 · 0,38694 | 2,61398 ± 4,98419 | 4,65477 (−0,04866) | 0,295 s |

**Interpretação.** A combinação teve a menor RMSPE completa entre as representações em cada painel. No principal, 98,70% da redução na soma dos erros quadráticos relativos frente ao C2-E002 corresponde ao preço 750. A melhora é preliminar. Manter a baseline histórica como referência e considerar a combinação para confirmação posterior. [Verificações](../registros/logs/2026-12-11-S011/verificacao.log)
