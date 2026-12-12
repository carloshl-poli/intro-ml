# EDA · Estimativa de preços de imóveis

Análise da [S004](../registros/sessoes/2026-12-11-S004.md) sobre os CSVs oficiais. O treino tem **4.683 × 21** e o teste **2.000 × 20**. Os IDs são únicos e disjuntos. A aba Data descreve o preço anunciado, cinco variáveis quantitativas, três categóricas, dez flags de amenidades e um campo textual. Não houve ausência nos campos das duas partições pelos marcadores verificados. Nenhum dos atributos é constante no treino. [Aba Data](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2/data) · [Inventário](results/eda/inventario.csv)

## Distribuições e sinais de inconsistência

A mediana de preço é **515.000**, com P25 de 355.000, P75 de 830.000 e P99 de 3.328.151. Há **zero** preços iguais a zero ou negativos. O mínimo de **750** e o máximo de **630.000.000** merecem confirmação de unidade ou digitação. Ambos permanecem na avaliação. Área útil tem mediana de 96 m² no treino e 100 no teste. Área extra é zero em 4.134 linhas de treino e chega a 17.450 m². O extremo de vagas é 30 em ambas as partições. Zero é um valor observado de área extra e vagas, mantido como tal.

![Distribuição de preços em escala logarítmica](results/eda/preço.svg)

A associação entre área útil e preço é forte em postos (Spearman 0,834), mas a correlação de Pearson em escala original é 0,028. Os extremos influenciam a leitura linear. Para os 22 rótulos de bairro com 50 ou mais anúncios de treino, as medianas variam de 249.500 a 1.135.000. Trata-se de uma associação descritiva com diferenças de composição e localização. [Distribuições](results/eda/numéricas.csv) · [Correlações](results/eda/correlações_treino.csv) · [Categorias e alvo](results/eda/categorias_e_alvo.csv)

## Texto e indicadores

`diferenciais` tem 83 valores distintos no treino. `Nenhum` representa 986 linhas do treino e 382 do teste. Nessas 986 linhas, todas as flags são zero. Uma regra de auditoria com minúsculas, remoção de acentos e expressões de amenidades reproduziu os dez indicadores em todo o treino. Por exemplo, “campo de futebol” e “quadra” cobrem a mesma flag, com 183 ocorrências, e “frente para o mar” cobre `vista_mar`, com 128. O texto também contém termos como “copa” e “esquina”, fora das dez flags. Oito linhas de teste têm texto integral que não apareceu no treino. A baseline usa as flags já disponíveis. Testar o valor incremental do texto fica para uma comparação posterior. [Auditoria texto × indicadores](results/eda/texto_indicadores.csv)

## Duplicatas, agrupamento e compatibilidade do teste

O treino tem **430 grupos de atributos idênticos**, excluídos ID e preço, com **1.061 linhas** nesses grupos. Em 383 deles há preços diferentes, o que impede interpretar a igualdade dos atributos como prova de que se trata do mesmo imóvel. Há **433** linhas de teste cuja assinatura de atributos aparece no treino. Não foram removidos registros.

A data do anúncio, a unidade do edifício e o endereço não constam dos CSVs. O ID sequencial descreve a partição publicada, sem evidência de que marque tempo. Por quintis de ordem do treino, a mediana de preço varia de 480.000 a 540.000. A validação usa um agrupamento físico mais amplo do que a assinatura exata e preserva os registros de cada grupo no mesmo fold. [Resumo e hashes](results/eda/resumo.json) · [Estratégia de validação](baselines.md)

O teste contém 56 rótulos de bairro, contra 66 no treino. Quatro anúncios têm um dos três rótulos que só aparecem no teste. Boa Viagem representa 34,14% do treino e 35,20% do teste. O perfil é compatível com avaliação de anúncios predominantemente de bairros já observados, com uma pequena fração de localidades inéditas. [Frequências completas](results/eda/bairros.csv)

![Bairros mais frequentes no treino](results/eda/bairros.svg)
