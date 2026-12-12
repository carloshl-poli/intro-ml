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
