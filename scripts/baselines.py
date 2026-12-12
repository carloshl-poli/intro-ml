"""Congelar partições e avaliar duas referências por competição, só no treino."""

import argparse
import csv
import json
import platform
import time
from pathlib import Path

import numpy as np
import scipy
import sklearn
from sklearn.base import clone
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import accuracy_score
from sklearn.model_selection import GroupKFold, StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from dados import GEO, IDS, INDICATORS, NUMERIC, TARGETS, TRAIN, competition, missing, read_csv, sha256, validation_groups

SEED = 20261211
FOLDS = 5
CREDIT_EXCLUDED = {
    *GEO[1], "sexo", "idade", "nacionalidade", "estado_civil", "profissao_companheiro",
    "grau_instrucao_companheiro", "grau_instrucao", "possui_telefone_celular",
    "qtde_contas_bancarias_especiais",
}


def rmspe(real, predicted):
    real, predicted = np.asarray(real, dtype=float), np.asarray(predicted, dtype=float)
    if real.shape != predicted.shape or not real.size:
        raise ValueError("RMSPE requer vetores compatíveis e não vazios.")
    if not np.isfinite(real).all() or not np.isfinite(predicted).all() or (real == 0).any():
        raise ValueError("RMSPE requer valores finitos e preços reais diferentes de zero.")
    return float(np.sqrt(np.mean(np.square((predicted - real) / real))))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def environment():
    return {
        "python": platform.python_version(), "numpy": np.__version__,
        "scipy": scipy.__version__, "scikit-learn": sklearn.__version__,
    }


def freeze(number, target, groups, digest, destination):
    splitter = (
        StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
        if number == 1 else GroupKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    )
    indices = np.arange(len(target))
    folds = [
        validate.tolist() for _, validate in splitter.split(indices, target, groups=groups)
    ]
    document = {
        "treino_sha256": digest, "n_linhas": len(target), "base_dos_índices": 0,
        "splitter": type(splitter).__name__, "semente": SEED, "ambiente": environment(),
        "validação": folds,
    }
    if destination.exists():
        if json.loads(destination.read_text()) != document:
            raise ValueError("Partições congeladas divergentes. Preservado o arquivo existente.")
    else:
        write_json(destination, document)
    print(f"Trabalho {number}: folds congelados: {[len(fold) for fold in folds]}.", flush=True)


def load_folds(path, groups, digest):
    document = json.loads(path.read_text())
    folds = [np.asarray(part, dtype=int) for part in document["validação"]]
    n = len(groups)
    if document["treino_sha256"] != digest or document["n_linhas"] != n:
        raise ValueError("Os dados não correspondem às partições congeladas.")
    if len(folds) != FOLDS or sorted(np.concatenate(folds).tolist()) != list(range(n)):
        raise ValueError("As partições não cobrem o treino uma vez.")
    indices = np.arange(n)
    for valid in folds:
        train = np.setdiff1d(indices, valid)
        if np.intersect1d(groups[train], groups[valid]).size:
            raise ValueError("Um grupo atravessa treino e validação.")
        yield train, valid


def design(number, rows):
    excluded = CREDIT_EXCLUDED if number == 1 else {"diferenciais"}
    features = [c for c in rows[0] if c not in {IDS[number], TARGETS[number], *excluded}]
    numeric_names = set(NUMERIC[number])
    if number == 2:
        numeric_names.update(INDICATORS[2])
    numerical = [i for i, name in enumerate(features) if name in numeric_names]
    categorical = [i for i, name in enumerate(features) if name not in numeric_names]
    matrix = np.empty((len(rows), len(features)), dtype=object)
    for index, row in enumerate(rows):
        for col, name in enumerate(features):
            value = row[name].strip()
            matrix[index, col] = np.nan if missing(name, value) else (
                float(value) if name in numeric_names else value
            )
    prep = ColumnTransformer([
        ("números", Pipeline([
            ("imputar", SimpleImputer(strategy="median")), ("escala", StandardScaler()),
        ]), numerical),
        ("categorias", Pipeline([
            ("imputar", SimpleImputer(strategy="constant", fill_value="__AUSENTE__")),
            ("codificar", OneHotEncoder(handle_unknown="ignore")),
        ]), categorical),
    ])
    return matrix, features, prep


