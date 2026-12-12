# S007 · Códigos de bairro e cobertura censitária

**Resultado.** A correspondência conservadora tem **64 rótulos validados em 61 bairros oficiais**. Todos os 111 campos brutos auditados e as 30 proporções derivadas estão disponíveis para **4.655 de 4.683 anúncios de treino (99,40%)** e **1.993 de 2.000 anúncios de teste (99,65%)**. A cobertura é suficiente para preparar um piloto por bairro, condicionado à verificação de que os dados de 2022 são temporalmente adequados ao problema.

[Correspondência dos 69 rótulos](results/s007/correspondencia-censo-2022.csv) · [Inventário dos indicadores](results/s007/inventario-indicadores.csv) · [Cobertura por indicador e partição](results/s007/cobertura-por-indicador.csv) · [Resumo e hashes](results/s007/resumo.json)

## Validação da chave

A malha oficial de Pernambuco contém 705 feições de bairro em SIRGAS 2000 (EPSG:4674), correspondentes a 660 chaves após reunir partes da mesma unidade. A validação usou os campos `CD_MUN`, `NM_MUN`, `CD_BAIRRO` e `NM_BAIRRO` do GeoPackage. Os códigos foram preservados como texto. Nenhuma geometria foi usada para inferir o endereço de um anúncio. Cada rótulo aceito aponta para uma chave única confirmada na malha e cada agregado foi conferido por código e nome. Rótulos equivalentes podem compartilhar o mesmo código, como `Setubal` e Boa Viagem, ou `Poco` e `Poco da Panela`. [Malha oficial CD2022 de Pernambuco](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/bairros/gpkg/UF/PE/)

### Revisão dos seis rótulos pendentes da S006

| Rótulo | Treino / teste | Evidência da malha | Tratamento |
| --- | ---: | --- | --- |
| Poco | 4 / 0 | Poço, Recife `2611606`, bairro `2611606057`. O IBGE documenta Poço da Panela dentro de Poço. | **Validado.** `Poco da Panela`, que já tinha suporte municipal na S006, usa a mesma chave censitária. |
| Piedade | 11 / 1 | Único bairro com esse nome na malha de PE. Jaboatão dos Guararapes `2607901`, bairro `2607901008`. | **Candidato oficial.** Mantido só na sensibilidade, pois o município do anúncio não consta dos dados. |
| Recife | 8 / 3 | O município `2611606` contém o bairro homônimo `2611606001`. | **Candidato homônimo.** A evidência disponível não distingue o bairro da referência genérica à cidade. |
| Benfica | 3 / 0 | A malha não tem esse nome de bairro. Há documentação de um endereço da Rua do Benfica na Madalena, `2611606062`. | **Candidato de logradouro.** A evidência para um endereço não resolve os anúncios que usam o rótulo. |
| Centro | 1 / 0 | 28 chaves homônimas em PE, nenhuma no Recife. | **Ambíguo.** Sem município identificável. |
| Beira Rio | 5 / 3 | Nenhum nome de bairro equivalente na malha de PE. O nome aparece em contexto viário no Recife. | **Ambíguo.** Sem localização suficiente para atribuir bairro. |

