"""Monta as páginas das portarias de um ano a partir do texto do Diário Oficial dos Municípios (Assomasul).

As portarias são as listadas pelo Gemini em FONTES/diario/AAAA/atos (scripts/diario/gemini-atos.sh); o texto vem de
FONTES/diario/AAAA/texto, já com CPF/RG mascarados (scripts/diario/textos.py), recortado por extrair.py. Prefeitura e
Câmara têm numeração própria: docs/portarias/AAAA/portaria-N-AAAA.md e portaria-camara-N-AAAA.md. Uma portaria
publicada mais de uma vez (republicação) mostra a última versão e, abaixo, as anteriores; outro ato com o mesmo
número (texto bem diferente do da primeira publicação) fica de fora, com AVISO, até o Diário corrigir. Depois refaz docs/portarias/AAAA/index.md, docs/portarias/index.md e o bloco "Portarias" do menu.

Uso: python3 scripts/portarias/montar.py 2026 01 [02 ...]   (os meses a incluir; os já montados continuam; com 12,
entram também as do ano publicadas no ano seguinte)
"""
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diario"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import indice  # noqa: E402
import baixar  # noqa: E402  (scripts/diario/baixar.py: omitir() mascara CPF/RG)
from extrair import do_ano_seguinte, portarias, recorte, sem_titulo  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
DOCS = RAIZ / "docs"
POR = DOCS / "portarias"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
         "novembro", "dezembro"]
NOVO = re.compile(r"^(Art\.?\s*\d|Parágrafo|§|[IVXL]+\s*[-–—]|[a-z]\)|RESOLVE|DECRETA|O PREFEITO|CONSIDERANDO|"
                  r"\d{1,2}º? de [a-zç]+\s*[-–]|Das \d)", re.I)
SECAO = re.compile(r"(DA|DAS|DO|DOS) [A-ZÀ-ÚÇ ,]+")  # "DAS ATRIBUIÇÕES", "DO MANDATO" (Portaria 192/2026)
FUNCAO = re.compile(r"(Titular|Suplente|Enfermeir[oa]|Agente Comunitári[oa] de Saúde)\s*:")
# com o mês da data: "Batayporã-MS, 01 de setembro de 2026." (não "Batayporã-MS, para o ano letivo de 2027.", linha
# quebrada no meio de um artigo da Resolução SECEL 018/2026)
FECHO = re.compile(r"^(?!Batayporã, atendendo)(Batayporã|Prefeitura Municipal de Batayporã|Gabinete d[ao])\b(?=.*(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)|.*\d{1,2}/\d{1,2}/\d{4}).*(\d{4}|mil e [a-zà-ú ]+)\.?$", re.I)


MANUAL = Path.home() / "Documents/leis-bataypora-fontes/portarias"


# links para os atos citados (mesmas regras de scripts/decretos/montar.py, mais as outras portarias do site)
DATA = r"(?:\s*/\s*(\d{4}|\d{2})\b|,?\s*de\s*\d{1,2}º?\s*de\s*[a-zç]+\s*(?:de\s*)?(\d{4}))"
NUM = r"\s*(?:n|N)?\.?[º°o]?\.?\s*[-–]?\s*"  # "nº", "nº.", "n.º"
# "Lei de reestruturação n°. 1.360, de 12 de junho de 2024" (resoluções do CMS)
LEI = re.compile(r"(?<!\[)(Lei(?: Ordinária)?(?: Municipal)?(?: de reestruturação)?" + NUM + r"(\d{1,2}\.?\d{3}|\d{1,4})" + DATA + ")", re.I)
LC = re.compile(r"(?<!\[)(Lei Complementar(?: Municipal)?" + NUM + r"(\d{1,3})" + DATA + ")", re.I)
EMENDA = re.compile(r"(?<!\[)(Emenda à Lei Orgânica(?: Municipal| do Município)?" + NUM + r"(\d{1,3})" + DATA + ")", re.I)
ORGANICA = re.compile(r"(?<!\[)(?<!Emenda à )(Lei Orgânica(?: Municipal| do Município(?: de Batayporã(?:-MS)?)?)?)(?![^\[]*\])")
DECRETO = re.compile(r"(?<!\[)(Decreto(?: Municipal)?" + NUM + r"(\d{1,3})" + DATA + ")", re.I)
PORTARIA = re.compile(r"(?<!\[)(Portaria" + NUM + r"(\d{1,3})" + DATA + ")", re.I)
PORTARIAS = re.compile(r"(\b[Pp]ortarias\s+)([^.;:]*)")
NUM_ANO = re.compile(r"(?<![\d\[/])(0*(\d{1,3})/(\d{4}))(?![\d\]])")


