# S009 · Previsão de imóveis sem chave censitária

## Regra avaliada

Para anúncios com chave geográfica validada, manter a previsão com os atributos censitários. Para anúncios sem chave, usar a previsão do Ridge original ajustado no mesmo fold. A regra depende exclusivamente da disponibilidade de chave. Ela foi avaliada sobre as OOF da S004 e S008, depois de a S008 já ter identificado piora no subgrupo. Trata-se de uma avaliação pareada e exploratória, sem confirmação independente. Foram recombinadas 4.683 previsões por painel, com retorno à referência em 28 posições em cada um.

## Resultados

| Validação | Referência original | Enriquecido | Enriquecido com retorno | RMSPE nos 28 sem chave, antes → após |
| --- | ---: | ---: | ---: | ---: |
| Folds principais · renda · C2-E012 | 3,724167 | 3,662194 | **3,662186** | 0,390539 → **0,377879** |
| Folds auxiliares por código · renda + infraestrutura · C2-E013 | 4,703438 | 4,125031 | **4,124923** | 0,603465 → **0,463225** |

A melhora global adicional sobre o enriquecido foi pequena, de 0,00000794 e 0,00010842 em RMSPE, respectivamente. Nos folds principais, o retorno melhorou dois folds e piorou três frente ao enriquecido. No painel auxiliar, os três folds com anúncios sem chave melhoraram e os outros dois ficaram iguais. Esse resultado apoia a regra como candidata para o subgrupo, com incerteza pelo tamanho reduzido e pela escolha após observar os resultados da S008. [Métricas por fold e OOF](results/s009/metricas.json) · [OOF principal](results/s009/C2-E012-oof.csv) · [OOF auxiliar](results/s009/C2-E013-oof.csv)

O anúncio de preço 750 tem chave de bairro e sua previsão permanece igual à do respectivo modelo enriquecido. A regra, portanto, não resolve a concentração de erro nesse preço. A avaliação oficial local continua incluindo todos os anúncios do treino.

## Pendências documentais

A descrição oficial da competição informa que a coluna `preco` é o preço de venda coletado de anúncios publicados em site especializado. O texto não documenta moeda, escala, período de coleta ou exceção para o preço 750. A consulta aos tópicos da competição retornou `No topics found`. A busca pública pelo enunciado e pela base não localizou uma errata vinculável a esta turma. A data de encerramento da competição não estabelece a data dos anúncios. [Descrição oficial no Kaggle](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2/data)

**Consulta preparada para o professor**

> Professor, poderia confirmar o período de coleta dos anúncios do Trabalho 2 e a unidade da coluna `preco`? Há um único anúncio com `preco = 750`, enquanto o segundo menor valor é 90.000. Esse valor está correto na mesma unidade dos demais ou existe uma errata? O período também ajudaria a verificar se os indicadores do Censo 2022 são temporalmente adequados ao trabalho.

Preservar a unidade original e todos os registros na avaliação. A adoção dos indicadores censitários depende da compatibilidade temporal. Enquanto isso, a linha de experimentação disponível usa os atributos originais e mantém os folds primários.
