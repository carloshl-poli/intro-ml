"""Reproduz as análises da S006, preservando os artefatos da S004."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline

from baselines import FOLDS, design, environment, evaluate, load_folds, rmspe, write_json
from dados import TARGETS, TRAIN, UF, competition, normal, read_csv, sha256, validation_groups


def original_oof(base, name, folds, n):
    rows = read_csv(base / f"{name}-oof.csv")
    expected = np.zeros(n, dtype=int)
    for fold, indices in enumerate(folds, 1):
        expected[indices] = fold
    if [int(row["posição_zero_based"]) for row in rows] != list(range(n)):
        raise ValueError(f"OOF com posições inválidas: {name}")
    if [int(row["fold"]) for row in rows] != expected.tolist():
        raise ValueError(f"OOF não corresponde às partições: {name}")
    return np.asarray([float(row["previsão_oof"]) for row in rows]), expected


def audit_price(base, out, rows, target, source):
    matches = np.flatnonzero(target == 750)
    if matches.size != 1:
        raise ValueError("Esperava uma única observação com preço 750.")
    position = int(matches[0])
    valid = np.arange(len(rows)) != position
    subject = rows[position]
    area = float(subject["area_util"])
    matched = np.asarray([
        normal(row["bairro"]) == normal(subject["bairro"])
        and row["tipo"] == subject["tipo"]
        and abs(float(row["area_util"]) - area) <= area * .10
        and i != position
        for i, row in enumerate(rows)
    ])
    if not matched.any():
        raise ValueError("Critério de comparação não encontrou registros.")
    folds = json.loads(source.read_text())["validação"]
    models = {}
    for name in ("C2-E001", "C2-E002"):
        prediction, fold_ids = original_oof(base, name, folds, len(rows))
        fold = fold_ids == fold_ids[position]
        squared = ((prediction - target) / target) ** 2
        models[name] = {
            "fold_preço_750": int(fold_ids[position]), "previsão_preço_750": float(prediction[position]),
            "rmspe_oof_oficial": rmspe(target, prediction), "rmspe_oof_apenas_diagnóstico": rmspe(target[valid], prediction[valid]),
            "rmspe_fold_oficial": rmspe(target[fold], prediction[fold]), "rmspe_fold_apenas_diagnóstico": rmspe(target[fold & valid], prediction[fold & valid]),
            "fração_sq_oof_preço_750": float(squared[position] / squared.sum()),
            "fração_sq_fold_preço_750": float(squared[position] / squared[fold].sum()),
        }
    report = {
        "casos_preço_750": int(matches.size), "segundo_menor_preço": float(np.min(target[valid])),
        "comparáveis": {"regra": "Mesmo rótulo normalizado, tipo e área útil dentro de ±10%, outros registros de treino",
                        "n": int(matched.sum()), "mediana": float(np.median(target[matched]))},
        "experimentos_s004": models, "partições_originais_sha256": sha256(source),
    }
    write_json(out / "auditoria-preco-750.json", report)
    print("Preço 750: influência calculada a partir das previsões OOF da S004.")


def save_result(out, name, prediction, fold_ids, result):
    with (out / f"{name}-oof.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("posição_zero_based", "fold", "previsão_oof"))
        writer.writerows(zip(range(len(prediction)), fold_ids.tolist(), prediction.tolist(), strict=True))
    print(f"{name}: OOF={result['oof']:.8f} média={result['média']:.8f} DP={result['dp_amostral']:.8f} tempo={result['tempo_segundos']:.3f}s")


def properties(base, out, rows, target, digest, source):
    if not np.isfinite(target).all() or (target <= 0).any():
        raise ValueError("Preço inválido para RMSPE ou log.")
    audit_price(base, out, rows, target, source)
    groups = np.asarray([normal(row["bairro"]) for row in rows])
    matrix, features, prep = design(2, rows)
    # Sem embaralhar, o GroupKFold 1.8 prioriza grupos maiores para distribuir o volume.
    folds = list(GroupKFold(n_splits=FOLDS).split(matrix, groups=groups))
    path = out / "particoes-por-bairro.json"
    write_json(path, {
        "treino_sha256": digest, "n_linhas": len(rows), "base_dos_índices": 0,
        "splitter": "GroupKFold", "shuffle": False, "n_splits": FOLDS,
        "agrupador": "bairro normalizado com dados.normal, sem aplicar a tabela de correspondência",
        "validação": [valid.tolist() for _, valid in folds],
    })
    folds = list(load_folds(path, groups, digest))
    report = {"atributos": features, "partições_sha256": sha256(path), "experimentos": {}}
    for name, model, weighted in (
        ("C2-E003", DummyRegressor(strategy="mean"), True),
        ("C2-E004", TransformedTargetRegressor(
            regressor=Pipeline([("preparo", prep), ("modelo", Ridge(alpha=1., solver="lsqr"))]),
            func=np.log, inverse_func=np.exp,
        ), False),
    ):
        predictions, fold_ids, result = evaluate(2, model, matrix, target, folds, weighted)
        for entry, (_, val) in zip(result["folds"], folds, strict=True):
            entry["n_bairros_validação"] = len(set(groups[val]))
        invalid = target == 750
        result["rmspe_oof_sem_caso_750_apenas_diagnóstico"] = rmspe(target[~invalid], predictions[~invalid])
        save_result(out, name, predictions, fold_ids, result)
        report["experimentos"][name] = result
    return report


def credit(base, out, rows, raw, digest, source):
    if set(raw) != {0, 1}:
        raise ValueError("Rótulos inválidos de crédito.")
    target = raw.astype(int)
    # Mesma chave do C1-E002, definida pela assinatura original.
    groups = np.asarray(validation_groups(1, rows))
    folds = list(load_folds(source, groups, digest))
    matrix, features, prep = design(1, rows)
    states = np.asarray([row["estado_onde_reside"].strip() for row in rows], dtype=object)
    if not set(states) <= UF:
        raise ValueError("UF residencial fora do domínio de S004.")
    columns = [
        (name, transformer, [*positions, len(features)] if name == "categorias" else positions)
        for name, transformer, positions in prep.transformers
    ]
    prep.set_params(transformers=columns)
    model = Pipeline([("preparo", prep), ("modelo", LogisticRegression(C=1., solver="lbfgs", max_iter=1000))])
    original, _ = original_oof(base, "C1-E002", [val.tolist() for _, val in folds], len(rows))
    predictions, fold_ids, result = evaluate(1, model, np.column_stack((matrix, states)), target, folds, False)
    old_ok, new_ok = original == target, predictions == target
    for entry, (_, val) in zip(result["folds"], folds, strict=True):
        entry["acurácia_original"] = float(old_ok[val].mean())
        entry["delta_acurácia"] = entry["métrica"] - entry["acurácia_original"]
    result["acurácia_original_oof"] = float(old_ok.mean())
    result["delta_acurácia_oof"] = float(new_ok.mean() - old_ok.mean())
    result["erros_corrigidos"] = int(np.count_nonzero(new_ok & ~old_ok))
    result["novos_erros"] = int(np.count_nonzero(old_ok & ~new_ok))
    save_result(out, "C1-E003", predictions, fold_ids, result)
    with (out / "erros-por-uf.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("uf", "n", "erros_original", "erros_com_uf", "delta_acurácia", "discordâncias"))
        for state, count in sorted(Counter(states).items()):
            if count < 100:
                continue
            mask = states == state
            writer.writerow((state, count, int((~old_ok[mask]).sum()), int((~new_ok[mask]).sum()),
                             float(new_ok[mask].mean() - old_ok[mask].mean()), int((old_ok[mask] != new_ok[mask]).sum())))
    return {"atributos": [*features, "estado_onde_reside"], "experimentos": {"C1-E003": result}}


def run(number):
    comp = competition(number)
    path = comp / "data" / TRAIN
    base = comp / "results" / "baselines"
    out = comp / "results" / "s006"
    out.mkdir(parents=True, exist_ok=True)
    source = base / "particoes.json"
    digest = sha256(path)
    rows = read_csv(path)
    target = np.asarray([float(row[TARGETS[number]]) for row in rows])
    provenance = {
        "ambiente": environment(), "treino_sha256": digest,
        "partições_originais_sha256": sha256(source),
        "código_sha256": {name: sha256(Path(__file__).with_name(name))
                          for name in ("s006.py", "baselines.py", "dados.py")},
    }
    historical = json.loads((base / "metricas.json").read_text())
    if historical["treino_sha256"] != digest or historical["partições_sha256"] != provenance["partições_originais_sha256"]:
        raise ValueError("Os dados e folds não correspondem aos resultados arquivados.")
    runner = credit if number == 1 else properties
    write_json(out / "metricas.json", {**provenance, **runner(base, out, rows, target, digest, source)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("competicao", type=int, choices=(1, 2))
    run(parser.parse_args().competicao)
