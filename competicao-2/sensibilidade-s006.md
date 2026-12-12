# S006 · Preço extremo e validação por bairro

## Auditoria do preço 750

A aba Data descreve `preco` como o preço de venda. Ela informa m² para as áreas, mas omite moeda, escala ou indicação de que algum anúncio tenha outra unidade. Há uma única observação com preço 750. O segundo menor preço de treino é 90.000. Entre cinco outros apartamentos do mesmo rótulo de bairro, do mesmo tipo e com área útil dentro de ±10%, a mediana é 280.000. Esse grupo contextualiza a discrepância, sem determinar a causa nem o preço correto. [Dados da competição](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2/data) · [Auditoria reproduzível](results/s006/auditoria-preco-750.json)

| OOF da S004 | RMSPE oficial | RMSPE diagnóstica sem o erro de 750 | Parcela do erro quadrático relativo OOF atribuída ao caso |
| --- | ---: | ---: | ---: |
| C2-E001 · Dummy ponderado | 6,931803 | 0,905563 | 98,29% |
| C2-E002 · Ridge log | 3,724167 | 0,417554 | 98,74% |

A análise diagnóstica reaproveita as previsões OOF e tira o caso apenas do cálculo auxiliar. Ela preserva os modelos ajustados, inclusive quando o caso fez parte de outros folds de treino. No fold 3, o Ridge teve RMSPE oficial de 8,006531 e RMSPE diagnóstica de 0,475486. O preço 750 permanece na métrica primária, nos folds oficiais locais e nos dados originais.

**Pergunta preparada para o professor.** “Na base de treinamento do Trabalho 2, há um único preço igual a 750, enquanto o segundo menor é 90.000. Qual é a unidade esperada para a coluna `preco`? O valor 750 está correto na mesma unidade ou há uma errata para essa observação?”

## Sensibilidade a bairros inéditos

Reexecutei o Dummy ponderado e o Ridge log com cinco folds de `GroupKFold` por rótulo de bairro normalizado, sem embaralhamento. Os rótulos foram normalizados por grafia, sem usar as equivalências geográficas auditadas na S006. Cada bairro pertence a um único fold, incluindo todos os anúncios dos correspondentes grupos físicos. O fold 1 contém os 1.599 anúncios de Boa Viagem. Os outros quatro têm 771 anúncios cada. O tamanho de Boa Viagem impede folds equilibrados por volume sem dividir esse bairro. [Partições de sensibilidade](results/s006/particoes-por-bairro.json) · [Comportamento de GroupKFold](https://scikit-learn.org/1.8/modules/generated/sklearn.model_selection.GroupKFold.html)

| Modelo | F1 | F2 | F3 | F4 | F5 | Média ± DP | RMSPE OOF | OOF sem o caso 750, apenas diagnóstico |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C2-E003 · Dummy ponderado | 0,991643 | 0,989179 | 0,987499 | 0,987595 | 17,261447 | 4,243473 ± 7,277269 | 7,062091 | 0,922911 |
| C2-E004 · Ridge log | 0,359963 | 0,312824 | 0,425957 | 0,361794 | 11,768499 | 2,645807 ± 5,099898 | 4,786830 | 0,419179 |

O Ridge continua à frente do Dummy nos cinco folds. Sua RMSPE OOF sobe de 3,724167 na validação principal para 4,786830 na sensibilidade. Ao isolar o erro de 750, os valores ficam próximos, em 0,417554 e 0,419179, respectivamente. Nessa comparação, a diferença na métrica completa está muito concentrada em um caso. A medida diagnóstica, os folds desbalanceados e a igualdade de rótulos sem equivalentes oficiais limitam conclusões sobre transferência geográfica. Os [folds por perfil físico da S004](results/baselines/particoes.json) continuam como referência principal para seleção. [Métricas e variabilidade](results/s006/metricas.json)
