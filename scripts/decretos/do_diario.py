"""Transcreve para Markdown os decretos de um ano a partir do texto do Diário Oficial (Assomasul) já baixado, para os
anos em que não há a pasta de decretos da prefeitura (2020).

Para cada "DECRETO Nº N" (ou "Decreto nº N") achado em FONTES/diario/AAAA/texto/*.txt recorta do título até "Matéria
enviada" e grava FONTES/decretos/AAAA/trabalho/wNNN/diario.md. Se o mesmo número saiu mais de uma vez, fica a última
publicação. Um texto revisado à mão em wNNN/revisado.md prevalece. Depois grava trabalho/diarioNNN.json, que o
montar.py usa (mesmo formato de scripts/diario/decreto_diario.py). Avisos e ajustes por decreto:
FONTES/decretos/AAAA/ajustes.json = {"8": {"trocas": [[antes, depois]], "publicar": [...], "avisos": [...], "altera": [...],
"revoga": [...]}}.

Uso: python3 scripts/decretos/do_diario.py 2020
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diario"))
import baixar  # noqa: E402

ANO = sys.argv[1]
DIARIO = baixar.FONTES / ANO
FONTES = Path.home() / "Documents/leis-bataypora-fontes/decretos" / ANO
TRAB = FONTES / "trabalho"
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
TITULO = re.compile(r"^\s*(?:REPUBLI\S* POR INCORREÇÃO,?\s*)?DECRETO\s+(?:MUNICIPAL\s+)?N[º°o.]+\s*(\d{1,3})(?:/" + ANO.replace("1", "[1I]") + r")?\s*,?\s*DE\s+"
                    r"(\d+)[º°]?\s+DE\s+(\w+)\s+DE\s+([\dI]{4})\.?\s*$", re.I)
LIXO = re.compile(r"^(ANO X|Diário Oficial Nº \d{4}\s|ASSOCIAÇÃO DOS MUNICÍPIOS DE MATO GROSSO DO SUL$|EDIÇÃO:|DATA: \d|\d+(/\d+)?$)|Órgão de divulgação oficial|diariooficialms\.com\.br")
NOVO = re.compile(r"^([“\"]?Art[.,]?\s*\d|[“\"]?Parágrafo [úu]nico|[“\"]?§|[IVXL]+\s*[-–—.)]\s|[IVXL]+\s*[-–—]|[a-z]\s?\)|\d+\s?\)|\d+(\.\d+)*[.\-–]\s|"
                  r"DECRETA|CONSIDERANDO|O PREFEITO|Batayporã\s?-\s?MS\.?,|Publicado e afixado|ANEXO|[•·]\s|Órgão/Entidade|\( ?\)|"
                  r"[A-ZÀ-Ú][\wà-ú/ -]{0,40}:(\s|$)|Representantes? |CAPÍTULO|SEÇÃO)")
FECHO = re.compile(r"^(Prefeitura Municipal de )?Batayporã\s?[-–/]\s?MS\s?\.?,?\s.*\d{2}\.?$")
LARGA = 88 if ANO > "2019" else 56  # caracteres: daí para cima a linha foi quebrada pela largura da coluna (até 2019
# o Diário tinha duas colunas por página, e a linha é mais curta)
FIM = re.compile(r"Matéria enviada|^Publicado por:$")  # até 2019 a matéria termina em "Publicado por: (nome)"
COMPOSTAS = re.compile(r"\b(ex|vice|pré|pós|não|recém)-$", re.I)


def recortes():
    out = []
    for f in sorted((DIARIO / "texto").glob("*.txt")):
        pg, cur = 0, None
        for l in f.read_text().split("\n"):
            m = re.match(r"===== página (\S+) do Di", l)
            if m:
                pg = int(m[1]) if m[1].isdigit() else 0
                continue
            s = l.strip()
            t = TITULO.match(l)
            if t and not (cur and not cur["fim"]):
                cur = {"n": int(t[1]), "dia": int(t[2]), "mes": t[3].lower(), "ed": f.stem, "ini": pg, "fim": 0, "l": [],
                       "republicado": "REPUBLI" in l.upper(), "ano_titulo": t[4]}
                out.append(cur)
                continue
            if not cur or cur["fim"] or not s or LIXO.search(s):
                continue
            if FIM.search(s):
                cur["fim"] = pg
            else:
                cur["l"].append(s.replace("O P REFEITO MUNICIPAL", "O PREFEITO MUNICIPAL").replace("―", "“").replace("‖", "”")
                                  .replace("20I9", "2019"))  # Decreto 18/2019: "I" no lugar do "1"
    # o texto guardado traz às vezes páginas de outro município: fica só o que cita Batayporã no começo
    return [c for c in out if re.search("BATAYPOR", " ".join(c["l"][:40]), re.I)]


def cols(s):
    return re.split(r"\s{4,}", s)


def junta(a, b):
    if a.endswith("CO-") and b.startswith("VID"):
        return a[:-1] + b
    if a.endswith("SARS-") and b.startswith("-"):
        return a[:-1] + b
    if a.endswith("SAR-") and b.startswith("S-CoV"):
        return a[:-1] + b
    if re.search(r"[A-ZÀ-Ú]{2}-$", a) and re.match(r"[A-ZÀ-Ú]{2,}", b) and not b.startswith("MS"):  # "SIL-" / "VA"
        print("  hífen tirado:", a[-12:], b[:12])
        return a[:-1] + b
    if re.search(r"[a-zà-ú]-$", a) and re.match(r"[a-zà-ú]", b) and not COMPOSTAS.search(a):
        if re.match(r"(se|lo|la|los|las|lhe|lhes|o|a|os|as)\b", b):
            return a + b
        return a[:-1] + b
    return a + ("" if a.endswith("-") and re.match(r"[a-zà-ú]", b) else " ") + b


def paragrafos(linhas):
    """[(texto)] com as linhas juntas; linha de tabela (2+ colunas) vira lista de colunas."""
    ps, ant = [], ""
    for s in linhas:
        c = cols(s)
        if s in ("Titular Titular", "Suplente Suplente"):  # quadro "Membro / Em substituição a"
            c = s.split()
        if len(c) == 2 and (c[0].endswith(":") or re.match(r"(Art\.? ?\d+|[a-z]\.$)", c[0]) or (
                len(c[1]) > 60 and re.search(r"[a-z]", c[1])) or re.match(r"(Titular|Suplente)(es|s)?\s*:", c[0]) or re.fullmatch(r"[IVXL]+\s?[-.–)]|[a-z]\)|\d+[.)]|•|-", c[0])):
            c, s = [f"{c[0]} {c[1]}"], f"{c[0]} {c[1]}"
        if len(c) >= 2 and len(s) < 400 and not (len(c) == 2 and len(re.sub(r"\s+", " ", s)) >= LARGA):
            ps.append(c)
            ant = ""
            continue
        s = re.sub(r"\s{2,}", " ", s)
        cont = ps and isinstance(ps[-1], str) and ant and not NOVO.match(s) and (
            s in ("e", "e;") or ps[-1].startswith("O PREFEITO") and s[:1].islower() or len(ant) >= LARGA and not re.search(r"[;:]$", ant) or s[:1].islower() and not re.search(r"[.;:]$", ant))
        if cont:
            ps[-1] = junta(ps[-1], s)
        else:
            ps.append(s)
        ant = s
    return ps


def bloco(p):
    p = re.sub(r"^Art[.,]?\s*(\d+)\s*(?:[º°]|o\b)?\s*\.?\s*[º°]?\s*([-–—]?)\s*",
               lambda m: f"**Art. {m[1]}{'º' if int(m[1]) < 10 else '.'}** {m[2] + ' ' if m[2] else ''}", p)
    p = re.sub(r"^Par[áa]grafo [Úú]nico\s*(?:[.:]\s*|(?=[-–]))", "**Parágrafo único.** ", p, flags=re.I)
    p = re.sub(r"^DECRETA\s*:?$", "**DECRETA:**", p)
    p = re.sub(r"^O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL",
               "**O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL**", p)
    return re.sub(r"^[•·]\s*", "- ", p)


def maiusculas(p):
    return p.isupper() and len(re.findall(r"[A-ZÀ-Ú]", p)) > 5 and not p.startswith("(") and "___" not in p


def curto(p):
    return isinstance(p, str) and len(p) <= 110 and not re.match(
        r"(Art|§|Parágrafo|CONSIDERANDO|DECRETA|O PREFEITO|CAPÍTULO|SEÇÃO|ANEXO|[“\"])", p) and not (
        maiusculas(p) and ":" not in p)


def corpo(ps):
    out, i = [], 0
    while i < len(ps):
        p = ps[i]
        if isinstance(p, list):
            j = i
            while j < len(ps) and isinstance(ps[j], list):
                j += 1
            n = max(len(x) for x in ps[i:j])
            # linha do total com uma coluna a menos: o valor fica na última coluna, como no Diário
            ls = [x[:1] + [""] * (n - 2) + x[1:] if len(x) == 2 < n and re.match(r"total\b", x[0], re.I) else
                  x + [""] * (n - len(x)) for x in ps[i:j]]
            out += ["\n".join(["| " + " | ".join(ls[0]) + " |", "|" + "---|" * n] + ["| " + " | ".join(x) + " |" for x in ls[1:]]), ""]
            i = j
            continue
        if curto(p):
            j = i
            while j < len(ps) and curto(ps[j]):
                j += 1
            if j - i > 1 and not all(re.match(r"([IVXL]+\s?[-.–)]|[a-z]\s?\))", x) for x in ps[i:j]):
                g = []
                for k in range(i, j):  # cada entidade com os seus titulares e suplentes num bloco
                    if g and k + 1 < j and re.match(r"Titular", ps[k + 1]) and not re.match(r"(Titular|Suplente)", ps[k]):
                        out += ["  \n".join(g), ""]
                        g = []
                    g.append(bloco(ps[k]))
                out += ["  \n".join(g), ""]
                i = j
                continue
        if maiusculas(p) and not re.match(r"([IVXL]+\s?[-–.)]|\d|DECRETA|CONSIDERANDO|O PREFEITO)", p) or re.match(r"(CAPÍTULO|SEÇÃO|ANEXO)\b", p) and len(p) < 120:
            out += [f"**{p}**", "{ .centro }", ""]
        else:
            out += [bloco(p), ""]
        i += 1
    return out


def citacao(out):
    """A nova redação de um artigo (“Art. 5º ... ”) vai em bloco de citação, como nas leis."""
    bs, res, dentro = re.split(r"\n\n", "\n".join(out)), [], False
    for i, b in enumerate(bs):
        if not dentro and re.match(r"[“\"](\*\*)?Art", b) and i and re.search(r"reda[çc][ãa]o", bs[i - 1]) and any(
                re.search(r"[”\"]\.?$", x) for x in bs[i:]):
            dentro = True
            res.append("> " + b.replace("\n", "\n> "))
        elif dentro:
            res[-1] += "\n>\n> " + b.replace("\n", "\n> ")
        else:
            res.append(b)
        if dentro and re.search(r"[”\"]\.?$", b):
            dentro = False
    return ["\n\n".join(res)]


def markdown(c):
    L = c["l"]
    k = next((i for i, s in enumerate(L) if FECHO.match(re.sub(r"\s+", " ", s))), None)
    if k is None:  # local e data quebrados em duas linhas pela largura da coluna (2019)
        k = next((i + 1 for i in range(len(L) - 1) if re.match(r"(Prefeitura Municipal de )?Batayporã", L[i])
                  and FECHO.match(re.sub(r"\s+", " ", L[i] + " " + L[i + 1]))), None)
    if k is None:
        print(f"AVISO: Decreto {c['n']} sem local e data")
        k = len(L) - 1
    out = [f"**Decreto nº {c['n']}, de {c['dia']} de {c['mes']} de {ANO}.**", "{ .centro }", ""]
    out += corpo(paragrafos(L[:k + 1]))
    r = [re.sub(r"\s+", " ", s) for s in L[k + 1:]]
    ip = next((i for i, s in enumerate(r) if re.match(r"Publicado e afixado", s)), None)
    if ip is None:
        ip = min(2, len(r))
        pub = []
    else:
        pub = [r[ip]]
    if r[:ip]:
        out += ["  \n".join(r[:ip]), "{ .centro }", ""]
    if pub:
        out += [pub[0], ""]
    j = ip + len(pub)
    f = j
    while f < len(r) and f - j < 4 and (f == j or re.match(r"(Secret|Administra|Planejamento|Finan|e Planej|Interin)", r[f])) and not r[f].startswith("ANEXO"):
        f += 1
    if r[j:f]:
        out += ["  \n".join(r[j:f]), "{ .centro }", ""]
    if r[f:]:
        # Decretos 10 e 25/2020: o texto inteiro saiu duas vezes na mesma matéria
        so = lambda ls: re.sub(r"\W", "", "".join(ls)).lower()
        if so(r[f:]) == so(L[:k + 1] + r[:f]):
            print(f"Decreto {c['n']}: texto repetido na mesma publicação; a repetição ficou de fora")
        else:
            out += corpo(paragrafos(L[k + 1 + f:]))
    md = re.sub(r"\n{3,}", "\n\n", "\n".join(citacao(out))).strip() + "\n"
    # espaços que sobram na extração do PDF: "2020 , e dá", "“ Dispõe", "providências ”"
    md = re.sub(r"(?<!CEP)(?<=[^\W_]|[”)]) ([,;.])(?=[ \n”])", r"\1", md)
    return re.sub(r"(?<=\w) ”", "”", re.sub(r"“ (?=\w)", "“", md))


def main():
    aj = json.loads((FONTES / "ajustes.json").read_text()) if (FONTES / "ajustes.json").exists() else {}
    (FONTES / "orig").mkdir(parents=True, exist_ok=True)
    ultimos = {}
    for c in recortes():
        ultimos[c["n"]] = c
    for n, c in sorted(ultimos.items()):
        w = TRAB / f"w{n:03d}"
        w.mkdir(parents=True, exist_ok=True)
        (w / "diario.md").write_text(markdown(c))
        md = (w / "revisado.md" if (w / "revisado.md").exists() else w / "diario.md").read_text()
        a = aj.get(str(n), {})
        for antes, depois in a.get("trocas", []):
            if antes not in md:
                print(f"AVISO: Decreto {n}: troca não achada: {antes[:60]!r}")
            md = md.replace(antes, depois)
        # linhas de preencher dos formulários: sem a barra, o Markdown as toma por negrito ou por linha divisória
        md = re.sub(r"_{2,}", lambda m: "\\_" * len(m[0]), md)
        # "publicar": números que a máscara toma por documento mas não são de pessoa (série de trator, Decreto 51/2020)
        livre = md
        for x in a.get("publicar", []):
            livre = livre.replace(x, "")
        if baixar.omitir(livre) != livre:
            raise SystemExit(f"Decreto {n}: o texto tem número de documento pessoal")
        info = json.loads((DIARIO / "edicoes" / f"{c['ed']}.json").read_text())
        em = a.get("ementa") or next(b for b in md.split("\n\n")[1:]).strip().strip("“”\".").strip("“”\".")
        (TRAB / f"diario{n:03d}.json").write_text(json.dumps({
            "structured_output": {"numero": n, "data": f"{ANO}-{MESES.index(c['mes']) + 1:02d}-{c['dia']:02d}",
                                  "ementa": em + ".", "corpo": md, "avisos": a.get("avisos", []),
                                  "altera": a.get("altera", []), "revoga": a.get("revoga", []), "observacoes": []},
            "diario": {"edicao": int(info["edicao"]), "data": info["data"], "pagina_inicial": c["ini"],
                       "pagina_final": c["fim"], "arquivo_edicao": c["ed"], "arquivo_prefeitura": "",
                       "motivo": "porque este decreto não está na pasta da prefeitura"}}, ensure_ascii=False, indent=1))
    ns = sorted(ultimos)
    print(len(ns), "decretos transcritos; faltam na sequência:", [x for x in range(1, ns[-1]) if x not in ultimos])


if __name__ == "__main__":
    main()
