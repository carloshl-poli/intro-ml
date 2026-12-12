# EEL891 — Introdução ao Aprendizado de Máquina — UFRJ — 2026.2

## 1. Escopo, objetivos e limites de atuação

Este repositório reúne os dois trabalhos práticos da disciplina EEL891, organizados como competições do Kaggle. Respeitar o escopo autorizado de cada sessão. Durante a preparação inicial, concentrar o trabalho na investigação e na organização do projeto. Iniciar a modelagem quando o usuário solicitar.

Preservar o caráter didático dos trabalhos. Explicar hipóteses, justificar decisões metodológicas e distinguir claramente resultados medidos, interpretações e propostas ainda não testadas.

A meta competitiva é obter o melhor desempenho possível, buscando o primeiro lugar, sem sacrificar a validade experimental. A validação local deve orientar a seleção de modelos e atributos; o Public Leaderboard não deve ser usado como mecanismo de otimização.

Toda submissão ao Kaggle exige autorização explícita do usuário para aquela submissão. Não enviar e-mails, não publicar artefatos e não realizar ações externas em nome do usuário sem solicitação explícita.

O encerramento das duas competições e o prazo da entrega acadêmica ocorrem em **19/12/2026 às 23:59:59, horário do Rio de Janeiro**. A entrega por e-mail para `heraldo@poli.ufrj.br` deverá conter o ID do aluno no Kaggle, o código-fonte que reproduz os resultados e o relatório de cada trabalho. O relatório pode ser PDF separado ou integrar um Jupyter Notebook, Kaggle Notebook ou Google Colab. Preparar os materiais para revisão do aluno; enviar o e-mail somente mediante solicitação explícita.

As páginas de avaliação consultadas em 11/12/2026 indicavam até 5 pontos para código, 2 para relatório e 3 para desempenho, com fórmula `3 × (n − p + 1) / n`, em que `n` é o número de participantes e `p` é a posição no ranking. Para o planejamento, considerar a orientação posterior do usuário de que o ranking vale 20% da nota, com 2 pontos para o primeiro lugar. A divergência de pontuação exige confirmação atualizada do professor antes de estimar a nota ou afirmar a composição definitiva.

### 1.1. Operação do projeto a partir da S006

A partir da sessão S006, o Codex é o agente principal de execução do projeto. O usuário inicia cada etapa diretamente no Codex. O `AGENTS.md`, os arquivos do repositório e os registros de sessão e decisões fornecem o contexto de trabalho. O fluxo dispensa preparar prompts ou transportar resultados entre o ChatGPT e o Codex.

Dentro do escopo autorizado para a sessão, o Codex mantém o contexto, planeja as etapas, investiga os dados, implementa scripts, executa e avalia experimentos, documenta o trabalho científico, mantém a trilha de auditoria e recomenda as próximas ações. Ao encerrar, deixa resultados e pendências no repositório para a sessão seguinte.

