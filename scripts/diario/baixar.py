"""Baixa, com calma, as edições do Diário Oficial dos Municípios (Assomasul) de um período e guarda só as páginas de
Batayporã.

Para cada dia, pede a lista de edições (https://www.diariooficialms.com.br?data=DD/MM/AAAA, uma resposta pequena) e
baixa cada PDF (ficam num armazenamento de arquivos, não no servidor do Diário). Do PDF tira, com pdftotext, as páginas
de Batayporã: as que têm "BATAYPORÃ" e as seguintes até aparecer o cabeçalho de outro município (atos longos ocupam
várias páginas sem repetir o cabeçalho). CPF e RG viram [omitido]. O PDF é apagado depois; fica só
FONTES/diario/AAAA/edicoes/NNNN.json com a edição, a data, o link e o texto de cada página de Batayporã (com o número
da página no Diário). Edições já guardadas não são baixadas de novo; o script pode parar e continuar depois.

Educação com o servidor: um download por vez, PAUSA_PDF segundos entre os PDFs, PAUSA_LISTA entre as listas do dia,
no máximo MAX_PDFS PDFs por execução, e para de vez se o servidor responder 429 ou 5xx.

Até 2019 o Diário tinha outro formato (duas colunas, vários municípios por página): colunas.py lê as colunas em ordem e
guarda só o trecho de Batayporã. A lista do site dá essas edições só pela data; o número vem do cabeçalho do PDF, e o
arquivo fica com o mesmo nome dos outros anos (2267-15-01-2019.json).

Uso: python3 scripts/diario/baixar.py 2021-01-01 2021-01-31
"""
import http.client
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import colunas  # noqa: E402

FONTES = Path.home() / "Documents/leis-bataypora-fontes/diario"
LISTA = "https://www.diariooficialms.com.br?data={}"
UA = "Mozilla/5.0 (compatible; leitor-de-diario/1.0)"
PAUSA_PDF, PAUSA_LISTA, MAX_PDFS = 60, 5, 40

CPF = re.compile(r"(CPF(?:/MF|\s*\(MF\))?\s*(?:n[º°o.]*|sob\s*(?:o\s*)?n?[º°o.]*|[:\-–])?\s*)(\d[\d.\-/ ]{9,16}\d)", re.I)  # aceita "123.456.789.10", "0123.456.789-10"
RG = re.compile(r"((?:\bRG\b\.?|\bR\.G\.|C[ée]dula\s+de\s+Identidade(?:\s+(?:RG|de\s+Registro\s+Geral))?|\bRegistro\s+Geral)\s*(?:n[º°o.]*|sob\s*(?:o\s*)?n?[º°o.]*|:)?\s*)"
                r"(\d[\d.\-xX ]{3,}\d)", re.I)
CPF_SOLTO = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{3}\.\d{3}\.\d{3}\s?/\s?\d{2}\b")
DV_SOBRA = re.compile(r"\[omitido\]-[ \t-]*\n?[ \t-]*\d{1,2}(?!\d)|\[omitido\]-(?=[ \t]*\n)")
CPF_TABELA = re.compile(r"(?<![\d.,/])\d{3}\.?\d{3}\.?\d{3}\s?[.\-_]{0,2}\s?\d{2}(?![\d,]|\.\d)")  # coluna de CPF
# em tabela, com separador trocado ou sobrando: "123.456.789.-10", "123.456.789_10", "123.456.789- 10", "123456789 10"
DEZ = re.compile(r"(?<![\w.,/])\d{10}(?![\w]|[.,/]\d)")  # CPF que perdeu o zero inicial numa coluna de tabela ("1234567890")
ONZE = re.compile(r"(?<![\d.,/])\d{11}(?!\d|[.,/]\d)")  # CPF sem pontuação, como no nome de MEI ("FULANO 12345678910")
# RG já mascarado só em parte pela prefeitura ou pela Câmara: "RG nº 1*****68" (Portaria 19/2025 da Câmara)
RG_ASTER = re.compile(RG.pattern.split("(\\d[")[0] + r"((?=[\d.\-]*\*)[\d*][\d*.\-]*[\d*])", re.I)
RG_SSP = re.compile(r"\b\d[\d.\-]{3,}\d(?=\s*[-/]?\s*SSP)", re.I)  # RG solto: "001234567/SSP/MS", "123.456 SSP/MS"
CPF_PARCIAL = re.compile(r"(?<![0-9A-Za-z_*])(?=[\d.X*\-–\s]{0,8}[X*])(?:[\dX*]{3}\s?\.?\s?[\dX*]{3}\.?\s?[\dX*]{3}\s?[-–]?\s?[\dX*]{1,2}|[\dX*]{1,3}\.[\dX*]{3}\.[\dX*]{2,3})(?![\w*])", re.I)  # já mascarado pela prefeitura: "123.XXX.XXX-10", "***.456.789-**", "1.***.**0", "012 .XXX.XXX-10", "123.XXX.\nXXX-10"
CPF_ASTER = re.compile(r"(CPF(?:/MF)?\s*(?:n[º°o.]*)?\s*[:\-–]?\s*)([\d*Xx](?=[\d*Xx.\-–/ ]*\d)[\d*Xx.\-–/ ]{5,}[\d*Xx])")  # mascarado só em parte: "CPF:***456.789.*** - **"
BATAYPORA = re.compile(r"BATAYPOR[ÃA]", re.I)
OUTRO = re.compile(r"(PREFEITURA|C[ÂA]MARA) MUNICIPAL\s+DE\s+(?!BATAYPOR)[A-ZÀ-Ú]", re.I)


