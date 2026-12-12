"""EDA agregada de crédito e imóveis com NumPy, SciPy e Gnuplot."""

import argparse
import csv
import itertools
import json
import re
import subprocess
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import rankdata

from dados import (
    EXAMPLE, GEO, IDS, INDICATORS, NUMERIC, PROPERTY_DESC, TARGETS, TEST, TRAIN, UF,
    competition, credit_dictionary, missing, normal, read_csv, sha256, signature,
    validation_groups,
)

TEXT_FLAGS = {
    "churrasqueira": r"\bchurrasqueira\b",
    "estacionamento": r"\bestacionamento\b",
    "piscina": r"\bpiscina\b",
    "playground": r"\bplayground\b",
    "quadra": r"\b(quadra|campo de futebol)\b",
    "s_festas": r"\bsalao de festas\b",
    "s_jogos": r"\bsalao de jogos\b",
    "s_ginastica": r"\bsala de ginastica\b",
    "sauna": r"\bsauna\b",
    "vista_mar": r"\b((frente|vista) (para )?(o )?mar)\b",
}


def table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def values(rows, column):
    return [row[column].strip() for row in rows if not missing(column, row[column])]


def numeric(rows, column):
    result = [
        np.nan if missing(column, row[column]) else float(row[column])
        for row in rows
    ]
    if sum(np.isfinite(result)) != len(values(rows, column)):
        raise ValueError(f"Valor numérico não finito: {column}")
    return np.asarray(result)


def stats(data):
    data = data[np.isfinite(data)]
    if not len(data):
        return {}
    p0, p01, p25, p50, p75, p99, p100 = np.quantile(data, [0, .01, .25, .5, .75, .99, 1])
    iqr = p75 - p25
    return {
        "min": p0, "p01": p01, "p25": p25, "mediana": p50, "p75": p75, "p99": p99,
        "max": p100, "média": float(data.mean()), "desvio": float(data.std()),
        "zeros": int(np.count_nonzero(data == 0)), "negativos": int(np.count_nonzero(data < 0)),
        "fora_3_iqr": int(np.count_nonzero((data < p25 - 3 * iqr) | (data > p75 + 3 * iqr))),
    }


def vartype(number, name):
    if name == IDS[number]:
        return "identificador"
    if name == TARGETS[number]:
        return "alvo"
    if name in NUMERIC[number]:
        return "numérico"
    if name in INDICATORS[number]:
        return "indicador"
    return "texto" if name == "diferenciais" else "categoria"


def profile(number, train, test, descriptions):
    profiles = []
    for name in train[0]:
        a, b = values(train, name), values(test, name) if name in test[0] else []
        kind = vartype(number, name)
        categories = set(a)
        compare = name in test[0] and kind in {"categoria", "indicador", "texto"}
        desc, domain, note = descriptions[name]
        profiles.append({
            "campo": name, "tipo": kind, "descrição": desc, "domínio_documentado": domain,
            "nota_documentada": note, "granularidade": GEO[number].get(name, ""),
            "presentes_treino": len(a), "ausentes_treino": len(train) - len(a),
            "cardinalidade_treino": len(categories),
            "presentes_teste": len(b) if name in test[0] else "",
            "ausentes_teste": len(test) - len(b) if name in test[0] else "",
            "cardinalidade_teste": len(set(b)) if name in test[0] else "",
            "níveis_exclusivos_teste": len(set(b) - categories) if compare else "",
            "linhas_com_nível_exclusivo_teste": sum(v not in categories for v in b) if compare else "",
        })
    return profiles


def repeated(rows, keys, target):
    targets = defaultdict(set)
    counts = Counter(keys)
    if target in rows[0]:
        for key, row in zip(keys, rows, strict=True):
            targets[key].add(row[target])
    return {
        "grupos_repetidos": sum(count > 1 for count in counts.values()),
        "linhas_em_grupos_repetidos": sum(count for count in counts.values() if count > 1),
        "linhas_excedentes": len(keys) - len(counts),
        "maior_grupo": max(counts.values()),
        "grupos_com_alvos_distintos": sum(len(group) > 1 for group in targets.values()),
    }


def correlations(number, rows):
    indicators = {
        name: np.asarray([
            float(row[name].strip() in {"1", "Y"}) if not missing(name, row[name]) else np.nan
            for row in rows
        ])
        for name in INDICATORS[number]
    }
    vectors = {name: numeric(rows, name) for name in (*NUMERIC[number], TARGETS[number])}
    vectors.update(indicators)
    result = []
    for (first, a), (second, b) in itertools.combinations(vectors.items(), 2):
        mask = np.isfinite(a) & np.isfinite(b)
        x, y = a[mask], b[mask]
        if len(x) < 2 or not np.ptp(x) or not np.ptp(y):
            continue
        result.append({
            "campo_a": first, "campo_b": second, "n": len(x),
            "pearson": float(np.corrcoef(x, y)[0, 1]),
            "spearman": float(np.corrcoef(rankdata(x), rankdata(y))[0, 1]),
        })
    return sorted(result, key=lambda row: -abs(row["spearman"]))


