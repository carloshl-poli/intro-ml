# S008 · Piloto de renda e infraestrutura

## Protocolo

Mantive o Ridge da S004. O modelo usa log do preço, inversão exponencial para calcular RMSPE e `alpha=1`, solver `lsqr`. O teste foi usado apenas para conferir a cobertura de junção. O bloco renda contém a mediana do rendimento mensal nominal dos responsáveis (`V06006`). O bloco infraestrutura contém as proporções de domicílios em faces de logradouro com calçada, arborização e ponto de ônibus ou van, calculadas conforme a [S007](auditoria-censo-s007.md).

O [arquivo derivado de atributos](results/s008/atributos-por-bairro.csv) possui uma linha por código de bairro. O mapeamento aceita apenas os 64 rótulos validados pela S007, que apontam a 61 bairros. Há chave e valores para 4.655 de 4.683 observações de treino e 1.993 de 2.000 de teste. As demais ficam ausentes na matriz. O pipeline ajusta mediana e escala numéricas apenas no treino do fold. Os destinos sem chave continuam incluídos na avaliação.

Além dos folds principais, usei cinco folds auxiliares determinísticos pelo **código de bairro do IBGE**. Para pendentes, usei o rótulo normalizado como aproximação de grupo. Na S006, o agrupamento pelo rótulo deixava três códigos oficiais em mais de um fold. O agrupamento por código reúne equivalentes como Setúbal e Boa Viagem. As partições auxiliares ficam em arquivo separado e todos os modelos desse painel, inclusive a referência, usam a mesma divisão. O fold auxiliar 1 reúne 1.650 anúncios de Boa Viagem, incluindo Setúbal. [Partições auxiliares](results/s008/particoes-por-codigo-ibge.json)

## Resultados

RMSPE calculada na escala original, apresentada como razão. Menor é melhor. A coluna diagnóstica recalcula a métrica a partir das mesmas previsões OOF, excluindo apenas a contribuição do anúncio com preço 750, sem novo ajuste e sem mudar a avaliação principal.

| Folds principais | F1 | F2 | F3 | F4 | F5 | Média ± DP | OOF oficial | OOF diagnóstico sem 750 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C2-E002 · Original | 0,30084 | 0,44389 | 8,00653 | 0,47975 | 0,34252 | 1,91470 ± 3,40621 | 3,72417 | 0,41755 |
| C2-E005 · Renda | 0,30104 | 0,44161 | 7,87268 | 0,47348 | 0,33912 | 1,88559 ± 3,34764 | **3,66219** | **0,41415** |
| C2-E006 · Infraestrutura | 0,30112 | 0,44200 | 7,89246 | 0,47685 | 0,33626 | 1,88974 ± 3,35641 | 3,67136 | 0,41497 |
| C2-E007 · Ambos | 0,30086 | 0,44121 | 7,88220 | 0,47674 | 0,33846 | 1,88789 ± 3,35169 | 3,66665 | 0,41488 |

| Folds auxiliares por código | F1 | F2 | F3 | F4 | F5 | Média ± DP | OOF oficial | OOF diagnóstico sem 750 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C2-E008 · Original | 0,35886 | 11,64951 | 0,46714 | 0,34794 | 0,40533 | 2,64576 ± 5,03347 | 4,70344 | 0,40866 |
| C2-E009 · Renda | 0,34646 | 10,46182 | 0,46223 | 0,33974 | 0,41025 | 2,40410 ± 4,50468 | 4,22633 | 0,39565 |
| C2-E010 · Infraestrutura | 0,34768 | 10,48403 | 0,47058 | 0,33265 | 0,41463 | 2,40991 ± 4,51390 | 4,23541 | 0,39711 |
| C2-E011 · Ambos | 0,34709 | 10,21021 | 0,44952 | 0,34240 | 0,39788 | 2,34942 ± 4,39453 | **4,12503** | **0,39010** |

## Interpretação e decisão

- Nos **folds principais**, as três variantes melhoraram quatro folds. A renda isolada teve a menor RMSPE, com queda de 1,66% na métrica OOF completa e de 0,82% no diagnóstico sem 750. Juntar infraestrutura não melhorou o resultado em relação à renda isolada nesse painel.
- Nos **folds auxiliares**, os dois blocos juntos melhoraram os cinco folds. O ganho OOF foi de 12,30% na métrica completa e 4,54% no diagnóstico sem 750. Essa avaliação mede a transferência para bairros agrupados por código, com tamanhos de fold diferentes dos folds principais.
- O preço 750 responde por **mais de 99% da redução da soma dos erros quadráticos relativos** nas seis ablações. O sinal nos outros anúncios é favorável, em especial no painel auxiliar, e pequeno no painel principal.
- Nos 28 anúncios de treino sem chave, a RMSPE aumentou em todas as variantes. Nos folds principais, por exemplo, renda passou de 0,37788 na referência para 0,39054. O recorte é pequeno e aponta para testar uma regra de retorno à baseline em anúncios sem chave, antes de adotá-la.

**Decisão:** manter o C2-E002 como referência principal e levar **renda isolada** para a próxima confirmação. Manter o **bloco combinado** como candidato para transferência entre bairros. A preferência experimental permanece condicionada à compatibilidade temporal: renda se refere a julho de 2022, infraestrutura à operação censitária de 2022 e o período dos anúncios segue desconhecido. A unidade do preço 750 também segue pendente. [Métricas, OOF, cobertura e hashes](results/s008/metricas.json) · [Sessão S008](../registros/sessoes/2026-12-11-S008.md)
