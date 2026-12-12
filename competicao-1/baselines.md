# Validação e baselines · Crédito

## Partições

Cinco folds de `StratifiedGroupKFold` embaralhados, com semente **20261211**. O grupo é a assinatura de todos os atributos de treino, excluídos ID e alvo. A análise prévia encontrou um par idêntico. O agrupador preserva esse par em um único fold, mantém 4.000 observações por validação e preserva a proporção de 50% de inadimplentes em todos os folds.

A cronologia não é recuperável no esquema observado. Usar UFs inteiras como folds principais mediria a transferência a regiões inéditas. As 27 UFs de residência aparecem em ambas as partições oficiais, favorecendo a avaliação por solicitações dentro da cobertura conhecida. Uma checagem posterior de robustez geográfica é independente desse protocolo principal. [EDA](eda.md) · [Índices congelados](results/baselines/particoes.json)

## Modelos e resultados

O `DummyClassifier` prevê a classe mais frequente no treino de cada fold. A regressão logística usa `C=1`, `lbfgs` e 1.000 iterações máximas. O `ColumnTransformer` imputa numéricos pela mediana e aplica `StandardScaler`. Para categóricos, token de ausência e one-hot com categorias inéditas ignoradas. Todo ajuste ocorre dentro do treino do fold. Foram excluídos o ID, os dois campos constantes documentados, uma cópia da quantidade de contas, geografia direta e códigos opacos de área, idade, sexo, nacionalidade, estado civil e dados do companheiro. Essa escolha define a baseline de referência. Variáveis restantes, como renda, ainda podem refletir desigualdades, e nenhuma medida de equidade foi inferida nesta análise. [Configuração e atributos](results/baselines/metricas.json)

| Modelo | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Fold 5 | Média | DP amostral | OOF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C1-E001 · DummyClassifier | 0,50000 | 0,50000 | 0,50000 | 0,50000 | 0,50000 | 0,50000 | 0,00000 | 0,50000 |
| C1-E002 · Regressão logística | 0,55625 | 0,55825 | 0,56400 | 0,55750 | 0,56800 | 0,56080 | 0,00500 | 0,56080 |

A logística ganhou **6,08 pontos percentuais** de Accuracy OOF. Os folds são de igual tamanho, por isso a média por fold coincide com a acurácia OOF. O ganho mede somente a validação local sobre solicitações aprovadas da competição. [Previsões C1-E001](results/baselines/C1-E001-oof.csv) · [Previsões C1-E002](results/baselines/C1-E002-oof.csv) · [Experimentos](experimentos.md)