class Parar(Exception):
    pass


def omitir(t):
    t = CPF.sub(lambda m: m.group(1) + "[omitido]", t)
    t = CPF_ASTER.sub(lambda m: m.group(1) + "[omitido]", t)
    t = RG.sub(lambda m: m.group(1) + "[omitido]", t)
    t = RG_SSP.sub("[omitido]", t)
    t = RG_ASTER.sub(lambda m: m.group(1) + "[omitido]", t)
    t = CPF_PARCIAL.sub("[omitido]", t)
    t = CPF_TABELA.sub("[omitido]", t)
    t = ONZE.sub("[omitido]", t)
    t = DEZ.sub("[omitido]", t)
    t = CPF_SOLTO.sub("[omitido]", t)
    # dígitos verificadores que ficaram depois da máscara, às vezes na linha seguinte ("CPF nº [omitido]-" / "53")
    return DV_SOBRA.sub("[omitido]", t)


def pedir(url, xhr=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"X-Requested-With": "XMLHttpRequest"} if xhr else {})})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 429 or e.code >= 500:
            raise Parar(f"servidor respondeu {e.code} em {url}")
        raise
    except (http.client.IncompleteRead, urllib.error.URLError, ConnectionError, TimeoutError) as e:
        # conexão caiu no meio: no PDF de 09/06/2026 o urllib parava sempre no mesmo byte e o curl baixava inteiro.
        # Espera e tenta uma vez com o curl; se falhar, para.
        print(f"  conexão falhou ({type(e).__name__}); nova tentativa com curl em {PAUSA_PDF}s", flush=True)
        time.sleep(PAUSA_PDF)
        cmd = ["curl", "-sSf", "--max-time", "300", "-A", UA] + (["-H", "X-Requested-With: XMLHttpRequest"] if xhr else []) + [url]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != 0:
            raise Parar(f"conexão falhou em {url}: {type(e).__name__}; curl: {r.stderr.decode().strip()}")
        return r.stdout


SO_DATA = re.compile(r"\d\d/\d\d/\d{4}")  # título das edições de 2019: "15/01/2019"


def edicoes_do_dia(d):
    html = pedir(LISTA.format(d.strftime("%d/%m/%Y")), xhr=True).decode("utf-8", "replace")
    out = []
    for m in re.finditer(r'href="(https://[^"]+\.pdf)".*?<i class="fas fa-file-pdf"></i>\s*([^<]+?)\s*<span', html, re.S):
        titulo = re.sub(r"\s+", " ", m.group(2)).strip()  # "2764 - 13-01-21" ou "4229 - 30-11-2026 - SUPLEMENTO"
        n = re.match(r"(\d+)", titulo)
        out.append({"url": m.group(1), "titulo": titulo, "edicao": int(n.group(1)) if n and not SO_DATA.match(titulo) else None})
    return out


def numero_pagina(texto):
    """Número da página do Diário: o número sozinho no fim da última linha com texto (rodapé)."""
    linhas = [l for l in texto.splitlines() if l.strip()]
    for l in reversed(linhas[-3:]):
        m = re.search(r"(?:^|\s)(\d{1,4})(?:/\d{2,4})?\s*$", l)  # "34/216" até janeiro de 2020
        if m:
            return int(m.group(1))
    return None


