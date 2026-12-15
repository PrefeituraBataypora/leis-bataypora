"""Leitura das edições do Diário (Assomasul) até 2019, no formato antigo (diariomunicipal.com.br): páginas em duas
colunas, com uma faixa "ESTADO DE MATO GROSSO DO SUL / PREFEITURA MUNICIPAL DE ..." no começo do trecho de cada
município, que pode estar no meio da página. O pdftotext -layout mistura as colunas e traz os municípios vizinhos.

Aqui, onde existe o fio vertical no meio da página, é lida primeiro a coluna da esquerda e depois a da direita; o resto
(tabelas e anexos na largura toda, no fim da edição) é lido na linha inteira. Do texto em ordem fica só o trecho de Batayporã.
Usado por baixar.py (paginas_bataypora).
"""
import re
import subprocess

CABECALHO = re.compile(r"^.*Mato Grosso do Sul\s*,\s*\d+º? de \w+ de \d{4}\s*•.*$", re.M)
NUMERO = re.compile(r"\bANO\s+[IVXL]+\s*\|\s*N[º°o]\s*(\d{4}[a-z]?)\b")
MUNICIPIO = re.compile(r"^\s*ESTADO DE MATO GROSSO DO SUL\s*$\n+^\s*((?:PREFEITURA|C[ÂA]MARA|CONS[ÓO]RCIO|ASSOCIA|FUNDO|INSTITUTO)[^\n]*)$", re.M)
RODAPE = re.compile(r"^\s*www\.diariomunicipal\.com\.br/assomasul.*$", re.M)
MAX_PAGINAS = 200
ALTO = 31  # o cabeçalho da página fica acima disso, em pontos


def _rodar(*cmd):
    return subprocess.run(cmd, capture_output=True).stdout


def _fio(pdf, p):
    """(largura, altura, x do fio, y onde ele acaba) da página, em pontos; y = 0 se não há colunas.

    O trecho em colunas começa sempre no alto da página, logo abaixo do cabeçalho, com o fio bem no meio. As tabelas
    largas também têm linhas verticais perto do meio: por isso o fio tem de começar no alto e nenhuma palavra pode
    cruzá-lo. Na capa (página 1) as colunas começam mais abaixo, depois do logotipo."""
    pgm = _rodar("pdftoppm", "-r", "72", "-gray", "-f", str(p), "-l", str(p), str(pdf))
    m = re.match(rb"P5\s+(\d+)\s+(\d+)\s+255\s", pgm)
    larg, alt = int(m.group(1)), int(m.group(2))
    px = pgm[m.end():]
    fio, ini, fim = larg // 2, 28, 0
    for x in range(larg // 2 - 2, larg // 2 + 2):
        y = next((y for y in range(28, 130 if p == 1 else 40)
                  if all(px[(y + k) * larg + x] < 170 for k in (range(100) if p == 1 else (0, 5)))), None)
        if y is None:
            continue
        comeco = y
        while y < alt and px[y * larg + x] < 170:
            y += 1
        if y > fim:
            fio, ini, fim = x, comeco, y
    if fim < 100:
        return larg, alt, fio, 0
    for x0, y0, x1, y1 in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)"',
                                     _rodar("pdftotext", "-bbox", "-f", str(p), "-l", str(p), str(pdf), "-").decode("utf-8", "replace")):
        if float(x0) < fio - 2 and float(x1) > fio + 3 and ini + 3 < float(y0) and float(y1) < fim:
            return larg, alt, fio, 0
    return larg, alt, fio, fim


def _recorte(pdf, p, x, y, w, h):
    t = _rodar("pdftotext", "-layout", "-f", str(p), "-l", str(p), "-x", str(x), "-y", str(y), "-W", str(w), "-H", str(h),
               str(pdf), "-").decode("utf-8", "replace").replace("\f", "")
    return t.strip("\n")


def pagina(pdf, p):
    larg, alt, fio, fim = _fio(pdf, p)
    partes = [_recorte(pdf, p, 0, ALTO, fio, fim - ALTO), _recorte(pdf, p, fio + 1, ALTO, larg - fio, fim - ALTO)] if fim else []
    if alt - fim > 10:
        partes.append(_recorte(pdf, p, 0, fim, larg, alt - fim))
    return "\n".join(t for t in partes if t.strip())


def numero(texto):
    """Número da edição, no cabeçalho da página ("... • ANO X | Nº 2267"); None se não for o formato antigo.
    A edição extraordinária tem uma letra depois do número e é devolvida como texto ("2278a")."""
    m = CABECALHO.search(texto) and NUMERO.search(texto)
    return (int(m.group(1)) if m.group(1).isdigit() else m.group(1)) if m else None


def trecho(pdf, total, bruto):
    """[(página, texto)] só com o trecho de Batayporã. `bruto`: texto simples de cada página, para achar onde começa."""
    out, dentro, p = [], False, 1
    while p <= total and len(out) < MAX_PAGINAS:
        if not dentro and not re.search(r"MUNICIPAL\s+DE\s+BATAYPOR", bruto[p - 1], re.I):
            p += 1
            continue
        t = RODAPE.sub("", CABECALHO.sub("", pagina(pdf, p)))
        partes, pos = [], 0
        for m in MUNICIPIO.finditer(t):
            if dentro:
                partes.append(t[pos:m.start()])
            dentro = bool(re.search(r"BATAYPOR", m.group(1)))
            pos = m.start()
        if dentro:
            partes.append(t[pos:])
        t = "\n".join(x.strip("\n") for x in partes if x.strip())
        if t.strip():
            out.append((p, t))
        p += 1
    return out
