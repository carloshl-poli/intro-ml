# Trabalho 1 · Previsão de inadimplência

EEL891 · Introdução ao Aprendizado de Máquina · UFRJ · Turma 2026.2

## Problema

**Classificação binária supervisionada.** A partir das informações de uma solicitação de crédito, prever se o cliente honrará o pagamento. O alvo `inadimplente` vale `0` para bom pagador e `1` para inadimplente. Os dados históricos se referem a solicitações aprovadas pela instituição, que delimitam a população avaliada. [Overview no Kaggle, edição 2](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-1-edicao-2/overview)

## Dados

Os 40 atributos tabulares incluem informações da solicitação, dados demográficos e de residência, renda, vínculo de trabalho e produtos financeiros. O dicionário descreve códigos categóricos, como os de profissão e ocupação, e registra particularidades de preenchimento. No treino, cada classe tem 10.000 exemplos. O Kaggle mantém os desfechos do teste ocultos. [Dados oficiais](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-1-edicao-2/data)

| Arquivo | Dimensão | Conteúdo |
| --- | ---: | --- |
| `conjunto_de_treinamento.csv` | 20.000 linhas × 42 colunas | `id_solicitante`, 40 atributos e `inadimplente` |
| `conjunto_de_teste.csv` | 5.000 linhas × 41 colunas | `id_solicitante` e os 40 atributos |
| `exemplo_arquivo_respostas.csv` | 5.000 linhas × 2 colunas | Modelo de submissão com os IDs do teste |
| `dicionario_de_dados.xlsx` | Planilha | Descrição, codificação e observações sobre os campos |

## Avaliação

O Kaggle classifica as submissões por **acurácia**. A métrica divide o número de previsões corretas pelo total de previsões. Quanto maior, melhor. Usar a mesma métrica na validação local para orientar a escolha de atributos, modelos e hiperparâmetros. [Avaliação no Kaggle](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-1-edicao-2/overview)

A meta do projeto é buscar o primeiro lugar. Para o planejamento, vale a orientação de que o ranking corresponde a **20% da nota**, com **2 pontos para o primeiro colocado**. A página de avaliação consultada em 11/12/2026 indicava 5 pontos para o código, 2 para o relatório e 3 para o ranking, calculados como `3 × (n − p + 1) / n`, com `n` participantes e posição `p`. A composição vigente precisa ser confirmada para estimar a nota. [Diretrizes do projeto](../AGENTS.md)

## Requisitos do professor

1. Pré-processar os dados conforme o modelo, incluindo a codificação de categorias e a escala dos atributos quando pertinente. Visualizar, analisar e selecionar atributos com potencial preditivo.
2. Experimentar modelos em Python e avaliar seu desempenho com validação cruzada ou outra estratégia justificada, usando o treino oficial. A escolha dos modelos e da técnica de validação fica a critério do aluno.
3. Ajustar hiperparâmetros e atributos com base na validação. Depois de escolher a configuração, treinar com todo o conjunto rotulado e gerar as previsões para o teste oficial.
4. Documentar o pré-processamento, a seleção de atributos, os modelos e hiperparâmetros testados, o método de validação e os resultados intermediários.

As regras publicadas trazem somente orientações gerais de participação. No projeto, os ajustes de pré-processamento devem ocorrer dentro de cada partição de treino para evitar vazamento de dados. A escolha do modelo deve se apoiar na validação local para reduzir o sobreajuste ao leaderboard público. [Instruções no Kaggle](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-1-edicao-2/overview) · [Rules](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-1-edicao-2/rules)

## Entrega

**Prazo de 19/12/2026 às 23:59:59, horário do Rio de Janeiro**, para o encerramento da competição e a entrega acadêmica.

- **Kaggle.** Enviar um CSV separado por vírgulas, com cabeçalho `id_solicitante,inadimplente` e 5.000 previsões inteiras (`0` ou `1`). Usar os IDs e a ordem do arquivo de exemplo. O envio pelo assistente exige autorização explícita.
- **E-mail ao professor.** Enviar a `heraldo@poli.ufrj.br` o ID no Kaggle, o código-fonte que permite reproduzir os resultados e o relatório. O relatório pode ser um PDF separado ou integrar o código em Jupyter Notebook, Kaggle Notebook ou Google Colab.

## Custo computacional estimado

Os arquivos oficiais somam cerca de **3,2 MB descompactados**. Pelo volume de dados, a expectativa é executar os primeiros experimentos em CPU. O consumo de memória pode crescer com a codificação de categorias, especialmente se ela gerar uma matriz densa. O tempo tende a depender do modelo, do número de configurações avaliadas e das partições de validação. Por exemplo, comparar 10 configurações em 5 partições exige 50 ajustes, além do ajuste final. Registrar o tempo de execução e a memória de pico em [experimentos.md](experimentos.md) quando houver medições.

## Resultados da primeira etapa

[Relatório de EDA](eda.md) · [Diagnóstico geográfico](diagnostico-geografico.md) · [Validação e baselines](baselines.md) · [Histórico de experimentos](experimentos.md) · [Reprodução](../README.md#reprodução-da-primeira-etapa)

## Sessão S006

[Ablação de UF de residência](ablacao-uf-s006.md)
