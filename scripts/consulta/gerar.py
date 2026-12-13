"""Gera docs/assets/consulta.json, a lista de todas as normas usada pela página Consulta (docs/consulta.md).

Rodar: python3 scripts/consulta/gerar.py            (--sobras lista as normas que ficaram só em "Outros")

O arquivo não vai para o Git: é gerado de novo a cada publicação (.github/workflows), então a consulta acompanha as
páginas sem precisar de nada à mão. No computador, rode uma vez antes de abrir o site local.

O assunto sai da ementa, pelas REGRAS abaixo (uma norma pode ter mais de um). Quando a ementa não diz nada ("Altera o
art. 3º da Lei nº 490/2001"), valem os assuntos da norma citada e, por fim, o começo do texto. O que as regras erram se
corrige em scripts/consulta/ajustes.json: {"decretos/2021/decreto-22-2021.md": ["Saúde"]}.
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
DOCS = RAIZ / "docs"
SAIDA = DOCS / "assets" / "consulta.json"
AJUSTES = Path(__file__).with_name("ajustes.json")
OUTROS = "Outros"

# Atos sobre uma pessoa ou um cargo: só este assunto, porque a secretaria citada é só o local de trabalho
SO_ESTE = [
    ("Processos disciplinares e sindicâncias",
     r"sindic[âa]ncia|processo administrativo|\bPAD\b|advert[êe]ncia|penalidade|aplica pena|suspens[ãa]o disciplinar|"
     r"infra[çc][ãa]o (contratual|disciplinar)|demiss[ãa]o|inqu[ée]rito administrativo"),
    ("Concursos e processos seletivos", r"concurso p[úu]blico|processo seletivo|candidat[oa]s? aprovad|aprovad[oa]s? em concurso"),
    ("Servidores e cargos",
     r"f[ée]rias|licen[çc]a[- ](pr[êe]mio|maternidade|paternidade|sem|para|m[ée]dica|por|a )|licen[çc]a [àa] |"
     r"cargos? (em|de provimento em) comiss[ãa]o|fun[çc][ãa]o gratificada|(servidora?|funcion[áa]ri[oa])s?( p[úu]blic[oa]s?)? que "
     r"(especifica|menciona)|\bexoner|afast(a|amento)[^.]*servidor|redu[çc][ãa]o (de|da) (jornada|carga)|"
     r"adicional de (capacita|insalubr|pericul)|tempo de servi[çc]o|(coloca|cede|ced[êe]ncia)[^.]*servidor|"
     r"servidor[^.]*[àa] disposi[çc][ãa]o|responder (interinamente )?(pel|por)|^(nomeia|exonera|designa)( o| a| os| as)? (diretor|secret[áa]ri|chefe|procurador|agente|assessor|coordenador|controlador|supervisor|gerente|ouvidor)|aposentadoria|pens[ãa]o por morte|progress[ãa]o"),
]

REGRAS = [
    ("Covid-19", r"coronav|covid|sars-cov|pandemia"),
    ("Concursos e processos seletivos", r"concurso p[úu]blico|processo seletivo|contrata[çc][ãa]o (tempor[áa]ria|(de pessoal,? )?por (tempo|prazo))"),
    ("Servidores e cargos",
     r"responder interinamente|servidor(a|es|as)? |servidor(a|es)?[,.]|funcion[áa]rios|funcionalismo|quadro (permanente|de pessoal|de cargos)|plano de (cargo|carreira)|"
     r"cria[çc][ãa]o de cargo|\bcargos?\b|est[áa]gi[oa]|\bempregos?\b|previd[êe]nci|\bINSS\b|magist[ée]rio|profissionais da educa[çc]|"
     r"estatuto dos (servidores|profissionais)|junta (de inspe[çc][ãa]o )?m[ée]dica|jornada|insalubridade|periculosidade|hor[áa]rio de (expediente|trabalho|funcionamento d[aeo]s? (reparti|[óo]rg))"),
    ("Salários, subsídios e diárias",
     r"sal[áa]ri|subs[íi]dio|remunera[çc]|vencimento|di[áa]rias|gratifica[çc]|bonifica[çc]|abono|reajust|revis[ãa]o (geral )?anual|"
     r"verba de representa|consignad|vale[- ]|aux[íi]lio[- ]alimenta|cesta b[áa]sica|14º|13º|piso (nacional|salarial)"),
    ("Orçamento e finanças",
     r"or[çc]ament|cr[ée]dito(s)?( adiciona(l|is))?( (suplementar|especia))|cr[ée]ditos? adiciona|plano plurianual|\bPPA\b|\bLOA\b|\bLDO\b|"
     r"estima a receita|receita e fixa|empenho|restos a pagar|financiamento|empr[ée]stimo|opera[çc][ãa]o de cr[ée]dito|programa[çc][ãa]o financeira|"
     r"balan[çc]|balancete|plano de aplica[çc][ãa]o|financeir|metas (fiscais|bimestrais)|desembolso|presta[çc][ãa]o de contas|demonstrativo|"
     r"conting[êe]nci|antecipa[çc][ãa]o (de|da) receita|parcelamento de d[ée]bito|parcelamento/|parcelamento de d[íi]vida|confiss[ãa]o de d[íi]vida|adiantamento|suprimento de fundos|"
     r"tesouraria|conta banc|contas banc|recursos (oriundos|do|financ)|saldos?\b|contabil|emenda parlamentar|precat[óo]ri|pequeno valor"),
    ("Tributos e taxas",
     r"tribut|\bIPTU\b|\bISS|\bITBI\b|impost|\btaxas?\b|contribui[çc][ãa]o (de melhoria|para (o )?custeio)|planta gen[ée]rica|d[íi]vida ativa|"
     r"valor de refer[êe]ncia|\bVTN\b|terra nua|\bREFIS\b|d[ée]bitos|isen[çc]|anistia|remiss[ãa]o|unidade fiscal|\bUFM|pre[çc]os? p[úu]blic|"
     r"nota fiscal|ilumina[çc][ãa]o p[úu]blica|simples nacional|tarifa|alvar[áa]"),
    ("Licitações, contratos e parcerias",
     r"licita[çc]|preg[ãa]o|pregoeir|leil[ãa]o|leiloeir|contrata[çc][ãõ](o|es) (p[úu]bl|de (empresa|servi|bens))|agente de contrata|fisca(l|is) (de|do|dos) contrato|"
     r"(fiscaliza|avalia)[çc][ãa]o (de|dos?) contrato|credenciamento|conv[êe]nio|parceri|organiza[çc][õo]es da sociedade civil|termo de (fomento|colabora|coopera)|"
     r"concess[ãa]o (de|do|dos) servi[çc]o|terceiriz|cons[óo]rcio|chamamento p[úu]blico|registro de pre[çc]o|recebimento de (obras|bens|materia)|14\.133|8\.666|"
     r"compras|coopera[çc][ãa]o (t[ée]cnica|m[úu]tua)|fornecedor"),
    ("Imóveis e bens do Município",
     r"doa[çc]|\bdoar\b|aquisi[çc][ãa]o|adquirir|permuta|aliena|desafeta|comodato|ced[êe]ncia|\bcess[ãa]o (de|do|gratuita)|direito real|desapropria|utilidade p[úu]blica(,| e| para) (fins|interesse|para)|"
     r"im[óo]ve(l|is)|inserv[íi]ve|patrim[ôo]ni|permiss[ãa]o de uso|concess[ãa]o de uso|bens (m[óo]veis|p[úu]blicos)|invent[áa]rio|loca[çc][ãa]o|venda de|"
     r"pr[óo]prios municipais que|servid[ãa]o|lotes|terreno|ve[íi]culo|frota|revers[ãa]o"),
    ("Obras, urbanismo e habitação",
     r"per[íi]metro urbano|zona urbana|expans[ãa]o urbana|loteament|parcelamento do solo|plano diretor|c[óo]digo de (obras|posturas?)|postura|"
     r"regulariza[çc][ãa]o fundi|habita[çc]|casas? popular|moradia|edifica|cal[çc]ad|drenagem|propriedades de terceiros|pavimenta|asfalt|desmembra|remembra|condom[íi]ni|"
     r"\bobras|logradouros p[úu]blicos?,? (dá|para)|muro|constru[çc]|bairro|conselho municipal d[ae]s? cidades?|conselho da cidade|\bfios|postes|[áa]rea urbana|cemit[ée]rio|sepult|cidades"),
    ("Nomes de ruas e prédios públicos", r"denomina(?!d)|d[áa] (o )?nome|nome d[aeo] (rua|avenida|pra[çc]a|pr[ée]dio|escola)|passa a (se )?(chamar|denominar)"),
    ("Educação",
     r"educa[çc]|ensino|escola|\bCEI\b|creche|magist[ée]rio|professor|alun|estudant|universit|matr[íi]cula|FUNDE[FB]|merenda|pedag[óo]g|alfabetiza|bolsas? de estudo|did[áa]tic|leitura|bibliotec"),
    ("Cultura, esporte e turismo",
     r"\bcultur|esport|desport|turis|\blazer\b|carnaval|\bfesta|festiv|show|bandeira|bras[ãa]o|\bhino\b|\bartes\b|art[íi]stic|audiovisual|aldir blanc|paulo gustavo|jogos|campeonato|expob|museu|folcl|feira"),
    ("Saúde",
     r"sa[úu]de|hospital|m[ée]dic|vacin|epidemi|dengue|sanit[áa]ri|vigil[âa]ncia (em sa|sanit|epid)|mortalidade|enfermag|odontol|quimioterapia|medicament|farm[áa]c|\bSUS\b|endemias|aut(ismo|ista)|doen[çc]|gestante|sangue|c[âa]ncer"),
    ("Assistência social e direitos",
     r"assist[êe]ncia social|\bCMAS\b|\bFMAS\b|\bFEAS\b|\bFNAS\b|\bSUAS\b|\bCRAS\b|\bCREAS\b|crian[çc]a|adolescent|idos[ao]|mulher|defici[êe]nc|conselho tutelar|conselheir[oa] tutelar|"
     r"investimentos? socia|benef[íi]cios? eventua|renda m[íi]nima|bolsa fam|carente|renda b[áa]sica|inclus[ãa]o alimentar|alimentar de inclus|registro civil|fam[íi]lias|vulnerab|viol[êe]ncia|direitos humanos|igualdade racial|juventude|seguran[çc]a alimentar|prote[çc][ãa]o social|cadastro [úu]nico|programa[çc][ãa]o nº"),
    ("Conselhos, comissões e conferências", r"conselh|comiss[ãa]o|comit[êe]|confer[êe]ncia|n[úu]cleo municipal|grupo de trabalho|junta |c[âa]mara t[ée]cnica|equipe de apoio|audi[êe]ncia p[úu]blica|f[óo]rum"),
    ("Feriados, pontos facultativos e luto", r"feriado|ponto facultativo|\bluto\b|recesso|data comemorativa|\bdia (municipal|do|da|de) |semana (municipal|da|do)|calend[áa]rio (oficial|de)|expediente"),
    ("Meio ambiente e defesa civil",
     r"meio ambiente|ambienta(l|is)|[áa]rvore|arboriza|res[íi]duo|\blixo\b|coleta seletiva|saneamento|esgoto|defesa civil|emerg[êe]ncia|calamidade|estiagem|desastre|fauna|anima(l|is)|queimada|recursos h[íi]dricos|\b[áa]gua\b|\bSAAE\b|APA\b|polui|ru[íi]do|reserva (ecol|legal|natur)|parque natural"),
    ("Agricultura, indústria e comércio",
     r"agr[íi]col|agricult|agropecu|agr[áa]ri|\brura(l|is)\b|pecu[áa]r|produtor|assentament|ind[úu]stri|com[ée]rci|comercial|(?<!contratação de )empresa|microempre|empreended|inspe[çc][ãa]o (municipal|sanit|industrial)|\bSIM\b|desenvolvimento econ[ôo]mico|ambulante|feira|incentivo fiscal|hortas?\b|artesan|mototaxi|varejo|estabeleciment"),
    ("Trânsito, transporte e segurança", r"tr[âa]nsito|transport|t[áa]xi|\bvias p[úu]blicas|estacionament|velocidade|guarda (municipal|civil)|seguran[çc]a p[úu]blica|aeroporto|aer[óo]dromo|rodovi[áa]ri|estradas?|vigilantes?|bombeir|pol[íi]cia"),
    ("Utilidade pública, auxílios e homenagens",
     r"utilidade p[úu]blica( municipal)? (a|à|ao)\b|certificado de utilidade|(declara|reconhece|considera)[^.]*utilidade p[úu]blica[^.]*(associa|entidade|sociedade|clube|sindicato|igreja|funda)|t[íi]tulo (de|honor)|cidad[ãa]o (honor|batay)|homenag|h[óo]spedes? oficia|o pr[êe]mio|honraria|medalha|"
     r"m[ée]rito|subven[çc]|aux[íi]lio financeiro|ajuda financeira|contribui[çc][ãa]o (financeira|mensal|[àa])|repass|associa[çc][ãa]o|entidade|premia"),
    ("Organização da administração",
     r"estrutura (administrativa|organizacional)|organiza[çc][ãa]o (estrutural|administrativa|da (prefeitura|administra|c[âa]mara|procuradoria|controladoria))|secretaria[^.]*(cria|extin)|cria[^.]*(secretaria|departamento|fundo|autarquia|funda[çc][ãa]o)|controladoria|controle interno|procuradoria|ouvidoria|"
     r"regimento interno|lei org[âa]nica|di[áa]rio oficial|transpar[êe]ncia|acesso [àa] informa|prote[çc][ãa]o de dados|\bLGPD\b|governo digital|transi[çc][ãa]o|reforma administrativa|s[íi]mbolos|arquivo|documentos|c[âa]mara municipal (de bata)?[^.]*(funciona|sede|sess)|sess(ão|ões)|revoga[çc][ãa]o de leis|em lei de sua autoria|delega|\bordenador|desburocrat"),
]
SO_ESTE = [(n, re.compile(r, re.I)) for n, r in SO_ESTE]
REGRAS = [(n, re.compile(r, re.I)) for n, r in REGRAS]
ORDEM = sorted({n for n, _ in SO_ESTE + REGRAS}, key=lambda n: n.translate(str.maketrans("áâãéêíóôõúçÁÂÓ", "aaaeeioooucAAO")))

# pedaços que enganam as regras: nomes de secretarias, fecho das ementas e o nome do Município
LIMPAR = re.compile(
    r"exerc[íi]cio financeiro|(,? e )?d[áa]o? (outras )?provid[êe]ncias( correlatas)?|"
    r"(,|-|\blotad[oa]s?)?\s*(d|n)?a?\(?\s*secretaria(s)? (municipal|municipais|mun\.)?\s*(de|da|do)\s+[A-ZÀ-Ú][\wÀ-ú]*((,| e|,? -) (de )?[A-ZÀ-Ú][\wÀ-ú]*( [A-ZÀ-Ú][\wÀ-ú]*)*| [A-ZÀ-Ú][\wÀ-ú]*)*")


def classificar(texto, tipo):
    for nome, regra in SO_ESTE:
        if not tipo.startswith("Lei") and regra.search(texto) and (tipo == "Portaria" or nome != "Servidores e cargos"):
            return [nome]
    achados = [nome for nome, regra in REGRAS if regra.search(texto)]
    if "Covid-19" in achados:  # a "emergência" desses decretos é a da saúde, não a da defesa civil
        achados = [a for a in achados if a != "Meio ambiente e defesa civil"]
    return achados


def campo(cabecalho, nome):
    m = re.search(rf"^{nome}: *(.*)$", cabecalho, re.M)
    if not m:
        return ""
    v = m.group(1).strip()
    return json.loads(v) if v.startswith('"') else v


def ler(arquivo):
    texto = arquivo.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return None
    cab, caminho = m.group(1), arquivo.relative_to(DOCS).as_posix()
    titulo, data = campo(cab, "title"), campo(cab, "data")
    if caminho.startswith("lei-organica/"):
        tipo, orgao = "Lei Orgânica", ""
    elif titulo.startswith("Lei Complementar"):
        tipo, orgao = "Lei Complementar", ""
    elif titulo.startswith("Lei"):
        tipo, orgao = "Lei Ordinária", ""
    elif titulo.startswith("Decreto"):
        tipo, orgao = "Decreto", "Prefeitura Municipal"
    elif titulo.startswith("Portaria"):
        tipo, orgao = "Portaria", campo(cab, "orgao")
    else:
        tipo = "Resolução"
        orgao = campo(cab, "orgao") or ("Secretaria Municipal de Educação, Cultura, Esporte e Lazer" if "SECEL" in titulo else "")
    m = re.search(r"nº ([\d.]+)(?:/(\d{4}))?", titulo)
    numero = int(m.group(1).replace(".", "")) if m else 0
    ano = int((m and m.group(2)) or data[:4] or 0)
    if not ano:
        m = re.search(r"-(\d{4})\.md$", caminho)
        ano = int(m.group(1)) if m else 0
    corpo = texto.split("<!-- início do texto -->")[-1]
    return {"caminho": caminho, "titulo": titulo, "tipo": tipo, "orgao": orgao, "numero": numero, "ano": ano,
            "data": data, "ementa": campo(cab, "ementa"), "corpo": corpo}


def artigo_primeiro(corpo):
    """O começo do art. 1º (ou do texto), que diz do que a norma trata quando a ementa não diz."""
    m = re.search(r"\*\*Art(?:igo)?\.? ?1[º°o]?.*?\*\*(.{0,400})", corpo, re.S)
    return re.sub(r"\]\([^)]*\)|[\[*_]", "", m.group(1) if m else corpo[:700])


def assuntos(normas, ajustes):
    # a Prefeitura e a Câmara numeram as portarias cada uma por si: a citada é sempre do mesmo órgão
    def chave(tipo, numero, ano, orgao):
        return tipo, numero, ano, orgao if tipo == "Portaria" else ""

    por_chave = {chave(n["tipo"], n["numero"], n["ano"], n["orgao"]): n for n in normas if n["numero"]}
    nomes = {"lei complementar": "Lei Complementar", "lei": "Lei Ordinária", "decreto": "Decreto", "portaria": "Portaria"}
    citacao = re.compile(r"(lei complementar|lei|decreto|portaria)s?(?: municipa(?:l|is))?,?\s*(?:(?:de )?n[.º°os]*\s*-?\s*)?0*([\d.]+)"
                         r"(?:\s*/\s*(\d{4}|\d{2})|,? (?:de )?[^/;]{0,30}?de (\d{4}))", re.I)

    def de(n, visitados=()):
        if n["caminho"] in ajustes:
            return ajustes[n["caminho"]]
        if "assuntos" in n:
            return n["assuntos"]
        ementa = LIMPAR.sub(" ", n["ementa"])
        r = classificar(ementa, n["tipo"])
        if not r or r == ["Organização da administração"]:
            # assuntos da norma citada na ementa ("Altera o art. 3º da Lei nº 490/2001")
            for m in citacao.finditer(ementa):
                ano = int(m.group(3) or m.group(4))
                ano += 0 if ano > 99 else (1900 if ano > 50 else 2000)
                citada = por_chave.get(chave(nomes[m.group(1).lower()], int(m.group(2).replace(".", "") or 0), ano, n["orgao"]))
                if citada and citada["caminho"] not in visitados and citada is not n:
                    r = r + [a for a in de(citada, visitados + (n["caminho"],)) if a not in r and a != OUTROS]
            if not r:
                r = classificar(LIMPAR.sub(" ", artigo_primeiro(n["corpo"])), n["tipo"])
        return r or [OUTROS]

    for n in normas:
        n["assuntos"] = de(n)


def main():
    arquivos = [a for a in sorted(DOCS.rglob("*.md")) if a.name != "index.md" and a.parent != DOCS]
    normas = [n for n in map(ler, arquivos) if n]
    ajustes = json.loads(AJUSTES.read_text(encoding="utf-8")) if AJUSTES.exists() else {}
    caminhos = {n["caminho"] for n in normas}
    for c, lista in ajustes.items():
        if c not in caminhos:
            print(f"AVISO: ajustes.json cita {c}, que não existe")
        for a in lista:
            if a not in ORDEM + [OUTROS]:
                raise SystemExit(f"ajustes.json: assunto desconhecido em {c}: {a}")
    assuntos(normas, ajustes)
    if "--sobras" in sys.argv:
        for n in normas:
            if n["assuntos"] == [OUTROS]:
                print(n["caminho"], "|", n["ementa"], "|", " ".join(artigo_primeiro(n["corpo"]).split())[:250])
    tipos = ["Lei Orgânica", "Lei Ordinária", "Lei Complementar", "Decreto", "Portaria", "Resolução"]
    orgaos = [""] + sorted({n["orgao"] for n in normas if n["orgao"]})
    temas = ORDEM + [OUTROS]
    # mais recentes primeiro; cada norma é uma lista, para o arquivo ficar pequeno
    normas.sort(key=lambda n: (n["data"] or f"{n['ano']}-00-00", n["numero"]), reverse=True)
    linhas = [[n["caminho"][:-3] + "/", n["titulo"], tipos.index(n["tipo"]), n["numero"], n["ano"], n["data"],
               orgaos.index(n["orgao"]), [temas.index(a) for a in n["assuntos"]], n["ementa"]] for n in normas]
    SAIDA.write_text(json.dumps({"tipos": tipos, "orgaos": orgaos, "assuntos": temas, "normas": linhas},
                                ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(linhas)} normas em {SAIDA.relative_to(RAIZ)} ({SAIDA.stat().st_size // 1024} KB)")
    if "--contar" in sys.argv:
        for i, a in enumerate(temas):
            print(f"{sum(i in l[7] for l in linhas):5} {a}")


if __name__ == "__main__":
    main()
