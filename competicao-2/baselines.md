# Validação e baselines · Imóveis

## Partições

Cinco folds de `GroupKFold` com embaralhamento e semente **20261211**. A chave de grupo combina bairro e tipo normalizados, área útil e extra, quartos, suítes e vagas. Dessa forma, anúncios com o mesmo perfil físico permanecem juntos mesmo se tipo de vendedor ou amenidades divergirem. Foram 696 grupos repetidos pelo critério físico, abrangendo 2.290 linhas, com tamanho máximo de 19. A chave é um agrupador conservador. Sem endereço, edifício, unidade ou data, ela tanto pode agrupar imóveis distintos quanto deixar de agrupar alterações de um mesmo anúncio.

Uma divisão aleatória por linha separaria alguns perfis coincidentes. Separar bairros inteiros avaliaria regiões desconhecidas, cenário com cobertura limitada no teste oficial. Manter grupos físicos como unidade de divisão conserva a proteção principal nesta etapa e deixa a avaliação de transferência entre bairros para uma análise de sensibilidade. Nenhuma partição foi alterada em função dos resultados. [EDA](eda.md) · [Índices congelados](results/baselines/particoes.json) · [GroupKFold no scikit-learn 1.8](https://scikit-learn.org/1.8/modules/generated/sklearn.model_selection.GroupKFold.html)

## Métrica e modelos

A fórmula oficial do Kaggle e a do `AGENTS.md` coincidem. RMSPE é `sqrt(mean(((predito - real) / real) ** 2))`, calculada em escala original e reportada aqui como razão, sem multiplicação por 100. Foram verificados zero preços nulos ou negativos. O cálculo rejeita valores incompatíveis, não finitos e preço real zero.

- **C2-E001 · DummyRegressor.** Estratégia `mean` com pesos proporcionais a `1/preco²` no treino de cada fold. Esse valor constante minimiza o erro quadrático relativo no treino, pois a perda para uma constante `c` é a média de `(c - preco)² / preco²`. Os pesos são normalizados por uma constante comum para preservar a equivalência.
- **C2-E002 · Ridge no log de preço.** `alpha=1` e solver `lsqr`, com `TransformedTargetRegressor` para aplicar `log` no treino e `exp` antes de medir RMSPE. O pipeline ajusta mediana e escala dos campos numéricos e flags. Os categóricos têm token de ausência e um one-hot que aceita categorias inéditas. Usa os 18 atributos originais restantes após a exclusão de ID e texto livre. O log é uma hipótese para assimetria e escala relativa, sem equivalência exata com a função objetivo RMSPE.

| Modelo | Fold 1 · 868 | Fold 2 · 893 | Fold 3 · 1.004 | Fold 4 · 975 | Fold 5 · 943 | Média | DP amostral | OOF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C2-E001 · DummyRegressor | 0,98908 | 0,98895 | 14,85048 | 0,98917 | 0,98893 | 3,76132 | 6,19903 | 6,93180 |
| C2-E002 · Ridge log | 0,30084 | 0,44389 | 8,00653 | 0,47975 | 0,34252 | 1,91470 | 3,40621 | 3,72417 |

A RMSPE OOF aplica a fórmula uma vez sobre todas as previsões individuais. Por ser uma raiz de média quadrática, ela incorpora o fold problemático com peso diferente da média simples por fold. Ridge superou o Dummy nos cinco folds, mas o pior erro quadrático relativo responde por **99,65%** da soma desse erro no fold 3 do Ridge e **99,89%** no Dummy. Esse é o fold que contém o preço real mínimo de 750. O caso tem influência decisiva na métrica. O relatório preserva o valor oficial. Antes de tuning, confirmar a unidade com o professor e considerar diagnósticos auxiliares robustos, mantida a métrica primária. [Métricas e concentração de erro](results/baselines/metricas.json) · [Previsões C2-E001](results/baselines/C2-E001-oof.csv) · [Previsões C2-E002](results/baselines/C2-E002-oof.csv) · [Experimentos](experimentos.md)