class _Num:  # adapta o achado de NUM_ANO ao formato que port() espera (grupos 1 a 4)
    def __init__(self, m):
        self.m = m

    def group(self, i):
        return {1: self.m.group(1), 2: self.m.group(2), 3: self.m.group(3), 4: None}[i]


LCS = {(int(p.stem.split("-")[1]), int(p.stem.split("-")[2])): p.relative_to(DOCS).as_posix()
       for p in DOCS.glob("*/lc-*-*.md") if "baixar" not in p.parts}


ORG_TEXTO = (DOCS / "lei-organica/lei-organica.md").read_text()


def ano4(a):
    a = int(a)
    return a if a > 999 else (1900 + a if a >= 50 else 2000 + a)


def links(md, ano, s_proprio):
    """"Lei Complementar nº 020/2012" vira [Lei Complementar nº 020/2012](../../plano-cargos/lc-020-2012.md); só liga para
    páginas que existem. O título, as tabelas e as citações que já têm link ficam como estão."""
    def pag(rel, texto):
        return f"[{texto}](../../{rel})" if (DOCS / rel).exists() else texto

    def lei(m):
        n, a = int(m.group(2).replace(".", "")), ano4(m.group(3) or m.group(4))
        return pag(f"leis-ordinarias/{a}/lei-{n}-{a}.md", m.group(1))

    def lc(m):
        alvo = LCS.get((int(m.group(2)), ano4(m.group(3) or m.group(4))))
        return f"[{m.group(1)}](../../{alvo})" if alvo else m.group(1)

    def emenda(m):  # as emendas ficam no fim da página da Lei Orgânica, com âncora #emenda-NNN-AAAA
        ancora = f"emenda-{int(m.group(2)):03d}-{ano4(m.group(3) or m.group(4))}"
        return f"[{m.group(1)}](../../lei-organica/lei-organica.md#{ancora})" if "{ #" + ancora in ORG_TEXTO else m.group(1)

    def dec(m):
        n, a = int(m.group(2)), ano4(m.group(3) or m.group(4))
        return pag(f"decretos/{a}/decreto-{n}-{a}.md", m.group(1))

    def port(m):
        n, a = int(m.group(2)), ano4(m.group(3) or m.group(4))
        alvo = f"portaria-{n}-{a}"
        if alvo == s_proprio:
            return m.group(1)
        return pag(f"portarias/{a}/{alvo}.md", m.group(1))

    bs = md.split("\n\n")
    out = bs[:1]
    for b in bs[1:]:
        if not b.startswith(("|", "{")):
            b = LC.sub(lc, b)
            b = LEI.sub(lei, b)
            b = EMENDA.sub(emenda, b)
            b = ORGANICA.sub(lambda m: f"[{m.group(1)}](../../lei-organica/lei-organica.md)", b)
            b = DECRETO.sub(dec, b)
            if "camara" not in s_proprio:  # a Câmara tem numeração própria; "Portaria nº X" nela é da Câmara
                b = PORTARIA.sub(port, b)
                # "as portarias 168/2025, 086/2025 item 07, 84/2026, 53/2026" (Portaria 138/2026): um link por número
                b = PORTARIAS.sub(lambda m: m.group(1) + NUM_ANO.sub(lambda k: port(_Num(k)), m.group(2)), b)
        out.append(b)
    return "\n\n".join(out)


def slug(n, ano, orgao):
    return f"portaria-{'camara-' if orgao.lower().startswith('c') else ''}{n}-{ano}"


