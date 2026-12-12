"""Avalia blocos do Censo no Ridge da S004 com validação local pareada."""

import csv
import json
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline

from auditoria_censo_s007 import (
    Bairro, ENTORNO_DIC, RAW, RENDA_DIC, read_aggregate, specifications,
    value, xlsx_dictionary,
)
from baselines import FOLDS, design, environment, evaluate, load_folds, rmspe, write_json
from dados import TEST, TRAIN, competition, normal, read_csv, sha256, validation_groups
from s006 import original_oof, save_result


RENDA = ("V06006",)
INFRA = ("prop_calcada", "prop_arborizacao", "prop_ponto_onibus_ou_van")
BLOCKS = {
    "renda": RENDA,
    "infraestrutura": INFRA,
    "renda_e_infraestrutura": RENDA + INFRA,
}


def census_lookup(path):
    accepted = {}
    for row in read_csv(path):
        label = row["rótulo"]
        if label in accepted:
            raise ValueError(f"Rótulo duplicado no crosswalk: {label}")
        accepted[label] = (
            Bairro(row["CD_MUN"], row["município"], row["CD_BAIRRO"], row["bairro_IBGE"])
            if row["CD_BAIRRO"] else None
        )
    wanted = {geo.codigo: geo for geo in accepted.values() if geo is not None}
    with ZipFile(RAW / ENTORNO_DIC) as book:
        infra_dict = xlsx_dictionary(book.read("dicionario_entorno_domicilios.xlsx"))
    income_dict = xlsx_dictionary((RAW / RENDA_DIC).read_bytes())
    income = read_aggregate("renda.zip", wanted, income_dict)
    infrastructure = read_aggregate("entorno-domicilios.zip", wanted, infra_dict)
    definitions = {
        variable.code: (source, variable)
        for family, universe, dictionary, source in (
            ("renda", "responsáveis", income_dict, income),
            ("domicílios", "domicílios particulares permanentes ocupados", infra_dict, infrastructure),
        )
        for variable in specifications(family, universe, dictionary)
        if variable.code in RENDA + INFRA
    }
    lookup = {}
    for code, geo in sorted(wanted.items()):
        lookup[code] = {}
        for feature in RENDA + INFRA:
            source, variable = definitions[feature]
            status, result = value(source, geo, variable)
            if status != "disponível":
                raise ValueError(f"Cobertura divergente da S007: {code} {feature} {status}")
            lookup[code][feature] = result
    return accepted, lookup


def join_codes(rows, accepted, lookup):
    codes = []
    for row in rows:
        geo = accepted[row["bairro"]]
        code = geo.codigo if geo else ""
        if code and code not in lookup:
            raise ValueError(f"Código sem valor no bloco censitário: {code}")
        codes.append(code)
    return np.asarray(codes)


def group_keys(rows, codes):
    return np.asarray([
        f"IBGE:{code}" if code else f"pendente:{normal(row['bairro'])}"
        for row, code in zip(rows, codes, strict=True)
    ])


def freeze_grouped(path, groups, digest):
    folds = [
        val.tolist() for _, val in GroupKFold(n_splits=FOLDS).split(np.arange(len(groups)), groups=groups)
    ]
    content = {
        "treino_sha256": digest, "n_linhas": len(groups), "base_dos_índices": 0,
        "splitter": "GroupKFold", "shuffle": False, "n_splits": FOLDS,
        "agrupador": "CD_BAIRRO para validados; rótulo normalizado para pendentes",
        "validação": folds,
    }
    if path.exists():
        if json.loads(path.read_text()) != content:
            raise ValueError("A partição auxiliar existente diverge. Arquivo preservado.")
    else:
        write_json(path, content)


def ridge_design(rows, codes, lookup, extras):
    matrix, columns, prep = design(2, rows)
    if extras:
        block = np.asarray([
            [lookup[code][name] if code else np.nan for name in extras]
            for code in codes
        ])
        positions = range(len(columns), len(columns) + len(extras))
        prep.set_params(transformers=[
            (name, trans, [*indices, *positions] if name == "números" else indices)
            for name, trans, indices in prep.transformers
        ])
        matrix = np.column_stack((matrix, block))
    model = TransformedTargetRegressor(
        regressor=Pipeline([("preparo", prep), ("modelo", Ridge(alpha=1., solver="lsqr"))]),
        func=np.log, inverse_func=np.exp,
    )
    return matrix, [*columns, *extras], model


def diagnostics(target, prediction, folds, codes, reference):
    ordinary = target != 750
    if int((~ordinary).sum()) != 1:
        raise ValueError("Esperava um único preço 750 para o corte diagnóstico.")
    real_rmspe = rmspe(target, prediction)
    real_ref = rmspe(target, reference)
    details = {
        "delta_oof": real_rmspe - real_ref,
        "rmspe_sem_750_apenas_diagnóstico": rmspe(target[ordinary], prediction[ordinary]),
        "delta_sem_750_apenas_diagnóstico": (
            rmspe(target[ordinary], prediction[ordinary]) - rmspe(target[ordinary], reference[ordinary])
        ),
        "previsão_preço_750": float(prediction[~ordinary][0]),
        "contribuição_quadrática_preço_750": float(np.square((prediction[~ordinary] - 750) / 750)[0]),
        "por_cobertura": {},
    }
    for label, selected in (("com_chave", codes != ""), ("sem_chave", codes == "")):
        if selected.any():
            details["por_cobertura"][label] = {
                "n": int(selected.sum()), "rmspe": rmspe(target[selected], prediction[selected]),
                "rmspe_referência": rmspe(target[selected], reference[selected]),
            }
    details["delta_por_fold"] = [
        rmspe(target[val], prediction[val]) - rmspe(target[val], reference[val])
        for _, val in folds
    ]
    return details


