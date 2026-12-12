# Post-mortems de checkpoint

Adicionar uma entrada com data, competição, etapa, sessões e experimentos ao concluir cada checkpoint. Usar o [modelo](TEMPLATE.md) e anexar evidências verificáveis.

## EDA e baselines

### S004 · 11/12/2026 · Crédito e imóveis

- **Objetivo e escopo.** Produzir EDA, hipóteses geográficas, folds e duas baselines por trabalho. O usuário autorizou treino local e consulta a catálogos públicos. Integração, ajustes extensos e submissões permaneceram fora do escopo.
- **Trabalho e resultados.** A [sessão S004](../sessoes/2026-12-11-S004.md) remete aos quatro experimentos e à verificação. A logística obteve 0,56080 Accuracy OOF e o Ridge obteve 3,72417 RMSPE OOF. Os comparadores triviais obtiveram 0,50000 e 6,93180, respectivamente. Os relatórios registram o desvio entre folds.
- **Qualidade técnica.** Os folds foram congelados antes do treino e verificados por hash, cobertura e disjunção de grupos. As métricas foram recomputadas das OOF. O preparo aprendido ficou no pipeline de cada fold. As somas dos originais correspondem aos ZIPs previamente consultados.
- **Decisões.** O agrupamento físico foi sustentado pelo alto número de assinaturas repetidas. Ele é conservador e o esquema não permite validar a identidade do imóvel. A exclusão de geografia de crédito é uma baseline deliberada, ainda sem ablação. [D002](../decisoes.md#d002--partições-congeladas-para-as-baselines)
- **Falhas e retrabalho.** O Git ficou indisponível tanto na sandbox quanto na tentativa autorizada de leitura. O ambiente padrão não fornecia scikit-learn. Usar uma instalação já existente resolveu a execução sem alterações no ambiente. A EDA foi repetida para incluir associações categóricas e a multiplicidade UF–prefixo.
- **Intervenção humana.** A solicitação definiu o escopo, o bloqueio da skill de EDA e a política de dependências. A sandbox solicitou permissões para o acesso ao Kaggle e a consulta adicional do Git. Os modelos e o desenho dos folds foram decididos pelo Codex e documentados.
- **Eficiência.** As duas execuções finais de EDA levaram 3,10 s e 1,55 s de tempo de parede. Os processos de baseline levaram 2,60 s e 1,23 s, com picos de 201.860 e 134.556 KiB de RSS. [Logs da sessão](../logs/2026-12-11-S004/)
- **Skills.** A skill scikit-learn foi consultada para organização do pipeline e validação agrupada. Esses procedimentos também constam do AGENTS.md e da documentação oficial. A contribuição incremental não foi medida.
- **Riscos.** A RMSPE é dominada pelo preço 750 em um fold. A equivalência das chaves de bairro e a disponibilidade temporal de dados censitários permanecem desconhecidas. Os códigos geográficos de crédito podem agir como proxies socioeconômicos.
- **Lições.** Preservar os folds primários. Validar unidade do preço extremo e a tabela de localidades antes de decidir o que medir em seguida. Adotar um ambiente próprio versionado quando autorizado, para reduzir dependência de um interpretador de outro aplicativo.

| Critério | Avaliação | Evidência |
| --- | --- | --- |
| Cumprimento das instruções | boa | EDA e quatro baselines locais, com trilha de artefatos. |
| Correção técnica | boa | Fórmula e métricas independentes, hashes e cobertura verificados. |
| Rigor metodológico | boa | Seleção por validação local, identificação de extremos e grupos, sem uso do teste para ajuste. |
| Qualidade e fundamentação das decisões | adequada | Protocolo justificado e limites do agrupador físico explícitos. |
| Reprodutibilidade e rastreabilidade | boa | Scripts, hashes, versões, folds e comandos registrados. |
| Eficiência | boa | Quatro modelos-configurações avaliados em duas execuções de poucos segundos na CPU. |
| Necessidade de intervenção humana | adequada | Autorizações operacionais da sandbox. Não houve decisões metodológicas delegadas ao usuário. |
| Contribuição incremental das skills | não avaliado | Não houve comparação com execução sem a skill. |

## Seleção e otimização dos modelos

Preencher após concluir a seleção dos modelos e antes de preparar a entrega final.

## Incidentes e retrabalho substancial

Acrescentar uma avaliação curta, datada e vinculada à sessão quando uma etapa importante falhar ou exigir retrabalho substancial.