def paginas_bataypora(pdf):
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    total = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    bruto = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout.split("\f")
    n = next((x for x in map(colunas.numero, bruto[:3]) if x), None)
    if n:  # formato antigo, em duas colunas
        return total, [{"pagina_pdf": i, "pagina_diario": numero_pagina(bruto[i - 1]) or i, "texto": omitir(t)}
                       for i, t in colunas.trecho(pdf, total, bruto)], n
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout.split("\f")
    escolhidas = escolher(list(enumerate(txt[:total], 1)))
    return total, [{"pagina_pdf": i, "pagina_diario": numero_pagina(txt[i - 1]), "texto": omitir(txt[i - 1])}
                   for i in escolhidas], None


def sumario(t):
    """A capa das edições recentes traz um SUMÁRIO com todos os municípios, Batayporã inclusive."""
    return bool(re.search(r"SUM[ÁA]RIO", t)) and len(re.findall(r"Prefeitura Municipal de", t, re.I)) >= 3


def escolher(pags):
    """[(página do PDF, texto)] -> páginas de Batayporã: as que citam Batayporã (menos o sumário) e até 10 seguintes,
    contíguas, até aparecer o cabeçalho de outro município. Também usado por textos.py sobre as páginas já guardadas."""
    escolhidas, seguindo, anterior = [], 0, None
    for i, t in pags:
        if anterior is not None and i != anterior + 1:
            seguindo = 0
        anterior = i
        if BATAYPORA.search(t) and not sumario(t):
            seguindo = 10  # até 10 páginas de continuação sem cabeçalho
            escolhidas.append(i)
        elif seguindo and not OUTRO.search(t) and not sumario(t):
            seguindo -= 1
            escolhidas.append(i)
        else:
            seguindo = 0
    return escolhidas


def guardar(e, d, pdf, pasta):
    """Grava o JSON da edição a partir do PDF baixado e devolve a linha do resumo."""
    tamanho = pdf.stat().st_size
    total, pags, n = paginas_bataypora(pdf)
    nome = nome_arquivo(e)
    if n:
        e = {**e, "edicao": n, "formato": "colunas"}
        nome = f"{n}-{nome}"
        outra = next((f.stem for f in sorted(pasta.glob(f"{n}-*.json"))
                      if json.loads(f.read_text())["data"] < d.isoformat()), None)
        if outra:  # o site repete a mesma edição numa data posterior: fica registrada, sem as páginas
            e, pags = {**e, "repetida": outra}, []
    (pasta / f"{nome}.json").write_text(json.dumps({**e, "data": d.isoformat(), "tamanho": tamanho, "paginas_total": total,
                                                    "paginas": pags}, ensure_ascii=False, indent=1))
    return f"{d} {e['titulo']}: {tamanho / 1e6:.1f} MB, {total} págs., {len(pags)} de Batayporã"


def nome_arquivo(e):
    return re.sub(r"\W+", "-", e["titulo"]).strip("-")


def guardada(e, pasta):
    """A edição já está em edicoes/? Duas edições de 2019 no mesmo dia podem ter o mesmo título: decide o endereço do PDF."""
    nome = nome_arquivo(e)
    if not SO_DATA.match(e["titulo"]):
        return (pasta / f"{nome}.json").exists()
    return any(json.loads(f.read_text())["url"] == e["url"] for f in pasta.glob(f"*{nome}.json"))


def main():
    ini, fim = (date.fromisoformat(a) for a in sys.argv[1:3])
    baixados = 0
    d = ini
    try:
        while d <= fim:
            pasta = FONTES / str(d.year) / "edicoes"
            pasta.mkdir(parents=True, exist_ok=True)
            lista = edicoes_do_dia(d)
            time.sleep(PAUSA_LISTA)
            for e in lista:
                if guardada(e, pasta):
                    continue
                if baixados >= MAX_PDFS:
                    raise Parar(f"limite de {MAX_PDFS} PDFs por execução")
                if baixados:
                    time.sleep(PAUSA_PDF)
                with tempfile.TemporaryDirectory() as tmp:
                    pdf = Path(tmp) / "e.pdf"
                    pdf.write_bytes(pedir(e["url"]))
                    linha = guardar(e, d, pdf, pasta)
                baixados += 1
                print(linha, flush=True)
            d += timedelta(days=1)
    except Parar as p:
        print("PARADO:", p, "— continue depois a partir de", d)
    print(f"fim: {baixados} PDFs baixados")


if __name__ == "__main__":
    main()
