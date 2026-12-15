"""Depois do baixar.py: passa de novo a máscara de CPF/RG nas edições guardadas, procura números de documento que
tenham sobrado e grava, para cada edição com páginas de Batayporã que ainda não tem atos/, o texto simples que vai para
a Haiku (FONTES/diario/AAAA/texto/NOME.txt). Lista as edições que faltam processar.

Uso: python3 scripts/diario/textos.py 2021
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import baixar  # noqa: E402

PASTA = baixar.FONTES / sys.argv[1]
SOBRA = re.compile(r"\b\d{9,11}\b|\d{3}\.\d{3}\.\d{3}|\bR\.?G\b\.?\s*(?:n[º°o.]*\s*)?\d|\d\s*[-/]?\s*SSP\b|\d{3}\.X{3}", re.I)


LINHA_TABELA = re.compile(r"^\s*\d{5,8}\s+\S")  # "1243388  DANIELA ...": inscrição + nome (listas de concurso)
CONTINUA = re.compile(r"^[^a-zà-ú]*$")  # nome quebrado em outra linha, escola, número da página: sem minúsculas
TITULO = re.compile(r"EDITAL|DECRETO|\bLEI\b|PORTARIA|RESOLU|EXTRATO|AVISO|PREFEITURA|SECRETARIA|LOCAL DE PROVA|"
                    r"CARGO|\bATO\b|TERMO|ERRATA|RETIFICA|^\s*\d+(\.\d+)*\.?\s+[A-ZÀ-Ú]")  # não some com títulos de ato


def compactar(linhas):
    """Listas longas de inscritos (centenas de páginas num concurso) não ajudam a Haiku a achar os atos e estouram o
    texto: de cada bloco de linhas de tabela ficam as 2 primeiras e uma nota com quantas foram tiradas."""
    out, bloco = [], 0
    for l in linhas + [""]:
        if l and (LINHA_TABELA.match(l) or bloco and CONTINUA.match(l) and not TITULO.search(l)):
            bloco += 1
            if bloco <= 2:
                out.append(l)
            continue
        if bloco > 2:
            out.append(f"[... mais {bloco - 2} linhas da mesma tabela ...]")
        bloco = 0
        if l:
            out.append(l)
    return out


VALORES = re.compile(r"(?:(?<!\S)-?\d{1,3}(?:\.\d{3})*,\d{1,2}\b.*){3}|^\s*\d(?:\.\d+){4,}\s")  # linha de balanço ou de anexo de orçamento


def compactar_valores(linhas):
    """Nas edições de 2019 os balanços e anexos de orçamento vêm em texto (dezenas de páginas): de cada sequência de mais
    de 8 linhas de valores ficam as 3 primeiras. O texto completo continua em edicoes/."""
    out, bloco = [], []
    for l in linhas + [""]:
        if VALORES.search(l):
            bloco.append(l)
            continue
        out += bloco if len(bloco) <= 8 else bloco[:3] + [f"[... mais {len(bloco) - 3} linhas da mesma tabela ...]"]
        bloco = []
        if l:
            out.append(l)
    return out


def main():
    (PASTA / "texto").mkdir(exist_ok=True)
    (PASTA / "atos").mkdir(exist_ok=True)
    sobras, faltam = [], []
    for f in sorted((PASTA / "edicoes").glob("*.json")):
        d = json.loads(f.read_text())
        if d.get("formato") != "colunas":  # no formato antigo o trecho já vem recortado
            ficam = set(baixar.escolher([(p["pagina_pdf"], p["texto"]) for p in d["paginas"]]))
            d["paginas"] = [p for p in d["paginas"] if p["pagina_pdf"] in ficam]  # tira o sumário da capa e o que veio atrás
        for p in d["paginas"]:
            p["texto"] = baixar.omitir(p["texto"])
            sobras += [f"{f.stem} pág. {p['pagina_diario']}: …{p['texto'][max(0, m.start() - 40):m.end() + 5]}…"
                       for m in SOBRA.finditer(p["texto"])]
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1))
        if not d["paginas"] or (PASTA / "atos" / f"{f.stem}.json").exists():
            continue
        out = [f"EDIÇÃO: {d['titulo']}", f"DATA: {d['data']}", ""]
        for p in d["paginas"]:
            out.append(f"===== página {p['pagina_diario']} do Diário (página {p['pagina_pdf']} do PDF) =====")
            linhas = [l.rstrip() for l in p["texto"].splitlines() if l.strip()]
            out += compactar(compactar_valores(linhas) if d.get("formato") == "colunas" else linhas)
        (PASTA / "texto" / f"{f.stem}.txt").write_text("\n".join(out) + "\n")
        faltam.append(f"{f.stem} ({len(d['paginas'])} págs.)")
    print("números que sobraram:", len(sobras))
    print("\n".join(sobras))
    print("edições para a Haiku:", len(faltam))
    print("\n".join(faltam))


if __name__ == "__main__":
    main()
