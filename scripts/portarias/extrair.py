"""Recorta do texto do Diário Oficial (FONTES/diario/AAAA/texto) as portarias de Batayporã listadas pelo Gemini em
FONTES/diario/AAAA/atos, já com CPF/RG mascarados por scripts/diario/textos.py.

Uso: python3 scripts/portarias/extrair.py 2026 01   -> imprime cada portaria do mês, crua, para conferência
"""
import json
import re
import sys
from pathlib import Path

FONTES = Path.home() / "Documents/leis-bataypora-fontes/diario"
LIXO = re.compile(r"^(=====|ANO [XVI]+ N[º°]|Diário Oficial Nº|ASSOCIAÇÃO DOS MUNIC|ASSOMASUL$|www\.diariooficialms|\d{1,4}$|PREFEITURA MUNICIPAL DE$|"
                  r"BATAYPOR[ÃA]$|_{5,})")


def fim_materia(l):
    """"Matéria enviada por ..."; até 2019, "Publicado por:" (com o nome na linha seguinte)."""
    return l.startswith("Matéria enviada por") or l == "Publicado por:"


def paginas(texto):
    """{página do Diário: [linhas]} a partir dos marcadores "===== página N do Diário"."""
    pg, out = None, {}
    for l in texto.split("\n"):
        m = re.match(r"===== página (\d+) do Diário", l)
        if m:
            pg = int(m.group(1))
            out[pg] = []
        elif pg is not None:
            out[pg].append(l)
    return out


def recorte(arquivo, numero, ini, fim, orgao="Prefeitura"):
    """Linhas da portaria nº numero entre as páginas ini e fim+1, do título até "Matéria enviada por"."""
    a = re.match(r"\d+[a-z]?-\d\d-\d\d-(\d{4}|\d\d)\b", arquivo).group(1)  # "2924-02-09-21": ano com 2 dígitos em 2021
    pgs = paginas((FONTES / (a if len(a) == 4 else "20" + a) / "texto" / f"{arquivo}.txt").read_text())
    # sem marca solta na margem do PDF ("v" na Portaria 191/2025)
    linhas = [l.strip() for p in range(ini, fim + 2) for l in pgs.get(p, []) if not re.fullmatch(r"\s{40,}[a-z]\s*", l)]
    linhas = [l for l in linhas if l and not LIXO.match(l)]
    for k in range(len(linhas) - 2, -1, -1):  # título partido: "REPUBLICAÇÃO POR INCORREÇÃO PORTARIA Nº." / "54/2019 DE ..." (2019)
        if re.search(r"PORTARIA\s+N[º°o]?\.?$", linhas[k], re.I) and re.match(r"\d+", linhas[k + 1]):
            linhas[k:k + 2] = [linhas[k] + " " + linhas[k + 1]]
    tit = re.compile(rf"PORTARIA\s+(N\.?[º°o]?\.?\s*\.?)?0*{numero}\b", re.I)  # "Portaria N.º 015/2024" (Câmara)
    for i, l in enumerate(linhas):
        antes = l[:tit.search(l).start()] if tit.search(l) else ""
        # "revoga a Portaria nº 97...", "tornar sem efeito a publicação da PORTARIA Nº 135" e o título do aviso
        # "AVISO DE ANULAÇÃO DE PUBLICAÇÃO – PORTARIA Nº 135/2023" não são a portaria; "REPUBLICAÇÃO DA PORTARIA Nº
        # 008/2025" e "Republica-se por incorreção a Portaria nº. 53" são
        if tit.search(l) and not (re.search(r"\b(da|na|pela|a)\s*$|ANULAÇÃO DE PUBLICAÇÃO\s*[-–]\s*$", antes, re.I)
                                  and not re.search(r"republica", antes, re.I)):
            # fim: "Matéria enviada por" ou, com várias portarias da Câmara na mesma matéria (2024), o cabeçalho
            # "CÂMARA MUNICIPAL DE BATAYPORÃ" seguido do título da portaria seguinte
            j = next((k for k in range(i + 1, len(linhas)) if fim_materia(linhas[k]) or (
                linhas[k].upper() == "CÂMARA MUNICIPAL DE BATAYPORÃ" and k + 1 < len(linhas)
                and re.match(r"PORTARIA\s+N", linhas[k + 1], re.I))), None)
            if j is None:
                continue
            r = linhas[i:j]
            # data numa linha à parte: "Portaria n.º 033/2024." / "De 03 de junho de 2024." (Câmara, 2024)
            if len(r) > 1 and re.fullmatch(r"de \d{1,2}º? de [a-zç]+ de \d{4}\.?", r[1], re.I):
                r = [r[0].rstrip(" .") + " de " + r[1][3:]] + r[2:]
            # o cabeçalho da secretaria ("SECRETARIA ... - DEPARTAMENTO DE" / "HUMANOS") fica antes do título
            return r
    return None


def sem_titulo(arquivo, ini, fim, titulo):
    """Republicação que saiu só com "REPUBLICADO POR INCORREÇÃO", sem o título da portaria (Câmara, edição 3079): o
    texto dali até "Matéria enviada por", com o título da primeira publicação."""
    a = re.match(r"\d+[a-z]?-\d\d-\d\d-(\d{4}|\d\d)\b", arquivo).group(1)
    pgs = paginas((FONTES / (a if len(a) == 4 else "20" + a) / "texto" / f"{arquivo}.txt").read_text())
    linhas = [l.strip() for p in range(ini, fim + 1) for l in pgs.get(p, [])]
    linhas = [l for l in linhas if l and not LIXO.match(l)]
    i = next((k for k, l in enumerate(linhas) if re.fullmatch(r"REPUBLICAD[AO] POR INCORREÇÃO\.?", l)), None)
    if i is None:
        return None
    j = next((k for k in range(i, len(linhas)) if fim_materia(linhas[k])), len(linhas))
    return [titulo] + linhas[i + 1:j]


def do_ano_seguinte(ano):
    """Portarias do ano publicadas no ano seguinte (de 20/12/2022, publicadas em 17/01/2023)."""
    for f in sorted((FONTES / str(int(ano) + 1) / "atos").glob("*.json")):
        for a in json.loads(f.read_text())["atos"]:
            if a["tipo"].strip().lower() == "portaria" and str(a.get("numero") or "").isdigit() and str(a.get("ano")) == ano:
                yield f.stem, a


def portarias(ano, mes):
    # "3394-07-11-2023.json"; as edições de 2021 têm o ano com 2 dígitos ("2924-02-09-21.json")
    arqs = set((FONTES / ano / "atos").glob(f"*-{mes}-{ano}*.json")) | set((FONTES / ano / "atos").glob(f"*-{mes}-{ano[2:]}.json"))
    for f in sorted(arqs):
        for a in json.loads(f.read_text())["atos"]:
            if a["tipo"].strip().lower() == "portaria" and str(a.get("numero") or "").isdigit():
                yield f.stem, a


if __name__ == "__main__":
    ano, mes = sys.argv[1], sys.argv[2]
    for arq, a in portarias(ano, mes):
        r = recorte(arq, int(a["numero"]), a["pagina_inicial"], a["pagina_final"] or a["pagina_inicial"])
        print(f"##### {arq} portaria {a['numero']} ({a.get('orgao')}) págs. {a['pagina_inicial']}-{a['pagina_final']}")
        print("\n".join(r) if r else "!!! NÃO ACHADA")
        print()
