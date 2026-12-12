# S011 · Texto de amenidades na regressão de imóveis

O campo `diferenciais` contém amenidades que ficam fora dos dez indicadores originais. A hipótese foi verificar se acrescentar o texto, ou usá-lo no lugar desses indicadores, reduziria a RMSPE do Ridge. As outras covariáveis foram mantidas em todas as variantes. As referências OOF de indicadores foram recuperadas das S004 e S008 e conferidas contra os mesmos folds e preços. [EDA](eda.md) · [S004](baselines.md) · [S008](piloto-censo-s008.md)

Usei Ridge com `alpha=1` e `solver=lsqr` sobre o log do preço, com exponencial na previsão. O TF-IDF usa palavras e pares de palavras, minúsculas, remoção de acentos, mínimo de cinco documentos, frequência sublinear e normalização L2. O vocabulário, o IDF e o preparo tabular foram ajustados no treino de cada fold. O literal `Nenhum` foi mantido e o treino não tinha texto ausente. Os folds principais agrupam anúncios por perfil físico. O painel auxiliar agrupa por bairro e só usa os códigos do IBGE para definir a separação. Nenhum indicador censitário entrou no modelo. [TF-IDF em scikit-learn 1.8](https://scikit-learn.org/1.8/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)

| Painel e representação de amenidades | F1 | F2 | F3 | F4 | F5 | Média ± DP | RMSPE OOF | OOF sem o erro de 750 (diagnóstico) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Principal · Indicadores · C2-E002 | 0,30084 | 0,44389 | 8,00653 | 0,47975 | 0,34252 | 1,91470 ± 3,40621 | 3,72417 | 0,41755 |
| Principal · TF-IDF · C2-E016 | 0,30129 | 0,43639 | 7,91905 | 0,46077 | 0,34399 | 1,89230 ± 3,36969 | 3,68321 | 0,41265 |
| Principal · TF-IDF + indicadores · C2-E017 | 0,30131 | 0,43201 | 7,91399 | 0,46168 | 0,34387 | 1,89057 ± 3,36782 | **3,68080** | **0,41251** |
| Auxiliar · Indicadores · C2-E008 | 0,35886 | 11,64951 | 0,46714 | 0,34794 | 0,40533 | 2,64576 ± 5,03347 | 4,70344 | 0,40866 |
| Auxiliar · TF-IDF · C2-E018 | 0,35864 | 11,53496 | 0,44811 | 0,34559 | 0,38849 | 2,61516 ± 4,98648 | 4,65689 | **0,39969** |
| Auxiliar · TF-IDF + indicadores · C2-E019 | 0,35960 | 11,52970 | 0,44716 | 0,34648 | 0,38694 | 2,61398 ± 4,98419 | **4,65477** | 0,39987 |

Nos folds principais, a combinação reduziu a RMSPE oficial em 1,16% e melhorou três dos cinco folds. No painel por bairro, reduziu a RMSPE em 1,03% e melhorou quatro folds. O texto em substituição aos indicadores obteve resultados próximos aos da combinação. Isso indica ganho incremental modesto nesta configuração, sem isolar quais termos o produziram.

No painel principal, o erro quadrático relativo do preço 750 responde por **98,70% da redução total** desse erro entre o Ridge original e a combinação. A decomposição compara as somas dos erros quadráticos relativos das duas OOF. Ao tirar apenas esse erro do cálculo, depois do ajuste, a RMSPE melhora de 0,41755 para 0,41251. A RMSPE oficial mantém todos os 4.683 anúncios. A concentração do ganho e a reutilização dos folds justificam tratar a combinação como candidata preliminar entre as opções com atributos originais. A unidade do preço 750 e a data dos anúncios seguem pendentes.

## Reprodução

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B scripts/texto_imoveis_s011.py
```

Dois painéis, duas variantes novas e 20 ajustes em CPU. O primeiro teste somou cerca de 0,98 s de ajuste e previsão. Uma segunda execução reproduziu os quatro arquivos OOF byte a byte, e o recálculo independente confirmou as métricas. [Métricas e hashes](results/s011/metricas.json) · [Sessão S011](../registros/sessoes/2026-12-11-S011.md)
