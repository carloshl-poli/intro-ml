"""Valida chaves de bairros na malha CD2022 e audita cobertura, sem usar preços."""

import csv
import io
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from zipfile import ZipFile

from dados import TEST, TRAIN, competition, normal, read_csv, sha256

BASE = competition(2)
RAW = BASE / "data" / "externos" / "ibge-2022"
OUT = BASE / "results" / "s007"
S006 = BASE / "results" / "s006" / "correspondencia-bairros.csv"
GPKG = "PE_bairros_CD2022.gpkg"
ENTORNO_DIC = "dicionarios-entorno.zip"
RENDA_DIC = "dicionario-renda.xlsx"
RECIFE = "2611606"
JABOATAO = "2607901"
MISSING = {"", ".", "..", "...", "-", "X", "x", "NA"}
POCO_SOURCE = "https://geoftp.ibge.gov.br/cartas_e_mapas/mapas_para_fins_de_levantamentos_estatisticos/censo_demografico_2022/mapas_e_descritivos_de_setores_censitarios/PE/2611606/26116060520/MSU/261160605200666/d_261160605200666.pdf"

# As posições apontam para as mesmas categorias em domicílios, moradores e faces.
PROPORTIONS = {
    "vias_para_caminhao_onibus": ((1,), (1, 2, 3, 4)),
    "pavimentacao": ((6,), (6, 7)),
    "bueiro": ((9,), (9, 10)),
    "iluminacao_publica": ((12,), (12, 13)),
    "ponto_onibus_ou_van": ((15,), (15, 16)),
    "sinalizacao_bicicleta": ((18,), (18, 19)),
    "calcada": ((21,), (21, 22)),
    "obstaculo_calcada": ((24,), (24, 25)),
    "rampa": ((27,), (27, 28)),
    "arborizacao": ((31, 32, 33), (30, 31, 32, 33)),
}

FILES = (
    ("renda", "renda.zip", None, "responsáveis, moradores, renda e variâncias", "julho de 2022", "2026-05-08"),
    ("domicílios", "entorno-domicilios.zip", "dicionario_entorno_domicilios.xlsx",
     "domicílios particulares permanentes ocupados", "operação censitária de 2022", "2025-04-17"),
    ("moradores", "entorno-moradores.zip", "dicionario_entorno_pessoas.xlsx",
     "moradores em domicílios particulares permanentes ocupados", "operação censitária de 2022", "2025-04-17"),
    ("faces", "entorno-faces.zip", "dicionario_entorno_faces.xlsx",
     "faces de quadra", "operação censitária de 2022", "2025-04-17"),
)


@dataclass(frozen=True, order=True)
class Bairro:
    municipio: str
    nome_municipio: str
    codigo: str
    nome: str


@dataclass(frozen=True)
class Variable:
    code: str
    name: str
    unit: str
    numerator: tuple[str, ...]
    denominator: tuple[str, ...] = ()


