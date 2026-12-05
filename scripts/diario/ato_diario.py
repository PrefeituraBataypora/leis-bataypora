"""Transcreve do texto de uma edição do Diário Oficial (Assomasul) um decreto ou uma lei que não estão na pasta da
prefeitura, no formato das páginas do site.

    python3 scripts/diario/ato_diario.py decreto 100 2026 4230-01-12-2026 54 57
        -> FONTES/decretos/2026/trabalho/w100/diario.md (depois: decreto_diario.py 100 2026 4230-01-12-2026 54 57 <esse .md>)
    python3 scripts/diario/ato_diario.py lei 1459 2026 4232-03-12-2026 57 58
        -> docs/leis-ordinarias/2026/lei-1459-2026.md (página pronta, com o aviso de que veio do Diário)

O texto vem de FONTES/diario/ANO/texto/EDICAO.txt (já com CPF e RG omitidos), do título do ato até "Matéria enviada".
Regras: junta as linhas quebradas pela largura da coluna (e as palavras hifenizadas no fim da linha); começa parágrafo
novo em Art., §, Parágrafo único, incisos, CONSIDERANDO, DECRETA, local e data, assinaturas e linhas em maiúsculas;
no anexo, títulos em maiúsculas viram negrito e as linhas de preencher (____) ficam como estão. Chaves Pix viram
[omitido] (são, em geral, celular ou CPF de pessoa física).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import baixar  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
ASSINA = {"Germino da Roz Silva", "Gabriel Boffo da Rocha"}
CARGOS = {"Prefeito Municipal", "Secretário Municipal de Administração e Finanças"}
NOVO = re.compile(r"(“Art\. ?\d+|Art\. ?\d+|§ ?\d+|Par[áa]grafo [úu]nico|[IVXL]+ ?[-–—]|CONSIDERANDO|DECRETA|Faz saber|O PREFEITO|"
                  r"Batayporã\s?-\s?MS\.?,|Publicado e afixado|\d+º Lugar|Premiação Individual|Nota:|"
                  r"\d+\. [A-ZÁÉÍÓÚÂÊÔÃÕÇ]|[a-z]\) )")
PIX = re.compile(r"(Chave Pix:\s*)(?!\[omitido\]).+", re.I)
COLUNAS = re.compile(r"\S\s{5,}\S")  # linha de tabela: colunas separadas por 5+ espaços
LARGA = 95  # linha quebrada pela largura da coluna: a seguinte continua o mesmo parágrafo


def ano_ed(edicao):
    """Ano da edição pelo nome ("3759-16-01-2025" -> "2025"): um decreto de 2024 pode sair numa edição de 2025."""
    return re.search(r"\d\d-\d\d-(\d{4})", edicao).group(1)



def linhas_do_ato(ano, edicao, tipo, n):
    L = (baixar.FONTES / ano_ed(edicao) / "texto" / f"{edicao}.txt").read_text().split("\n")
    num = f"1\\.{str(n)[1:]}" if tipo == "lei" and n >= 1000 else f"0*{n}"
    i = next(k for k, l in enumerate(L) if re.match(rf"\s*{tipo.capitalize()} nº\.?\s*{num}\s*,\s*de", l))
    out = []
    for l in L[i:]:
        s = l.strip()
        if "Matéria enviada" in s:
            break
        if s and not re.match(r"(Diário Oficial Nº|ASSOCIAÇÃO DOS|www\.diario|=====|\d+$)", s):
            out.append(s)
    return out


def maiuscula(s):
    return s == s.upper() and re.search(r"[A-ZÁÉÍÓÚ]{3}", s) and not re.match(r"[IVXL]+ ?[-–—]", s) \
        and not re.match(r"[\d.]+ ?[-–]", s)


def paragrafos(linhas):
    """Junta as linhas em parágrafos. Devolve [(texto, quebrada)], onde quebrada indica linhas curtas seguidas
    (lista de premiação, dotações) que ficam no mesmo parágrafo com quebra de linha."""
    ps, anterior = [], ""
    for s in linhas:
        s = PIX.sub(lambda m: m.group(1) + "[omitido]", s)
        sublinha = re.fullmatch(r"_+", s)
        tabela = bool(COLUNAS.search(s))
        if not tabela:
            s = re.sub(r"\s{2,}", " ", s)
        longa = len(anterior) >= LARGA or (re.match(r"[a-zà-ú]", s) and not re.search(r"[.;:]$", anterior))
        dotacao = maiuscula(s) and anterior == anterior.upper() and len(anterior) >= LARGA  # "...RECURSOS NÃO" / "VINCULADOS..."
        continua = (ps and not tabela and not COLUNAS.search(anterior) and longa and not NOVO.match(s)
                    and (not maiuscula(s) or dotacao) and not sublinha
                    and not re.fullmatch(r"_+", anterior) and s not in ASSINA | CARGOS)
        if sublinha and ps and re.fullmatch(r"_+", ps[-1]):
            ps[-1] += s
        elif continua:
            if re.search(r"[a-zà-ú]-$", ps[-1]) and re.match(r"[a-zà-ú]", s):
                ps[-1] = ps[-1][:-1] + s  # "con-" + "feridas"
            else:
                ps[-1] += " " + s
        else:
            ps.append(s)
        anterior = s
    return ps


def corpo_md(linhas, tipo):
    titulo = linhas[0]
    j = next(k for k, l in enumerate(linhas) if re.search(r"[”\"]\.?$", l))
    ementa = re.sub(r"\s{2,}", " ", " ".join(linhas[1:j + 1]))
    ps = paragrafos(linhas[j + 1:])
    anexo = next((k for k, p in enumerate(ps) if re.match(r"ANEXO", p)), len(ps))
    out = [f"**{titulo.rstrip('.')}.**", "{ .centro }", "", ementa, ""]
    k = 0
    while k < len(ps):
        p = ps[k]
        ma = re.match(r"Art\. ?(\d+) ?(º\.?|\.)\s*-?\s*(.*)", p)
        if k >= anexo:
            if COLUNAS.search(p):
                rows = []
                while k < len(ps) and COLUNAS.search(ps[k]):
                    rows.append(re.split(r"\s{5,}", ps[k]))
                    k += 1
                out += ["| " + " | ".join(rows[0]) + " |", "| " + " | ".join("---" for _ in rows[0]) + " |"]
                out += ["| " + " | ".join(r) + " |" for r in rows[1:]] + [""]
                continue
            if p in ASSINA and k + 1 < len(ps) and ps[k + 1] in CARGOS:
                out += [f"{p}  \n{ps[k + 1]}", "{ .centro }", ""]
                k += 2
                continue
            if maiuscula(p):
                out += [f"**{p}**", "{ .centro }" if k == anexo else "", ""]
            elif p.startswith("Nota:"):
                out += [f"**Nota:** {p[5:].strip()}", ""]
            else:
                out += [p, ""]
        elif ma:
            out += [f"**Art. {ma.group(1)}{ma.group(2).replace(' ', '')}** {ma.group(3)}", ""]
        elif p.startswith("“Art."):
            out += [f"> {p}", ""]  # redação nova citada (modelo: LC 012/2006)
        elif p in ASSINA and k + 1 < len(ps) and ps[k + 1] in CARGOS:
            if tipo == "lei":
                out += [f"**{p}**", "{ .centro }", "", ps[k + 1], "{ .centro }", ""]
            else:
                out += [f"{p}  \n{ps[k + 1]}", "{ .centro }", ""]
            k += 1
        elif p == "DECRETA:":
            out += ["**DECRETA:**", ""]
        elif p.startswith("O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL") and tipo == "decreto":
            out += [p.replace("O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL",
                              "**O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL**", 1), ""]
        else:
            # linhas curtas seguidas (premiação, dotações): mesmo parágrafo, com quebra de linha
            grupo = [p]
            while (k + 1 < anexo and len(ps[k]) < LARGA and len(ps[k + 1]) < 2 * LARGA and not NOVO.match(ps[k + 1])
                   and not re.match(r"Art\.", ps[k + 1]) and ps[k + 1] not in ASSINA and not p.startswith("CONSIDERANDO")
                   and not re.match(r"(Batayporã|Publicado|Faz saber|O PREFEITO)", p)):
                k += 1
                grupo.append(ps[k])
            out += ["  \n".join(grupo), ""]
        k += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip() + "\n", ementa


def pagina_lei(n, ano, edicao, ini, fim, md, ementa):
    info = __import__("json").loads((baixar.FONTES / ano_ed(edicao) / "edicoes" / f"{edicao}.json").read_text())
    m = re.search(r"de (\d{1,2})º? de (\w+) de (\d{4})", md.split("\n")[0])
    data = f"{m.group(3)}-{MESES.index(m.group(2).lower()) + 1:02d}-{int(m.group(1)):02d}"
    d = info["data"]
    pags = f"pág. {ini}" if ini == fim else f"págs. {ini} a {fim}"
    link = f"{info['url']}#page={ini}"
    em = ementa.strip().strip("“”\"").rstrip(".").rstrip("”").strip() + "."
    slug = f"lei-{n}-{ano}"
    # artigos com âncora, como nas outras leis
    md = re.sub(r"^(\*\*Art\. (\d+)[^*]*\*\*.*)$", lambda x: f"{x.group(1)}\n{{ #art-{x.group(2)} }}", md, flags=re.M)
    aviso = ("Este texto não substitui o publicado no Diário Oficial da Assomasul." if int(ano) >= 2024 else  # novo aviso a partir das leis de 2024
             f"Transcrito da publicação no Diário Oficial dos Municípios (Assomasul) [nº {info['edicao']}, de {d[8:]}/{d[5:7]}/{d[:4]}, {pags}]({link}){{ target=\"_blank\" rel=\"noopener\" }}, "
             "porque esta lei ainda não está na pasta da prefeitura, e **ainda em revisão**. Esta lei não está publicada na "
             "[página de legislação da prefeitura](https://bataypora.ms.gov.br/cidadao/legislacao-municipal).")
    texto = f"""---
