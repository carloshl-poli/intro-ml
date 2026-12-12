# Diagnóstico geográfico · Imóveis

## Cidade, chaves e frequência

**Recife (PE) é a referência municipal predominante, inferida pelos rótulos de bairro.** Boa Viagem, Casa Forte, Espinheiro, Madalena e Torre aparecem no conjunto e em referências municipais. O enunciado descreve uma cidade brasileira sem informá-la nominalmente. O CSV não contém a cidade por observação. O rótulo `Piedade` ocorre 11 vezes no treino e uma no teste e corresponde ao nome de um bairro oficial de Jaboatão dos Guararapes. Isso é evidência de que atribuir Recife a todas as linhas seria arriscado. A localização dessas 12 observações segue sem verificação direta. [Prefeitura do Recife · Boa Viagem](https://www2.recife.pe.gov.br/servico/boa-viagem) · [Recife · Divisões municipais](https://dados.recife.pe.gov.br/dataset/mapas-de-limites-e-divisoes-territoriais) · [Jaboatão · Plano municipal](https://portaldatransparencia.jaboatao.pe.gov.br/pdf/PLANO_ESTRATEGICO_2026_2029_VF__1_.pdf#page=40)

| Rótulo | Treino | Teste |
| --- | ---: | ---: |
| Boa Viagem | 1.599 | 704 |
| Madalena | 327 | 145 |
| Torre | 240 | 80 |
| Casa Amarela | 225 | 97 |
| Espinheiro | 208 | 75 |

São **69 rótulos distintos** nas duas partições, 66 no treino e 56 no teste, com cobertura de preenchimento de 100%. A granularidade efetiva é **bairro ou localidade declarada**. CEP, logradouro, endereço, coordenadas e data do anúncio estão ausentes. A grafia inclui formas sem acento (`Gracas`, `Varzea`), abreviações (`Sto Amaro`, `Cid Universitaria`) e rótulos cuja equivalência exige verificação, como `Poco` e `Poco da Panela`, `Setubal`, `Lagoa do Araca` e `Centro`. A normalização de acentos e espaços gera uma chave de comparação preliminar. A equivalência administrativa deve ser confirmada por uma tabela rastreável. [Frequências completas e chave normalizada](results/eda/bairros.csv)

## Prioridades para enriquecimento

| Prioridade | Fonte e unidade | Atributos candidatos e viabilidade |
| --- | --- | --- |
| Alta | Recife, limites oficiais de bairros de 2023 e malha de bairros e setores do IBGE de 2022 | Construir a tabela rótulo → município + bairro oficial. Conferir limites, homônimos e rótulos não reconhecidos. Integrar cada bairro validado a um único agregado e preservar rótulos ambíguos como ausentes. [Recife · Limites (ODbL)](https://dados.recife.pe.gov.br/dataset/mapas-de-limites-e-divisoes-territoriais) · [IBGE · Malhas](https://www.ibge.gov.br/estatisticas/sociais/populacao/22827-censo-demografico-2022.html?edicao=41851) |
| Alta | Censo 2022, rendimento do responsável pelo domicílio e pesquisa urbanística do entorno | Rendimento médio ou participação em faixas, proporção de domicílios com pavimentação, arborização, calçada e iluminação. Usar agregados de bairro quando disponíveis ou agregar setores compatíveis com a unidade documentada, ponderando por denominadores apropriados. [IBGE · Agregados por setor](https://www.ibge.gov.br/estatisticas/sociais/saude/22827-censo-demografico-2022.html?edicao=41852&t=downloads) · [IBGE · Entorno](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/tipologias-do-territorio/24702-caracteristicas-urbanisticas-do-entorno-dos-domicilios.html) |
| Média | ESIG Recife e Condepe/Fidem | Recursos de parques e equipamentos agregáveis por bairro, ou indicadores municipais de contexto caso o município possa ser identificado. Cobertura geográfica e ano variam por camada. O perfil municipal estadual isolado oferece pouca variação dentro do Recife. [ESIG](https://investerecife.recife.pe.gov.br/esig-sistema-de-informacoes-geograficas/) · [Condepe/Fidem](https://cf.pe.gov.br/dados/) |
| Baixa a média | Atlas Brasil, IDHM municipal e UDH | IDHM municipal tem baixa variação esperada se a maior parte for da mesma cidade. Indicadores intramunicipais de renda, educação e longevidade exigem compatibilidade UDH–bairro, com defasagem da edição baseada em 2010. [PNUD · Atlas](https://www.undp.org/pt/brazil/desenvolvimento-humano/atlas-do-desenvolvimento-humano-no-brasil) · [Ipea · Edição baseada no Censo 2010](https://www.ipea.gov.br/sites/pt-br/idhm/noticiasidhm/51-ipea-pnud-e-fjp-lancam-atlas-do-desenvolvimento-humano) |

Para medir potencial competitivo, o primeiro bloco deve combinar renda e infraestrutura **no nível do bairro**, especialmente para que bairros de poucos anúncios possam compartilhar sinal com áreas semelhantes. Nas localidades já bem representadas, parte da informação pode estar capturada pela categoria `bairro`. Uma ablação nas partições congeladas deve comparar os dois efeitos. Como as datas dos anúncios são desconhecidas, a compatibilidade com Censo 2022 ou malha de 2023 precisa ser registrada como incerta até verificação. Atribuir setor censitário ou proximidade a equipamentos para um imóvel individual exige uma chave mais fina. Agregados por bairro descrevem somente o contexto local. Nenhuma fonte foi integrada, e as taxas de junção seguem por medir.