Solicitar autorização explícita para cada submissão ao Kaggle, envio de e-mail, publicação externa de artefatos, instalação de novas dependências e operação destrutiva ou irreversível. Para treinamento ou buscas de custo computacional relevante, informar o orçamento e seguir os limites da seção 11. A autorização de instalação da S005 se aplica àquela sessão. O início da S006 e a execução do backlog dependem de solicitação do usuário. [Decisão D003](registros/decisoes.md#d003--operação-do-projeto-pelo-codex)

## 2. Competições e contratos de dados

| Diretório       | Competição oficial                                                                               | Problema                                                                    | Métrica              | Arquivo de submissão                                                                                           |
|-----------------|--------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------|----------------------|----------------------------------------------------------------------------------------------------------------|
| `competicao-1/` | [Trabalho 1 — edição 2](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-1-edicao-2) | Classificação binária de inadimplência em solicitações de crédito aprovadas | Acurácia (Accuracy) — maximizar | 5.000 linhas; cabeçalho `id_solicitante,inadimplente`; classes inteiras `0` (bom pagador) e `1` (inadimplente) |
| `competicao-2/` | [Trabalho 2](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2)                     | Regressão multivariável do preço anunciado de imóveis residenciais          | RMSPE — minimizar    | 2.000 linhas; cabeçalho `Id,preco`; preço numérico na escala original                                          |

Os dois pacotes de dados possuem `conjunto_de_treinamento.csv`, `conjunto_de_teste.csv` e `exemplo_arquivo_respostas.csv`. Como os nomes coincidem, manter cada pacote no diretório de sua competição. Os CSVs usam vírgula.

Preservar os dados oficiais como recebidos. Não sobrescrever os arquivos originais. Registrar origem, data de obtenção, versão e hash dos arquivos.

Antes de qualquer submissão, conferir:

- quantidade de linhas e cabeçalho exato do arquivo de exemplo;
- correspondência, ordem e unicidade dos IDs em relação ao teste;
- ausência de valores ausentes nas previsões;
- tipo e domínio das previsões;
- ausência de coluna de índice acidental;
- nome e ordem das colunas exatamente como exigidos.

### 2.1. Trabalho 1 — Crédito

- Treinamento: 20.000 solicitações rotuladas, com 10.000 observações de cada classe.
- Teste: 5.000 observações, com ID e 40 atributos.
- Consultar `dicionario_de_dados.xlsx` antes de interpretar códigos, marcadores de ausência e campos indicados como constantes ou redundantes.
- O identificador serve para alinhar as previsões; não o tratar como atributo preditivo sem hipótese e validação específicas.
- A população observada corresponde a solicitações de crédito aprovadas. Não generalizar automaticamente os resultados para todos os solicitantes.
- A métrica oficial é Accuracy: `mean(y_pred == y_true)`. Maximizar a métrica calculada localmente sobre previsões out-of-fold (OOF) ou folds de validação.

### 2.2. Trabalho 2 — Imóveis

- Treinamento: 4.683 anúncios rotulados.
- Teste: 2.000 observações, com 20 colunas incluindo o ID.
- O alvo é `preco`. A aba Data da competição documenta os campos.
- Dez indicadores representam expressões presentes no campo textual `diferenciais`. Verificar a relação entre o texto original e esses indicadores antes de criar novas representações.
- Calcular RMSPE exatamente na escala original do preço:

``` python
import numpy as np

def rmspe(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    if not np.all(np.isfinite(y_true)) or not np.all(np.isfinite(y_pred)):
        raise ValueError("RMSPE requer valores finitos.")
    if np.any(y_true == 0):
        raise ValueError("RMSPE indefinido para valores reais iguais a zero.")

    return np.sqrt(np.mean(((y_pred - y_true) / y_true) ** 2))
```

- Verificar a existência de preços reais iguais a zero antes de calcular a métrica. Não descartar observações silenciosamente para contornar a divisão por zero.
- Se o modelo for treinado em uma transformação do alvo (por exemplo, logaritmo), inverter a transformação antes de calcular RMSPE.
- Não aplicar clipping ou pós-processamento arbitrário às previsões. Qualquer tratamento para previsões não positivas deve ser justificado, registrado e avaliado na mesma validação local.
- Como RMSPE pondera os erros relativamente ao preço real, RMSE e MAE podem ser métricas auxiliares, mas não substituem RMSPE na seleção da configuração final.

### 2.3. Fontes e inconsistências conhecidas

As instruções das competições contêm links antigos para dados de 2024. Usar os identificadores das competições de 2026 indicados acima. A menção a regressão no parágrafo de pontuação do Trabalho 1 é inconsistente com o alvo binário, a métrica e o exemplo oficiais. As páginas Rules consultadas em 11/12/2026 contêm apenas incentivos gerais. Consultar o professor se uma decisão depender de condição acadêmica não publicada.

## 3. Organização do repositório

Manter a estrutura compartilhada, evitando duplicar infraestrutura:

``` text
.
├── AGENTS.md
├── README.md
├── .gitignore
├── competicao-1/
│   ├── README.md
│   ├── experimentos.md
│   ├── data/
│   ├── src/
│   └── results/
├── competicao-2/
│   ├── README.md
│   ├── experimentos.md
│   ├── data/
│   ├── src/
│   └── results/
└── registros/
    ├── README.md
    ├── diario.md
    ├── decisoes.md
    ├── fontes_externas.md
    ├── sessoes/
    ├── logs/
    └── postmortem/
        ├── TEMPLATE.md
        ├── checkpoints.md
        ├── final-competicao-1.md
        ├── final-competicao-2.md
        └── final-consolidado.md
```

- O `README.md` da raiz documenta o ambiente comum e os comandos gerais.
- Cada README de competição documenta pergunta, origem dos dados, métrica, formato de submissão e reprodução.
- `data/` guarda cópias locais dos arquivos oficiais, sem modificá-los.
- `src/` contém scripts reutilizáveis e código de experimentos.
- `results/` contém tabelas, figuras, previsões e outros artefatos identificados pelo experimento.
- `experimentos.md` registra o histórico científico de experimentação de cada trabalho; cada experimento deve possuir um identificador estável e apontar para a sessão do Codex que o implementou ou executou.
- `registros/` mantém a trilha de auditoria do trabalho do agente, decisões, logs e post-mortems. Não misturar o diário de atividade do agente com os resultados científicos em `experimentos.md`.
- `registros/diario.md` funciona como índice cronológico das sessões; `registros/sessoes/` contém um arquivo por sessão; `registros/decisoes.md` registra decisões metodológicas, técnicas e operacionais relevantes.
- `registros/logs/` guarda saídas de comandos e logs técnicos relevantes que não caibam nos registros de sessão. Não armazenar credenciais, tokens, dados pessoais ou linhas brutas dos datasets.
- `registros/postmortem/` contém avaliações periódicas e finais da atuação do agente, conforme a seção de post-mortem.
- Manter os relatórios junto ao diretório do respectivo trabalho.
- Usar um ambiente virtual Python comum aos dois trabalhos. Registrar a versão do Python e fixar as versões das dependências utilizadas.
- Manter credenciais, tokens, ambiente virtual, caches e cópias dos datasets fora do controle de versão. Conferir `.gitignore`.

## 4. Protocolo experimental comum

### 4.1. Inspeção e preparação

1.  Examinar esquema, tipos, cardinalidade, valores ausentes, distribuições, valores extremos, possíveis inconsistências e duplicatas.
2.  Investigar registros repetidos ou relacionados que possam exigir divisão por grupos. Não assumir que uma divisão aleatória é válida antes dessa inspeção.
3.  Produzir uma baseline simples antes de investir em feature engineering ou otimização.
4.  Separar claramente análise exploratória, decisões tomadas antes da validação e resultados medidos nos folds.
5.  Não utilizar o conjunto de teste oficial para escolher modelos, atributos, transformações, hiperparâmetros, limiares ou regras de pós-processamento. Limitar a inspeção do teste às verificações de esquema, compatibilidade, cobertura e integridade descritas nas seções 2 e 7. Usar o treino para as decisões de modelagem.

### 4.2. Validação

- Para crédito, começar considerando validação cruzada estratificada, mantendo a proporção das classes em cada fold.
- Para imóveis, começar considerando K-fold com embaralhamento e semente fixa, após investigar duplicatas e grupos. Se houver observações relacionadas, avaliar uma estratégia de divisão por grupos e justificar a escolha.
- Escolher e justificar o número de folds de acordo com os dados e o custo computacional.
- Congelar e reutilizar exatamente as mesmas partições ao comparar experimentos. Registrar índices ou outra representação reproduzível dos folds.
- Quando apropriado, gerar previsões OOF para todo o conjunto de treinamento. Não comparar modelos com partições diferentes sem explicitar a razão.
- Reconhecer que muitas rodadas de seleção sobre os mesmos folds podem sobreajustar a própria validação. Se a busca se tornar extensa, propor uma avaliação de confirmação independente ou validação aninhada, considerando o custo computacional.

### 4.3. Prevenção de data leakage

- Imputação, codificação, escalonamento, seleção de atributos, vetorização de texto e demais transformações aprendidas devem ser ajustadas exclusivamente com a parte de treino de cada fold.
- Preferir `Pipeline` e `ColumnTransformer` do scikit-learn quando aplicáveis.
- Ajustar o pipeline no treino do fold e somente transformar a validação com os parâmetros aprendidos no treino.
- Target encoding deve ser calculado de forma out-of-fold dentro do treino do fold externo. Nunca calcular médias do alvo usando a validação ou o conjunto completo antes da divisão.
- Agregações por grupo que dependam do alvo ou de estatísticas aprendidas devem ser calculadas exclusivamente a partir do treino do fold. Features que utilizem outras linhas devem ter sua disponibilidade em inferência e seu risco de contaminação explicitamente avaliados.
- Qualquer representação de `diferenciais` aprendida dos dados (por exemplo, vocabulário TF-IDF) deve ser ajustada dentro do fold.
- Não usar rótulos do teste oficial, informações futuras ou estatísticas indisponíveis no momento da previsão.

### 4.4. Registro de experimentos

Para cada execução de treinamento, validação, avaliação ou geração de previsões, registrar em `experimentos.md`:

- identificador estável do experimento e data/hora;
- hipótese que motivou o experimento;
- identificador da sessão do Codex relacionada;
- versão/commit do código, hashes ou versões dos dados e dependências;
- comando de execução, configuração, sementes e ambiente;
- protocolo e partições de validação;
- atributos e transformações utilizados;
- modelo, hiperparâmetros e orçamento computacional;
- métrica por fold e resumo agregado;
- comparação com a baseline;
- interpretação, limitações e decisão sobre a próxima etapa;
- caminhos dos artefatos gerados e logs relevantes.

Registrar também tentativas malsucedidas que tenham valor explicativo. Não inventar métricas ou apresentar resultados não executados como medidos. O registro científico deve permitir que outra pessoa reproduza a execução sem depender do histórico da conversa.

## 5. Estratégia de modelagem e bibliotecas

1.  Começar com baselines simples e verificáveis. Para classificação, incluir uma baseline trivial e pelo menos um modelo convencional apropriado; para regressão, fazer o equivalente. A finalidade é estabelecer uma referência, não presumir que modelos simples serão competitivos.
2.  Comparar famílias de modelos progressivamente. Não implementar simultaneamente muitas variantes sem hipótese clara.
3.  Scikit-learn é a base comum para pipelines, validação, métricas e modelos convencionais.
4.  CatBoost, LightGBM e XGBoost são bibliotecas candidatas, não requisitos. Usá-las somente quando a comparação com baselines justificar o custo de instalação e experimentação.
5.  Consultar a documentação oficial da versão efetivamente instalada. Não presumir que o tratamento de variáveis categóricas seja idêntico entre as bibliotecas.
6.  Para CatBoost, avaliar o uso de categorias nativas e não aplicar one-hot encoding previamente por hábito. Qualquer codificação alternativa deve ser um experimento deliberado.
7.  Para LightGBM, considerar o risco de overfitting em conjuntos pequenos e avaliar controles como profundidade, número de folhas, tamanho mínimo de folhas, bagging e feature sampling.
8.  Para XGBoost, verificar o suporte categórico e os requisitos de versão e tipos de dados da API utilizada.
9.  Começar em CPU. Não introduzir GPU, serviços externos ou infraestrutura distribuída sem evidência de necessidade.
10. Não instalar uma biblioteca ou skill apenas por popularidade. Registrar a justificativa e as versões efetivamente utilizadas.

## 6. Feature engineering

- Cada transformação deve responder a uma hipótese sobre os dados ou o domínio.
- Alterar uma hipótese ou um pequeno conjunto coerente de features por experimento, para que o efeito possa ser interpretado.
- Comparar cada conjunto de features com a baseline usando as mesmas partições congeladas e a métrica oficial.
- Verificar redundância, colinearidade, cardinalidade, estabilidade entre folds e disponibilidade em inferência.
- Não criar dezenas de razões, interações ou agregações automaticamente sem justificativa.
- Para imóveis, comparar de forma controlada: (a) os dez indicadores existentes de `diferenciais`; (b) representação do texto original; e (c) combinação das representações. A representação textual deve ser aprendida dentro de cada fold.
- Para crédito, interpretar os códigos com o dicionário de dados antes de decidir se uma variável é nominal, ordinal, numérica ou um marcador de ausência.
- Não selecionar features exclusivamente por importância calculada no conjunto completo ou por SHAP. Toda seleção deve ser confirmada por validação sem leakage.

## 7. Enriquecimento de atributos com fontes externas

O enriquecimento com fontes externas é uma linha prioritária de investigação. O professor informou ao aluno que complementar os atributos com informações públicas externas é permitido, especialmente no trabalho de imóveis. Investigar a possibilidade nos dois trabalhos, sem presumir que a viabilidade ou os riscos sejam iguais.

### 7.1. Momento no fluxo de trabalho

Seguir esta ordem:

1.  **Perfilamento inicial:** inspecionar os atributos reais do treino e do teste, o dicionário, identificadores geográficos, granularidade espacial, datas e cobertura.
2.  **Baseline original:** concluir uma EDA inicial e medir uma baseline reproduzível usando somente os dados originais.
3.  **Estudo de viabilidade externa:** antes de extensa engenharia de atributos e antes de tuning amplo, identificar fontes candidatas, compatibilidade das chaves, resolução espacial, período de referência, licença e cobertura.
4.  **Integração controlada:** construir features externas independentes dos rótulos e realizar joins reproduzíveis.
5.  **Avaliação por ablação:** comparar, nas mesmas partições congeladas, a baseline original com cada bloco externo e combinações justificadas.
6.  **Modelagem aprofundada:** só depois de identificar quais blocos externos acrescentam valor estável, avançar para engenharia mais ampla e otimização.

A busca preliminar de fontes pode ocorrer em paralelo à EDA. Concluir a baseline original antes do estudo formal de viabilidade e da integração. Conhecer as chaves e a granularidade reais antes de implementar junções.

### 7.2. Inventário obrigatório dos dados

Para cada competição, produzir uma tabela com nome e descrição dos atributos, identificadores de localização, nível geográfico (endereço, coordenada, CEP, setor censitário, bairro, distrito, município, UF ou região), cardinalidade, cobertura, valores ausentes, ambiguidades e campos de data/período.

Não presumir que há endereço completo, CEP, coordenadas ou município porque a descrição menciona bairro ou residência. Confirmar os campos reais no CSV e no dicionário. Não usar ID de linha/solicitação como chave geográfica sem documentação. Se não houver chave espacial confiável, declarar a limitação e não fabricar correspondências.

### 7.3. Trabalho 2 — imóveis: prioridade alta

A localização pode explicar diferenças de preço não capturadas pelas características físicas. Investigar, conforme a resolução disponível:

- renda e indicadores socioeconômicos agregados;
- escolaridade e composição demográfica agregadas;
- densidade populacional e domiciliar;
- infraestrutura urbana, pavimentação, iluminação, arborização, calçadas e transporte;
- acesso a equipamentos e serviços urbanos, se houver dados geográficos confiáveis;
- indicadores de desenvolvimento humano municipais ou intramunicipais, quando a resolução e a data forem adequadas.

Fontes candidatas, não recomendações automáticas:

- **IBGE, Censo 2022:** agregados por setores censitários, bairros e outros recortes, incluindo rendimento e características urbanísticas do entorno; consultar dicionários, notas metodológicas, cobertura e malhas territoriais.
- **Atlas do Desenvolvimento Humano no Brasil:** IDHM e outros indicadores, em parceria entre PNUD, Ipea e Fundação João Pinheiro. Não atribuir o IDHM ao IBGE. Verificar edição e ano de referência: parte importante dos indicadores municipais e intramunicipais tem como base os Censos de 1991, 2000 e 2010.
- Bases públicas municipais/estaduais e dados geoespaciais abertos, somente se cobertura, licença, qualidade e data forem verificáveis.

A existência de tabelas nacionais do Censo não garante que a cidade ou todos os bairros estejam cobertos, nem que os nomes e limites coincidam. Se só houver `bairro`, não atribuir indicadores de setor censitário por aproximação arbitrária. Se houver endereço ou coordenadas, avaliar geocodificação ou junção espacial com polígonos oficiais, registrando precisão e taxa de correspondência. Não enviar endereços ou dados potencialmente identificáveis a geocodificadores externos sem autorização; preferir processamento local ou arquivos em lote.

O IDHM é uma hipótese de feature, não uma solução presumida. Um indicador municipal único pode não discriminar imóveis de uma mesma cidade; indicadores intramunicipais podem ter referência temporal antiga. Comparar sua utilidade com agregados do Censo 2022 e indicadores locais mais recentes.

### 7.4. Trabalho 1 — crédito: viabilidade condicionada

Investigar se o dicionário contém município, UF, CEP, região ou outra chave territorial que possa ser relacionada a indicadores públicos agregados. Se houver variação e cobertura suficientes, avaliar indicadores municipais de renda, emprego, educação, atividade econômica, densidade e urbanização.

Não fazer correspondência de pessoas por nome, CPF, endereço individual ou identificadores pessoais. Não buscar histórico individual de crédito, renda individual ou cadastros privados. Não usar atributos sensíveis ou proxies discriminatórios sem análise e justificativa explícitas.

Como se trata de previsão de inadimplência, indicadores territoriais socioeconômicos podem atuar como proxies de características protegidas ou vulnerabilidade. Documentar esse risco e, se os dados permitirem, comparar erros entre grupos geográficos de forma agregada e responsável. Aumento de acurácia, isoladamente, não torna uma feature apropriada. Se a informação territorial for constante, muito incompleta ou não tiver chave confiável, não insistir no enriquecimento.

### 7.5. Proveniência, temporalidade e integridade

Para cada fonte externa, registrar em `registros/fontes_externas.md`:

- instituição, nome da base, URL oficial e data de acesso;
- licença e atribuição exigida;
- versão, data de publicação e período de referência;
- unidade geográfica, sistema de referência espacial e cobertura;
- variáveis, definições, unidades e limitações;
- chave/crosswalk e método de junção;
- taxa de correspondência em treino e teste, ambiguidades e missingness;
- transformações, scripts, hashes e caminhos dos arquivos;
- riscos de defasagem temporal e mudanças de limites.

Requisitos:

- Preferir fontes oficiais, abertas, documentadas e reproduzíveis.
- Verificar compatibilidade do período de referência com o período dos anúncios/solicitações. Se a data das observações não for conhecida, declarar a incerteza.
- Evitar informação publicada após o período de previsão quando isso introduzir informação futura. Distinguir data de publicação da fonte e período a que os dados se referem.
- Não usar dados externos que contenham o próprio alvo, cópia do anúncio, preço observado, desfecho de crédito ou transformação derivada deles.
- Agregações externas calculadas a partir dos rótulos do treino (por exemplo, preço ou inadimplência média por bairro) são target encoding e só podem ser calculadas dentro de cada fold, nunca sobre o conjunto completo.
- Aplicar a mesma definição e processo de enriquecimento a treino e teste. Não ajustar joins com base no desempenho do teste oficial.
- Medir cobertura, taxa de match, ambiguidades, missingness e duplicações. O join não pode multiplicar linhas silenciosamente.
- Imputações aprendidas devem ocorrer dentro do pipeline/fold.
- Manter dados externos brutos separados dos dados oficiais e processados; nunca sobrescrever CSVs originais.
- Auditar scripts, downloads, dependências e serviços externos. Não transmitir dados, endereços ou credenciais a terceiros sem autorização.

### 7.6. Avaliação experimental

Para cada bloco externo, usar as mesmas partições congeladas e o mesmo modelo/protocolo da baseline. Comparar: (a) atributos originais; (b) originais + bloco externo A; (c) originais + bloco B; (d) combinações justificadas. Avaliar a métrica oficial por fold e agregada, sua variabilidade, cobertura e impacto de correspondências ausentes. Não concluir utilidade por uma melhora isolada em um único split.

Para imóveis, validação aleatória mede o cenário em que bairros podem aparecer em treino e validação. Se também for importante medir generalização para bairros não vistos, realizar análise de sensibilidade com grupos geográficos, sem substituir automaticamente a validação principal. Escolher o protocolo principal de acordo com o provável mecanismo de divisão da competição.

Para crédito, só avaliar enriquecimento se houver variação territorial e correspondência confiável. Considerar análise agregada de erros por região quando viável.

Manter apenas features externas com contribuição estável, cobertura adequada, integridade temporal e justificativa plausível. Registrar resultados neutros ou negativos.

## 8. Otimização de hiperparâmetros com Optuna

Optuna é opcional. Não iniciar tuning antes de ter baselines confiáveis e identificar quais modelos merecem otimização.

Quando utilizado:

- otimizar a métrica oficial: maximizar Accuracy no Trabalho 1 e minimizar RMSPE no Trabalho 2;
- usar as mesmas partições congeladas adotadas na comparação de modelos;
- definir previamente espaço de busca, orçamento de trials e/ou limite de tempo;
- fixar sementes e registrar sampler, pruner, versão do Optuna e configurações;
- evitar paralelismo quando a reprodutibilidade estrita for prioritária, pois execuções paralelas podem introduzir não determinismo;
- implementar corretamente `trial.report()` e `trial.should_prune()` quando um pruner for utilizado; não declarar pruning que não participa efetivamente do loop;
- registrar falhas, trials interrompidos e critério de seleção;
- não otimizar sobre o leaderboard público nem sobre o teste oficial;
- considerar o risco de sobreajuste aos folds após muitas tentativas. Se a busca for extensa, reservar uma avaliação de confirmação ou propor validação aninhada.

Não instalar skills comunitárias de Optuna ou feature engineering previamente rejeitadas nesta investigação. Consultar a documentação oficial do Optuna e implementar o procedimento de forma explícita.

## 9. Interpretabilidade e SHAP

SHAP é uma etapa posterior, destinada a modelos finalistas ou semifinalistas, não uma condição para começar a modelagem.

Quando utilizado:

- explicar um modelo que já tenha sido avaliado preditivamente;
- documentar o output explicado, a população de referência/background e a amostra utilizada;
- verificar a propriedade de aditividade quando aplicável;
- distinguir explicação associativa de causalidade;
- não apresentar SHAP como prova de fairness, causalidade ou validade do modelo;
- não usar importância SHAP como substituto da validação preditiva nem como mecanismo automático de seleção de atributos.

A skill SHAP da K-Dense pode ser considerada nessa fase, após inspeção e aprovação do usuário.

## 10. Skills e fontes de conhecimento

A pilha pretendida é deliberadamente pequena. A presença de uma skill não deve ser presumida: verificar se ela está instalada e disponível antes de invocá-la.

- Skills centrais selecionadas para avaliação/uso: Kaggle CLI, scikit-learn, exploratory-data-analysis e Jupyter Notebooks (preferir a versão mantida em `openai/plugins`, não assumir que a versão do repositório `openai/skills` descontinuado seja a atual).
- Skills de visualização científica podem ser utilizadas quando acrescentarem valor concreto.
- Reaproveitar as skills de produção de relatórios técnicos selecionadas anteriormente para o trabalho de SGBD; não duplicar essa investigação.
- Manter `dinabandhu50/kaggle-tabular-skill` como referência metodológica, sem importar automaticamente seu scaffold, harness de Optuna ou estrutura de repositório.
- Não instalar skills separadas de CatBoost, LightGBM, XGBoost ou Optuna sem nova justificativa.
- Não instalar as skills comunitárias de Optuna e feature engineering rejeitadas na pesquisa complementar.
- Considerar SHAP apenas na fase de interpretação dos modelos finalistas.
- Para detalhes de API, comportamento e hiperparâmetros, priorizar a documentação oficial da biblioteca e da versão instalada.
- Se uma skill não estiver disponível, seguir com a documentação oficial e estas instruções. Instalar dependências somente mediante autorização do usuário.

## 11. Notebooks, scripts e execução

- Tratar notebooks como artefatos versionáveis, preservando células Markdown, metadados e estrutura.
- Ao editar `.ipynb` programaticamente, preferir `nbformat`; validar o notebook após modificações.
- Evitar sobrescrever alterações manuais não salvas. Antes de modificar um notebook, verificar o estado do arquivo e informar se houver risco de conflito.
- Não assumir que modificar o arquivo atualiza o estado de um kernel já aberto.
- Manter lógica reutilizável em scripts dentro de `src/` quando isso melhorar a reprodução; o notebook pode chamar esses scripts e apresentar análise, gráficos e resultados.
- Separar código de preparação, treinamento, avaliação e geração de submissão quando apropriado.
- Não iniciar treinamentos longos, buscas extensas de hiperparâmetros ou processos com custo relevante sem informar o orçamento e obter autorização quando necessário.

## 12. Treinamento final e submissões

- Selecionar a configuração pela validação local, considerando a estabilidade entre folds e a métrica oficial.
- Ajustar o modelo escolhido com todo o conjunto de treinamento rotulado somente depois de encerrar a seleção metodológica.
- Gerar previsões para o teste oficial sem utilizar seus alvos (que permanecem ocultos).
- Para o Trabalho 1, produzir exatamente `id_solicitante,inadimplente`, com 5.000 linhas e classes inteiras 0/1.
- Para o Trabalho 2, produzir exatamente `Id,preco`, com 2.000 linhas e preços numéricos na escala original.
- Validar os arquivos localmente contra `exemplo_arquivo_respostas.csv` e o teste correspondente.
- Registrar separadamente qualquer score público obtido após submissão autorizada. Não usar posição no leaderboard para selecionar features, hiperparâmetros, limiares ou modelos.
- Não executar `kaggle competitions submit` sem autorização explícita do usuário para aquele envio.

## 13. Relatórios e entrega

O professor pede experimentação em Python, pré-processamento, visualização, análise e seleção de atributos, ajuste de variáveis e hiperparâmetros e avaliação usando o treino fornecido. A escolha dos modelos e da técnica de validação fica a critério do aluno. Depois da seleção, ajustar o modelo com o treino completo e gerar as previsões para o teste, conforme a seção 12.

Documentar:

- problema e dados;
- pré-processamento e justificativas;
- visualizações e análise exploratória;
- atributos selecionados e hipóteses de feature engineering;
- modelos e configurações experimentadas;
- protocolo de validação e prevenção de leakage;
- resultados intermediários e finais com a métrica correta;
- limitações, tentativas malsucedidas relevantes e interpretação;
- procedimento para reproduzir os resultados.

Distinguir métricas de treino, validação local e leaderboard público. Não apresentar score público como estimativa imparcial de generalização.

Todo resultado, gráfico, tabela ou afirmação quantitativa incluído no relatório deve poder ser rastreado até um experimento, script/notebook, configuração, partição e log correspondentes. Manter referências cruzadas para os IDs dos experimentos e sessões do Codex. Não reconstruir retrospectivamente números que não tenham sido registrados.

Reutilizar as skills documentais já selecionadas no trabalho de SGBD. Preparar código, relatórios e identificação Kaggle para revisão do aluno. O envio final por e-mail permanece condicionado à solicitação explícita do usuário.

## 14. Rastreabilidade da atuação do Codex

O trabalho deve deixar uma trilha de auditoria suficientemente completa para reconstruir o que foi feito, por que foi feito, quais resultados foram obtidos e quais alterações foram introduzidas. Não depender do histórico efêmero da conversa como único registro.

### 14.1. Registro por sessão

No início de cada sessão de trabalho do Codex neste projeto, criar um identificador único e sequencial (por exemplo, `S001`, `S002`) e um arquivo em `registros/sessoes/`, com nome que inclua data e identificador. Atualizar `registros/diario.md` com um link para esse arquivo.

Cada registro de sessão deve conter:

- data, horário e fuso horário;
- identificador da sessão;
- objetivo solicitado pelo usuário e escopo autorizado;
- resumo fiel das instruções/prompt relevantes;
- contexto e estado inicial do repositório (branch/commit, `git status` e arquivos relevantes);
- skills efetivamente consultadas ou utilizadas e sua versão/origem, quando verificável;
- ferramentas e comandos significativos executados, em ordem cronológica;
- resultado observado de cada ação relevante, incluindo código de saída quando disponível;
- arquivos criados, alterados, movidos ou removidos;
- testes, verificações e validações executados, com seus resultados;
- experimentos iniciados/concluídos e seus IDs em `experimentos.md`;
- problemas, falhas, tentativas descartadas e como foram tratados;
- decisões tomadas, alternativas consideradas e evidências observáveis que as sustentam;
- intervenções, correções, aprovações ou decisões solicitadas ao usuário;
- artefatos e logs gerados, com caminhos relativos;
- pendências, riscos e próximo passo recomendado.

Registrar as ações materiais mesmo quando não resultarem em alteração de arquivos: inspeções relevantes, consultas externas, instalação/remoção de dependências, downloads, execuções, alterações de configuração e submissões. Não é necessário registrar cada comando trivial de navegação, mas não omitir comandos que alterem estado, consumam recursos relevantes ou influenciem decisões.

### 14.2. Comandos, logs e alterações

- Para comandos importantes, registrar o comando exato, diretório de execução, finalidade, resultado e código de saída quando disponível.
- Para execuções longas ou com saída extensa, salvar stdout/stderr em `registros/logs/` e referenciá-los no registro da sessão. Resumir a saída no registro; não copiar grandes blocos de log para `experimentos.md`.
- Seguir as condições de instalação da seção 10. Registrar os pacotes instalados, suas versões, a origem, o comando utilizado e o resultado.
- Registrar alterações de arquivos com caminho e resumo objetivo do diff. Usar Git como apoio à auditoria quando disponível, mas não presumir que commits serão feitos automaticamente.
- Não reescrever silenciosamente registros anteriores. Corrigir erros por meio de uma entrada datada que aponte para o registro original e explique a correção.
- Se uma ação não puder ser registrada integralmente, declarar a limitação e registrar o máximo de informação verificável. Nunca inventar comandos, saídas, horários, métricas ou estados.
- Identificar claramente ações propostas, ações tentadas e ações efetivamente concluídas.

### 14.3. Privacidade e segurança dos registros

Os dados de crédito e imóveis devem ser tratados com cautela, mesmo que pareçam anonimizados.

- Não copiar linhas completas dos datasets, informações pessoais, credenciais, tokens, cookies ou segredos para registros, logs, prompts ou relatórios.
- Redigir ou omitir valores sensíveis de comandos e saídas antes de salvar logs.
- Não enviar datasets, credenciais ou artefatos a serviços externos sem necessidade, autorização e conformidade com as regras da competição.
- Preferir estatísticas agregadas, nomes de colunas e exemplos sintéticos quando forem suficientes para explicar uma decisão.
- Não versionar credenciais, arquivos de autenticação do Kaggle ou logs que revelem segredos.

### 14.4. Separação entre tipos de registro

Manter finalidades distintas:

- `experimentos.md`: protocolo científico, hipóteses, configurações e resultados quantitativos dos experimentos de ML.
- `registros/sessoes/`: atividades do Codex e do usuário, comandos, alterações, verificações e resultados operacionais de cada sessão.
- `registros/decisoes.md`: decisões duradouras, com contexto, alternativas, justificativa, evidências, responsável pela decisão e data.
- `registros/logs/`: saídas técnicas extensas referenciadas pelas sessões.
- `registros/postmortem/`: avaliação retrospectiva da qualidade do processo e da contribuição do agente.

Uma mesma atividade pode aparecer em mais de um registro, mas com propósitos diferentes e referências cruzadas. Por exemplo, a sessão registra que o experimento `C1-E003` foi executado; `experimentos.md` contém seu protocolo e métricas.

## 15. Post-mortem da atuação do agente

Produzir post-mortems para permitir que o usuário avalie a eficácia do Codex, a qualidade do processo de trabalho e o valor incremental das skills. O post-mortem avalia o comportamento observável do agente e os resultados verificáveis; não é um relatório de raciocínio interno.

### 15.1. Momentos de produção

- Produzir um post-mortem de checkpoint ao concluir a EDA e as baselines.
- Produzir outro checkpoint ao concluir a seleção/otimização dos modelos e antes da preparação final da entrega.
- Produzir um post-mortem final independente para cada competição.
- Produzir `final-consolidado.md`, comparando a atuação do agente nos dois trabalhos e identificando padrões comuns.
- Se uma etapa importante falhar ou exigir retrabalho substancial, registrar um post-mortem curto específico, sem esperar o checkpoint seguinte.

Criar `registros/postmortem/TEMPLATE.md` com a estrutura desta seção. Os arquivos previstos são `registros/postmortem/checkpoints.md`, `final-competicao-1.md`, `final-competicao-2.md` e `final-consolidado.md`. Atualizar os arquivos à medida que os checkpoints forem concluídos; não preencher avaliações futuras com conjecturas.

### 15.2. Conteúdo obrigatório

Cada post-mortem deve conter:

1.  **Objetivo e escopo:** tarefa solicitada, critérios de sucesso e limites autorizados.
2.  **Resumo do trabalho realizado:** etapas, sessões e experimentos envolvidos, com links para os registros correspondentes.
3.  **Resultados verificáveis:** entregáveis, testes, métricas, validações e estado final. Diferenciar claramente resultados medidos de avaliações qualitativas.
4.  **Qualidade técnica:** correção do código, adequação metodológica, prevenção de leakage, validade da avaliação, tratamento de erros e reprodutibilidade.
5.  **Qualidade das decisões:** decisões corretas, decisões frágeis, hipóteses não verificadas, omissões e mudanças de direção.
6.  **Falhas e retrabalho:** erros do agente, comandos malsucedidos, resultados incorretos, afirmações sem evidência, correções necessárias e custo do retrabalho.
7.  **Intervenção humana:** decisões, correções, revisões e aprovações que dependeram do usuário. Distinguir trabalho autônomo do agente de trabalho orientado ou corrigido pelo usuário.
8.  **Eficiência operacional:** tempo decorrido quando mensurável, duração de execuções, número de tentativas/trials, custo computacional e ferramentas utilizadas. Se uma medida não estiver disponível, declarar isso; não estimar como fato.
9.  **Skills e instruções:** quais skills foram realmente ativadas/usadas, em que tarefa, que contribuição observável trouxeram, redundâncias, conflitos e casos em que documentação oficial ou `AGENTS.md` foram suficientes. Não atribuir melhoria causal a uma skill sem comparação que sustente essa conclusão.
10. **Riscos e limitações:** aspectos não verificados, fragilidades da validação, dependência de dados/ambiente, riscos de sobreajuste e limitações do próprio registro.
11. **Lições e ações corretivas:** o que manter, alterar ou evitar nas próximas sessões e recomendações concretas para o próximo ciclo.

### 15.3. Avaliação explícita

Quando houver evidência suficiente, atribuir avaliação qualitativa (insatisfatória, fraca, adequada, boa ou muito boa) para:

- cumprimento das instruções;
- correção técnica;
- rigor metodológico;
- qualidade e fundamentação das decisões;
- reprodutibilidade e rastreabilidade;
- eficiência;
- necessidade de intervenção humana;
- contribuição incremental das skills.

Cada avaliação deve vir acompanhada de evidência ou referência a sessão, diff, log, teste ou experimento. Se não houver evidência suficiente, marcar como **não avaliado**, em vez de inferir uma nota.

### 15.4. Limites do post-mortem

- Não solicitar nem produzir cadeia de pensamento privada, raciocínio interno oculto ou transcrições especulativas de estados mentais do modelo.
- Descrever justificativas externas e resumidas, evidências consultadas, alternativas registradas, ações executadas e resultados observados.
- Não confundir confiança declarada pelo agente com correção demonstrada.
- Não afirmar que o Codex causou melhora de desempenho apenas porque uma métrica melhorou depois de uma alteração. Considerar mudanças simultâneas, variabilidade dos folds e seleção repetida.
- Não omitir falhas para tornar a avaliação mais favorável. Incluir resultados negativos e incertezas.
- O post-mortem é uma avaliação do processo e do agente; não substitui o relatório acadêmico do trabalho nem o histórico quantitativo em `experimentos.md`.

## 16. Consulta pelo Kaggle CLI

Comandos de leitura conferidos com Kaggle CLI 2.2.5. Usar como SLUG o último componente da URL oficial. Nesta versão, a listagem com conteúdo funcionou repetindo o identificador antes e depois de `list`.

``` sh
kaggle competitions list --group entered --csv
kaggle competitions pages "$SLUG" list "$SLUG" --content --format json
kaggle competitions files "$SLUG" --csv
kaggle competitions submission-limits "$SLUG" --json
```

Para obter os arquivos na pasta escolhida:

``` sh
kaggle competitions download "$SLUG" -p "$DESTINO"
```

Descompactar na pasta `data/` do trabalho correspondente. A consulta de páginas retorna Description, Instruções, Avaliação, Prazo, data-description e rules. A consulta de limites informa o saldo disponível naquele momento. O Kaggle mantém os alvos do teste ocultos.
