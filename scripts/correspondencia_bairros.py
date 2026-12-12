"""Produz a auditoria de rótulos por apoio documental, sem integrar atributos."""

import csv
from collections import defaultdict

from dados import competition, normal, read_csv

CATALOGO = "https://dome.recife.pe.gov.br/upload_dome/DO_058_14.05.26_compressed.pdf#page=10"
PLANO = "https://acaoinverno.recife.pe.gov.br/wp-content/uploads/2025/04/PLANO_DE_CONTINGC38ANCIA_2025_-_DIGITAL-1.pdf#page=18"
SETUBAL = "https://www2.recife.pe.gov.br/node/294135"
ARACA = "https://meioambiente.recife.pe.gov.br/lagoa-do-araca"
PIEDADE = "https://portaldatransparencia.jaboatao.pe.gov.br/pdf/PLANO_ESTRATEGICO_2026_2029_VF__1_.pdf#page=40"
BENFICA = "https://www.legiscidade.recife.pe.gov.br/lei/05730/"
BEIRA_RIO = "https://www2.recife.pe.gov.br/noticias/10/01/2018/prefeitura-do-recife-apresenta-novo-plano-de-circulacao-da-ilha-do-retiro"
# Subconjunto de localidades do inventário oficial relevante aos 69 rótulos.
OFFICIAL = (
    "Aflitos;Afogados;Água Fria;Apipucos;Areias;Arruda;Barro;Beberibe;Boa Viagem;Boa Vista;"
    "Bongi;Cajueiro;Campo Grande;Casa Amarela;Casa Forte;Caxangá;Cidade Universitária;Coelhos;"
    "Cohab;Cordeiro;Derby;Dois Irmãos;Encruzilhada;Engenho do Meio;Espinheiro;Estância;Fundão;"
    "Graças;Guabiraba;Hipódromo;Ibura;Ilha do Leite;Ilha do Retiro;Imbiribeira;Ipsep;Iputinga;"
    "Jaqueira;Jardim São Paulo;Macaxeira;Madalena;Monteiro;Paissandu;Parnamirim;Pina;"
    "Poço da Panela;Ponto de Parada;Prado;Rosarinho;São José;San Martin;Sancho;Santana;"
    "Soledade;Santo Amaro;Santo Antônio;Tamarineira;Tejipió;Torre;Torreão;Várzea;Zumbi"
).split(";")
EXPANDED = {
    "Cid Universitaria": "Cidade Universitária", "Jd S Paulo": "Jardim São Paulo",
    "S Jose": "São José", "Sto Amaro": "Santo Amaro", "Sto Antonio": "Santo Antônio",
}
DOCUMENTED = {
    "Setubal": ("Boa Viagem", SETUBAL, "A Prefeitura situa a localidade de Setúbal em Boa Viagem."),
    "Lagoa do Araca": ("Imbiribeira", ARACA, "A Prefeitura situa a Lagoa do Araçá no bairro da Imbiribeira."),
}
REVIEW = {
    "Beira Rio": ("", "", "Topônimo viário sem bairro inequívoco na documentação consultada.", BEIRA_RIO),
    "Benfica": ("Recife", "Madalena", "A fonte vincula endereço na Rua do Benfica à Madalena; insuficiente para todos os anúncios.", BENFICA),
    "Centro": ("", "", "Designação genérica sem entrada inequívoca na lista oficial de bairros.", CATALOGO),
    "Piedade": ("Jaboatão dos Guararapes", "Piedade", "Bairro consta no plano municipal; município de cada anúncio segue sem confirmação.", PIEDADE),
    "Poco": ("Recife", "Poço da Panela", "Abreviação plausível sem confirmação da localidade do anúncio.", PLANO),
    "Recife": ("Recife", "Bairro do Recife", "Homônimo do município; rótulo isolado admite as duas leituras.", PLANO),
}


def classify(label, official):
    if label in REVIEW:
        municipality, name, note, url = REVIEW[label]
        return "pendente", "", "", municipality, name, url, note
    if label in DOCUMENTED:
        name, url, note = DOCUMENTED[label]
        return "localidade_documentada", "Recife", name, "", "", url, note
    if label in EXPANDED:
        name = EXPANDED[label]
        if name not in official.values():
            raise ValueError(f"Expansão ausente no catálogo oficial: {label}")
        return "abreviação_expandida", "Recife", name, "", "", PLANO, "Expansão explícita da grafia."
    name = official.get(normal(label))
    if name is None:
        raise ValueError(f"Rótulo sem revisão: {label}")
    return "nome_oficial_normalizado", "Recife", name, "", "", CATALOGO, "Igualdade após normalizar acentos e espaços."


def run():
    base = competition(2)
    observed = read_csv(base / "results" / "eda" / "bairros.csv")
    dest = base / "results" / "s006" / "correspondencia-bairros.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)
    official = {normal(name): name for name in OFFICIAL}
    if len(official) != len(OFFICIAL) or len({row["rótulo"] for row in observed}) != 69:
        raise ValueError("Catálogo ou inventário de rótulos inconsistente.")
    outcomes = [(row, classify(row["rótulo"], official)) for row in observed]
    counts = defaultdict(lambda: [0, 0, 0])
    with dest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("rótulo", "treino", "teste", "status", "município_mapeado", "bairro_mapeado",
                         "município_candidato", "bairro_candidato", "fonte", "justificativa"))
        for row, result in outcomes:
            writer.writerow((row["rótulo"], row["treino"], row["teste"], *result))
            total = counts[result[0]]
            total[0] += 1
            total[1] += int(row["treino"])
            total[2] += int(row["teste"])
    for status, (labels, train, test) in sorted(counts.items()):
        print(f"{status}: {labels} rótulos, {train} treino, {test} teste")


if __name__ == "__main__":
    run()
