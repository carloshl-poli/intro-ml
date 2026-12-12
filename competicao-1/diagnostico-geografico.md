# Diagnóstico geográfico · Crédito

## Chaves, granularidade e cobertura

| Campo ou grupo | Granularidade | Evidência de cobertura e limitações |
| --- | --- | --- |
| `estado_onde_reside` | UF | 27 UFs válidas, 100% de cobertura no treino e no teste. É a chave territorial mais confiável no arquivo. |
| `estado_onde_nasceu` | UF de nascimento ou naturalização | 822 ausências no treino e 210 no teste. Mede origem, com semântica distinta de residência. |
| `estado_onde_trabalha` | UF | 13.573 ausências no treino e 3.433 no teste. Uso limitado pela cobertura e pelo padrão de ausência ligado aos dados profissionais. |
| `local_onde_reside`, `local_onde_trabalha` | Três primeiros dígitos de CEP, segundo o dicionário | 743 prefixos no treino, 602 no teste. Os campos são idênticos em todas as 25.000 linhas. O mesmo prefixo residencial aparece associado a mais de uma UF em 251 níveis no treino e 105 no teste. A chave isolada não é unívoca no arquivo. |
| Códigos de área de telefone | Granularidade desconhecida | Pseudocódigos, explicitamente descritos como distintos de DDD. Sem tabela de correspondência, devem ser interpretados apenas como categorias. |

Os arquivos não fornecem município, código municipal, CEP completo, endereço, coordenadas nem data de solicitação. O dicionário não documenta como resolver as associações divergentes entre prefixo e UF. A origem ou a residência não pode ser inferida a partir do ID sequencial. [Inventário](results/eda/inventario.csv) · [Auditoria agregada](results/eda/resumo.json)

## Fontes candidatas e prioridade

- **UF de residência · prioridade média para viabilidade, baixa para adoção imediata.** O Censo 2022 oferece recortes por UF para rendimento domiciliar per capita, desigualdade e mercado de trabalho. A chave observada permite uma correspondência tecnicamente simples. Indicadores candidatos incluem renda domiciliar mediana e composição do trabalho. Data de solicitação desconhecida impede confirmar a disponibilidade temporal desses valores. Como haveria apenas uma linha externa por UF, o valor incremental precisa ser testado contra a categoria UF em si. [IBGE · Trabalho e rendimento](https://www.ibge.gov.br/estatisticas/Sociais/populacao/22827-censo-demografico-2022.html?edicao=44663)
- **Prefixo de CEP · prioridade baixa.** Investigar apenas se houver referência oficial de cobertura por prefixo, possibilidade de distinguir incompatibilidades com a UF e método de agregação que trate prefixos multiterritoriais. Atribuir município ou setor por uma única correspondência arbitrária pode produzir uma falsa precisão. A redundância entre os dois prefixos elimina a hipótese de duas chaves independentes.
- **Atlas/IDHM · prioridade baixa.** A edição baseada em 2010 é um candidato histórico e exige checagem de recorte, licenciamento e temporalidade. O recorte municipal falta nos dados. Uma tabulação por UF, se confirmada no produto escolhido, deve competir com indicadores recentes do Censo 2022. [PNUD · Atlas](https://www.undp.org/pt/brazil/desenvolvimento-humano/atlas-do-desenvolvimento-humano-no-brasil) · [Ipea · Referência censitária](https://www.ipea.gov.br/sites/pt-br/idhm/noticiasidhm/51-ipea-pnud-e-fjp-lancam-atlas-do-desenvolvimento-humano)

## Riscos e avaliação futura

UF e renda da região podem funcionar como proxies de vulnerabilidade e de características protegidas. As taxas descritivas do alvo por UF de residência, considerando apenas níveis com pelo menos 50 linhas, variam de 38,6% a 60,0% na amostra balanceada. Esse intervalo pode refletir composição e seleção de solicitações aprovadas. Pode-se testar, quando autorizado, a sequência baseline sem geografia, baseline + UF, baseline + UF e agregados públicos. Comparar performance e erros por grupos com tamanho suficiente, incluir incerteza e considerar diferenças de oportunidade. A geografia ficou fora da baseline desta etapa.