def write_csv(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def mesh():
    url = (RAW / GPKG).resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(url, uri=True) as db:
        rows = db.execute(
            'SELECT CD_MUN, NM_MUN, CD_BAIRRO, NM_BAIRRO '
            'FROM "PE_bairros_CD2022" WHERE CD_BAIRRO IS NOT NULL ORDER BY 1,3'
        ).fetchall()
        crs, = db.execute("SELECT srs_id FROM gpkg_geometry_columns").fetchone()
    unique = {Bairro(*row) for row in rows}
    by_code = {row.codigo: row for row in unique}
    if len(by_code) != len(unique) or any(not row.codigo.startswith(row.municipio) for row in unique):
        raise ValueError("Código de bairro não unívoco após remover partes de polígonos.")
    by_name = defaultdict(list)
    for row in sorted(unique):
        by_name[normal(row.nome)].append(row)
    return by_name, {"crs": crs, "feições": len(rows), "bairros_distintos": len(unique)}


def require_one(index, municipality, name):
    matches = [entry for entry in index[normal(name)] if entry.municipio == municipality]
    if len(matches) != 1:
        raise ValueError(f"Procurava uma chave única: {municipality}, {name}.")
    return matches[0]


def mapping(index, train, test):
    source = read_csv(S006)
    if {row["rótulo"] for row in source} != train.keys() | test.keys():
        raise ValueError("O inventário S006 não coincide com os dados oficiais.")
    validated, candidates, counts = {}, {}, []
    for row in source:
        label, previous = row["rótulo"], row["bairro_mapeado"]
        possible = index.get(normal(label), [])
        status, accepted, candidate = "pendente", None, None
        source_note = row["fonte"]
        note = row["justificativa"]
        if previous:
            alias = "Poço" if previous == "Poço da Panela" else previous
            accepted = require_one(index, RECIFE, alias)
            status = "recife_documental_malha"
            if alias != previous:
                source_note = POCO_SOURCE
                note = "Denominação municipal Poço da Panela vinculada a Poço, nome no IBGE."
        elif label == "Poco":
            accepted = require_one(index, RECIFE, "Poço")
            status = "recife_nome_na_malha"
            note = "Poço é o nome oficial na malha de Recife."
        elif label == "Piedade":
            candidate = require_one(index, JABOATAO, "Piedade")
            status = "candidato_município"
            note = "Nome único na malha de Pernambuco. Município do imóvel depende de confirmação."
        elif label == "Recife":
            candidate = require_one(index, RECIFE, "Recife")
            status = "candidato_homônimo"
            note = "A malha tem bairro Recife. O rótulo também pode designar o município."
        elif label == "Benfica":
            candidate = require_one(index, RECIFE, "Madalena")
            status = "candidato_logradouro"
        elif label == "Centro":
            note = f"{len(possible)} chaves homônimas em PE, nenhuma em Recife; falta o município."
        if accepted:
            validated[label] = accepted
        if candidate:
            candidates[label] = candidate
        counts.append({
            "rótulo": label, "treino": train[label], "teste": test[label], "status": status,
            "município": accepted.nome_municipio if accepted else "",
            "CD_MUN": accepted.municipio if accepted else "",
            "bairro_IBGE": accepted.nome if accepted else "",
            "CD_BAIRRO": accepted.codigo if accepted else "",
            "município_candidato": candidate.nome_municipio if candidate else "",
            "CD_MUN_candidato": candidate.municipio if candidate else "",
            "bairro_candidato": candidate.nome if candidate else "",
            "CD_BAIRRO_candidato": candidate.codigo if candidate else "",
            "homônimos_na_malha_PE": len(possible),
            "fonte_documental": source_note, "justificativa": note,
        })
    write_csv("correspondencia-censo-2022.csv", counts)
    return validated, candidates, counts


def xlsx_dictionary(data):
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with ZipFile(io.BytesIO(data)) as book:
        strings = (
            ["".join(node.itertext()) for node in ET.fromstring(book.read("xl/sharedStrings.xml"))]
            if "xl/sharedStrings.xml" in book.namelist() else []
        )
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    definitions = {}
    for line in sheet.findall(".//m:row", ns):
        values = []
        for cell in line.findall("m:c", ns):
            v = cell.find("m:v", ns)
            inline = cell.find("m:is", ns)
            if v is not None:
                values.append(strings[int(v.text)] if cell.get("t") == "s" else v.text)
            elif inline is not None:
                values.append("".join(inline.itertext()))
        if len(values) >= 2 and re.fullmatch(r"V\d{5}", values[-2]):
            definitions[values[-2]] = values[-1]
    return definitions


def read_aggregate(filename, wanted, definitions):
    with ZipFile(RAW / filename) as archive:
        name, = [entry for entry in archive.namelist() if entry.endswith(".csv")]
        content = archive.read(name).decode("cp1252")
    reader = csv.DictReader(io.StringIO(content), delimiter=";")
    codes = {c for c in reader.fieldnames if re.fullmatch(r"V\d{5}", c)}
    if codes != definitions.keys():
        raise ValueError(f"Dicionário divergente em {filename}: {codes ^ definitions.keys()}")
    rows = {}
    for row in reader:
        code = row["CD_BAIRRO"].strip()
        if code not in wanted:
            continue
        if code in rows:
            raise ValueError(f"Código duplicado em {filename}: {code}.")
        if normal(row["NM_BAIRRO"]) != normal(wanted[code].nome):
            raise ValueError(f"Nome divergente em {filename}: {code}.")
        rows[code] = row
    return rows


def get_number(token):
    value = token.strip()
    if value in MISSING:
        return None
    # Os decimais do IBGE usam vírgula, sem separador de milhar nas tabelas.
    try:
        result = Decimal(value.replace(",", "."))
    except InvalidOperation as exc:
        raise ValueError(f"Valor censitário desconhecido: {value!r}.") from exc
    if not result.is_finite() or result < 0:
        raise ValueError(f"Valor censitário fora do domínio: {value!r}.")
    return result


def value(rows, bairro, variable):
    if bairro is None:
        return "sem_chave", None
    if bairro.codigo not in rows:
        return "sem_linha_ibge", None
    row = rows[bairro.codigo]
    numerator = [get_number(row[code]) for code in variable.numerator]
    denominator = [get_number(row[code]) for code in variable.denominator]
    if None in numerator or None in denominator:
        return "célula_indisponível", None
    if denominator:
        total = sum(denominator)
        if not total:
            return "denominador_zero", None
        if sum(numerator) > total:
            raise ValueError(f"Proporção inválida para {bairro.codigo}, {variable.code}.")
        return "disponível", float(sum(numerator) / total)
    return "disponível", float(sum(numerator))


def specifications(family, universe, definitions):
    income_units = {
        "V06001": "pessoas responsáveis", "V06002": "moradores", "V06003": "moradores²",
        "V06004": "R$ nominais/mês", "V06005": "(R$ nominais/mês)²", "V06006": "R$ nominais/mês",
    }
    raw = [
        Variable(code, description, income_units.get(code, f"contagem de {universe}"), (code,))
        for code, description in sorted(definitions.items())
    ]
    if family == "renda":
        return raw
    start = int(raw[0].code[1:])
    def names(offsets):
        return tuple(f"V{start + i:05d}" for i in offsets)

    return raw + [
        Variable(f"prop_{name}", f"Proporção de {universe}: {name.replace('_', ' ')}",
                 "fração dos casos declarados", names(num), names(den))
        for name, (num, den) in PROPORTIONS.items()
    ]


def summarize(rows, mapping_, frequencies, variable):
    counters, observed = Counter(), {}
    for label, count in frequencies.items():
        geo = mapping_.get(label)
        status, number = value(rows, geo, variable)
        counters[status] += count
        if status == "disponível":
            observed[geo.codigo] = number
    n = sum(frequencies.values())
    return {
        "n_anúncios": n, "n_disponível": counters["disponível"],
        "cobertura_pct": round(100 * counters["disponível"] / n, 5),
        "sem_chave": counters["sem_chave"], "sem_linha_ibge": counters["sem_linha_ibge"],
        "célula_indisponível": counters["célula_indisponível"], "denominador_zero": counters["denominador_zero"],
        "bairros_disponíveis": len(observed), "valores_distintos": len(set(observed.values())),
        "mínimo": min(observed.values()) if observed else "", "máximo": max(observed.values()) if observed else "",
    }


def audit_sources(validated, candidates, train, test):
    piedade = {**validated, "Piedade": candidates["Piedade"]}
    wanted = {row.codigo: row for row in [*validated.values(), *candidates.values()]}
    inventory, coverage, candidate_data, checks = [], [], [], {}
    with ZipFile(RAW / ENTORNO_DIC) as dict_archive:
        for family, file, dictionary_file, universe, period, revision in FILES:
            data = dict_archive.read(dictionary_file) if dictionary_file else (RAW / RENDA_DIC).read_bytes()
            definitions = xlsx_dictionary(data)
            rows = read_aggregate(file, wanted, definitions)
            checks[family] = {"bairros_solicitados": len(wanted), "linhas_recebidas": len(rows)}
            for variable in specifications(family, universe, definitions):
                numerator = "+".join(variable.numerator)
                denominator = "+".join(variable.denominator)
                inventory.append({
                    "família": family, "indicador": variable.code, "descrição": variable.name,
                    "granularidade": "bairro CD2022", "universo": universe, "unidade": variable.unit,
                    "referência": period, "data_arquivo_no_IBGE": revision,
                    "numerador_ou_coluna": numerator, "denominador": denominator, "arquivo_local": file,
                    "limitação": (
                        "Escala de bairro, sem vínculo com renda do comprador ou preço do imóvel."
                        if family == "renda" else
                        "Entorno observado em setores selecionados; não descreve o logradouro de cada anúncio."
                    ),
                })
                for scenario, correspondence in (("conservador", validated), ("sensibilidade_piedade", piedade)):
                    for split, frequency in (("treino", train), ("teste", test)):
                        stats = summarize(rows, correspondence, frequency, variable)
                        if split == "teste":
                            # O teste só informa cobertura, sem distribuição das variáveis.
                            for key in ("valores_distintos", "mínimo", "máximo"):
                                stats[key] = ""
                        coverage.append({
                            "cenário": scenario, "partição": split, "família": family,
                            "indicador": variable.code, **stats,
                        })
                for label, geo in candidates.items():
                    status, _ = value(rows, geo, variable)
                    candidate_data.append({"rótulo": label, "CD_BAIRRO_candidato": geo.codigo,
                                           "família": family, "indicador": variable.code, "disponibilidade": status})
    write_csv("inventario-indicadores.csv", inventory)
    write_csv("cobertura-por-indicador.csv", coverage)
    write_csv("disponibilidade-dos-candidatos.csv", candidate_data)
    return inventory, coverage, checks


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    train, test = [
        Counter(row["bairro"] for row in read_csv(BASE / "data" / filename)) for filename in (TRAIN, TEST)
    ]
    index, mesh_stats = mesh()
    validated, candidates, mappings = mapping(index, train, test)
    inventory, coverage, checks = audit_sources(validated, candidates, train, test)
    status_counts = Counter(row["status"] for row in mappings)
    summary = {
        "malha": mesh_stats, "rótulos": len(mappings),
        "rótulos_validados": len(validated), "bairros_validados_distintos": len({b.codigo for b in validated.values()}),
        "status": dict(status_counts),
        "cobertura_geográfica": {
            split: {"total": sum(freq.values()), "com_chave": sum(freq[label] for label in validated)}
            for split, freq in (("treino", train), ("teste", test))
        },
        "indicadores_brutos": sum(not row["denominador"] for row in inventory),
        "indicadores_derivados": sum(bool(row["denominador"]) for row in inventory),
        "checagem_de_fontes": checks,
        "origens_sha256": {p.name: sha256(p) for p in sorted(RAW.iterdir()) if p.suffix != ".html"},
        "s006_sha256": sha256(S006),
        "dados_sha256": {name: sha256(BASE / "data" / name) for name in (TRAIN, TEST)},
        "partições_s004_sha256": sha256(BASE / "results/baselines/particoes.json"),
    }
    (OUT / "resumo.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(validated)}/{len(mappings)} rótulos validados; {len(inventory)} indicadores; {len(coverage)} auditorias por partição e cenário.")


if __name__ == "__main__":
    main()
