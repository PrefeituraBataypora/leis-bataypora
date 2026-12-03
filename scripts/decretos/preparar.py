"""Prepara os decretos de um ano para a conversão com o Gemini.

Lê os arquivos da prefeitura em FONTES/decretos/ANO/orig (cópia da pasta da rede "DECRETOS MUN.ANO") e monta,
para cada número, a pasta de trabalho FONTES/decretos/ANO/trabalho/wNNN com:
  texto.md            o .doc principal convertido (textutil -> docx -> pandoc markdown)
  extra-*.md          anulação, retificação, republicação, extrato e termo de posse, se houver
  pg-N.png            páginas do PDF assinado/publicado, se houver
  arquivos.txt        de onde veio cada coisa
Os .doc da contabilidade que só têm o papel timbrado (sem texto) ficam marcados como "sem texto".
Rascunhos ("MINUTA", "DECRETO 000") ficam de fora.

Uso: python3 scripts/decretos/preparar.py 2025
"""
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import defaultdict
from pathlib import Path

ANO = sys.argv[1]
FONTES = Path.home() / "Documents/leis-bataypora-fontes/decretos" / ANO
ORIG, TRAB = FONTES / "orig", FONTES / "trabalho"
EXTRAS = ("ANULAÇÃO", "RETIFICAÇÃO", "REPUBLICAÇÃO", "SEGUNDA PUBLICAÇÃO", "EXTRATO", "TERMO DE POSSE", "ANEXO")
PDF_PREF = ("PUBLICAÇÃO", "DIGITAL", "ASSINADO", "")  # PDF do decreto inteiro, nessa ordem; extrato só se não houver outro


def nfc(s):
    return unicodedata.normalize("NFC", s)


NOME = re.compile(r"DECRETO (\d{2,3})\.(\d{4})(?:\s*(E|A0|AO|A)\s*(\d{2,3})\.\d{4})?", re.I)


PUBLICACAO = re.compile(r"PUBLICAÇÃO - DECRETO (\d{2,3})-(\d{4})", re.I)


def logico(nome):
    """"PUBLICAÇÃO - DECRETO 059-2026.pdf" é tratado como "DECRETO 059.2026-PUBLICAÇÃO.pdf"."""
    m = PUBLICACAO.match(nome)
    return f"DECRETO {int(m.group(1)):03d}.{m.group(2)}-PUBLICAÇÃO{nome[m.end():]}" if m else nome


def numeros(nome):
    """Números citados no nome: "DECRETO 107.2024 E 108.2024" -> [107, 108]; "095.2024 A0 099.2024" -> 95 a 99."""
    m = NOME.match(logico(nome))
    if not m or int(m.group(1)) == 0:
        return [], None
    a = int(m.group(1))
    if not m.group(4):
        return [a], m.group(2)
    b = int(m.group(4))
    return ([a, b] if m.group(3).upper() == "E" else list(range(a, b + 1))), m.group(2)


def numero(nome, tmp, aceitos):
    """Número do decreto: o do nome do arquivo; se o ano do nome estiver errado ("DECRETO 004.2023-EXECUÇÃO ORÇAMENTÁRIA
    PARA 2024"), vale o que está no texto do .doc, e os outros arquivos com o mesmo começo de nome vão junto."""
    ns, ano = numeros(nome)
    if not ns:
        return None
    n = ns[0]
    if ano == ANO:
        return n
    prefixo = nome[:13]
    if prefixo in aceitos:
        return aceitos[prefixo]
    if nome.lower().endswith((".doc", ".docx")):
        t = texto_doc(ORIG / nome, tmp)
        if re.search(rf"Decreto n[º°o]?\.? ?{n}, de .{{3,25}} de {ANO}", t, re.I):
            aceitos[prefixo] = n
            return n
    return None


def texto_doc(arq, tmp):
    docx = Path(tmp) / "x.docx"
    subprocess.run(["textutil", "-convert", "docx", "-output", str(docx), str(arq)], check=True, capture_output=True)
    r = subprocess.run(["pandoc", "-f", "docx", "-t", "markdown-smart-simple_tables-multiline_tables-grid_tables",
                        "--wrap=none", str(docx)], check=True, capture_output=True, text=True)
    return omitir(r.stdout)


CPF = re.compile(r"(CPF(?:/MF)?\s*(?:n[º°o.]*|sob\s*(?:o\s*)?n?[º°o.]*|:)?\s*)(\d{3}\.?\d{3}\.?\d{3}-?\d{2})", re.I)
RG = re.compile(r"((?:\bRG\b|\bR\.G\.|C[ée]dula de Identidade(?: RG)?)\s*(?:n[º°o.]*|sob\s*(?:o\s*)?n?[º°o.]*|:)?\s*)"
                r"(\d[\d.\-xX ]{3,}\d)", re.I)
CPF_SOLTO = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")


