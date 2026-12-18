"""Transcreve leis ordinárias e complementares do texto de uma edição do Diário Oficial (Assomasul) e põe cada uma na sua
seção: página, linha no índice da seção e entrada no menu (zensical.toml).

    python3 scripts/diario/leis_diario.py EDICAO lei:1463:67:68 lc:82:68:70:plano-cargos ...
        lei:NÚMERO:PÁG. INICIAL:PÁG. FINAL            -> docs/leis-ordinarias/AAAA/
        lc:NÚMERO:PÁG. INICIAL:PÁG. FINAL:SEÇÃO       -> docs/SEÇÃO/   (codigo-tributario, plano-cargos, leis-complementares...)

Junta as linhas como o ato_diario.py. O texto novo de artigo de outra lei (entre “ e ”) vira citação, como na LC 012/2006;
os capítulos viram títulos; as leis municipais citadas ganham link. Pode rodar de novo: refaz a página sem repetir a linha
do índice nem a do menu. Nas leis com capítulos, rodar depois scripts/indice.py na página.
As notas nas leis alteradas e revogadas são feitas à parte.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ato_diario as ato  # noqa: E402
import baixar  # noqa: E402

DOCS = ato.RAIZ / "docs"
MENU = ato.RAIZ / "zensical.toml"
DIARIO = "Diário Oficial dos Municípios (Assomasul)"


def linhas_do_ato(edicao, tipo, n):
    L = (baixar.FONTES / ato.ano_ed(edicao) / "texto" / f"{edicao}.txt").read_text().split("\n")
    nome = "Lei Complementar" if tipo == "lc" else "Lei"
    num = f"{str(n)[0]}\\.?{str(n)[1:]}" if n >= 1000 else f"0*{n}"
    i = next(k for k, l in enumerate(L) if re.match(rf"\s*{nome} nº\.?\s*{num}\s*,", l))
    out = []
    for l in L[i:]:
        s = l.strip()
        if "Matéria enviada" in s:
            return out
        if s and not re.match(r"(Diário Oficial Nº|ASSOCIAÇÃO DOS|www\.diario|=====|\d+$)", s):
            out.append(s)


def links(md, pagina):
    """Link nas leis municipais citadas (as que têm página e, quando a citação diz o ano, do mesmo ano)."""
    def achar(num, ano, lc):
        num = int(num.replace(".", ""))
        alvos = [p for p in (DOCS.glob(f"*/lc-{num:03d}-*.md") if lc else DOCS.glob(f"leis-ordinarias/*/lei-{num}-*.md"))
                 if not ano or p.stem.endswith(ano)]
        return alvos[0] if len(alvos) == 1 and alvos[0] != pagina else None

    def rel(alvo):
        return Path(__import__("os").path.relpath(alvo, pagina.parent)).as_posix()

    def troca(m):
        ano = re.search(r"\d{4}$", m.group(0))
        alvo = achar(m.group("n"), ano and ano.group(0), m.group(0).startswith("Lei Complementar") or m.group(0).startswith("nº"))
        return f"[{m.group(0)}]({rel(alvo)})" if alvo else m.group(0)

    data = r"(?:/\d{4}|, de \d{1,2}º? de \w+ de \d{4}|, de \d{4})?"
    md = re.sub(rf"Lei (?:Complementar )?(?:Municipal )?nº\.? (?P<n>\d[\d.]*\d){data}", troca, md)
    # "Leis Complementares nº 003, de 2001, e nº 020, de 2012"
    return re.sub(r"Leis Complementares nº .*?, de \d{4}, e nº \d+, de \d{4}",
                  lambda x: re.sub(r"nº (?P<n>\d+), de \d{4}", troca, x.group(0)), md)


def corpo(linhas, tipo):
    """(texto em Markdown, ementa)"""
    j = next(k for k, l in enumerate(linhas) if k and re.search(r"[”\"]\.?$", l))
    ementa = re.sub(r"\s{2,}", " ", " ".join(linhas[1:j + 1]))
    ps = ato.paragrafos([re.sub(r"(?:\s*[.:]{6,})+", " ...", l).strip() for l in linhas[j + 1:]])
    out = [f"**{linhas[0].rstrip('.')}.**\n{{ .centro }}", ementa]
    ps = [re.sub(r"(?<=[A-Z])- (?=[A-Z])", "-", p).replace("Batayporã/ MS", "Batayporã/MS") for p in ps]  # quebra de linha
    ps = [p.replace("contrári0", "contrário") for p in ps]  # zero no lugar do "o" (LC 83/2026)
    citacao, k = [], 0
    while k < len(ps):
        p = ps[k]
        cap = re.fullmatch(r"CAPÍTULO ([IVXL]+)", p)
        m = re.match(r"Art\. ?(\d+) ?(º\.?|\.)\s*-?\s*(.*)", p)
        if citacao or re.match(r"“Art\.", p):
            if p != "..." or citacao[-1] != "...":
                if not (p == "..." and citacao[-1].endswith("...")):
                    citacao.append(p)
            if re.search(r"”\.?(?: ?\(NR\))?\.?$", p):
                out.append("\n>\n".join(f"> {c}" for c in citacao))
                citacao = []
        elif cap:
            k += 1
            out.append(f"## CAPÍTULO {cap.group(1)} — {ps[k]} {{ .centro }}")
        elif m:
            out.append(f"**Art. {m.group(1)}{m.group(2)}** {m.group(3)}\n{{ #art-{m.group(1)} }}")
        elif p in ato.ASSINA:
            k += 1
            out += [f"**{p}**\n{{ .centro }}", f"{ps[k]}\n{{ .centro }}"]
        else:
            out.append(p)
        k += 1
    if citacao:
        raise SystemExit("citação sem fechar as aspas: " + citacao[0])
    return "\n\n".join(out) + "\n", ementa.strip().strip("“”\".").strip() + "."


def por_no_indice(indice, arq, linha, primeiro):
    t = indice.read_text()
    t = re.sub(rf"^\| \[[^\]]*\]\({re.escape(arq)}\).*\n", "", t, flags=re.M)
    linhas = t.rstrip("\n").split("\n")
    i = next(k for k, l in enumerate(linhas) if l.startswith("|---")) + 1
    # leis ordinárias: da mais nova para a mais antiga; complementares: ao contrário
    chave = lambda l: int(re.search(r"nº (\d+)/", l).group(1))  # noqa: E731
    fim = i
    while fim < len(linhas) and linhas[fim].startswith("| ["):
        if primeiro and chave(linhas[fim]) < chave(linha):
            break
        fim += 1
    linhas.insert(fim, linha)
    indice.write_text("\n".join(linhas) + "\n")


def por_no_menu(caminho, primeiro):
    t = MENU.read_text()
    if f'"{caminho}"' in t:
        return
    pasta, arq = caminho.rsplit("/", 1)
    prefixo = re.match(r"[a-z]+-", arq).group(0)
    itens = list(re.finditer(rf'^( *)"{re.escape(pasta)}/{prefixo}(\d+)-\d{{4}}\.md",\n', t, flags=re.M))
    n = int(re.search(r"\d+", arq).group(0))
    nova = f'{itens[0].group(1)}"{caminho}",\n'
    if primeiro:
        pos = next(m.start() for m in itens if int(m.group(2)) < n)
    else:
        pos = itens[-1].end()
    MENU.write_text(t[:pos] + nova + t[pos:])


def montar(edicao, pedido):
    tipo, n, ini, fim, *resto = pedido.split(":")
    n = int(n)
    info = json.loads((baixar.FONTES / ato.ano_ed(edicao) / "edicoes" / f"{edicao}.json").read_text())
    md, ementa = corpo(linhas_do_ato(edicao, tipo, n), tipo)
    if baixar.omitir(md) != md:
        raise SystemExit(f"{pedido}: o texto tem número de documento pessoal")
    m = re.search(r"(\d{1,2})º? de (\w+) de (\d{4})", md.split("\n")[0])
    ano = m.group(3)
    data = f"{ano}-{ato.MESES.index(m.group(2).lower()) + 1:02d}-{int(m.group(1)):02d}"
    if tipo == "lei":
        titulo, pasta, arq = f"Lei nº {n}/{ano}", f"leis-ordinarias/{ano}", f"lei-{n}-{ano}.md"
    else:
        titulo, pasta, arq = f"Lei Complementar nº {n:03d}/{ano}", resto[0], f"lc-{n:03d}-{ano}.md"
    pagina = DOCS / pasta / arq
    i = md.index("\n**Art.")
    if "\n## CAP" in md:
        i = min(i, md.index("\n## CAP"))
    md = md[:i] + links(md[i:], pagina)
    br = lambda d: f"{d[8:]}/{d[5:7]}/{d[:4]}"  # noqa: E731
    pags = f"pág. {ini}" if ini == fim else f"págs. {ini} a {fim}"
    url = f"{info['url']}#page={ini}"
    pagina.write_text(f"""---
