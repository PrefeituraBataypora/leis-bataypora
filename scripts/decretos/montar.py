"""Monta as páginas dos decretos de um ano a partir das respostas do Gemini (trabalho/saidaNNN.json).

Para cada decreto grava docs/decretos/ANO/decreto-N-ANO.md (cabeçalho, ementa, aviso de revisão, avisos de
anulação/retificação/republicação, botões de download e o texto com âncoras #art-N e links para as leis e
decretos citados que estão no site). O PDF assinado vai para docs/assets/decreto-N-ANO/ (comprimido) quando o
texto não tem documentos pessoais. Depois refaz docs/decretos/ANO/index.md, docs/decretos/index.md, o menu
(zensical.toml) e os avisos de revogação/alteração entre decretos do site.

Uso: python3 scripts/decretos/montar.py 2025
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diario"))
import indice  # noqa: E402  (scripts/diario/indice.py)

ANO = sys.argv[1]
RAIZ = Path(__file__).resolve().parents[2]
DOCS = RAIZ / "docs"
DEC = DOCS / "decretos"
FONTES = Path.home() / "Documents/leis-bataypora-fontes/decretos" / ANO
TRAB = FONTES / "trabalho"
ANOS_AVISO_DIARIO = {"2023", "2024", "2025", "2026"}  # anos em que todo decreto leva o aviso curto, mesmo os transcritos do arquivo da prefeitura
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
         "novembro", "dezembro"]


def slug(n, ano=ANO):
    return f"decreto-{n}-{ano}"


def br(data):
    a, m, d = data.split("-")
    return f"{d}/{m}/{a}"


def yaml(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def publicacoes(n, data_decreto=None):
    """Publicações do decreto no Diário Oficial: as que o Gemini achou nos PDFs da pasta da prefeitura
    (publicacao/saidaNNN.json, de publicacoes.py) e as das edições do Diário baixadas (scripts/diario/indice.py)."""
    s = FONTES / "publicacao" / f"saida{n:03d}.json"
    gemini = (json.loads(s.read_text()).get("structured_output") or {}).get("publicacoes", []) if s.exists() else []
    return indice.juntar(gemini, indice.do_diario("decreto", n, ANO), data_ato=data_decreto, aviso=f"Decreto {n}/{ANO}")


linha_publicacao, coluna_publicacao, yaml_publicacao = indice.linhas_md, indice.coluna, indice.yaml_front


def botoes(rel):
    b = f"../../baixar/decretos/{ANO}/{rel}"
    return ("Baixar: " + " ".join(f"[{nome}]({b}{ext}){{ .md-button download=\"{rel}{dl}\" }}" for nome, ext, dl in (
        ("PDF", ".pdf", ".pdf"), ("Word (.docx)", ".docx", ".docx"), ("Texto (.txt)", ".txt", ".txt"),
        ("Markdown (.md)", ".md.txt", ".md"))))


def ancoras(corpo):
    out = []
    for b in corpo.strip().split("\n\n"):
        m = re.match(r"^\*\*Art\.? ?(\d+)", b)
        if m and "{ #art-" not in b:
            b += f"\n{{ #art-{m.group(1)} }}"
        out.append(b)
    return "\n\n".join(out)


DATA = r"(?:\s*/\s*(\d{4}|\d{2})\b|,?\s*de\s*\d{1,2}º?\s*de\s*[a-zç]+\s*de\s*(\d{4}))"
LEI = re.compile(r"(?<!\[)(Lei(?: Ordinária)?(?: Municipal)?\s*n?\.?[º°o]?\.?\s*(\d{1,2}\.?\d{3}|\d{1,4})" + DATA + ")", re.I)
LC = re.compile(r"(?<!\[)(Lei Complementar(?: Municipal)?\s*n?\.?[º°o]?\.?\s*(\d{1,3})" + DATA + ")", re.I)
ORGANICA = re.compile(r"(?<!\[)(Lei Orgânica(?: Municipal| do Município(?: de Batayporã(?:-MS)?)?)?)(?![^\[]*\])")
# leis complementares: as páginas ficam em várias seções (codigo-tributario/lc-001-1991.md, estatuto-servidores/...)
LCS = {(int(p.stem.split("-")[1]), int(p.stem.split("-")[2])): p.relative_to(DOCS).as_posix()
       for p in DOCS.glob("*/lc-*-*.md") if "baixar" not in p.parts}


def ano4(a):
    a = int(a)
    return a if a > 999 else (1900 + a if a >= 50 else 2000 + a)
DECRETO = re.compile(r"(?<!\[)(Decreto(?: Municipal)?\s*n\.?[º°o]?\.?\s*(\d{1,3})"
                     r"(?:\s*[/.]\s*(\d{4})|,?\s*de\s*\d{1,2}º?\s*de\s*[a-zç]+\s*de\s*(\d{4})))", re.I)


def links(corpo, n_proprio):
    def lei(m):
        num, ano = int(m.group(2).replace(".", "")), ano4(m.group(3) or m.group(4))
        alvo = DOCS / "leis-ordinarias" / str(ano) / f"lei-{num}-{ano}.md"
        return f"[{m.group(1)}](../../leis-ordinarias/{ano}/lei-{num}-{ano}.md)" if alvo.exists() else m.group(1)

    def lc(m):
        alvo = LCS.get((int(m.group(2)), ano4(m.group(3) or m.group(4))))
        return f"[{m.group(1)}](../../{alvo})" if alvo else m.group(1)

    def organica(m):
        return f"[{m.group(1)}](../../lei-organica/lei-organica.md)"

    def dec(m):
        num, ano = int(m.group(2)), m.group(3) or m.group(4)
        if ano == ANO and num == n_proprio:
            return m.group(1)
        alvo = DEC / ano / f"{slug(num, ano)}.md"
        rel = f"{slug(num, ano)}.md" if ano == ANO else f"../{ano}/{slug(num, ano)}.md"
        return f"[{m.group(1)}]({rel})" if alvo.exists() or (ano == ANO and any((TRAB / f"{p}{num:03d}.json").exists() for p in ("saida", "diario"))) else m.group(1)

    bs = corpo.split("\n\n")
    out = [bs[0]]  # a linha do título fica sem link
    for b in bs[1:]:
        if b.startswith(("|", "{")):
            out.append(b)
            continue
        b = LC.sub(lc, b)
        b = LEI.sub(lei, b)
        b = ORGANICA.sub(organica, b)
        out.append(DECRETO.sub(dec, b))
    return "\n\n".join(out)


def origem(w):
    linhas = (w / "arquivos.txt").read_text().splitlines() if (w / "arquivos.txt").exists() else []
    doc = next((l.split(" <- ", 1)[1] for l in linhas if l.startswith("texto.md <- ")), None)
    pdf = next((l.split(" <- ", 1)[1] for l in linhas if l.startswith("pg-*.png <- ")), None)
    return doc, pdf


def publicar_pdf(n, pdf, corpo):
    """Copia (comprimido) o PDF do decreto inteiro para docs/assets, se não for extrato e não houver dados pessoais."""
    if not pdf or "EXTRATO" in pdf.upper() or "[omitido]" in corpo:
        return None
    src = FONTES / "orig" / pdf
    texto = subprocess.run(["pdftotext", str(src), "-"], capture_output=True, text=True).stdout
    # CPF inteiro ou parcialmente mascarado pelo Diário (123.456.XXX-XX, ***.456.789-**) ou RG: cópia não publicada
    if re.search(r"\d{3}\.\d{3}\.[\dXx*]{3}-[\dXx*]{2}|[Xx*]{3}\.\d{3}\.\d{3}-[\dXx*]{2}|C[ée]dula de Identidade|\bRG\b",
                 texto):
        return None
    destino = DOCS / "assets" / slug(n) / f"{slug(n)}.pdf"
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists():
        subprocess.run(["gs", "-q", "-sDEVICE=pdfwrite", "-dPDFSETTINGS=/ebook", "-dColorImageResolution=110",
                        "-dGrayImageResolution=110", "-dMonoImageResolution=200", "-dDownsampleColorImages=true",
                        "-dDownsampleGrayImages=true", "-dNOPAUSE", "-dBATCH", f"-sOutputFile={destino}", str(src)],
                       check=True)
        if destino.stat().st_size > src.stat().st_size:  # comprimido ficou maior: usa o original
            destino.write_bytes(src.read_bytes())
    return f"../../assets/{slug(n)}/{slug(n)}.pdf"


def pagina(n, r):
    w = TRAB / f"w{n:03d}"
    doc, pdf = origem(w)
    corpo = links(ancoras(r["corpo"]), n)
    link_pdf = publicar_pdf(n, pdf, r["corpo"])
    if r.get("_diario"):  # trabalho/diarioNNN.json: o arquivo da prefeitura está vazio; texto tirado do Diário
        x = r["_diario"]
        url = indice.link({"diario": indice.ASSOMASUL, "edicao": x["edicao"], "pagina_inicial": x["pagina_inicial"],
                           "arquivo_edicao": x.get("arquivo_edicao")})
        ref = f"nº {x['edicao']}, de {br(x['data'])}, {indice.paginas(x)}"
        fonte = ("Transcrito da publicação no Diário Oficial dos Municípios (Assomasul) "
                 + (f"[{ref}]({url}){indice.NOVA_ABA}" if url else ref)
                 + ", " + x.get("motivo", "porque o arquivo do decreto na pasta da prefeitura está vazio") + ",")
        extracao, fonte_doc = "Diário Oficial dos Municípios (Assomasul)", x.get("arquivo_prefeitura", "")
    elif doc:
        fonte = f"Transcrito do arquivo .doc da prefeitura"
        fonte += f", conferido com a [cópia assinada]({link_pdf})," if link_pdf else ""
        extracao, fonte_doc = "documento .doc da prefeitura", doc
    else:
        fonte = f"Transcrito da [cópia assinada]({link_pdf})" if link_pdf else "Transcrito da cópia assinada"
        extracao, fonte_doc = "PDF da prefeitura", pdf
    aviso = f'!!! warning "Texto em revisão"\n    ' + (
        "Este texto não substitui o publicado no Diário Oficial da Assomasul." if r.get("_diario") or ANO in ANOS_AVISO_DIARIO
        else f"{fonte} e **ainda em revisão**.")
    if "[omitido]" in r["corpo"]:
        aviso += (" Os números de documentos pessoais (CPF e RG) foram omitidos; por isso a cópia assinada não é "
                  "publicada.")
    def titulo(a):
        tipo = a["tipo"][:1].upper() + a["tipo"][1:]
        return f"{tipo} ({br(a['data'])})" if re.match(r"\d{4}-\d\d-\d\d$", a["data"]) else tipo
    notas = [f'!!! info "{titulo(a)}"\n    {a["texto"]}' for a in r["avisos"]]
    ementa = r["ementa"].strip().strip('“”"').rstrip(".") + "."
    pubs = publicacoes(n, r["data"])
    cab = ["---", f'title: "Decreto nº {n}/{ANO}"', f"data: {r['data']}", f"ementa: {yaml(ementa)}",
           f"extracao: {yaml(extracao)}", *([f"fonte_doc: {yaml(fonte_doc + ' (arquivo da prefeitura)')}"] if fonte_doc else []),
           "revisao: pendente"] + yaml_publicacao(pubs) + ["hide:", "  - toc", "---", "", f"# Decreto nº {n}/{ANO}", "",
           f"> {ementa}", ""] + linha_publicacao(pubs) + [aviso, ""] + [x for nt in notas for x in (nt, "")] + [botoes(slug(n)), ""]
    texto = "\n".join(cab) + "\n" + corpo.rstrip() + "\n"
    # ajustes.json (opcional, na pasta de trabalho): [[antes, depois], ...] para erros do original, como um ano errado
    if (w / "ajustes.json").exists():
        for antes, depois in json.loads((w / "ajustes.json").read_text()):
            texto = texto.replace(antes, depois)
    # anexos-diario.md (opcional): anexos que não estão no arquivo da prefeitura, transcritos do Diário (Decreto 5/2025)
    if (w / "anexos-diario.md").exists():
        texto += "\n" + (w / "anexos-diario.md").read_text().rstrip() + "\n"
    return texto, ementa


def sem_texto(com_resposta):
    """Decretos cujo .doc na pasta da prefeitura só tem o papel timbrado (os da contabilidade) e números cobertos por
    um arquivo "DECRETO 023.2025 AO 025.2025": página com o aviso "Texto não disponível"."""
    import unicodedata
    arqs = {}
    for a in sorted((FONTES / "orig").iterdir()):
        nome = unicodedata.normalize("NFC", a.name)
        m = re.match(rf"DECRETO (\d{{2,3}})\.{ANO}(?:\s*(E|A0|AO|A)\s*(\d{{2,3}})\.{ANO})?", nome, re.I)
        if not m or int(m.group(1)) == 0 or "RESERVA" in nome.upper():  # "DECRETO 029.2021-RESERVA": número não usado
            continue
        a, b = int(m.group(1)), int(m.group(3) or m.group(1))
        for n in ([a, b] if (m.group(2) or "").upper() == "E" else range(a, b + 1)):
            arqs.setdefault(n, []).append(nome)
    linhas = []
    for n in sorted(arqs):
        if n in com_resposta:
            continue
        arq = min(arqs[n], key=len)
        m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", arq)
        data = f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m and m.group(3) == ANO else None
        assunto = "Decreto da contabilidade (o assunto não consta no nome do arquivo)." if "CONTAB" in arq.upper() else \
            re.sub(r"^DECRETO [\d.]+(?:\s*(?:E|A0|AO|A)\s*[\d.]+)?-?\s*", "", arq.rsplit(".", 1)[0], flags=re.I).strip(" -").capitalize() + "."
        mm = re.match(r"DECRETO (\d{2,3})\.\d{4}\s*(E|A0|AO|A)\s*(\d{2,3})", arq, re.I)
        if len(arqs[n]) == 1 and mm:
            liga = "e" if mm.group(2).upper() == "E" else "a"
            cobre = f" O arquivo reúne os decretos {int(mm.group(1))} {liga} {int(mm.group(3))}."
        else:
            cobre = ""
        obs = (" A data vem do nome do arquivo." if data else " A data não aparece no nome do arquivo e fica em branco "
               "até a transcrição.")
        titulo = f"Decreto nº {n}/{ANO}"
        pubs = publicacoes(n, data)
        cab = ["---", f'title: "{titulo}"'] + ([f"data: {data}"] if data else []) + [
            f"ementa: {yaml(assunto)}", 'extracao: "sem texto"',
            f"fonte_doc: {yaml(arq + ' (arquivo da prefeitura, vazio)')}", "revisao: pendente"] + yaml_publicacao(pubs) + [
            "hide:", "  - toc", "---", "", f"# {titulo}", "", f"> {assunto}", ""] + linha_publicacao(pubs) + [
            '!!! warning "Texto não disponível"',
            f"    O arquivo deste decreto na pasta da prefeitura (“{arq}”) está vazio: tem só o papel timbrado com o "
            f"brasão.{cobre}{obs} O texto ainda não foi transcrito; ele pode ser obtido na publicação do Diário Oficial "
            "dos Municípios (Assomasul) ou com a contabilidade da prefeitura.", ""]
        (DEC / ANO / f"{slug(n)}.md").write_text("\n".join(cab))
        linhas.append((data, n, assunto))
    return linhas


def menu(paginas):
    toml = RAIZ / "zensical.toml"
    t = toml.read_text()
    bloco = [f'  {{ "Decretos" = [', '    "decretos/index.md",']
    for ano in sorted({p.parent.name for p in paginas} | {d.name for d in DEC.iterdir() if d.is_dir()}, reverse=True):
        nums = sorted((int(p.stem.split("-")[1]) for p in (DEC / ano).glob("decreto-*.md")), reverse=True)
        bloco += [f'    {{ "{ano}" = [', f'      "decretos/{ano}/index.md",'] + \
                 [f'      "decretos/{ano}/{slug(x, ano)}.md",' for x in nums] + ["    ] },"]
    bloco.append("  ] },")
    novo = "\n".join(bloco) + "\n"
    t = re.sub(r'(?ms)^  \{ "Decretos" = \[\n.*?^  \] \},\n', "", t)  # tira o bloco antigo
    i = t.index('  { "Leis" = [')  # a aba dos decretos vem logo depois da aba Leis (scripts/abas.py)
    j = re.compile(r"(?m)^  \] \},\n").search(t, i).end()
    toml.write_text(t[:j] + novo + t[j:])


def revogacoes():
    """Avisos de revogação/alteração nos decretos do site, a partir das respostas do Gemini de todos os anos (um decreto
    de 2025 que revoga um de 2024 põe o aviso na página de 2024). Pode rodar de novo sem duplicar."""
    for trab in sorted(FONTES.parent.glob("*/trabalho")):
        ano_de = trab.parent.name
        for s in sorted(trab.glob("saida*.json")) + sorted(trab.glob("diario*.json")):  # diario: transcritos do Diário
            r = json.loads(s.read_text()).get("structured_output")
            if not r:
                continue
            n = int(re.sub(r"\D", "", s.stem))
            if not (DEC / ano_de / f"{slug(n, ano_de)}.md").exists():
                continue
            for tipo, lista in (("revoga", r["revoga"]), ("altera", r["altera"])):
                for x in lista:
                    a = str(x["ano"])
                    p = DEC / a / f"{slug(x['numero'], a)}.md"
                    if not x["norma"].lower().startswith("decreto") or not p.exists() or (a, x["numero"]) == (ano_de, n):
                        continue
                    rel = f"{slug(n, ano_de)}.md" if a == ano_de else f"../{ano_de}/{slug(n, ano_de)}.md"
                    total = tipo == "revoga" and re.search(r"todos|totalidade|íntegra|inteiro", x["o_que"], re.I)
                    cab = '!!! danger "Decreto revogado"' if total else (
                        f'!!! info "{"Revogado em parte" if tipo == "revoga" else "Alterado"} pelo Decreto nº {n}/{ano_de}"')
                    frase = (f"Revogado {x['o_que']} pelo [Decreto nº {n}/{ano_de}]({rel})." if tipo == "revoga" else
                             f"O [Decreto nº {n}/{ano_de}]({rel}) alterou {x['o_que']}.")
                    bs = p.read_text().rstrip("\n").split("\n\n")
                    if any(b.startswith(cab) and slug(n, ano_de) in b for b in bs):
                        continue
                    k = next((k for k, b in enumerate(bs) if b.startswith("Baixar: ")), len(bs))  # sem texto: no fim
                    bs.insert(k, cab + "\n    " + frase)
                    p.write_text("\n\n".join(bs) + "\n")


def main():
    (DEC / ANO).mkdir(parents=True, exist_ok=True)
    saidas, linhas = {}, []
    for s in sorted(TRAB.glob("saida*.json")):
        d = json.loads(s.read_text())
        r = d.get("structured_output")
        if d.get("status") != "SUCCESS" or not r:
            print("sem resposta:", s.name)
            continue
        n = int(s.stem[5:])
        if r["numero"] != n:
            print(f"AVISO: {s.name} diz Decreto nº {r['numero']}")
        saidas[n] = r
    for s in sorted(TRAB.glob("diario*.json")):  # decretos com arquivo vazio, transcritos do Diário Oficial
        n = int(s.stem[6:])
        d = json.loads(s.read_text())
        if n not in saidas or d["diario"].get("prevalece"):  # "prevalece": o arquivo da pasta não é o texto publicado
            saidas[n] = dict(d["structured_output"], _diario=d["diario"])
    for n, r in saidas.items():
        texto, ementa = pagina(n, r)
        (DEC / ANO / f"{slug(n)}.md").write_text(texto)
        linhas.append((r["data"], n, ementa))
    revogacoes()
    linhas += sem_texto(saidas)
    linhas.sort(key=lambda x: x[1], reverse=True)
    (DEC / ANO / "index.md").write_text(
        f'---\ntitle: "Decretos de {ANO}"\nhide:\n  - toc\n---\n\n# Decretos de {ANO}\n\n| Norma | Data | Ementa | Publicação |\n|---|---|---|---|\n'
        + "".join(f"| [Decreto nº {n}/{ANO}]({slug(n)}.md) | {br(d) if d else '—'} | {e} | {coluna_publicacao(publicacoes(n))} |\n"
                  for d, n, e in linhas))
    anos = sorted((d.name for d in DEC.iterdir() if (d / "index.md").exists()), reverse=True)
    # quantos decretos cada ano tem: as linhas da tabela do índice do ano (inclusive os que estão sem texto)
    qtd = {a: sum(l.startswith("| [Decreto") for l in (DEC / a / "index.md").read_text().splitlines()) for a in anos}
    (DEC / "index.md").write_text(
        '---\ntitle: "Decretos"\nhide:\n  - toc\n---\n\n# Decretos\n\nDecretos do Poder Executivo Municipal de '
        "Batayporã, separados pelo ano de publicação. Escolha o ano no menu ou na tabela abaixo.\n\n"
        "| Ano | Decretos |\n|---|---:|\n"
        + "".join(f"| [{a}]({a}/index.md) | {qtd[a] or '—'} |\n" for a in anos))
    menu(list((DEC / ANO).glob("decreto-*.md")))
    subprocess.run([sys.executable, str(RAIZ / "scripts/revogados.py")] + [str(p) for p in DEC.glob("*/decreto-*.md")],
                   check=True)
    print(len(saidas), "decretos montados")


main()