def plot(out, name, title, xlabel, ylabel, points, categorical=False):
    rows = "\n".join(f'{json.dumps(label, ensure_ascii=False)} {count}' for label, count in points)
    if categorical:
        command = "plot $Dados using 0:2:xtic(1) with boxes notitle"
    else:
        command = "plot $Dados using 1:2 with boxes notitle"
        rows = "\n".join(f"{label} {count}" for label, count in points)
    rotation = "set xtics rotate by -35" if categorical else ""
    program = f"""
set encoding utf8
set terminal svg size 1000,540
set output '{name}.svg'
set title '{title}'
set xlabel '{xlabel}'
set ylabel '{ylabel}'
set grid ytics
set style fill solid 0.85
set boxwidth 0.8 relative
set yrange [0:*]
{rotation}
$Dados << EOD
{rows}
EOD
{command}
"""
    subprocess.run(["gnuplot"], input=program, text=True, cwd=out, check=True)


def property_details(out, train, test):
    counts = [Counter(row["bairro"].strip() for row in rows) for rows in (train, test)]
    bairros = sorted(counts[0].keys() | counts[1].keys())
    table(out / "bairros.csv", [
        {"rótulo": name, "chave_normalizada": normal(name), "treino": counts[0][name], "teste": counts[1][name]}
        for name in bairros
    ])
    flags = [
        {
            "indicador": name, "treino_positivos": sum(r[name] == "1" for r in train),
            "texto_positivo": sum(bool(re.search(pattern, normal(r["diferenciais"]))) for r in train),
            "discordâncias_treino": sum(
                bool(re.search(pattern, normal(r["diferenciais"]))) != (r[name] == "1") for r in train
            ),
        }
        for name, pattern in TEXT_FLAGS.items()
    ]
    table(out / "texto_indicadores.csv", flags)
    plot(out, "bairros", "Imóveis · bairros mais frequentes no treino", "Bairro", "Anúncios",
         counts[0].most_common(10), categorical=True)
    return {
        "bairros_treino": len(counts[0]), "bairros_teste": len(counts[1]),
        "bairros_total": len(bairros), "bairros_só_no_teste": len(counts[1].keys() - counts[0].keys()),
        "linhas_bairros_só_no_teste": sum(n for k, n in counts[1].items() if k not in counts[0]),
        "texto_nenhum_treino": sum(normal(r["diferenciais"]) == "nenhum" for r in train),
        "texto_nenhum_teste": sum(normal(r["diferenciais"]) == "nenhum" for r in test),
        "texto_nenhum_com_indicador_treino": sum(
            normal(r["diferenciais"]) == "nenhum" and any(r[c] == "1" for c in INDICATORS[2])
            for r in train
        ),
    }


def credit_details(train, test):
    output = {}
    for split, rows in (("treino", train), ("teste", test)):
        expected = {c: (UF if c.startswith("estado") else None) for c in GEO[1]}
        residence = defaultdict(set)
        for row in rows:
            prefix = row["local_onde_reside"].strip().partition(".")[0]
            if prefix.isdigit() and row["estado_onde_reside"].strip() in UF:
                residence[prefix].add(row["estado_onde_reside"].strip())
        output[split] = {
            "uf_inválidas": {
                c: sum(v not in allowed for v in values(rows, c))
                for c, allowed in expected.items() if allowed is not None
            },
            "prefixos_formato_inválido": {
                c: sum(not re.fullmatch(r"\d{3}(?:\.0+)?", v) for v in values(rows, c))
                for c in ("local_onde_reside", "local_onde_trabalha")
            },
            "prefixos_residência_trabalho_iguais": sum(
                r["local_onde_reside"] == r["local_onde_trabalha"] for r in rows
            ),
            "vínculo_formal_sem_uf_trabalho": sum(
                r["vinculo_formal_com_empresa"] == "Y" and missing("estado_onde_trabalha", r["estado_onde_trabalha"])
                for r in rows
            ),
            "prefixos_residenciais_com_mais_de_uma_uf": sum(len(states) > 1 for states in residence.values()),
        }
    return output


def category_relations(number, rows):
    """Compara a distribuição do alvo por categorias frequentes, sem divulgar categorias raras."""
    target = TARGETS[number]
    result = []
    for column in rows[0]:
        if vartype(number, column) not in ("categoria", "indicador"):
            continue
        subsets = defaultdict(list)
        for row in rows:
            if not missing(column, row[column]):
                subsets[row[column].strip()].append(float(row[target]))
        aggregate = np.mean if number == 1 else np.median
        values_by_group = [float(aggregate(group)) for group in subsets.values() if len(group) >= 50]
        if len(values_by_group) >= 2:
            result.append({
                "campo": column, "níveis_com_pelo_menos_50_registros": len(values_by_group),
                "estatística": "taxa observada" if number == 1 else "mediana do preço",
                "mínimo": min(values_by_group), "máximo": max(values_by_group),
                "amplitude": max(values_by_group) - min(values_by_group),
            })
    return sorted(result, key=lambda row: -row["amplitude"])


