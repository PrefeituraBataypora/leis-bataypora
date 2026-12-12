"""Põe no site o texto de um decreto cujo arquivo na pasta da prefeitura está vazio, transcrito da publicação no Diário
Oficial dos Municípios (Assomasul).

Grava ~/Documents/leis-bataypora-fontes/decretos/AAAA/trabalho/diarioNNN.json, que o scripts/decretos/montar.py usa no
lugar da resposta do Gemini (com o aviso "Transcrito da publicação no Diário Oficial ... nº X, de D, págs. a b").
O texto (Markdown, no padrão das páginas de decreto) vem num arquivo à parte, transcrito do texto da edição já baixado
e mascarado (FONTES/diario/AAAA/texto/), e é conferido aqui: o título tem de ser o do decreto pedido e não pode haver
número de documento pessoal (passa pela mesma máscara de CPF/RG do baixar.py).

Uso: python3 scripts/diario/decreto_diario.py 14 2026 4036-20-02-2026 52 52 texto.md
     python3 scripts/diario/decreto_diario.py 19 2026 4044-04-03-2026 51 51   (decreto que cancela restos a pagar:
     o texto é transcrito automaticamente da edição e fica também em trabalho/wNNN/diario.md para conferência)
     python3 scripts/diario/decreto_diario.py 35 2026 4090-12-05-2026 44 46 texto.md --motivo="porque o arquivo ..."
     (o arquivo da pasta existe mas não é o texto publicado: o texto do Diário passa a valer no lugar dele)
     python3 scripts/diario/decreto_diario.py 46 2026 4110-10-06-2026 44 46 concurso   (decreto do concurso público)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import baixar  # noqa: E402

MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()


CAMPOS = [("ENTIDADE", r"ENTIDADE"), ("Credor", r"Credor:|CREDOR"), ("Contrato", r"CONTRATO N[º°o.]*"), ("Empenho", r"EMPENHO"),
          ("Valor", r"VALOR A CANCELAR|VALOR DO EMPENHO|VALOR"), ("Recurso", r"RECURSO")]


def ano_ed(edicao):
    """Ano da edição pelo nome ("3759-16-01-2025" -> "2025"): um decreto de 2024 pode sair numa edição de 2025."""
    a = re.match(r"\d+-\d\d-\d\d-(\d{4}|\d\d)\b", edicao).group(1)  # "2956-22-10-21": as edições de 2021 têm ano com 2 dígitos
    return a if len(a) == 4 else "20" + a



def empenhos(n, ano, edicao):
    """Transcreve um decreto de cancelamento de restos a pagar ("Cancela empenhos ...") do texto da edição: cabeçalho,
    ementa, preâmbulo, art. 1º com a tabela dos empenhos (ENTIDADE / Credor / EMPENHO / VALOR / RECURSO), parágrafo
    único, demais artigos, local e data, assinaturas."""
    L = (baixar.FONTES / ano_ed(edicao) / "texto" / f"{edicao}.txt").read_text().split("\n")
    i = next(k for k, l in enumerate(L) if re.match(rf"Decreto nº\.?\s*0*{n}\s*,\s*de", l.strip()))
    j = next(k for k in range(i, len(L)) if "Matéria enviada" in L[k])
    L = [l.strip().replace("O P REFEITO", "O PREFEITO") for l in L[i:j] if l.strip()  # espaço do PDF (Decretos 121/2024, 12/2025)
         and not re.match(r"(Diário Oficial Nº|ASSOCIAÇÃO DOS|www\.diario|=====|\d+$)", l.strip())]
    L = [l for x, l in enumerate(L) if x == 0 or l.strip().rstrip(".") != L[x - 1].strip().rstrip(".")]  # título repetido na linha seguinte (Decreto 92/2026)
    m = re.search(r"de (\d{1,2})º? (?:de )?(\w+) de (\d{4})", L[0])  # "de 14 outubro de 2026" (Decreto 90/2026)
    titulo = f"**Decreto nº {n}, de {int(m.group(1))} de {m.group(2).lower()} de {m.group(3)}.**"
    k = L.index("DECRETA:")
    pre = " ".join(L[2:k]).replace("O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL",
                                   "**O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL**", 1)
    rot = re.compile("^(" + "|".join(r for _, r in CAMPOS) + r")\s*")
    e = next(i for i, l in enumerate(L) if l.startswith("ENTIDADE"))
    art1 = " ".join(L[k + 1:e])
    linhas, cur, i = [], {}, e
    while rot.match(L[i]):
        for nome, r in CAMPOS:
            mm = re.match(rf"({r})\s*(.*)", L[i])
            if mm:
                cur[nome] = mm.group(2).strip()
                break
        if nome == "Recurso":
            linhas.append(cur)
            cur = {}
        i += 1
    resto = [p for l in L[i:] for p in re.split(r"\s(?=Batayporã\s?-\s?MS,)", l)]  # data colada no fim de um artigo
    par = []
    while not re.match(r"\.?Art\. 2º", resto[0]):
        par.append(resto.pop(0))
    if not linhas:
        raise SystemExit(f"Decreto {n}: nenhum empenho reconhecido na tabela")
    arts = []
    while resto and not re.match(r"Batayporã\s?-\s?MS", resto[0]):
        l = resto.pop(0)
        if re.match(r"\.?Art\.", l):
            arts.append(l)
        else:
            arts[-1] += " " + l
    local, ass = resto[0], resto[1:]

    def art(s):
        mm = re.match(r"(Art\. ?\d+ ?º)\s*-?\s*(.*)", s.lstrip("."))
        return f"**{mm.group(1).replace(' º', 'º')}** - {mm.group(2)}"
    rotulo_valor = "Valor do empenho" if "VALOR DO EMPENHO" in "\n".join(L) else "Valor a cancelar"
    contrato = any("Contrato" in x for x in linhas)
    cols = ["ENTIDADE", "Credor"] + (["Contrato"] if contrato else []) + ["Empenho", "Valor", "Recurso"]
    nomes = {"ENTIDADE": "Entidade", "Valor": f"{rotulo_valor} (R$)"}
    tab = ["| " + " | ".join(nomes.get(c, c) for c in cols) + " |",
           "|" + "|".join("---:" if c == "Valor" else "---" for c in cols) + "|"]
    tab += ["| " + " | ".join(x.get(c, "") for c in cols) + " |" for x in linhas]
    ip = ass.index("Publicado e afixado na forma da Lei.")
    par = " ".join(par).replace("Parágrafo único.", "**Parágrafo único.**").replace("- se ", "-se ")
    texto = [titulo, "{ .centro }", "", L[1], "", pre, "", "**DECRETA:**", "", art(art1), "", *tab, "", par, ""]
    for a in arts:
        texto += [art(a), ""]
    texto += [local, "", "  \n".join(ass[:ip]), "{ .centro }", "", ass[ip], "", "  \n".join(ass[ip + 1:]), "{ .centro }"]
    return "\n".join(texto) + "\n", len(linhas)


def concurso(n, ano, edicao):
    """Transcreve um decreto do concurso público (nomeação, reclassificação, nomeação sem efeito): ementa, preâmbulo,
    artigos, local e data, assinaturas e, se houver, o "ANEXO I" com uma tabela por cargo (inscrição, nome, vaga,
    condição, classificação) e, quando o Diário traz, o motivo escrito abaixo de cada candidato."""
    L = (baixar.FONTES / ano_ed(edicao) / "texto" / f"{edicao}.txt").read_text().split("\n")
    i = next(k for k, l in enumerate(L) if re.match(rf"Decreto nº\.?\s*0*{n}\s*,\s*de", l.strip()))
    j = next(k for k in range(i + 1, len(L)) if "Matéria enviada" in L[k])
    L = [l.strip().replace("O P REFEITO", "O PREFEITO") for l in L[i:j] if l.strip()  # espaço do PDF (Decretos 121/2024, 12/2025)
         and not re.match(r"(Diário Oficial Nº|ASSOCIAÇÃO DOS|www\.diario|=====|\d+$)", l.strip())]
    L = [l for x, l in enumerate(L) if x == 0 or l.strip().rstrip(".") != L[x - 1].strip().rstrip(".")]  # título repetido na linha seguinte (Decreto 92/2026)
    m = re.search(r"de (\d{1,2})º? (?:de )?(\w+) de (\d{4})", L[0])  # "de 14 outubro de 2026" (Decreto 90/2026)
    titulo = f"**Decreto nº {n}, de {int(m.group(1))} de {m.group(2).lower()} de {m.group(3)}.**"
    k = next(i for i, l in enumerate(L) if l.startswith("O PREFEITO"))
    ementa = " ".join(L[1:k])
    d = L.index("DECRETA:")
    pre = " ".join(L[k:d]).replace("O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL",
                                   "**O PREFEITO MUNICIPAL DE BATAYPORÃ, ESTADO DE MATO GROSSO DO SUL**", 1)
    loc = next(i for i, l in enumerate(L) if re.match(r"Batayporã\s?-\s?MS", l))
    arts = []
    for l in L[d + 1:loc]:
        if re.match(r"Art\. ?\d+", l):
            arts.append(l)
        else:
            arts[-1] += " " + l
    anexo = next((i for i, l in enumerate(L) if l.startswith("ANEXO")), len(L))
    ip = next(i for i in range(loc, anexo) if L[i] == "Publicado e afixado na forma da Lei.")

    def art(s):
        mm = re.match(r"(Art\. ?\d+ ?º)\s*-?\s*(.*)", s)
        return f"**{mm.group(1).replace(' º', 'º')}** - {mm.group(2)}"
    out = [titulo, "{ .centro }", "", ementa, "", pre, "", "**DECRETA:**", ""]
    for a in arts:
        out += [art(a), ""]
    out += [L[loc], "", "  \n".join(L[loc + 1:ip]), "{ .centro }", "", L[ip], "", "  \n".join(L[ip + 1:anexo]),
            "{ .centro }", ""]
    nomeados = 0
    if anexo < len(L):
        out += [f"**{L[anexo]}**", "{ .centro }", ""]
        x = anexo + 1
        leg = []
        while x < len(L) and not L[x].startswith("CARGO"):
            leg += re.split(r"\s{3,}", L[x])
            x += 1
        siglas = [s for s in leg if re.match(r"[A-Z]{2,3} – ", s)]
        outros = [s for s in leg if s not in siglas]
        out += [f"**{s}**" for s in outros] + ([""] if outros else [])
        out += (["Legenda: " + "; ".join(siglas) + ".", ""] if siglas else [])
        blocos = []  # [(cargo, [[insc, nome, vaga, condição, cg, motivo]])]
        while x < len(L):
            l = L[x]
            if l.startswith("CARGO"):
                blocos.append((re.sub(r"CARGO:\s*", "CARGO: ", l), []))
            elif l.upper().startswith("N.INSC"):
                pass
            elif re.match(r"\d{4}\s", l):
                c = re.split(r"\s{2,}", l)
                if len(c) != 5:
                    raise SystemExit(f"Decreto {n}: linha do anexo não reconhecida: {l!r}")
                blocos[-1][1].append(c + [""])
                nomeados += 1
            elif blocos and blocos[-1][1] and len(re.split(r"\s{3,}", l)) == 1:
                blocos[-1][1][-1][5] = (blocos[-1][1][-1][5] + " " + l).strip()  # motivo abaixo do candidato
            else:
                break
            x += 1
        motivo = any(r[5] for _, rs in blocos for r in rs)
        for cargo, rs in blocos:
            cols = "| Nº inscr. | Nome | Vaga | Condição | CG/CC |" + (" Motivo |" if motivo else "")
            out += [f"**{cargo}**", "", cols, "|---|---|---|---|---|" + ("---|" if motivo else "")]
            out += ["| " + " | ".join(r[:5] + ([r[5]] if motivo else [])) + " |" for r in rs] + [""]
        fim = L[x:]
        if fim:  # assinaturas lado a lado no fim do anexo: "Germino ...   Gabriel ..." / "Prefeito ...   Secretário ..."
            p1, p2 = re.split(r"\s{3,}", fim[0]), re.split(r"\s{3,}", fim[1])
            extra = " ".join(fim[2:])
            out += [f"{p1[0]}  \n{p2[0]}", "{ .centro }", "", f"{p1[1]}  \n{p2[1]} {extra}".rstrip(), "{ .centro }"]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip() + "\n", nomeados


def main():
    n, ano, edicao, ini, fim = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    args = [a for a in sys.argv[6:] if not a.startswith("--motivo=")]
    motivo = next((a[len("--motivo="):] for a in sys.argv[6:] if a.startswith("--motivo=")), None)
    arq = args[0] if args else "empenhos"
    if arq in ("empenhos", "concurso"):  # transcrição automática (restos a pagar ou concurso público)
        md, qtd = (empenhos if arq == "empenhos" else concurso)(n, ano, edicao)
        destino = Path.home() / "Documents/leis-bataypora-fontes/decretos" / ano / "trabalho" / f"w{n:03d}" / "diario.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(md)
        print(f"  {qtd} {'empenho(s)' if arq == 'empenhos' else 'candidato(s) no anexo'}; texto em {destino}")
    else:
        md = Path(arq).read_text().strip() + "\n"
    if baixar.omitir(md) != md:
        raise SystemExit("o texto tem número de documento pessoal: passe a máscara antes")
    m = re.search(rf"\*\*Decreto nº {n}, de (\d{{1,2}})º? de (\w+) de ({ano})\.\*\*", md)
    if not m:
        raise SystemExit(f"o título não é o do Decreto nº {n}/{ano}")
    data = f"{ano}-{MESES.index(m.group(2).lower()) + 1:02d}-{int(m.group(1)):02d}"
    ementa = next(l for l in md[m.end():].split("\n") if l.strip() and not l.startswith("{")).strip().strip("“”\".").rstrip(".") + "."
    info = json.loads((baixar.FONTES / ano_ed(edicao) / "edicoes" / f"{edicao}.json").read_text())
    trab = Path.home() / "Documents/leis-bataypora-fontes/decretos" / ano / "trabalho"
    lista = trab / f"w{n:03d}" / "arquivos.txt"
    prefeitura = "; ".join(re.sub(r"^\(vazio[^)]*\)\s*|^.*?<-\s*", "", l).strip() for l in lista.read_text().splitlines()
                           if l.strip()) + ", vazio" if lista.exists() else ""
    saida = {"structured_output": {"numero": n, "data": data, "ementa": ementa, "corpo": md, "avisos": [],
                                   "altera": [], "revoga": [], "observacoes": []},
             "diario": {"edicao": int(info["edicao"]), "data": info["data"], "pagina_inicial": ini, "pagina_final": fim,
                        "arquivo_edicao": edicao, "arquivo_prefeitura": prefeitura}}
    if not lista.exists() and not motivo:  # decreto novo, que ainda não está na pasta da prefeitura
        saida["diario"]["motivo"] = "porque este decreto ainda não está na pasta da prefeitura"
    if motivo:  # o arquivo da pasta existe, mas não é o texto publicado: o do Diário prevalece
        saida["diario"].update(prevalece=True, motivo=motivo,
                               arquivo_prefeitura=re.sub(r", vazio$", "", prefeitura) + ", diferente do publicado")
    (trab / f"diario{n:03d}.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1))
    print(f"Decreto {n}/{ano}, de {data}: {ementa} (edição {info['edicao']}, págs. {ini}-{fim}) -> diario{n:03d}.json")


if __name__ == "__main__":
    main()
