"""Avalia o texto de amenidades nos dois planos arquivados de imóveis."""

import json
from pathlib import Path

import numpy as np
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline

from baselines import design, environment, evaluate, load_folds, rmspe, write_json
from dados import INDICATORS, TRAIN, competition, missing, read_csv, sha256, validation_groups
from piloto_censo_s008 import diagnostics, group_keys
from s006 import original_oof, save_result


TEXT = "diferenciais"
TFIDF = {
    "ngram_range": (1, 2), "min_df": 5, "lowercase": True,
    "strip_accents": "unicode", "norm": "l2", "sublinear_tf": True,
}
RIDGE = {"alpha": 1., "solver": "lsqr"}


def text_model(prep, features, keep_indicators):
    transformers = [
        (name, transform, [col for col in columns if keep_indicators or features[col] not in INDICATORS[2]])
        for name, transform, columns in prep.transformers
    ]
    # A seleção escalar fornece ao vetorizador uma sequência de documentos.
    transformers.append(("texto", TfidfVectorizer(**TFIDF), len(features)))
    return TransformedTargetRegressor(
        regressor=Pipeline([
            ("preparo", ColumnTransformer(transformers)),
            ("modelo", Ridge(**RIDGE)),
        ]),
        func=np.log, inverse_func=np.exp,
    )


def run():
    base = competition(2)
    historical = base / "results/baselines"
    pilot = base / "results/s008"
    out = base / "results/s011"
    train_path = base / "data" / TRAIN
    crosswalk = base / "results/s007/correspondencia-censo-2022.csv"
    baseline = json.loads((historical / "metricas.json").read_text())
    recorded = json.loads((pilot / "metricas.json").read_text())
    digest = sha256(train_path)
    crosswalk_digest = sha256(crosswalk)
    if not (digest == baseline["treino_sha256"] == recorded["treino_sha256"]
            and crosswalk_digest == recorded["crosswalk_sha256"]):
        raise ValueError("Treino ou correspondência geográfica diverge do arquivo histórico.")

    rows = read_csv(train_path)
    y = np.asarray([float(row["preco"]) for row in rows])
    if not np.isfinite(y).all() or (y <= 0).any():
        raise ValueError("Os preços precisam ser positivos e finitos.")
    links = read_csv(crosswalk)
    lookup = {row["rótulo"]: row["CD_BAIRRO"] for row in links}
    if len(lookup) != len(links):
        raise ValueError("Rótulo de bairro repetido na correspondência geográfica.")
    codes = np.asarray([lookup[row["bairro"]] for row in rows])
    tabular, features, prep = design(2, rows)
    documents = [row[TEXT].strip() for row in rows]
    documents = np.asarray(["" if missing(TEXT, value) else value for value in documents], dtype=object)
    matrix = np.column_stack((tabular, documents))

    plans = {
        "principais": (historical, "particoes.json", baseline["partições_sha256"], "C2-E002",
                       recorded["referência_principal"], validation_groups(2, rows), ("C2-E016", "C2-E017")),
        "auxiliares": (pilot, "particoes-por-codigo-ibge.json", recorded["partições_auxiliares_sha256"],
                       "C2-E008", recorded["auxiliares"]["C2-E008"]["oof"],
                       group_keys(rows, codes), ("C2-E018", "C2-E019")),
    }
    out.mkdir(parents=True, exist_ok=True)
    results = {}
    for panel, (folder, filename, plan_hash, ref_name, ref_oof, groups, identifiers) in plans.items():
        plan = folder / filename
        if sha256(plan) != plan_hash:
            raise ValueError(f"Partições divergentes: {plan}")
        folds = list(load_folds(plan, np.asarray(groups), digest))
        reference, fold_ids = original_oof(folder, ref_name, [val.tolist() for _, val in folds], len(y))
        if not np.isclose(rmspe(y, reference), ref_oof, rtol=0, atol=1e-12):
            raise ValueError(f"Previsões de referência inconsistentes: {ref_name}")
        for exp, keep_indicators in zip(identifiers, (False, True), strict=True):
            model = text_model(prep, features, keep_indicators)
            prediction, ids, scores = evaluate(2, model, matrix, y, folds, False)
            if not np.array_equal(ids, fold_ids) or not np.isfinite(prediction).all() or (prediction <= 0).any():
                raise ValueError(f"Previsões OOF inválidas: {exp}")
            results[exp] = {
                "painel": panel, "com_indicadores": keep_indicators,
                "atributos_entrada": [f for f in features if keep_indicators or f not in INDICATORS[2]] + [TEXT],
                "referência": ref_name, "rmspe_referência": ref_oof,
                "referência_oof_sha256": sha256(folder / f"{ref_name}-oof.csv"),
                "partições_sha256": plan_hash, **scores, **diagnostics(y, prediction, folds, codes, reference),
            }
            save_result(out, exp, prediction, ids, results[exp])

    script = Path(__file__)
    write_json(out / "metricas.json", {
        "ambiente": environment(), "treino_sha256": digest, "crosswalk_sha256": crosswalk_digest,
        "código_sha256": {name: sha256(script.with_name(name)) for name in
                          (script.name, "dados.py", "baselines.py", "s006.py", "piloto_censo_s008.py")},
        "parâmetros_tfidf": TFIDF, "parâmetros_ridge": RIDGE,
        "n_textos_vazios": int((documents == "").sum()), "experimentos": results,
    })


if __name__ == "__main__":
    run()
