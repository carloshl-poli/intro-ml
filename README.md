# EEL891 · Trabalhos de Introdução ao Aprendizado de Máquina

- [Trabalho 1 · Crédito](competicao-1/README.md)
- [Trabalho 2 · Imóveis](competicao-2/README.md)
- [Sessão S004 · EDA, geografia e baselines](registros/sessoes/2026-12-11-S004.md)
- [Sessão S005 · Ambiente, reprodução e transição operacional](registros/sessoes/2026-12-11-S005.md)

## Ambiente local

Os dois trabalhos usam o mesmo `.venv` com **Python 3.12.3**, **NumPy 2.4.4**, **SciPy 1.17.1** e **scikit-learn 1.8.0**. O [requirements.lock](requirements.lock) fixa também as dependências transitivas que foram instaladas. O pip é provisionado na criação do ambiente.

Na raiz do projeto, confirme a versão antes de criar o ambiente. Se `.venv` já existir, confira suas versões e dependências.

```sh
python3.12 --version
if [ ! -e .venv ]; then
  python3.12 -m venv .venv
fi
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip check
```

A EDA usa **Gnuplot** para gerar gráficos SVG. É uma dependência externa, disponível no `PATH` durante essa etapa. A versão da execução original foi 6.0 patchlevel 0. As baselines usam apenas o ambiente Python.

## Reprodução da primeira etapa

Os originais ficam em `data/` de cada trabalho. As competições usam nomes de arquivo iguais. As somas SHA-256 do download e as comparações de integridade constam no registro da S004.

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1

for trabalho in 1 2; do
  .venv/bin/python -B scripts/eda.py "$trabalho"
  .venv/bin/python -B scripts/baselines.py "$trabalho" --congelar
  .venv/bin/python -B scripts/baselines.py "$trabalho"
done
```

`--congelar` cria o plano uma vez e verifica a reprodução quando o arquivo já existe. O comando de avaliação lê o plano salvo, confere o hash do CSV de treino, a cobertura e a ausência de grupos compartilhados entre ajuste e validação. Os CSVs OOF usam posições de linha com base zero, folds de 1 a 5 e previsões exclusivamente sobre o treino.
