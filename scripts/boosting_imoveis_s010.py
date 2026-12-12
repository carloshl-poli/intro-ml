"""Compara uma configuração de boosting em log a referências OOF congeladas."""

import json
from pathlib import Path

import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import Pipeline

from baselines import SEED, design, environment, evaluate, load_folds, rmspe, write_json
from dados import TRAIN, competition, read_csv, sha256, validation_groups
from piloto_censo_s008 import diagnostics, group_keys
from s006 import original_oof, save_result


PARAMETERS = {
    "learning_rate": 0.05, "max_iter": 150, "max_leaf_nodes": 15,
    "min_samples_leaf": 20, "l2_regularization": 1., "early_stopping": False,
    "random_state": SEED,
}


def run():
    competition_dir = competition(2)
    train_path = competition_dir / "data" / TRAIN
    historical = competition_dir / "results" / "baselines"
    pilot = competition_dir / "results" / "s008"
    out = competition_dir / "results" / "s010"
    out.mkdir(parents=True, exist_ok=True)
    crosswalk = competition_dir / "results/s007/correspondencia-censo-2022.csv"
    recorded = json.loads((pilot / "metricas.json").read_text())
    digest = sha256(train_path)
    if digest != recorded["treino_sha256"] or sha256(crosswalk) != recorded["crosswalk_sha256"]:
        raise ValueError("Os dados deixam de corresponder à S008.")
    rows = read_csv(train_path)
    y = np.asarray([float(r["preco"]) for r in rows])
    if not np.isfinite(y).all() or (y <= 0).any():
        raise ValueError("Os preços precisam ser positivos e finitos.")
    links = read_csv(crosswalk)
    lookup = {r["rótulo"]: r["CD_BAIRRO"] for r in links}
    if len(lookup) != len(links):
        raise ValueError("Rótulo de bairro repetido no crosswalk.")
    codes = np.asarray([lookup[r["bairro"]] for r in rows])

    matrix, features, prep = design(2, rows)
    model = TransformedTargetRegressor(
        regressor=Pipeline([
            ("preparo", prep.set_params(sparse_threshold=0.0)),
            ("modelo", HistGradientBoostingRegressor(**PARAMETERS)),
        ]),
        func=np.log, inverse_func=np.exp,
    )
    panels = (
        ("C2-E014", "principais", historical / "particoes.json", historical, "C2-E002",
         recorded["referência_principal"], recorded["partições_principais_sha256"],
         np.asarray(validation_groups(2, rows))),
        ("C2-E015", "auxiliares", pilot / "particoes-por-codigo-ibge.json", pilot, "C2-E008",
         recorded["auxiliares"]["C2-E008"]["oof"], recorded["partições_auxiliares_sha256"],
         group_keys(rows, codes)),
    )
    results = {}
    for exp, panel, plan, ref_dir, ref_name, ref_oof, plan_hash, groups in panels:
        if sha256(plan) != plan_hash:
            raise ValueError(f"Plano divergente: {plan}")
        folds = list(load_folds(plan, groups, digest))
        reference, _ = original_oof(ref_dir, ref_name, [val.tolist() for _, val in folds], len(y))
        if not np.isclose(rmspe(y, reference), ref_oof, rtol=0, atol=1e-12):
            raise ValueError(f"Previsões de referência inconsistentes: {ref_name}")
        predictions, ids, score = evaluate(2, model, matrix, y, folds, False)
        details = diagnostics(y, predictions, folds, codes, reference)
        results[exp] = {
            "painel": panel, "referência": ref_name, "rmspe_referência": ref_oof,
            "referência_oof_sha256": sha256(ref_dir / f"{ref_name}-oof.csv"),
            "partições_sha256": plan_hash, **score, **details,
        }
        save_result(out, exp, predictions, ids, results[exp])
    script = Path(__file__)
    write_json(out / "metricas.json", {
        "ambiente": environment(), "treino_sha256": digest, "crosswalk_sha256": sha256(crosswalk),
        "código_sha256": {name: sha256(script.with_name(name)) for name in
                          (script.name, "dados.py", "baselines.py", "s006.py", "piloto_censo_s008.py")},
        "parâmetros": PARAMETERS, "atributos": features, "experimentos": results,
    })


if __name__ == "__main__":
    run()