def titulo(n, ano, orgao):
    return f"Portaria nº {n}/{ano}" + (" da Câmara Municipal" if orgao.lower().startswith("c") else "")


def br(data):
    a, m, d = data.split("-")
    return f"{d}/{m}/{a}"


def yaml(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def limpa(l):
    l = re.sub(r"(Administra[çc][ãa]o)(?:\s*e\s*|(?=Finan))(Finan[çc]as)", lambda m: m[1] + (" e " if len(m[0]) > len(m[1] + m[2]) else " ") + m[2], l)  # "AdministraçãoeFinanças" (pdftotext)
    l = re.sub(r"\bPrefeitoMunicipal\b", "Prefeito Municipal", l)
    l = l.replace("\u200b", "")  # espaços invisíveis antes da assinatura (Portarias 131 e 165/2022)
    l = re.sub(r"^ESOLVE:", "RESOLVE:", l)  # Portaria 183/2022
    l = re.sub(r"^\d+\.\s+(Art\.? \dº)", r"\1", l)  # a lista numerada seguiu pelos artigos (Portaria 100/2022)
    l = re.sub(r"\bO PR EFEITO\b", "O PREFEITO", l)  # Portaria 4/2022
    return re.sub(r"\bde(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b",
                  r"de \1", l)  # "mês demarço" (Portaria 75/2026)


def paragrafos(linhas):
    """Junta as linhas quebradas do PDF em parágrafos."""
    ps = []
    linhas = list(linhas)
    for i, l in enumerate(linhas):
        # "15.     ELISANGELA ..., ocupando o cargo de Fisioterapeuta   II" (Portaria 121/2022): item de lista com o
        # texto justificado, não tabela
        if re.match(r"\d+\.\s{3,}[A-ZÀ-Ú]", l.strip()):
            l = re.sub(r"\s{2,}", " ", l)
        l = limpa(re.sub(r"\s{2,}", " ", l)) if len(re.split(r"\s{3,}", l)) < 3 else l
        seguinte = linhas[i + 1].strip() if i + 1 < len(linhas) else ""
        # "...serão distribuídos:" / "Presidente, 1° e 2° membro, respectivamente." (uma linha só depois dos dois-pontos)
        fim_de_frase = ps and ps[-1].endswith(":") and l.endswith(".") and not l.endswith(";") and \
            (not seguinte or NOVO.match(seguinte)) and not (ps[-1].endswith("segue:") or "abaixo" in ps[-1][-80:])
        # composição de comissão: "SECRETARIA MUNICIPAL DE SAÚDE" / "Titular: ..." / "Suplente: ..." (Portaria 92/2026)
        item = FUNCAO.match(l) or SECAO.fullmatch(l) or (ps and SECAO.fullmatch(ps[-1])) or (
            ps and l.isupper() and len(l) > 8 and (FUNCAO.match(ps[-1]) or re.search(r"[.;:]$", ps[-1])))
        if ps and not item and not NOVO.match(l) and (not re.search(r"([.;:]|[;,] e)$", ps[-1]) or l[:1].islower()
                                         or l in ("e", "e;") or fim_de_frase
                                         # "...196/2023, e" / "88/2024." (Portarias 84 e 85/2025)
                                         or (ps[-1].endswith(", e") and re.match(r"\d+/\d{4}\.?$", l))) \
                and len(re.split(r"\s{3,}", l)) < 3 and len(re.split(r"\s{3,}", ps[-1])) < 3:
            ps[-1] += " " + l
        else:
            ps.append(l)
    return ps


def negrito(p):
    # ordinal até o 9º, cardinal do 10 em diante ("Art. 10.")
    p = re.sub(r"^Art\.?\s*(\d+)\s*[º°o]?\s*\.?\s*([-–—]?)\s*", lambda m: f"**Art. {m.group(1)}{'º' if int(m.group(1)) < 10 else '.'}** "
               f"{m.group(2) + ' ' if m.group(2) else ''}", p)
    p = re.sub(r"^Parágrafo [Úú]nico\s*[.:]?\s*", "**Parágrafo único.** ", p, flags=re.I)
    p = re.sub(r"^(RESOLVE|DECRETA)\s*:?\s*$", r"**\1:**", p)
    p = p.replace("O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL,",
                  "**O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL**,")
    return p


def tabela(ps):
    """Linhas com colunas separadas por 3+ espaços viram tabela (a primeira é o cabeçalho)."""
    out, bloco = [], []
    for p in ps + [""]:
        cols = re.split(r"\s{3,}", p.strip())
        if len(cols) >= 3:
            bloco.append(cols)
            continue
        if bloco:
            n = max(len(c) for c in bloco)
            bloco = [c + [""] * (n - len(c)) for c in bloco]
            out.append("\n".join(["| " + " | ".join(bloco[0]) + " |", "|" + "---|" * n] +
                                 ["| " + " | ".join(c) + " |" for c in bloco[1:]]))
            bloco = []
        if p:
            out.append(p)
    return out


def listas(ps):
    """Itens curtos seguidos (nomes de uma comissão, datas de feriados) ficam num bloco só, um por linha."""
    item = lambda p: len(p) <= 110 and "\n" not in p and not SECAO.fullmatch(p) and not re.match(
        r"^(Art\.?\s*\d|Parágrafo|RESOLVE|DECRETA|O PREFEITO|CONSIDERANDO|[“\"])", p, re.I)
    out, i = [], 0
    while i < len(ps):
        j = i
        while j < len(ps) and item(ps[j]):
            j += 1
        if j - i >= 2:
            out.append("  \n".join(ps[i:j]))
            i = j
        else:
            out.append(ps[i])
            i += 1
    return out


def markdown(linhas):
    """Texto da portaria em Markdown: título, corpo com artigos em negrito e assinaturas centralizadas."""
    tit = re.sub(r"\s+", " ", linhas[0]).strip().rstrip(".")
    resto = linhas[1:]
    resto = [x for l in resto for x in re.sub(r"([a-zà-ú])(Secret[áa]ri[oa] )", r"\1\n\2", l).split("\n")]  # "RochaSecretário"
    for i in range(len(resto) - 1):  # data por extenso quebrada em duas linhas ("...dois mil e vinte" / "e seis.")
        if re.search(r"mil e( [a-zà-ú ]+)?$", resto[i].strip()) and resto[i + 1].strip()[:1].islower():
            resto[i] = resto[i].rstrip() + " " + resto[i + 1].strip()
            resto[i + 1] = ""
    resto = [l for l in resto if l.replace("\u200b", "").strip()]
    k = next((i for i, l in enumerate(resto) if FECHO.match(re.sub(r"\s+", " ", l.strip()))), len(resto))
    corpo, fim = [limpa(l) for l in resto[:k + 1]], resto[k + 1:]
    out = [f"**{tit}.**", "{ .centro }", ""]
    for p in listas(tabela(paragrafos(corpo))):
        if SECAO.fullmatch(p):
            out += [f"**{p}**", "{ .centro }", ""]
            continue
        p = re.sub(r"(^|  \n)• ", lambda m: ("\n" if m.group(1) else "") + "- ", negrito(p))  # "•" -> lista (Portaria 117/2026)
        out += [p, ""]
    i = 0
    while i < len(fim):
        l = limpa(re.sub(r"\s+", " ", fim[i]).strip())
        if re.match(r"^(Publicado|Registrada)", l):
            while not l.endswith(".") and i + 1 < len(fim):
                i += 1
                l += " " + fim[i].strip()
            out += [l, ""]
        else:
            cargo = limpa(re.sub(r"\s+", " ", fim[i + 1]).strip()) if i + 1 < len(fim) else ""
            i += 1
            while re.search(r"(\s(e|de|da|do)|,|Administração)$", cargo) and i + 1 < len(fim):
                i += 1
                cargo = limpa(cargo + " " + fim[i].strip())
            out += [f"{l}  \n{cargo.rstrip('.')}" if cargo else l, "{ .centro }", ""]
        i += 1
    md = re.sub(r"(Batayporã)-\s+(MS)\b", r"\1-\2", "\n".join(out))  # "Batayporã-" / "MS" quebrado na linha
    return re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"


DIAS = ("primeiro um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete "
        "dezoito dezenove vinte").split()


def dia_extenso(t):
    """"aos doze dias do mês de janeiro de 2026" -> "12 de janeiro de 2026" (o fecho de algumas portarias)."""
    def num(m):
        p = m.group(1).replace("catorze", "quatorze").split(" e ")
        v = {"vinte": 20, "trinta": 30}.get(p[0], max(DIAS.index(p[0]), 1) if p[0] in DIAS else 0)
        if len(p) > 1 and p[1] in DIAS:
            v += DIAS.index(p[1])
        return f"{v} de " if v else m.group(0)
    return re.sub(r"aos ([a-zç ]+?) dias? do m[êe]s de ", num, t)


def data_do_titulo(t, ano):
    m = re.search(r"\b(\d{1,2})º? (?:de )?([a-zç]+),? (?:de )?(\d{4})", dia_extenso(t), re.I)  # "DE 16 DE FEVEREIRO DE 2023", "23 de outubro 2023", "03 outubro de 2022"
    if m and m.group(2).lower() in MESES:
        return f"{m.group(3)}-{MESES.index(m.group(2).lower()) + 1:02d}-{int(m.group(1)):02d}"
    return None


def ementa_do_texto(linhas):
    """A ementa entre aspas logo abaixo do título, se houver (pode quebrar em duas linhas)."""
    t = " ".join(l.strip() for l in linhas[1:4])
    m = re.match(r"^[“\"](.+?)[”\"]", t)
    if m:
        return m.group(1).strip().rstrip(".") + "."
    return None


def publicacoes(n, ano, orgao):
    pubs = [x for x in indice.do_diario("portaria", n, ano) if (x.get("orgao") or "Prefeitura")[:1].lower() == orgao[:1].lower()]
    return indice.juntar(pubs)


def pagina(ano, n, orgao, versoes):
    """versoes: [(arquivo da edição, ato do Gemini, linhas)], da mais antiga para a mais nova."""
    # o texto da publicação tornada sem efeito não entra como versão anterior (Portaria 116/2024, republicada)
    versoes = [v for v in versoes if not v[1].get("sem_efeito")] or versoes
    arq, a, linhas = versoes[-1]
    # texto revisado à mão (ex.: anexo em tabela que o PDF embaralha): fontes/portarias/AAAA/<slug>.md
    revisado = MANUAL / ano / f"{slug(n, ano, orgao)}.md"
    md = links(revisado.read_text() if revisado.exists() else markdown(linhas), ano, slug(n, ano, orgao))
    if baixar.omitir(md) != md:
        raise SystemExit(f"Portaria {n}/{ano}: o texto tem número de documento pessoal")
    # sem data no título (Portaria 003/2026 da Câmara): a do fecho ("Gabinete da Presidência, 02 de fevereiro de 2026.")
    data = data_do_titulo(linhas[0], ano) or next(
        (d for l in linhas if FECHO.match(re.sub(r"\s+", " ", l.strip())) and (d := data_do_titulo(l, ano))), "")
    if data and data[:4] != ano:  # ano trocado no texto (Portaria 92/2026: "30 de abril de 2025", publicada em 2026)
        print(f"AVISO: Portaria {n}/{ano} datada de {data} no texto; data corrigida para {ano}")
        data = ano + data[4:]
    ementa = ementa_do_texto(linhas) or (a.get("ementa") or "").strip().strip("“”\"").rstrip(".") + "."
    pubs = publicacoes(n, ano, orgao)
    tit = titulo(n, ano, orgao)
    s = slug(n, ano, orgao)
    cab = ["---", f'title: "{tit}"', *([f"data: {data}"] if data else []), f"ementa: {yaml(ementa)}",
           f"orgao: {yaml('Câmara Municipal' if orgao.lower().startswith('c') else 'Prefeitura Municipal')}",
           'extracao: "Diário Oficial dos Municípios (Assomasul)"', "revisao: pendente"] + indice.yaml_front(pubs) + [
           "hide:", "  - toc", "---", "", f"# {tit}", "", f"> {ementa}", ""] + indice.linhas_md(pubs) + [
           '!!! warning "Texto em revisão"',
           "    Este texto não substitui o publicado no Diário Oficial da Assomasul.",
           ""]
    if len(versoes) > 1:
        textos = {tuple(markdown(v[2]).split("\n")[2:]) for v in versoes}
        if len(textos) > 1:
            cab += ['!!! info "Publicada com textos diferentes"',
                    "    Esta portaria saiu mais de uma vez no Diário Oficial com o mesmo número; abaixo está a última "
                    "versão e, depois dela, as anteriores.", ""]
    b = f"../../baixar/portarias/{ano}/{s}"
    cab += ["Baixar: " + " ".join(f"[{nome}]({b}{ext}){{ .md-button download=\"{s}{dl}\" }}" for nome, ext, dl in (
        ("PDF", ".pdf", ".pdf"), ("Word (.docx)", ".docx", ".docx"), ("Texto (.txt)", ".txt", ".txt"),
        ("Markdown (.md)", ".md.txt", ".md"))), "", md]
    if len(versoes) > 1 and len({tuple(markdown(v[2]).split("\n")[2:]) for v in versoes}) > 1:
        for arq0, a0, l0 in reversed(versoes[:-1]):
            d0 = json.loads(next(indice.FONTES.glob(f"*/atos/{arq0}.json")).read_text())["data"]
            rev0 = MANUAL / ano / f"{s}@{arq0[:4]}.md"
            cab += ["", f"## Versão publicada em {br(d0)} (edição nº {arq0[:4]})", "",
                    links(rev0.read_text() if rev0.exists() else markdown(l0), ano, s)]
    (POR / ano).mkdir(parents=True, exist_ok=True)
    (POR / ano / f"{s}.md").write_text("\n".join(cab).rstrip("\n") + "\n")
    return data, ementa, pubs


def indice_ano(ano):
    linhas = []
    for p in (POR / ano).glob("portaria-*.md"):
        t = p.read_text()
        fm = t.split("\n---\n", 1)[0]
        g = lambda k: (re.search(rf"^{k}: (.*)$", fm, re.M) or [None, ""])[1].strip('"')
        camara = "-camara-" in p.stem
        n = int(p.stem.split("-")[-2])
        pubs = []
        for m in re.finditer(r"  - diario: .*\n    edicao: (\d+)\n    data: (\S+)\n    paginas: \"(.*)\"\n    tipo: \"(.*)\"(?:\n    link: \"(.*)\")?", fm):
            pubs.append({"diario": indice.ASSOMASUL, "edicao": int(m.group(1)), "data": m.group(2), "tipo": m.group(4),
                         "pagina_inicial": int(re.findall(r"\d+", m.group(3))[0]) if m.group(3) else 0,
                         "pagina_final": int(re.findall(r"\d+", m.group(3))[-1]) if m.group(3) else 0,
                         "arquivo_edicao": None})
        linhas.append((camara, g("data"), n, p.stem, g("title"), g("ementa"), indice.coluna(pubs)))
    out = ["---", f'title: "Portarias de {ano}"', "hide:", "  - toc", "---", "", f"# Portarias de {ano}", "",
           "Transcritas das publicações no Diário Oficial dos Municípios (Assomasul). A Prefeitura e a Câmara Municipal "
           "têm numeração própria.", ""]
    for camara, nome in ((False, "Prefeitura Municipal"), (True, "Câmara Municipal")):
        ls = sorted((l for l in linhas if l[0] == camara), key=lambda l: (l[2], l[1]), reverse=True)
        if not ls:
            continue
        out += [f"## {nome}", "", "| Norma | Data | Ementa | Publicação |", "|---|---|---|---|"]
        out += [f"| [{l[4].replace(' da Câmara Municipal', '')}]({l[3]}.md) | {br(l[1]) if l[1] else '—'} | "
                f"{l[5].replace('|', '/')} | {l[6]} |" for l in ls] + [""]
    (POR / ano / "index.md").write_text("\n".join(out).rstrip("\n") + "\n")


def indice_geral():
    anos = sorted((d.name for d in POR.iterdir() if (d / "index.md").exists()), reverse=True)
    qtd = {a: sum(l.startswith("| [Portaria") for l in (POR / a / "index.md").read_text().splitlines()) for a in anos}
    out = ["---", "title: Portarias", "hide:", "  - toc", "---", "", "# Portarias", "",
           "Portarias do Poder Executivo e da Câmara Municipal de Batayporã, separadas pelo ano de publicação. "
           "Escolha o ano no menu ou na tabela abaixo.", "", "| Ano | Portarias |", "|---|---:|"] + \
        [f"| [{a}]({a}/index.md) | {qtd[a] or '—'} |" for a in anos]
    (POR / "index.md").write_text("\n".join(out) + "\n")


def menu():
    toml = RAIZ / "zensical.toml"
    t = toml.read_text()
    bloco = ['  { "Portarias" = [', '    "portarias/index.md",']
    for ano in sorted((d.name for d in POR.iterdir() if d.is_dir()), reverse=True):
        ps = sorted((POR / ano).glob("portaria-*.md"), key=lambda p: ("-camara-" in p.stem, -int(p.stem.split("-")[-2])))
        bloco += [f'    {{ "{ano}" = [', f'      "portarias/{ano}/index.md",'] + \
                 [f'      "portarias/{ano}/{p.name}",' for p in ps] + ["    ] },"]
    bloco.append("  ] },")
    t = re.sub(r'(?ms)^  \{ "Portarias" = \[\n.*?^  \] \},\n', "\n".join(bloco) + "\n", t)
    toml.write_text(t)


def main():
    ano, meses = sys.argv[1], sys.argv[2:]
    grupos = {}
    # com dezembro entram também as portarias do ano que só saíram no Diário do ano seguinte
    for lista in [portarias(ano, mes) for mes in meses] + ([do_ano_seguinte(ano)] if "12" in meses else []):
        for arq, a in lista:
            orgao = a.get("orgao") or "Prefeitura"
            n = int(a["numero"])
            linhas = recorte(arq, n, a["pagina_inicial"], a["pagina_final"] or a["pagina_inicial"])
            antes = grupos.get((n, orgao[:1].upper()))
            if not linhas and a.get("republicacao") and antes:
                linhas = sem_titulo(arq, a["pagina_inicial"], a["pagina_final"] or a["pagina_inicial"], antes[0][2][0])
            if not linhas:
                print(f"AVISO: Portaria {n}/{ano} ({orgao}) não achada em {arq}, pág. {a['pagina_inicial']}")
                continue
            if int(a.get("ano") or ano) != int(ano):
                continue
            grupos.setdefault((n, orgao[:1].upper()), []).append((arq, a, linhas))
    for (n, o), versoes in sorted(grupos.items()):
        # número repetido para outro ato (Portaria 192/2026: 26/11, Núcleo de Segurança do Paciente; 01/12, suspensão
        # de férias): fica só a primeira portaria com esse número; as outras esperam correção no Diário
        # (republicação tem quase o mesmo texto; ato diferente, não)
        texto = lambda v: re.sub(r"\s+", " ", " ".join(v[2][1:])).lower()
        outro = [difflib.SequenceMatcher(None, texto(versoes[0]), texto(v), autojunk=False).ratio() < 0.6
                 for v in versoes]
        if any(outro):
            print(f"AVISO: Portaria {n}/{ano}: publicação(ões) {', '.join(v[0] for v, o in zip(versoes, outro) if o)} "
                  f"com outro texto ficaram de fora (número repetido?)")
            versoes = [v for v, o in zip(versoes, outro) if not o]
        pagina(ano, n, "Câmara" if o == "C" else "Prefeitura", versoes)
    indice_ano(ano)
    indice_geral()
    menu()
    print(f"{len(grupos)} portarias montadas")


if __name__ == "__main__":
    main()
