# EDA · Previsão de inadimplência

Análise da [S004](../registros/sessoes/2026-12-11-S004.md) sobre os CSVs oficiais da edição 2. O treino tem **20.000 × 42**, o teste **5.000 × 41**. As classes no treino são balanceadas, com **10.000 casos de cada desfecho**, entre solicitações aprovadas. O balanceamento observado descreve o pacote da competição. A prevalência na carteira de origem é desconhecida. Os IDs são únicos dentro de cada partição e disjuntos entre treino e teste. [Resumo e hashes](results/eda/resumo.json)

## Variáveis, ausências e redundâncias

O [inventário](results/eda/inventario.csv) combina o dicionário XLSX com tipo semântico, domínio, cardinalidade, ausências e níveis que aparecem somente no teste. Códigos de produto, profissão, ocupação, residência e território são categóricos. O dia de vencimento representa uma escolha recorrente de calendário. Campos de tempo em meses, idade, quantidade e valores monetários são quantitativos. As flags foram interpretadas como Y/N ou 0/1 conforme o dicionário. Foram contabilizados vazios e marcadores como `NULL`, `XX` de UF e `N` de sexo quando significam informação ausente.

| Campo | Ausência no treino | Ausência no teste |
| --- | ---: | ---: |
| Código de área do telefone de trabalho | 72,63% | 73,22% |
| UF de trabalho | 67,87% | 68,66% |
| Instrução do companheiro | 64,30% | 64,20% |
| Profissão do companheiro | 57,57% | 57,74% |
| Profissão do solicitante | 15,49% | 15,24% |
| Tipo de residência | 2,68% | 2,50% |

A ausência é conjunta. O padrão mais frequente no treino reúne UF e código de área de trabalho e as duas variáveis do companheiro, em 3.429 solicitações. A UF de trabalho falta até em 2.745 linhas com vínculo formal. O significado dos zeros de `meses_no_trabalho` merece revisão, pois aparecem em 19.973 linhas de treino. [Padrões de ausência](results/eda/ausências_padrões.csv)

`grau_instrucao` e `possui_telefone_celular` são constantes no treino. `qtde_contas_bancarias_especiais` repete `qtde_contas_bancarias`. Os prefixos de CEP de trabalho e residência são idênticos em todas as linhas dos dois conjuntos. Os campos de profissão do solicitante e ocupação têm 18 e 6 níveis observados no treino, respectivamente. O prefixo residencial tem 743 níveis, com 22 linhas de teste em níveis ausentes do treino.

![Ausências no treino](results/eda/ausências.svg)

## Distribuições e relações

A idade tem mediana de 40 anos em ambas as partições. O intervalo de treino, 7 a 106, inclui valores que merecem confirmação com a origem. A renda mensal regular tem mediana de 500 em ambos os conjuntos. No treino, P99 é 3.685 e o máximo é 959.000. O patrimônio tem 19.072 zeros e máximo de 6 milhões. Há 53 dependentes no extremo do treino. Esses casos foram mantidos e registrados como extremos ou potenciais inconsistências, conforme o campo. [Distribuições e extremos](results/eda/numéricas.csv)

A quantidade de contas e a flag de carro têm Spearman de aproximadamente 0,856. A flag de e-mail e a de carro têm Spearman de −0,699. Essas relações sugerem dependência entre variáveis declaradas. A tabela de categorias compara taxas do alvo em níveis com ao menos 50 ocorrências. Por exemplo, a taxa observada por nível de profissão vai de 37,6% a 63,9% entre os dez níveis elegíveis. Essas diferenças podem refletir composição da amostra, seleção ou confundimento. [Correlações](results/eda/correlações_treino.csv) · [Categorias e alvo](results/eda/categorias_e_alvo.csv)

![Distribuição de idade no treino](results/eda/idade.svg)

## Duplicatas, ordem e compatibilidade do teste

Há um par de linhas com todos os atributos iguais e mesmo rótulo no treino. O teste tem assinaturas únicas e nenhuma coincide integralmente com o treino. A assinatura exclui ID e desfecho. O ID é sequencial. O vencimento é apenas dia do mês e os tempos de residência e trabalho são durações, portanto não há uma data de solicitação que sustente divisão cronológica. Por quintis da ordem das linhas, a fração rotulada como inadimplente varia de 48,03% a 51,23%. A cobertura de UFs de residência é a mesma nos dois conjuntos. As maiores diferenças nas variáveis quantitativas aparecem nas caudas, como renda e número de dependentes. A análise do teste limita-se ao esquema, cobertura e integridade. [Estratégia de validação](baselines.md)
