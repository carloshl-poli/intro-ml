"""Recompõe OOF de imóveis conforme a disponibilidade de chave censitária."""

import csv
import json
from pathlib import Path

import numpy as np

from baselines import environment, rmspe, write_json
from dados import TRAIN, competition, read_csv, sha256
from s006 import original_oof


def compare(target, reference, enriched, use_original):
    routed = np.where(use_original, reference, enriched)
    return {
        "rmspe_referência": rmspe(target, reference),
        "rmspe_enriquecida": rmspe(target, enriched),
        "rmspe_recombinada": rmspe(target, routed),
    }


def run():
    comp = competition(2)
    train_path = comp / "data" / TRAIN
    previous = comp / "results" / "s008"
    historical = comp / "results" / "baselines"
    crosswalk = comp / "results" / "s007" / "correspondencia-censo-2022.csv"
    pilot = json.loads((previous / "metricas.json").read_text())
    recorded = {
        train_path: pilot["treino_sha256"],
        crosswalk: pilot["crosswalk_sha256"],
        historical / "particoes.json": pilot["partições_principais_sha256"],
        previous / "particoes-por-codigo-ibge.json": pilot["partições_auxiliares_sha256"],
    }
    if any(sha256(path) != expected for path, expected in recorded.items()):
        raise ValueError("Dados, mapeamento ou partições divergiram da S008.")
    rows = read_csv(train_path)
    target = np.asarray([float(r["preco"]) for r in rows])
    links = read_csv(crosswalk)
    codes = {r["rótulo"]: r["CD_BAIRRO"] for r in links}
    if len(codes) != len(links):
        raise ValueError("Rótulo duplicado no mapeamento.")
    use_original = np.asarray([not codes[row["bairro"]] for row in rows])
    minimum = target == 750
    if not use_original.any() or minimum.sum() != 1 or use_original[minimum].any():
        raise ValueError("A cobertura ou o caso extremo divergiram do protocolo.")
    if int((~use_original).sum()) != pilot["cobertura"]["treino_com_chave"]:
        raise ValueError("Cobertura divergente da S008.")
    out = comp / "results" / "s009"
    out.mkdir(parents=True, exist_ok=True)
    results = {}
    input_hashes = {}
    for exp, panel, plan_path, reference_dir, ref_name, enriched_name in (
        ("C2-E012", "principais", historical / "particoes.json", historical, "C2-E002", "C2-E005"),
        ("C2-E013", "auxiliares", previous / "particoes-por-codigo-ibge.json", previous, "C2-E008", "C2-E011"),
    ):
        folds = json.loads(plan_path.read_text())["validação"]
        reference, fold_ids = original_oof(reference_dir, ref_name, folds, len(rows))
        enriched, _ = original_oof(previous, enriched_name, folds, len(rows))
        for folder, name in ((reference_dir, ref_name), (previous, enriched_name)):
            input_hashes[name] = sha256(folder / f"{name}-oof.csv")
        if not np.isclose(rmspe(target, enriched), pilot[panel][enriched_name]["oof"], rtol=0, atol=1e-12):
            raise ValueError(f"OOF divergente da S008: {enriched_name}")
        joined = np.where(use_original, reference, enriched)
        with (out / f"{exp}-oof.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("posição_zero_based", "fold", "previsão_oof", "origem"))
            writer.writerows(
                (i, fold, pred, ref_name if fallback else enriched_name)
                for i, (fold, pred, fallback) in enumerate(zip(fold_ids, joined, use_original, strict=True))
            )
        by_fold = []
        for i, valid in enumerate(folds, 1):
            by_fold.append({
                "fold": i, "n_validação": len(valid), "n_sem_chave": int(use_original[valid].sum()),
                **compare(target[valid], reference[valid], enriched[valid], use_original[valid]),
            })
        ordinary = ~minimum
        result = {
            "painel": panel, "baseline": ref_name, "enriquecido": enriched_name,
            "partições_sha256": sha256(plan_path), "folds": by_fold,
            "oof": compare(target, reference, enriched, use_original),
            "sem_chave": {
                "n": int(use_original.sum()),
                **compare(target[use_original], reference[use_original], enriched[use_original], use_original[use_original]),
            },
            "sem_750_apenas_diagnóstico": compare(target[ordinary], reference[ordinary], enriched[ordinary], use_original[ordinary]),
        }
        results[exp] = result
        print(f"{exp}: {result['oof']}; sem chave: {result['sem_chave']}", flush=True)
    write_json(out / "metricas.json", {
        "ambiente": environment(), "treino_sha256": sha256(train_path),
        "crosswalk_sha256": sha256(crosswalk), "oof_entrada_sha256": input_hashes,
        "código_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                          ("retorno_baseline_s009.py", "baselines.py", "dados.py", "s006.py")},
        "experimentos": results,
    })


if __name__ == "__main__":
    run()