def evaluate(number, model, matrix, target, folds, weighted_dummy):
    score = accuracy_score if number == 1 else rmspe
    oof = np.empty(len(target))
    fold_ids = np.empty(len(target), dtype=int)
    by_fold = []
    for i, (train, valid) in enumerate(folds, start=1):
        estimator = clone(model)
        start = time.perf_counter()
        weights = {}
        if weighted_dummy:
            y = target[train]
            weights["sample_weight"] = np.square(y.min() / y)
        estimator.fit(matrix[train], target[train], **weights)
        predicted = estimator.predict(matrix[valid])
        oof[valid] = predicted
        fold_ids[valid] = i
        record = {
            "fold": i, "n_treino": len(train), "n_validação": len(valid),
            "métrica": float(score(target[valid], predicted)),
            "tempo_segundos": time.perf_counter() - start,
        }
        if number == 1:
            record["prevalência_validação"] = float(target[valid].mean())
        else:
            errors = np.square((predicted - target[valid]) / target[valid])
            record["menor_preço_real"] = float(target[valid].min())
            record["fração_do_maior_erro_quadrático_relativo"] = float(errors.max() / errors.sum()) if errors.sum() else 0.
        by_fold.append(record)
    scores = [record["métrica"] for record in by_fold]
    return oof, fold_ids, {
        "folds": by_fold, "média": float(np.mean(scores)), "dp_amostral": float(np.std(scores, ddof=1)),
        "oof": float(score(target, oof)), "tempo_segundos": sum(row["tempo_segundos"] for row in by_fold),
    }


def run(number, freeze_only):
    base = competition(number)
    train_path = base / "data" / TRAIN
    rows = read_csv(train_path)
    digest = sha256(train_path)
    target = np.asarray([float(r[TARGETS[number]]) for r in rows])
    if not np.isfinite(target).all() or (
        number == 1 and set(target) != {0, 1}
    ) or (number == 2 and (target <= 0).any()):
        raise ValueError("Alvo fora do domínio desta etapa. Verificar os dados antes de treinar.")
    if number == 1:
        target = target.astype(int)
    groups = np.asarray(validation_groups(number, rows))
    out = base / "results" / "baselines"
    out.mkdir(parents=True, exist_ok=True)
    folds_path = out / "particoes.json"
    if freeze_only:
        freeze(number, target, groups, digest, folds_path)
        return
    folds = list(load_folds(folds_path, groups, digest))
    matrix, features, prep = design(number, rows)
    if number == 1:
        metric = "Accuracy"
        configurations = [
            ("C1-E001", "DummyClassifier(strategy=most_frequent)", DummyClassifier(strategy="most_frequent"), False),
            ("C1-E002", "LogisticRegression(C=1, solver=lbfgs, max_iter=1000)",
             Pipeline([("preparo", prep), ("modelo", LogisticRegression(C=1., solver="lbfgs", max_iter=1000))]), False),
        ]
    else:
        metric = "RMSPE"
        configurations = [
            ("C2-E001", "DummyRegressor(strategy=mean, peso proporcional a 1/preco²)",
             DummyRegressor(strategy="mean"), True),
            ("C2-E002", "Ridge(alpha=1, solver=lsqr) no log do preço",
             TransformedTargetRegressor(
                 regressor=Pipeline([("preparo", prep), ("modelo", Ridge(alpha=1., solver="lsqr"))]),
                 func=np.log, inverse_func=np.exp,
             ), False),
        ]
    results = {}
    for identifier, label, model, weights in configurations:
        predictions, fold_ids, result = evaluate(number, model, matrix, target, folds, weights)
        with (out / f"{identifier}-oof.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("posição_zero_based", "fold", "previsão_oof"))
            writer.writerows(zip(range(len(rows)), fold_ids.tolist(), predictions.tolist(), strict=True))
        results[identifier] = {"modelo": label, **result}
        print(f"{identifier}: {metric} {result['oof']:.6f} OOF; média {result['média']:.6f}; "
              f"DP {result['dp_amostral']:.6f}; {result['tempo_segundos']:.2f} s.", flush=True)
    write_json(out / "metricas.json", {
        "métrica": metric, "ambiente": environment(), "treino_sha256": digest, "partições_sha256": sha256(folds_path),
        "código_sha256": {path.name: sha256(path) for path in (Path(__file__), Path(__file__).with_name("dados.py"))},
        "atributos_modelo_convencional": features, "experimentos": results,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("competicao", type=int, choices=(1, 2))
    parser.add_argument("--congelar", action="store_true", help="Grava apenas as partições, sem ajustar modelos.")
    arguments = parser.parse_args()
    run(arguments.competicao, arguments.congelar)
