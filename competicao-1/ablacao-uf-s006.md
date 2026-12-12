# S006 · Ablação de UF de residência

**Hipótese.** A UF de residência acrescenta sinal regional acima dos atributos do C1-E002. Para testá-la, mantive a mesma regressão logística, o mesmo preparo e os cinco folds congelados. O C1-E003 acrescentou somente a UF de residência como categoria, codificada dentro do treino de cada fold. Os 20.000 registros de treino têm UF válida. O experimento não usou indicadores socioeconômicos externos.

| Modelo | F1 | F2 | F3 | F4 | F5 | Média ± DP | Accuracy OOF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C1-E002 · Logística | 0,55625 | 0,55825 | 0,56400 | 0,55750 | 0,56800 | 0,56080 ± 0,00500 | 0,56080 |
| C1-E003 · Logística + UF | 0,55900 | 0,55675 | 0,56500 | 0,55675 | 0,56150 | 0,55980 ± 0,00351 | 0,55980 |

A UF melhorou dois folds e piorou três. Em 20.000 previsões pareadas, corrigiu 1.157 erros e criou 1.177, saldo de **20 acertos a menos**, ou **−0,10 ponto percentual**. Os efeitos regionais variaram. Por exemplo, São Paulo passou de 1.594 para 1.590 erros entre 3.578 solicitações, enquanto o Rio de Janeiro passou de 359 para 375 erros entre 863 solicitações. A tabela divulga somente totais agregados de UFs com pelo menos 100 observações. Essas diferenças, calculadas em dados históricos de solicitações aprovadas, não estabelecem efeitos causais nem demonstram equidade.

**Decisão:** manter o C1-E002 como referência principal. A ablação reduz a prioridade de indicadores agregados por UF. Ela deixa em aberto se outro modelo, uma chave territorial mais precisa ou um bloco externo bem definido acrescentaria sinal estável. [Métricas](results/s006/metricas.json) · [Erros pareados por UF](results/s006/erros-por-uf.csv) · [OOF](results/s006/C1-E003-oof.csv)
