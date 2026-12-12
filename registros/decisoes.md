# Decisões do projeto

Para cada decisão duradoura, registrar identificador, data, contexto, alternativas, justificativa, evidências, responsável e sessão relacionada. Referenciar a decisão anterior quando houver revisão.

## D001 · Instruções permanentes

- **Data e sessão.** 11/12/2026, [S001](sessoes/2026-12-11-S001.md).
- **Decisão.** Consolidar as instruções no `AGENTS.md` da raiz, preservando os detalhes locais ainda aplicáveis. Arquivar o documento recebido junto ao diff da atualização.
- **Alternativas e justificativa.** A substituição literal eliminaria detalhes locais sobre prazos, requisitos acadêmicos e versionamento de dados. Manter os dois arquivos na raiz deixaria duas referências concorrentes.
- **Responsável.** O usuário definiu a consolidação e a referência única na raiz. O Codex aplicou a integração e organizou a trilha de auditoria.
- **Evidência.** [AGENTS.md](../AGENTS.md) · [Diff da consolidação](logs/2026-12-11-S001/AGENTS.diff)

## D002 · Partições congeladas para as baselines

- **Data e sessão.** 11/12/2026, [S004](sessoes/2026-12-11-S004.md).
- **Decisão.** Usar cinco folds com semente 20261211. Em crédito, `StratifiedGroupKFold` por igualdade de atributos sem ID/alvo. Em imóveis, `GroupKFold` por bairro, tipo e características físicas, excluídos preço, ID, anunciante e amenidades.
- **Alternativas e justificativa.** Divisão por linha pode separar perfis coincidentes e a data das observações não foi fornecida. Divisão por UF ou bairro inteiro avalia transferência geográfica e pode ser executada como sensibilidade. A partição principal considera a cobertura territorial predominantemente compartilhada.
- **Evidência e responsável.** O usuário pediu validar a estratégia antes de ajustar modelos. O Codex escolheu os protocolos após a EDA e congelou os planos antes dos ajustes. [Crédito](../competicao-1/baselines.md) · [Imóveis](../competicao-2/baselines.md)

## D003 · Operação do projeto pelo Codex

- **Data e sessão.** 11/12/2026, [S005](sessoes/2026-12-11-S005.md).
- **Decisão.** A partir da sessão S006, o usuário inicia cada etapa diretamente no Codex. O Codex mantém o contexto e os registros, planeja o trabalho, investiga os dados, implementa os scripts, executa e avalia experimentos, documenta resultados científicos e recomenda próximos passos.
- **Alternativa e justificativa.** O usuário decidiu encerrar o fluxo em que prompts e resultados eram transportados entre o ChatGPT e o Codex. O repositório passa a sustentar a continuidade desse trabalho com o ambiente local, a documentação e a trilha de auditoria.
- **Limites.** A autonomia cobre a execução integral do escopo autorizado. Submissões, e-mails, publicação externa, novas instalações e operações destrutivas ou irreversíveis exigem autorização explícita. Treinamentos e buscas de custo relevante seguem a seção 11 do `AGENTS.md`. A autorização de instalação da S005 vale apenas para aquela sessão.
- **Responsável e evidência.** Decisão expressa do usuário, formalizada pelo Codex no [AGENTS.md](../AGENTS.md#11-operação-do-projeto-a-partir-da-s006). O [backlog da S006](sessoes/2026-12-11-S005.md#backlog-da-s006) aguarda abertura pelo usuário.

## D004 · Referências experimentais após a sensibilidade S006

- **Data e sessão.** 11/12/2026, [S006](sessoes/2026-12-11-S006.md).
- **Decisão.** Manter a RMSPE completa e os folds principais de imóveis. Usar a exclusão do erro de 750 apenas como diagnóstico e os folds por bairro como avaliação de sensibilidade. Em crédito, manter como referência a logística sem UF. Priorizar a preparação da junção de imóveis no nível do bairro.
- **Alternativas e justificativa.** Alterar o preço exige confirmação da unidade. A validação por bairro altera a população avaliada e coloca Boa Viagem inteira em um fold. Adicionar UF isoladamente reduziu a Accuracy OOF em 0,10 ponto percentual. A correspondência textual e documental apoia um piloto de imóveis após validar códigos, temporalidade e cobertura dos indicadores.
- **Responsável e evidência.** Decisões metodológicas do Codex no escopo do plano aprovado. [Sensibilidade e preço](../competicao-2/sensibilidade-s006.md) · [Crédito com UF](../competicao-1/ablacao-uf-s006.md) · [Correspondência](../competicao-2/correspondencia-bairros-s006.md)

## D005 · Chave territorial e primeiro piloto de imóveis

- **Data e sessão.** 11/12/2026, [S007](sessoes/2026-12-11-S007.md).
- **Decisão.** Usar `CD_BAIRRO` confirmado na malha do Censo 2022 como chave para preparar um piloto. Rótulos sem correspondência suficiente ficam sem chave. Piedade é um candidato de Jaboatão, medido em um cenário de sensibilidade, com dados de renda e entorno disponíveis para seu código.
- **Justificativa.** Os 64 rótulos aceitos cobrem 99,40% do treino e 99,65% do teste com as quatro tabelas. Os cinco rótulos remanescentes exigem informação sobre o município, bairro ou logradouro. O ganho de incluir Piedade é pequeno e não justifica assumir o município de cada anúncio.
- **Próxima ablação proposta.** Testar renda e um bloco pequeno de infraestrutura por domicílios, em separado e em conjunto, se a verificação temporal permitir. Manter os folds, a métrica e a baseline da S004.
- **Responsável e evidência.** Decisão do Codex no escopo de auditoria solicitado. [Relatório S007](../competicao-2/auditoria-censo-s007.md)

## D006 · Resultado exploratório dos blocos censitários

- **Data e sessão.** 11/12/2026, [S008](sessoes/2026-12-11-S008.md).
- **Decisão.** Preservar C2-E002 como referência principal. Retomar renda isolada para confirmação nos folds principais e o bloco combinado para avaliar transferência entre bairros. Adoção depende de verificação temporal e de avaliar a deterioração nos anúncios sem chave.
- **Justificativa.** Renda isolada teve a menor RMSPE OOF nos folds da S004, em 3,66219 ante 3,72417. A combinação teve a menor RMSPE OOF no painel auxiliar por códigos oficiais, em 4,12503 ante 4,70344. Mais de 99% da redução da soma dos erros quadráticos relativos vem da previsão do preço 750. O restante da amostra também melhorou, com efeito mais visível no painel auxiliar.
- **Responsável e evidência.** Decisão exploratória registrada pelo Codex após a ablação autorizada. [Protocolo, resultados e limitações](../competicao-2/piloto-censo-s008.md)
