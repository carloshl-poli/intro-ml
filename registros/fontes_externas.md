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
