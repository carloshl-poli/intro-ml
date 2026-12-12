# Trabalho 2 · Estimativa de preços de imóveis

EEL891 · Introdução ao Aprendizado de Máquina · UFRJ · Turma 2026.2

## Problema

**Regressão supervisionada multivariável.** Estimar o preço de um imóvel residencial a partir das características do anúncio. O alvo `preco` é um valor numérico. Os 6.683 registros foram coletados de ofertas de venda em um site especializado, para imóveis de uma cidade brasileira. [Overview no Kaggle](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2/overview)

## Dados

São 19 atributos além do identificador `Id`. Os dados incluem tipo de imóvel, bairro, tipo de vendedor, quartos, suítes, vagas, áreas útil e extra, o campo textual `diferenciais` e dez indicadores binários derivados desse texto. Entre os indicadores estão piscina, churrasqueira e vista para o mar. A aba Data descreve os campos. O Kaggle mantém os preços do teste ocultos. [Dados oficiais](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2/data)

| Arquivo | Dimensão | Conteúdo |
| --- | ---: | --- |
| `conjunto_de_treinamento.csv` | 4.683 linhas × 21 colunas | `Id`, 19 atributos e `preco` |
| `conjunto_de_teste.csv` | 2.000 linhas × 20 colunas | `Id` e os 19 atributos |
| `exemplo_arquivo_respostas.csv` | 2.000 linhas × 2 colunas | Modelo de submissão com os IDs do teste |

## Avaliação

O Kaggle usa **RMSPE**, a raiz quadrada da média dos erros percentuais ao quadrado. Quanto menor, melhor. A expressão publicada é `sqrt(mean(((predito - real) / real) ** 2))`. O denominador é o preço real, por isso um desvio de mesmo valor absoluto pesa mais em imóveis de menor preço. Calcular a métrica de validação na escala original do preço e conferir se os valores reais são diferentes de zero. [Avaliação no Kaggle](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2/overview)

A meta do projeto é buscar o primeiro lugar. Para o planejamento, vale a orientação de que o ranking corresponde a **20% da nota**, com **2 pontos para o primeiro colocado**. A página de avaliação consultada em 11/12/2026 indicava 5 pontos para o código, 2 para o relatório e 3 para o ranking, calculados como `3 × (n − p + 1) / n`, com `n` participantes e posição `p`. A composição vigente precisa ser confirmada para estimar a nota. [Diretrizes do projeto](../AGENTS.md)

## Requisitos do professor

1. Pré-processar os dados conforme o modelo, incluindo a codificação de categorias e a escala dos atributos quando pertinente. Visualizar, analisar e selecionar atributos com potencial preditivo.
2. Experimentar modelos em Python e avaliar seu desempenho com validação cruzada ou outra estratégia justificada, usando o treino oficial. A escolha dos modelos e da técnica de validação fica a critério do aluno.
3. Ajustar hiperparâmetros e atributos com base na validação. Depois de escolher a configuração, treinar com todo o conjunto rotulado e gerar as previsões para o teste oficial.
4. Documentar o pré-processamento, a seleção de atributos, os modelos e hiperparâmetros testados, o método de validação e os resultados intermediários.

As regras publicadas trazem somente orientações gerais de participação. No projeto, os ajustes de pré-processamento devem ocorrer dentro de cada partição de treino para evitar vazamento de dados. A escolha do modelo deve se apoiar na validação local para reduzir o sobreajuste ao leaderboard público. [Instruções no Kaggle](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2/overview) · [Rules](https://www.kaggle.com/competitions/eel-891-2026-02-trabalho-2/rules)

## Entrega

**Prazo de 19/12/2026 às 23:59:59, horário do Rio de Janeiro**, para o encerramento da competição e a entrega acadêmica.

- **Kaggle.** Enviar um CSV separado por vírgulas, com cabeçalho `Id,preco` e 2.000 preços numéricos na escala original. Usar os IDs e a ordem do arquivo de exemplo. O envio pelo assistente exige autorização explícita.
- **E-mail ao professor.** Enviar a `heraldo@poli.ufrj.br` o ID no Kaggle, o código-fonte que permite reproduzir os resultados e o relatório. O relatório pode ser um PDF separado ou integrar o código em Jupyter Notebook, Kaggle Notebook ou Google Colab.

## Custo computacional estimado

Os arquivos oficiais somam cerca de **0,68 MB descompactados**. A expectativa é executar os primeiros experimentos de regressão tabular em CPU. O consumo de memória pode crescer com a expansão dos bairros e a vetorização de `diferenciais`. O tempo tende a depender da complexidade dos modelos e do número de ajustes na validação. Por exemplo, comparar 10 configurações em 5 partições exige 50 ajustes, além do ajuste final. Registrar o tempo de execução e a memória de pico em [experimentos.md](experimentos.md) quando houver medições.

## Resultados da primeira etapa

[Relatório de EDA](eda.md) · [Diagnóstico geográfico](diagnostico-geografico.md) · [Validação e baselines](baselines.md) · [Histórico de experimentos](experimentos.md) · [Reprodução](../README.md#reprodução-da-primeira-etapa)

## Sessão S006

[Auditoria de preço e validação por bairro](sensibilidade-s006.md) · [Correspondência geográfica](correspondencia-bairros-s006.md)

## Sessão S007

[Validação dos códigos do Censo 2022, cobertura por indicador e recomendação de atributos](auditoria-censo-s007.md)

## Sessão S008

[Piloto de renda e infraestrutura com ablações pareadas](piloto-censo-s008.md)

## Sessão S009

[Retorno à baseline em anúncios sem chave e pendências documentais](retorno-baseline-s009.md)

## Sessão S010

[Boosting com atributos originais e comparação pareada com o Ridge](boosting-s010.md)

## Sessão S011

[Ablação do texto `diferenciais` com Ridge nos folds arquivados](texto-s011.md)
