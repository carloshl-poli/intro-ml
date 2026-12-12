# EEL891 · Trabalhos de Introdução ao Aprendizado de Máquina

- [Trabalho 1 · Crédito](competicao-1/README.md)
- [Trabalho 2 · Imóveis](competicao-2/README.md)
- [Sessão S004 · EDA, geografia e baselines](registros/sessoes/2026-12-11-S004.md)

## Reprodução da primeira etapa

A execução da S004 usou Python 3.12.3, NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0 e Gnuplot 6.0. O interpretador padrão do projeto estava sem scikit-learn. Os comandos abaixo usam o interpretador já disponível no ambiente de `marker-pdf`, sem modificar seus pacotes. Em outra máquina, aponte `EEL891_PYTHON` para um interpretador com essas versões.

Os originais ficam em `data/` de cada trabalho. As competições usam nomes de arquivo iguais. As somas SHA-256 do download e as comparações de integridade constam no registro da S004.

```sh
export EEL891_PYTHON="$HOME/.local/share/pipx/venvs/marker-pdf/bin/python"
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1

for trabalho in 1 2; do
  "$EEL891_PYTHON" -B scripts/eda.py "$trabalho"
  "$EEL891_PYTHON" -B scripts/baselines.py "$trabalho" --congelar
  "$EEL891_PYTHON" -B scripts/baselines.py "$trabalho"
done
```

`--congelar` cria o plano uma vez e verifica a reprodução quando o arquivo já existe. O comando de avaliação lê o plano salvo, confere o hash do CSV de treino, a cobertura e a ausência de grupos compartilhados entre ajuste e validação. Os CSVs OOF usam posições de linha com base zero, folds de 1 a 5 e previsões exclusivamente sobre o treino.