title: "Lei nº {n}/{ano}"
data: {data}
ementa: "{em.replace('"', "'")}"
extracao: "Diário Oficial dos Municípios (Assomasul)"
revisao: pendente
hide:
  - toc
---

# Lei nº {n}/{ano}

> {em}

!!! warning "Texto em revisão"
    {aviso}

Baixar: [PDF](../../baixar/leis-ordinarias/{ano}/{slug}.pdf){{ .md-button download="{slug}.pdf" }} [Word (.docx)](../../baixar/leis-ordinarias/{ano}/{slug}.docx){{ .md-button download="{slug}.docx" }} [Texto (.txt)](../../baixar/leis-ordinarias/{ano}/{slug}.txt){{ .md-button download="{slug}.txt" }} [Markdown (.md)](../../baixar/leis-ordinarias/{ano}/{slug}.md.txt){{ .md-button download="{slug}.md" }}

{md}"""
    def link(x):
        alvo = RAIZ / "docs/leis-ordinarias" / x.group(3) / f"lei-1{x.group(2)}-{x.group(3)}.md"
        if not alvo.exists() or f"lei-1{x.group(2)}-{x.group(3)}" == slug:
            return x.group(0)
        rel = alvo.name if x.group(3) == ano else f"../{x.group(3)}/{alvo.name}"
        return f"[{x.group(0)}]({rel})"
    corte = texto.index("\n**Art.")  # só nos artigos (não no cabeçalho, no resumo nem na ementa)
    texto = texto[:corte] + re.sub(r"(?<!\[)Lei (?:Municipal )?nº\.? 1\.(\d{3}), de \d{1,2}º? de \w+ de (\d{4})",
                   lambda x: link(type("M", (), {"group": lambda self, i: (x.group(0), None, x.group(1), x.group(2))[i]})()),
                   texto[corte:])
    destino = RAIZ / "docs/leis-ordinarias" / ano / f"{slug}.md"
    destino.write_text(texto)
    return destino, data, em


def main():
    tipo, n, ano, edicao, ini, fim = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
    md, ementa = corpo_md(linhas_do_ato(ano, edicao, tipo, n), tipo)
    if baixar.omitir(md) != md:
        raise SystemExit("o texto tem número de documento pessoal: passe a máscara antes")
    if tipo == "decreto":
        md = re.sub(r"^\*\*Decreto nº 0*(\d+)", r"**Decreto nº \1", md)
        destino = Path.home() / "Documents/leis-bataypora-fontes/decretos" / ano / "trabalho" / f"w{n:03d}" / "diario.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(md)
        print(f"Decreto {n}/{ano}: {destino}")
    else:
        destino, data, em = pagina_lei(n, ano, edicao, ini, fim, md, ementa)
        print(f"Lei {n}/{ano}, de {data}: {destino}")


if __name__ == "__main__":
    main()
