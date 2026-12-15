"""Índice das publicações de Batayporã no Diário Oficial dos Municípios (Assomasul) e a formatação da publicação nas
páginas do site.

As publicações vêm de FONTES/diario/AAAA/atos/*.json: os atos de cada edição, listados pela Haiku a partir das
páginas de Batayporã que scripts/diario/baixar.py guardou (instruções em scripts/diario/pedido-atos.txt). Usado por
scripts/decretos/montar.py (decretos) e scripts/diario/aplicar.py (leis).
"""
import json
import re
from functools import lru_cache
from pathlib import Path

FONTES = Path.home() / "Documents/leis-bataypora-fontes/diario"
ASSOMASUL = "Diário Oficial dos Municípios (Assomasul)"
NOVA_ABA = '{ target="_blank" rel="noopener" }'  # o PDF da edição abre em outra aba


def br(data):
    a, m, d = data.split("-")
    return f"{d}/{m}/{a}"


def yaml(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


@lru_cache(maxsize=None)
def _edicoes():
    """Edições baixadas: {nome do arquivo: (link do PDF, {página do Diário: página do PDF})} e, para as edições
    normais (não suplemento), também {número da edição: ...}, para dar link às publicações achadas pelo Gemini."""
    ed = {}
    for f in sorted(FONTES.glob("*/edicoes/*.json")):
        d = json.loads(f.read_text())
        info = (d["url"], {p["pagina_diario"]: p["pagina_pdf"] for p in d["paginas"] if p["pagina_diario"]})
        ed[f.stem] = info
        if str(d.get("edicao") or "").isdigit() and "SUPLEMENTO" not in d["titulo"].upper():  # 2278a: extraordinária
            ed[int(d["edicao"])] = info
    return ed


def link(x):
    """Link do PDF da edição no Diário da Assomasul, aberto na página do ato (#page=N), ou None."""
    if nome_diario(x) != ASSOMASUL or x["edicao"] <= 0:
        return None
    info = _edicoes().get(x.get("arquivo_edicao")) or _edicoes().get(x["edicao"])
    if not info:
        return None
    url, mapa = info
    pg = x["pagina_inicial"]
    return f"{url}#page={mapa.get(pg, pg)}" if pg else url


@lru_cache(maxsize=None)
def _indice():
    idx = {}
    for f in sorted(FONTES.glob("*/atos/*.json")):
        d = json.loads(f.read_text())
        edicao = int(re.match(r"\d+", str(d["edicao"])).group())
        for a in d["atos"]:
            if not a.get("ato_referido") and (not (a.get("ementa") or "").strip() or re.search(
                    r"sem (o )?(texto|corpo)|s[óo] (o )?t[íi]tulo|apenas (o )?t[íi]tulo|n[ãa]o h[áa] texto|n[ãa]o consta|t[íi]tulo de portaria",
                    a["ementa"], re.I)):
                continue  # só o título, sem texto (ex.: "Portaria nº 2, de 04/01/2021" citada na assinatura de um edital)
            if re.search(r"anula", a["tipo"], re.I):
                continue  # aviso de anulação: a publicação anulada é marcada em correcoes.json (Decreto 45/2024, ed. 3594)
            alvo = a.get("ato_referido") or a  # retificação de outro ato: vale para o ato retificado
            if not alvo.get("numero") or not alvo.get("ano") or not str(alvo["numero"]).isdigit():
                continue
            tipo = alvo["tipo"].strip().lower()
            if tipo == "decreto" and (alvo.get("orgao") or a.get("orgao") or "").lower().startswith("c"):
                tipo = "decreto da câmara"  # numeração própria (ex.: Decreto nº 3/2026 da Câmara, concurso)
            chave = (tipo, int(alvo["numero"]), int(alvo["ano"]))
            rotulo = ("publicação sem efeito" if a.get("sem_efeito") else  # anulada por aviso (correcoes.json)
                      "retificação" if re.search(r"retific|errata", a["tipo"], re.I) else
                      "republicação" if a.get("republicacao") or re.search(r"republica", a["tipo"], re.I) else
                      "retificação" if a.get("ato_referido") else "publicação")
            idx.setdefault(chave, []).append({
                "diario": ASSOMASUL, "edicao": edicao, "data": d["data"], "pagina_inicial": a["pagina_inicial"] or 0,
                "pagina_final": a["pagina_final"] or a["pagina_inicial"] or 0, "confirma_decreto": True,
                "tipo": rotulo, "fonte": f.name, "arquivo_edicao": f.stem,
                "orgao": a.get("orgao") or "Prefeitura"})  # portarias: Prefeitura e Câmara têm numeração própria
    return idx


def do_diario(tipo, numero, ano):
    """Publicações de um ato achadas nas edições baixadas: do_diario("decreto", 13, 2021)."""
    return list(_indice().get((tipo, int(numero), int(ano)), []))


def nome_diario(x):
    nome = x["diario"].strip()
    return ASSOMASUL if re.search(r"assomasul|munic[íi]pios", nome, re.I) else nome


def juntar(*listas, data_ato=None, aviso=""):
    """Junta publicações de várias fontes, sem repetir a mesma edição e página; da mais antiga para a mais nova."""
    pubs, vistas = [], set()
    for x in sorted((x for l in listas for x in l), key=lambda x: x["data"]):
        comprovante = x["tipo"].strip().lower() == "comprovante"  # envio à Assomasul: tem a data, mas não a edição
        chave = (nome_diario(x), x["edicao"], x["pagina_inicial"]) if x["edicao"] > 0 else (nome_diario(x), x["data"])
        if (not x["confirma_decreto"] or (x["edicao"] <= 0 and not comprovante)
                or not re.match(r"\d{4}-\d\d-\d\d$", x["data"])):
            continue
        mesma = [p for p in pubs if x["edicao"] > 0 and p["edicao"] == x["edicao"] and nome_diario(p) == nome_diario(x)
                 and abs((p["pagina_inicial"] or 0) - (x["pagina_inicial"] or 0)) <= 1]
        if chave in vistas or mesma:
            # mesma publicação vinda de outra fonte: a anulação e a republicação (correcoes.json) valem sobre a da
            # pasta da prefeitura (Decreto 3/2024: republicado na edição 3509)
            if x["tipo"] == "publicação sem efeito":
                for p in mesma or [p for p in pubs if p["edicao"] == x["edicao"] and nome_diario(p) == nome_diario(x)]:
                    p["tipo"] = x["tipo"]
            elif x["tipo"] == "republicação":
                for p in mesma:
                    if p["tipo"].strip().lower() == "publicação":
                        p["tipo"] = x["tipo"]
            continue
        vistas.add(chave)
        if data_ato and x["data"] < data_ato:
            print(f"AVISO: {aviso} de {data_ato} publicado em {x['data']} (edição {x['edicao']})")
        pubs.append(x)
    # comprovante de envio (sem edição) é redundante quando uma edição de até 7 dias antes ou depois já foi achada
    # (Decreto 44/2026: mesmo dia; Decretos 91 e 92/2025: comprovante de 22/12, edição de 19/12)
    from datetime import date
    datas = [date.fromisoformat(x["data"]) for x in pubs if x["edicao"] > 0]
    return [x for x in pubs if not (x["tipo"].strip().lower() == "comprovante"
                                    and any(abs((date.fromisoformat(x["data"]) - d).days) <= 7 for d in datas))]


def paginas(x):
    a, b = x["pagina_inicial"], x["pagina_final"]
    if not a:
        return ""
    return f"págs. {a} a {b}" if b and b != a else f"pág. {a}"


def linhas_md(pubs):
    """"**Publicação:** Diário Oficial dos Municípios (Assomasul) nº 2764, de 13/01/2021, pág. 76." (uma por linha)"""
    if not pubs:
        return []
    out = []
    for x in pubs:
        tipo = x["tipo"].strip().lower()
        rot = "Publicação" if tipo in ("publicação", "comprovante", "") else tipo[:1].upper() + tipo[1:]
        rot = re.sub(r"\banexo ([ivx]+)\b", lambda m: "Anexo " + m[1].upper(), rot)
        pg = paginas(x)
        if x["edicao"] > 0:
            texto = f"nº {x['edicao']}, de {br(x['data'])}" + (f", {pg}" if pg else "")
            url = link(x)
            out.append(f"**{rot}:** {nome_diario(x)} " + (f"[{texto}]({url}){NOVA_ABA}" if url else texto) + ".")
        else:
            out.append(f"**{rot}:** {nome_diario(x)}, de {br(x['data'])} (o comprovante de envio da matéria não traz o "
                       "número da edição nem a página).")
    return ["  \n".join(out), ""]


def coluna(pubs):
    if not pubs:
        return "—"
    validas = [x for x in pubs if x["tipo"].strip().lower() != "publicação sem efeito"] or pubs
    x = next((x for x in validas if x["tipo"].strip().lower() == "publicação"), validas[0])
    if x["edicao"] <= 0:
        return br(x["data"])
    pref = "" if nome_diario(x) == ASSOMASUL else nome_diario(x) + " "
    pg = paginas(x).replace("págs.", "p.").replace("pág.", "p.")
    texto = f"nº {x['edicao']}, {br(x['data'])}" + (f", {pg}" if pg else "")
    url = link(x)
    # só houve a publicação tornada sem efeito, sem republicação (Portaria 18/2025)
    aviso = " (publicação sem efeito)" if x["tipo"].strip().lower() == "publicação sem efeito" else ""
    return (f"{pref}[{texto}]({url}){NOVA_ABA}" if url else pref + texto) + aviso


def yaml_front(pubs):
    out = ["publicacao:"] if pubs else []
    for x in pubs:
        out += [f"  - diario: {yaml(nome_diario(x))}", f"    edicao: {x['edicao'] or 'null'}", f"    data: {x['data']}",
                f"    paginas: {yaml(paginas(x))}", f"    tipo: {yaml(x['tipo'])}"]
        if link(x):
            out.append(f"    link: {yaml(link(x))}")
    return out