def run(number):
    base = competition(number)
    data, out = base / "data", base / "results" / "eda"
    out.mkdir(parents=True, exist_ok=True)
    train, test, example = (read_csv(data / name) for name in (TRAIN, TEST, EXAMPLE))
    target, identifier = TARGETS[number], IDS[number]
    columns = tuple(c for c in test[0] if c != identifier)
    assert tuple(c for c in train[0] if c != target) == tuple(test[0])
    assert tuple(example[0]) == (identifier, target)
    assert [r[identifier] for r in test] == [r[identifier] for r in example]
    if number == 1:
        descriptions = credit_dictionary(data / "dicionario_de_dados.xlsx")
    else:
        descriptions = {k: (v, "", "") for k, v in PROPERTY_DESC.items()}
    profiles = profile(number, train, test, descriptions)
    table(out / "inventario.csv", profiles)
    table(out / "numéricas.csv", [
        {"partição": split, "campo": name, **stats(numeric(rows, name))}
        for split, rows in (("treino", train), ("teste", test))
        for name in (*NUMERIC[number], target) if name in rows[0]
    ])
    table(out / "correlações_treino.csv", correlations(number, train))
    table(out / "categorias_e_alvo.csv", category_relations(number, train))
    patterns = [
        {"partição": split, "campos_ausentes": " + ".join(key) or "nenhum", "linhas": n}
        for split, rows in (("treino", train), ("teste", test))
        for key, n in Counter(
            tuple(c for c in columns if missing(c, row[c])) for row in rows
        ).most_common(20)
    ]
    table(out / "ausências_padrões.csv", patterns)
    simple = {split: [signature(row, columns) for row in rows] for split, rows in (("treino", train), ("teste", test))}
    overlap = set(simple["treino"]) & set(simple["teste"])
    target_values = numeric(train, target)
    summary = {
        "arquivos_sha256": {path.name: sha256(path) for path in sorted(data.iterdir()) if path.is_file()},
        "treino_dimensão": [len(train), len(train[0])], "teste_dimensão": [len(test), len(test[0])],
        "id_repetido_treino": len(train) - len({r[identifier] for r in train}),
        "id_repetido_teste": len(test) - len({r[identifier] for r in test}),
        "ids_em_comum": len({r[identifier] for r in train} & {r[identifier] for r in test}),
        "assinaturas_em_comum": len(overlap), "linhas_teste_com_assinatura_no_treino": sum(k in overlap for k in simple["teste"]),
        "duplicatas_treino": repeated(train, simple["treino"], target),
        "duplicatas_teste": repeated(test, simple["teste"], target),
        "grupos_para_validação": repeated(train, validation_groups(number, train), target),
        "constantes_treino": [p["campo"] for p in profiles if p["cardinalidade_treino"] <= 1],
        "colunas_idênticas_treino": [
            (a, b) for a, b in itertools.combinations(columns, 2) if all(r[a].strip() == r[b].strip() for r in train)
        ],
        "alvo_treino": dict(Counter(r[target] for r in train)) if number == 1 else stats(target_values),
        "alvo_por_quintil_da_ordem": [
            {"n": len(part), "média": float(part.mean()), "mediana": float(np.median(part))}
            for part in np.array_split(target_values, 5)
        ],
        "geografia": credit_details(train, test) if number == 1 else property_details(out, train, test),
    }
    (out / "resumo.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    missing_cols = sorted(profiles, key=lambda p: -p["ausentes_treino"])[:10]
    if missing_cols[0]["ausentes_treino"]:
        plot(out, "ausências", f"Trabalho {number} · ausências no treino", "Atributo", "Linhas (%)",
             [(p["campo"].replace("_", "-"), 100 * p["ausentes_treino"] / len(train))
              for p in missing_cols if p["ausentes_treino"]], categorical=True)
    if number == 1:
        age = numeric(train, "idade")
        age = age[np.isfinite(age)]
        counts, edges = np.histogram(age, bins=np.arange(0, max(110, age.max() + 5), 5))
        plot(out, "idade", "Crédito · idade no treino", "Idade (anos)", "Solicitações",
             list(zip((edges[:-1] + edges[1:]) / 2, counts, strict=True)))
    else:
        positive = target_values[target_values > 0]
        counts, edges = np.histogram(np.log10(positive), bins=20)
        plot(out, "preço", "Imóveis · distribuição de preços no treino", "log10(preço anunciado)", "Anúncios",
             list(zip((edges[:-1] + edges[1:]) / 2, counts, strict=True)))
    print(f"Trabalho {number}: {len(train)} treino, {len(test)} teste. Artefatos em {out.relative_to(base.parent)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("competicao", type=int, choices=(1, 2))
    run(parser.parse_args().competicao)
