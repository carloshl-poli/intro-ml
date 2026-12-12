"""Esquema documentado e leitura dos arquivos oficiais, sem alterar os originais."""

import csv
import hashlib
import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
TRAIN = "conjunto_de_treinamento.csv"
TEST = "conjunto_de_teste.csv"
EXAMPLE = "exemplo_arquivo_respostas.csv"
IDS = {1: "id_solicitante", 2: "Id"}
TARGETS = {1: "inadimplente", 2: "preco"}
NUMERIC = {
    1: (
        "idade", "qtde_dependentes", "meses_na_residencia", "renda_mensal_regular",
        "renda_extra", "qtde_contas_bancarias", "qtde_contas_bancarias_especiais",
        "valor_patrimonio_pessoal", "meses_no_trabalho",
    ),
    2: ("quartos", "suites", "vagas", "area_util", "area_extra"),
}
INDICATORS = {
    1: (
        "possui_telefone_residencial", "possui_telefone_celular", "possui_email",
        "possui_cartao_visa", "possui_cartao_mastercard", "possui_cartao_diners",
        "possui_cartao_amex", "possui_outros_cartoes", "possui_carro",
        "vinculo_formal_com_empresa", "possui_telefone_trabalho",
    ),
    2: (
        "churrasqueira", "estacionamento", "piscina", "playground", "quadra",
        "s_festas", "s_jogos", "s_ginastica", "sauna", "vista_mar",
    ),
}
GEO = {
    1: {
        "estado_onde_nasceu": "UF de nascimento", "estado_onde_reside": "UF de residência",
        "estado_onde_trabalha": "UF de trabalho",
        "local_onde_reside": "prefixo de três dígitos do CEP residencial",
        "local_onde_trabalha": "prefixo de três dígitos do CEP de trabalho",
        "codigo_area_telefone_residencial": "código opaco do telefone residencial",
        "codigo_area_telefone_trabalho": "código opaco do telefone de trabalho",
    },
    2: {"bairro": "bairro ou localidade informada no anúncio"},
}
PROPERTY_KEY = ("bairro", "tipo", *NUMERIC[2])
UF = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
PROPERTY_DESC = {
    "Id": "identificador sequencial do anúncio", "tipo": "tipo de imóvel",
    "bairro": "bairro/localidade anunciada", "tipo_vendedor": "tipo de anunciante",
    "quartos": "número de quartos", "suites": "número de suítes",
    "vagas": "número de vagas", "area_util": "área útil em m²",
    "area_extra": "área extra em m²", "diferenciais": "texto com atributos do anúncio",
    "churrasqueira": "menção a churrasqueira", "estacionamento": "menção a estacionamento",
    "piscina": "menção a piscina", "playground": "menção a playground",
    "quadra": "menção a quadra ou campo", "s_festas": "menção a salão de festas",
    "s_jogos": "menção a salão de jogos", "s_ginastica": "menção a sala de ginástica",
    "sauna": "menção a sauna", "vista_mar": "menção a vista para o mar",
    "preco": "preço anunciado no treino",
}


def competition(number):
    return ROOT / f"competicao-{number}"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
    if not rows or any(None in row or None in row.values() for row in rows):
        raise ValueError(f"CSV vazio ou irregular: {path}")
    return rows


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def missing(column, value):
    value = value.strip().upper()
    return value in {"", "NULL", "NA", "NAN"} or (
        (column.startswith("estado_onde_") and value == "XX")
        or (column == "sexo" and value == "N")
    )


def normal(text):
    plain = unicodedata.normalize("NFKD", text.casefold())
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in plain if not unicodedata.combining(c))))


def credit_dictionary(path):
    """Lê a primeira aba do dicionário XLSX oficial nas colunas B–E."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with ZipFile(path) as archive:
        strings = ["".join(item.itertext()) for item in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    descriptions = {}
    for row in sheet.findall(".//m:row", ns)[1:]:
        cells = {}
        for cell in row.findall("m:c", ns):
            value = cell.find("m:v", ns)
            if value is not None:
                cells[cell.get("r").rstrip("0123456789")] = (
                    strings[int(value.text)] if cell.get("t") == "s" else value.text
                )
        if "B" in cells:
            descriptions[cells["B"]] = tuple(cells.get(key, "") for key in ("C", "D", "E"))
    return descriptions


def signature(row, columns):
    return tuple(row[key].strip() for key in columns)


def validation_groups(number, rows):
    if number == 1:
        columns = tuple(key for key in rows[0] if key not in (IDS[1], TARGETS[1]))
        keys = [signature(row, columns) for row in rows]
    else:
        keys = [
            tuple(
                float(row[key]) if key in NUMERIC[2] else normal(row[key])
                for key in PROPERTY_KEY
            )
            if all(not missing(key, row[key]) for key in PROPERTY_KEY)
            else ("linha isolada", index)
            for index, row in enumerate(rows)
        ]
    ids = {}
    return [ids.setdefault(key, len(ids)) for key in keys]