def run_panel(out, rows, codes, lookup, target, folds, reference, configs):
    outputs = {}
    for identifier, variant in configs:
        matrix, columns, model = ridge_design(rows, codes, lookup, BLOCKS.get(variant, ()))
        pred, ids, metrics = evaluate(2, model, matrix, target, folds, False)
        if reference is None:
            reference = pred
        result = {
            "variante": variant, "atributos": columns, **metrics,
            **diagnostics(target, pred, folds, codes, reference),
        }
        save_result(out, identifier, pred, ids, result)
        outputs[identifier] = result
    return outputs


def main():
    comp = competition(2)
    old = comp / "results" / "baselines"
    audit = comp / "results" / "s007"
    out = comp / "results" / "s008"
    out.mkdir(parents=True, exist_ok=True)
    crosswalk = audit / "correspondencia-censo-2022.csv"
    source_summary = json.loads((audit / "resumo.json").read_text())
    for filename, digest in source_summary["origens_sha256"].items():
        if sha256(RAW / filename) != digest:
            raise ValueError(f"Arquivo externo mudou desde a S007: {filename}")
    for filename, digest in source_summary["dados_sha256"].items():
        if sha256(comp / "data" / filename) != digest:
            raise ValueError(f"Arquivo oficial mudou desde a S007: {filename}")
    accepted, lookup = census_lookup(crosswalk)
    attribute_rows = [
        {"CD_BAIRRO": code, **features} for code, features in sorted(lookup.items())
    ]
    with (out / "atributos-por-bairro.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=attribute_rows[0])
        writer.writeheader()
        writer.writerows(attribute_rows)

    raw_train = comp / "data" / TRAIN
    digest = sha256(raw_train)
    rows = read_csv(raw_train)
    codes = join_codes(rows, accepted, lookup)
    test_codes = join_codes(read_csv(comp / "data" / TEST), accepted, lookup)
    target = np.asarray([float(row["preco"]) for row in rows])
    if not np.isfinite(target).all() or (target <= 0).any():
        raise ValueError("O Ridge em log exige preços positivos e finitos.")
    originals = old / "particoes.json"
    if sha256(originals) != source_summary["partições_s004_sha256"]:
        raise ValueError("As partições originais divergiram da S007.")
    main_folds = list(load_folds(originals, np.asarray(validation_groups(2, rows)), digest))
    reference, _ = original_oof(old, "C2-E002", [val.tolist() for _, val in main_folds], len(target))
    archived = json.loads((old / "metricas.json").read_text())["experimentos"]["C2-E002"]
    if not np.isclose(rmspe(target, reference), archived["oof"], rtol=0, atol=1e-12):
        raise ValueError("O OOF original divergiu das métricas arquivadas.")

    # Aliases oficiais não podem entrar em folds de bairros diferentes.
    groups = group_keys(rows, codes)
    grouped_path = out / "particoes-por-codigo-ibge.json"
    freeze_grouped(grouped_path, groups, digest)
    geo_folds = list(load_folds(grouped_path, groups, digest))
    raw_groups = json.loads((comp / "results/s006/particoes-por-bairro.json").read_text())["validação"]
    seen = defaultdict(set)
    for fold, valid in enumerate(raw_groups, 1):
        for position in valid:
            if codes[position]:
                seen[codes[position]].add(fold)
    shared_in_s006 = sum(len(fold_ids) > 1 for fold_ids in seen.values())

    print("Folds principais (referência C2-E002):", flush=True)
    main_result = run_panel(out, rows, codes, lookup, target, main_folds, reference, (
        ("C2-E005", "renda"), ("C2-E006", "infraestrutura"), ("C2-E007", "renda_e_infraestrutura"),
    ))
    print("Folds auxiliares por chave de bairro:", flush=True)
    geo_result = run_panel(out, rows, codes, lookup, target, geo_folds, None, (
        ("C2-E008", "original"), ("C2-E009", "renda"), ("C2-E010", "infraestrutura"),
        ("C2-E011", "renda_e_infraestrutura"),
    ))
    write_json(out / "metricas.json", {
        "ambiente": environment(), "treino_sha256": digest, "crosswalk_sha256": sha256(crosswalk),
        "fontes_sha256": source_summary["origens_sha256"],
        "código_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                          ("piloto_censo_s008.py", "auditoria_censo_s007.py", "baselines.py", "dados.py", "s006.py")},
        "partições_principais_sha256": sha256(originals),
        "partições_auxiliares_sha256": sha256(grouped_path),
        "partições_s006_sha256": sha256(comp / "results/s006/particoes-por-bairro.json"),
        "códigos_IBGE_em_múltiplos_folds_s006": shared_in_s006,
        "n_grupos_auxiliares": len(set(groups)), "referência_principal": archived["oof"],
        "cobertura": {
            "treino_total": len(codes), "treino_com_chave": int((codes != "").sum()),
            "teste_total": len(test_codes), "teste_com_chave": int((test_codes != "").sum()),
        },
        "principais": main_result, "auxiliares": geo_result,
    })


if __name__ == "__main__":
    main()