def omitir(t):
    """Troca números de CPF e RG por [omitido] (nunca vão para o Gemini nem para o site)."""
    t = CPF.sub(lambda m: m.group(1) + "[omitido]", t)
    t = RG.sub(lambda m: m.group(1) + "[omitido]", t)
    return CPF_SOLTO.sub("[omitido]", t)


def tipo(nome):
    # "ANULAÇÃO DE EMPENHO" e "ANULAÇÃO DE TERMO ADITIVO" são o assunto do decreto, não aviso de anulação de publicação
    u = re.sub(r"ANULAÇÃO DE (EMPENHO|TERMO)", r"\1", logico(nome).upper())
    for k in EXTRAS:
        if k in u:
            return k
    return "principal"


def agrupar(tmp):
    """Arquivos de cada decreto: {número: [arquivos]} (usado também por publicacoes.py)."""
    grupos = defaultdict(list)
    aceitos = {}
    arqs = sorted((a for a in ORIG.iterdir() if a.is_file()), key=lambda a: not a.name.lower().endswith((".doc", ".docx")))
    for arq in arqs:  # os .doc primeiro: o ano errado no nome é conferido no texto
        nome = nfc(arq.name)
        if nome.startswith(("~$", ".")) or not logico(nome).upper().startswith("DECRETO"):
            continue
        n = numero(nome, tmp, aceitos)
        if n:
            grupos[n].append(arq)
    return grupos


def main():
    TRAB.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        grupos = agrupar(tmp)
        resumo = []
        for n in sorted(grupos):
            w = TRAB / f"w{n:03d}"
            shutil.rmtree(w, ignore_errors=True)
            w.mkdir()
            log = []
            docs = [a for a in grupos[n] if a.suffix.lower() in (".doc", ".docx")]
            pdfs = [a for a in grupos[n] if a.suffix.lower() == ".pdf"]
            principais = sorted((a for a in docs if tipo(nfc(a.name)) == "principal"), key=lambda a: len(a.name))
            texto = ""
            for a in principais:  # o de nome mais curto primeiro; pula o papel timbrado vazio
                t = texto_doc(a, tmp)
                if len(re.findall(r"\w+", t)) > 60:
                    texto = t
                    log.append(f"texto.md <- {nfc(a.name)}")
                    break
                log.append(f"(vazio, só o papel timbrado) {nfc(a.name)}")
            if not texto:  # o .doc do decreto pode ter "ANEXO" no nome (ex.: "... - ANEXO REGIMENTO.doc")
                for a in sorted((a for a in docs if tipo(nfc(a.name)) == "ANEXO"), key=lambda a: len(a.name)):
                    t = texto_doc(a, tmp)
                    if re.search(r"Decreto n[º°o]?\.? ?\d+, de", t, re.I):
                        texto = t
                        log.append(f"texto.md <- {nfc(a.name)} (o nome tem ANEXO, mas é o decreto)")
                        break
            if texto:
                (w / "texto.md").write_text(texto)
            com_documentos = "[omitido]" in texto
            for a in docs:
                k = tipo(nfc(a.name))
                if k != "principal":
                    t = texto_doc(a, tmp)
                    slug = re.sub(r"\W+", "-", k.lower()).strip("-")
                    destino = w / f"extra-{slug}.md"
                    i = 2
                    while destino.exists():
                        destino = w / f"extra-{slug}-{i}.md"
                        i += 1
                    destino.write_text(t)
                    log.append(f"{destino.name} <- {nfc(a.name)}")
            pdf = None
            for pref in PDF_PREF:
                pdf = next((a for a in pdfs if pref in nfc(a.name).upper() and "EXTRATO" not in nfc(a.name).upper()), None)
                if pdf:
                    break
            pdf = pdf or next(iter(pdfs), None)
            if pdf and com_documentos:
                log.append(f"(PDF {nfc(pdf.name)} não convertido: o texto tem CPF/RG, e a imagem mostraria os números)")
                pdf = None
            if pdf:
                subprocess.run(["pdftoppm", "-q", "-r", "110", "-gray", "-png", str(pdf), str(w / "pg")], check=False)
                for f in w.glob("pg-*.png"):
                    f.rename(w / re.sub(r"pg-0*(\d+)", r"pg-\1", f.name))
                log.append(f"pg-*.png <- {nfc(pdf.name)}")
            (w / "arquivos.txt").write_text("\n".join(log) + "\n")
            estado = "texto" if texto else ("só pdf" if pdf else "SEM TEXTO")
            resumo.append(f"{n:3d} {estado:9s} pdf={'sim' if pdf else 'não'} extras={sum(1 for l in log if l.startswith('extra'))}")
        print("\n".join(resumo))
        faltam = [n for n in range(1, max(grupos) + 1) if n not in grupos]
        print("números sem arquivo:", faltam)


if __name__ == "__main__":
    main()