title: "{titulo}"
data: {data}
ementa: "{ementa.replace('"', "'")}"
extracao: "{DIARIO}"
revisao: pendente
publicacao:
  - diario: "{DIARIO}"
    edicao: {info['edicao']}
    data: {info['data']}
    paginas: "{pags}"
    tipo: "publicação"
    link: "{url}"
hide:
  - toc
---

# {titulo}

> {ementa}

**Publicação:** {DIARIO} [nº {info['edicao']}, de {br(info['data'])}, {pags}]({url}){{ target="_blank" rel="noopener" }}.

!!! warning "Aviso"
    Este texto não substitui o publicado no Diário Oficial da Assomasul.

{ato.MARCA}

{md}""")
    por_no_indice(DOCS / pasta / "index.md", arq, f"| [{titulo}]({arq}) | {br(data)} | {ementa} | Diário Oficial |", tipo == "lei")
    por_no_menu(f"{pasta}/{arq}", tipo == "lei")
    if tipo == "lei":  # total do ano na tabela de Leis Ordinárias
        total = len(list((DOCS / pasta).glob("lei-*.md")))
        g = DOCS / "leis-ordinarias/index.md"
        g.write_text(re.sub(rf"(\| \[{ano}\]\({ano}/index\.md\) \| )\d+", rf"\g<1>{total}", g.read_text()))
    print(f"{titulo}, de {br(data)}: {pagina.relative_to(ato.RAIZ)}")


if __name__ == "__main__":
    for p in sys.argv[2:]:
        montar(sys.argv[1], p)
