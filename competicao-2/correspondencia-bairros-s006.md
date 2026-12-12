# S006 · Correspondência documental dos bairros

A [tabela de 69 rótulos](results/s006/correspondencia-bairros.csv) registra a cobertura por partição, o status, a chave municipal e de bairro quando sustentada, os candidatos em aberto e a origem de cada decisão. Ela serve para planejar uma junção futura. Nenhum modelo ou dataset foi enriquecido nesta sessão.

| Evidência usada | Rótulos | Anúncios de treino | Anúncios de teste |
| --- | ---: | ---: | ---: |
| Nome oficial igual após normalizar acentos e espaços | 56 | 4.530 | 1.929 |
| Abreviação expandida para denominação oficial | 5 | 68 | 33 |
| Localidade vinculada a bairro em fonte municipal | 2 | 53 | 31 |
| Correspondência pendente | 6 | 32 | 7 |
| **Total** | **69** | **4.683** | **2.000** |

Considerando nomes oficiais e abreviações inequívocas, a cobertura documental é **98,18% do treino** e **98,10% do teste**. Incluindo as duas localidades documentadas, sobe a **99,32%** e **99,65%**. Essas taxas medem rótulos dos anúncios com correspondência documental, sem verificar coordenadas ou disponibilidade dos indicadores finais. [Diário Oficial do Recife, tabela de bairros](https://dome.recife.pe.gov.br/upload_dome/DO_058_14.05.26_compressed.pdf#page=10) · [Plano de Contingência do Recife, quadro de RPAs](https://acaoinverno.recife.pe.gov.br/wp-content/uploads/2025/04/PLANO_DE_CONTINGC38ANCIA_2025_-_DIGITAL-1.pdf#page=18)

- **Localidades documentadas.** A Prefeitura situa Setúbal em Boa Viagem e a Lagoa do Araçá na Imbiribeira. Essas correspondências usam a localização administrativa da localidade, com a perda de granularidade inerente à agregação por bairro. [Setúbal](https://www2.recife.pe.gov.br/node/294135) · [Lagoa do Araçá](https://meioambiente.recife.pe.gov.br/lagoa-do-araca)
- **Candidatos pendentes.** Piedade consta oficialmente em Jaboatão dos Guararapes, mas o município dos 12 anúncios com esse rótulo segue sem confirmação. Recife pode indicar o município ou o bairro homônimo. Poço pode ser uma abreviação de Poço da Panela. A legislação situa um endereço da Rua do Benfica na Madalena, evidência insuficiente para atribuir o rótulo Benfica inteiro a esse bairro. Centro e Beira Rio permanecem genéricos. [Piedade no plano municipal](https://portaldatransparencia.jaboatao.pe.gov.br/pdf/PLANO_ESTRATEGICO_2026_2029_VF__1_.pdf#page=40) · [Rua do Benfica na legislação](https://www.legiscidade.recife.pe.gov.br/lei/05730/)

**Decisão:** a cobertura documental sustenta preparar um piloto de renda e infraestrutura no nível do bairro, começando pelas correspondências de nomes oficiais e abreviações. A junção ainda exige validar os códigos e limites contra a malha do Censo 2022 e medir a cobertura de cada variável. Rótulos pendentes devem permanecer com geografia ausente nesse piloto. O portal municipal informa licença ODbL para o catálogo de limites, mas o download da malha GeoJSON retornou HTTP 503 nesta sessão. A tabela foi construída com a documentação textual oficial. A ausência de datas dos anúncios mantém a incerteza temporal. [Catálogo de limites](https://dados.recife.pe.gov.br/dataset/mapas-de-limites-e-divisoes-territoriais) · [IBGE · Agregados do Censo 2022](https://www.ibge.gov.br/estatisticas/sociais/saude/22827-censo-demografico-2022.html?edicao=41852&t=downloads)
