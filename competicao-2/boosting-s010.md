# S010 · Boosting com atributos originais

**Hipótese.** Árvores podem capturar relações não lineares entre áreas, tipologia, bairro e preço além das capturadas pelo Ridge. Para reduzir mudanças simultâneas, mantive os 18 atributos do Ridge, a codificação one-hot, a imputação, a escala e o alvo em log. A matriz foi convertida para saída densa. Usei HistGradientBoostingRegressor com perda quadrática no log, 150 iterações, taxa de aprendizado 0,05, até 15 folhas, 20 amostras mínimas por folha e L2 igual a 1. Semente 20261211, com parada antecipada desativada. Todos os parâmetros foram fixados antes de observar o resultado. [scikit-learn 1.8](https://scikit-learn.org/1.8/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html)

Os folds principais são os da S004 por perfil físico. A sensibilidade usa os folds da S008 por código oficial de bairro, com rótulo normalizado para os pendentes. Cada painel compara com o Ridge original avaliado nos mesmos folds. Os atributos censitários foram excluídos do ajuste, e o preço 750 foi preservado no treino e nas métricas primárias.

| Painel e modelo | F1 | F2 | F3 | F4 | F5 | Média ± DP | RMSPE OOF | OOF com erro de 750 isolado, só diagnóstico |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Principal · C2-E002 Ridge | 0,30084 | 0,44389 | 8,00653 | 0,47975 | 0,34252 | 1,91470 ± 3,40621 | **3,72417** | 0,41755 |
| Principal · C2-E014 Boosting | 0,24753 | 0,28564 | 9,28496 | 0,26383 | 0,26225 | 2,06884 ± 4,03396 | 4,30559 | **0,26188** |
| Auxiliar · C2-E008 Ridge | 0,35886 | 11,64951 | 0,46714 | 0,34794 | 0,40533 | 2,64576 ± 5,03347 | 4,70344 | 0,40866 |
| Auxiliar · C2-E015 Boosting | 0,27718 | 11,28637 | 0,24440 | 0,26803 | 0,27238 | 2,46967 ± 4,92870 | **4,55037** | **0,27287** |

## Interpretação

- **Painel principal.** O boosting melhorou quatro folds, mas a RMSPE oficial OOF subiu de 3,72417 a 4,30559. No fold 3, para o alvo 750, o Ridge previu 190.685 e o boosting 221.323.
- **Sensibilidade.** O boosting melhorou os cinco folds e a RMSPE oficial OOF caiu de 4,70344 para 4,55037. É uma comparação dentro dos folds auxiliares, que medem transferência entre bairros.
- **Diagnóstico.** Ao isolar o erro de 750, a RMSPE OOF cai de 0,41755 para 0,26188 no painel principal. Essa comparação reaproveita os modelos ajustados e distingue a contribuição extrema na avaliação.

**Decisão:** manter o Ridge como referência principal pelo critério oficial. O boosting permanece candidato por seu desempenho nos demais anúncios e por bairro inédito. A adoção de qualquer tratamento do preço extremo depende de confirmar sua unidade ou testar um protocolo bem justificado com a RMSPE completa.

[Métricas, parâmetros e hashes](results/s010/metricas.json) · [OOF principal](results/s010/C2-E014-oof.csv) · [OOF auxiliar](results/s010/C2-E015-oof.csv) · [Sessão S010](../registros/sessoes/2026-12-11-S010.md)
