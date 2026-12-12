# Fontes externas para enriquecimento

Preencher uma entrada por fonte efetivamente investigada quando a etapa for autorizada. As fontes candidatas e os critérios de avaliação constam na [seção 7 do AGENTS.md](../AGENTS.md#7-enriquecimento-de-atributos-com-fontes-externas).

## Campos por fonte

- Competição, identificador da fonte, status e sessão da consulta.
- Instituição, nome da base, URL oficial, versão e data de acesso.
- Licença, forma de atribuição, data de publicação e período de referência.
- Unidade geográfica, sistema de referência espacial e cobertura.
- Variáveis, definições, unidades e limitações.
- Chave ou tabela de correspondência, método de junção e compatibilidade temporal e espacial.
- Taxa de correspondência no treino e no teste, ambiguidades, ausências e duplicações.
- Transformações, scripts, hashes, caminhos e identificadores dos experimentos de avaliação.
- Riscos de defasagem, mudanças de limites, vazamento de informação e privacidade.

## Fontes registradas

### S004 · Candidatos consultados em 11/12/2026

A consulta abrangeu documentação e catálogos. Licenças e atribuições por recurso, versão reproduzível dos arquivos, sistema de referência espacial, hash e cobertura da junção devem ser confirmados antes da integração. A ausência de datas nos dois datasets limita o teste de temporalidade.

| Fonte | Período e unidade | Uso candidato | Situação |
| --- | --- | --- | --- |
| [IBGE · Censo, agregados por setor](https://www.ibge.gov.br/estatisticas/sociais/saude/22827-censo-demografico-2022.html?edicao=41852&t=downloads) | Censo 2022, setores e agregados em recortes publicados. Entorno incluído em 17/04/2025. Rendimento do responsável atualizado em 08/05/2026. | Imóveis. Agregar rendimento e proporções de condições urbanísticas ao bairro documentado. | Catálogo consultado. Checar denominadores, versões e atribuição do arquivo escolhido. |
| [IBGE · Malha de bairros e setores](https://www.ibge.gov.br/estatisticas/sociais/populacao/22827-censo-demografico-2022.html?edicao=41851) | Malha censitária 2022. Setor, bairro, distrito e município quando disponíveis. | Imóveis. Resolver chaves oficiais após listar municípios candidatos. | Catálogo consultado. Compatibilidade de limites e CRS pendentes. |
| [IBGE · Trabalho e rendimento](https://www.ibge.gov.br/estatisticas/Sociais/populacao/22827-censo-demografico-2022.html?edicao=44663) | Censo 2022, incluindo UF e município. | Crédito. Eventuais agregados de UF com avaliação de proxies. | Edição e abrangência consultadas. Licença e variáveis específicas a confirmar. |
| [Prefeitura do Recife · Limites e divisões](https://dados.recife.pe.gov.br/dataset/mapas-de-limites-e-divisoes-territoriais) | Limites de bairros e RPAs de 2023, catálogo atualizado em 02/03/2026. | Imóveis. Equivalência de nomes e limites. | Metadados consultados. Licença ODbL indicada no catálogo. Atribuição à Prefeitura/SEDUL e termos por recurso a conferir. |
| [ESIG Recife](https://investerecife.recife.pe.gov.br/esig-sistema-de-informacoes-geograficas/) | Camadas municipais, período e CRS variáveis. | Imóveis. Parques ou equipamentos por bairro. | Descrição consultada. Seleção, licenças e cobertura pendentes. |
| [Condepe/Fidem · Dados](https://cf.pe.gov.br/dados/) | Pernambuco e municípios, período por série. | Imóveis. Contexto municipal e da região metropolitana. | Catálogo consultado. Fonte primária, licença e edição a confirmar por série. |
| [PNUD/Ipea/FJP · Atlas Brasil](https://www.undp.org/pt/brazil/desenvolvimento-humano/atlas-do-desenvolvimento-humano-no-brasil) | IDHM municipal e recortes intramunicipais. Uma edição usa o Censo de 2010. | Imóveis. Comparar IDHM intramunicipal quando houver correspondência. Crédito. Baixa prioridade sem chave municipal. | Descrição consultada. Conferir edição, compatibilidade UDH–bairro, licença e atribuição. |

Diagnósticos com granularidade, ambiguidades, prioridade e riscos em [Crédito](../competicao-1/diagnostico-geografico.md) e [Imóveis](../competicao-2/diagnostico-geografico.md). Dados externos, scripts de junção, geocodificação, hashes e taxas de correspondência ficaram fora desta etapa.

### S006 · Correspondência por rótulo de bairro

Consulta em 11/12/2026. O [Diário Oficial de Recife de 14/05/2026](https://dome.recife.pe.gov.br/upload_dome/DO_058_14.05.26_compressed.pdf#page=10) e o [Plano de Contingência de Recife de 2025](https://acaoinverno.recife.pe.gov.br/wp-content/uploads/2025/04/PLANO_DE_CONTINGC38ANCIA_2025_-_DIGITAL-1.pdf#page=18) forneceram a nomenclatura de bairros e RPAs. Publicações municipais fundamentam as correspondências de Setúbal e Lagoa do Araçá. O plano de Jaboatão documenta Piedade como candidato. As evidências e ambiguidades por rótulo estão no [diagnóstico S006](../competicao-2/correspondencia-bairros-s006.md).

O [catálogo da Prefeitura do Recife](https://dados.recife.pe.gov.br/dataset/mapas-de-limites-e-divisoes-territoriais) informa ODbL para a malha de limites. A API CKAN identificou o recurso d5f956ce-7e1f-4c74-839b-06cb490c3721, Limites dos Bairros 2023, com atualização em 02/03/2026. O download do GeoJSON retornou HTTP 503. Assim, esta auditoria usou as listas e publicações oficiais, com correspondência lexical normalizada e revisão explícita de abreviações e localidades. Licença específica, CRS e cobertura por indicador de futuras junções permanecem por conferir. Nenhum indicador externo foi integrado.

### S007 · Malha do Censo e agregados por bairro medidos

Consultados em 11/12/2026. Todas as fontes são do IBGE e constam dos catálogos públicos. A documentação consultada não indicou uma licença específica por arquivo. Atribuir a origem ao IBGE, distinguir a fonte estatística da nomenclatura municipal e conferir termos específicos antes de publicar uma base derivada.

| Arquivo local em `competicao-2/data/externos/ibge-2022/` | Referência, unidade e procedência |
| --- | --- |
| `PE_bairros_CD2022.gpkg` | Bairros de Pernambuco, malha CD2022, EPSG:4674. Arquivo de 12/11/2024 no catálogo. [IBGE · GeoPackage de Pernambuco](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/bairros/gpkg/UF/PE/PE_bairros_CD2022.gpkg) |
| `renda.zip` e `dicionario-renda.xlsx` | Bairro, julho de 2022. Rendimento nominal do responsável. Revisão de 08/05/2026. [CSV compactado](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/Agregados_por_bairros_renda_responsavel_BR_20260508_csv.zip) · [Dicionário](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/dicionario_de_dados_renda_responsavel_20260508.xlsx) |
| `entorno-domicilios.zip`, `entorno-moradores.zip`, `entorno-faces.zip` e `dicionarios-entorno.zip` | Bairro, pesquisa de entorno vinculada à operação CD2022. Três universos de observação, CSVs de 17/04/2025 e dicionários revistos em 07/05/2025. [Domicílios](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/Agregados_por_Bairro_csv/Agregados_por_bairros_entorno_domic%C3%ADlios_BR.zip) · [Moradores](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/Agregados_por_Bairro_csv/Agregados_por_bairros_entorno_moradores_BR.zip) · [Faces](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/Agregados_por_Bairro_csv/Agregados_por_bairros_entorno_faces_BR.zip) · [Dicionários](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/dicionarios_de_dados_entorno.zip) |

Método: colapsar partes de polígonos pela identidade CD2022, conferir nomes municipais e de bairro, revisar aliases explicitamente, e consultar cada tabela em relação muitos-para-um por `CD_BAIRRO`. Preservados códigos sem evidência como ausentes. Os 64 rótulos validados e a cobertura de 99,40%/99,65% são documentados na [auditoria](../competicao-2/auditoria-censo-s007.md), com [tabela de chaves](../competicao-2/results/s007/correspondencia-censo-2022.csv), [valores e denominadores disponíveis por indicador](../competicao-2/results/s007/cobertura-por-indicador.csv) e [hashes](../competicao-2/results/s007/resumo.json). Datas dos anúncios desconhecidas. As fontes foram auditadas separadamente, sem junção aos arquivos de treino e teste.

### S008 · Blocos usados no piloto de imóveis

Foram usadas apenas as fontes IBGE auditadas na S007, sem novos downloads. A renda usa `V06006` e as proporções de entorno por domicílios usam `V05021/(V05021+V05022)` para calçada, `(V05031+V05032+V05033)/(V05030+V05031+V05032+V05033)` para arborização e `V05015/(V05015+V05016)` para ponto de ônibus ou van. Os não declarados ficam fora dos denominadores. A associação por `CD_BAIRRO` validado cobre 4.655/4.683 anúncios de treino e 1.993/2.000 de teste. As 61 chaves no artefato derivado são únicas. No modelo, rótulos sem chave ficam com valores ausentes que passam pelo imputador aprendido dentro de cada fold. A [tabela derivada](../competicao-2/results/s008/atributos-por-bairro.csv), o [relatório](../competicao-2/piloto-censo-s008.md) e os [hashes](../competicao-2/results/s008/metricas.json) documentam valores e rastreabilidade. A compatibilidade temporal segue por confirmar por falta de data dos anúncios.