A correspondência de Poço é sustentada pelo [descritivo censitário do IBGE](https://geoftp.ibge.gov.br/cartas_e_mapas/mapas_para_fins_de_levantamentos_estatisticos/censo_demografico_2022/mapas_e_descritivos_de_setores_censitarios/PE/2611606/26116060520/MSU/261160605200666/d_261160605200666.pdf#page=1). As evidências externas para os demais casos estão no [Plano Estratégico de Jaboatão](https://portaldatransparencia.jaboatao.pe.gov.br/pdf/PLANO_ESTRATEGICO_2026_2029_VF__1_.pdf#page=40), na [legislação da Rua do Benfica](https://www.legiscidade.recife.pe.gov.br/lei/05730/) e na [documentação viária de Beira Rio](https://www2.recife.pe.gov.br/noticias/10/01/2018/prefeitura-do-recife-apresenta-novo-plano-de-circulacao-da-ilha-do-retiro).

Piedade tem valores utilizáveis para todos os 141 indicadores auditados. Aceitar a hipótese de Jaboatão acrescentaria 11 anúncios de treino e um de teste, elevando a cobertura para **4.666/4.683 (99,64%)** e **1.994/2.000 (99,70%)**. Madalena e o bairro Recife também têm indicadores disponíveis. As lacunas desses rótulos são de identificação dos anúncios. [Disponibilidade dos candidatos](results/s007/disponibilidade-dos-candidatos.csv)

## Inventário e cobertura efetiva

| Família | Campos brutos + proporções | Unidade de observação do agregado | Referência | Cobertura por indicador, cenário conservador |
| --- | ---: | --- | --- | --- |
| Rendimento do responsável | 6 + 0 | Bairro. Responsáveis e moradores em domicílios particulares permanentes ocupados, com estatísticas da renda dos responsáveis com rendimento. | Julho de 2022. Arquivos revistos em 08/05/2026. | 4.655 treino / 1.993 teste |
| Entorno por domicílios | 35 + 10 | Bairro. Contagem de domicílios particulares permanentes ocupados segundo as características da face de logradouro, em setores selecionados. | Operação Censo 2022, divulgação de 17/04/2025. | 4.655 / 1.993 |
| Entorno por moradores | 35 + 10 | Bairro. Contagem de moradores dos domicílios nas condições acima. | Operação Censo 2022, divulgação de 17/04/2025. | 4.655 / 1.993 |
| Entorno por faces | 35 + 10 | Bairro. Contagem de faces de quadra segundo cada característica observada. | Operação Censo 2022, divulgação de 17/04/2025. | 4.655 / 1.993 |

Renda inclui contagens, variância do número de moradores e rendimento nominal mensal médio, mediano e sua variância. Entorno inclui circulação da via, pavimentação, bueiro, iluminação, ponto de ônibus ou van, sinalização para bicicleta, calçada, obstáculos, rampas e arborização. As três famílias de entorno são versões ponderadas por unidades diferentes e não equivalentes. [Renda do responsável · dados e dicionário](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/) · [Entorno · metodologia](https://www.ibge.gov.br/estatisticas/sociais/populacao/22827-censo-demografico-2022.html?edicao=43160&t=resultados) · [Entorno · tabelas por bairro](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/Agregados_por_Bairro_csv/)

Cada proporção usa apenas os casos declarados do quesito. Por exemplo, pavimentação por domicílios é `V05006 / (V05006 + V05007)`, com `V05008` fora do denominador. Arborização soma as classes com uma ou mais árvores e divide pela soma das classes declaradas. As 564 linhas da tabela de cobertura correspondem a 141 indicadores, dois cenários e duas partições. Ela conta anúncios por frequência do rótulo em cada split e distingue falta de chave, linha IBGE ausente, célula indisponível e denominador nulo. Nos bairros aceitos, nenhuma das três últimas causas foi observada. O único motivo de falta é a chave geográfica pendente em 28 anúncios de treino e sete de teste. O teste foi usado somente para esses totais de cobertura.

**Cobertura de junção e cobertura territorial são medidas diferentes.** Um agregado numérico disponível para o bairro pode descrever apenas os setores selecionados para a pesquisa de entorno. As proporções indicam contexto desses setores e carregam a unidade da família escolhida. Renda do responsável não equivale a renda domiciliar per capita. As datas dos anúncios são desconhecidas, e as datas de publicação são posteriores ao período de referência. Convém confirmar se o uso dessas fontes é coerente com a cronologia pretendida antes da ablação.

## Atributos que merecem teste

1. **Renda mediana nominal do responsável, `V06006`.** Um atributo de contexto com cobertura de 99,40%/99,65%. Usar a média `V06004` como alternativa em uma comparação separada. Nos bairros representados no treino, a mediana tem 23 valores distintos e a média 58. Usar uma por vez facilita atribuir uma diferença de desempenho ao atributo.
2. **Infraestrutura com ponderação por domicílios.** Um primeiro bloco pequeno com `prop_calcada`, `prop_arborizacao` e `prop_ponto_onibus_ou_van`. As três medidas representam condições distintas e variam no treino. O indicador de ponto mede presença na face, sem estimar distância nem frequência do serviço. Avaliar pavimentação e iluminação em uma segunda comparação caso exista justificativa, pois ambas chegam a 100% em parte dos bairros.
3. **Ablação futura.** Nos folds principais da S004, comparar baseline, baseline + renda, baseline + infraestrutura e a combinação, respeitando a mesma preparação e usando a RMSPE oficial. Tratar casos sem geografia como ausentes, com imputação dentro de cada fold se necessária. Conferir o cenário de transferência em folds por bairro separadamente. Evitar empilhar os mesmos quesitos ponderados por domicílios, pessoas e faces no primeiro piloto.

A cobertura sustenta um piloto, mas **não há ganho preditivo medido** nesta auditoria. Priorização baseada no significado das variáveis, na disponibilidade e na variação entre bairros representados no treino. A reprodução usa `.venv/bin/python -B scripts/auditoria_censo_s007.py`, com as fontes relatadas na [S007](../registros/sessoes/2026-12-11-S007.md). Nenhum CSV de anúncios foi enriquecido, e as baselines da S004 e partições congeladas foram preservadas.
