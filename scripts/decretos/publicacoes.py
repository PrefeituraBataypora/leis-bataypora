"""Prepara, para o Gemini, a busca da publicação de cada decreto no Diário Oficial (edição, data e página).

Muitos PDFs da pasta da prefeitura ("...-PUBLICAÇÃO.pdf", "...-REPUBLICAÇÃO.pdf", extratos) são a própria página do
Diário Oficial dos Municípios (Assomasul), com o número da edição e a data no cabeçalho e o número da página no
rodapé. Para cada decreto, grava em FONTES/decretos/ANO/publicacao/wNNN:
  pdf-K.txt           o texto do PDF que é página do Diário (CPF e RG já trocados por [omitido]), página a página
  pdf-K-pN-topo.png   nos PDFs escaneados (sem texto), só o cabeçalho de cada página...
  pdf-K-pN-rodape.png ...e o rodapé: o meio da página, que pode ter documentos pessoais, não vai para o Gemini
  arquivos.txt        de qual arquivo veio cada pdf-K
Os decretos sem nenhum PDF candidato ficam de fora. Depois: MODO=publicacao scripts/decretos/gemini.sh ANO N...
e scripts/decretos/montar.py ANO, que põe a publicação na página e no índice.

Uso: python3 scripts/decretos/publicacoes.py 2025
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import preparar  # noqa: E402  (lê o ANO de sys.argv)

PUB = preparar.FONTES / "publicacao"
DIARIO = re.compile(r"Di[áa]rio Oficial|ASSOMASUL", re.I)
RES = 110  # dpi dos recortes


def paginas_texto(pdf):
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                                                         text=True).stdout).group(1))
    return [subprocess.run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), str(pdf), "-"], capture_output=True,
                           text=True).stdout for i in range(1, n + 1)]


def recortes(pdf, destino, k):
    """Cabeçalho (13% de cima) e rodapé (8% de baixo) de cada página, em PNG."""
    info = subprocess.run(["pdfinfo", "-f", "1", "-l", "999", str(pdf)], capture_output=True, text=True).stdout
    for m in re.finditer(r"Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+)", info):
        i, w, h = int(m.group(1)), float(m.group(2)) * RES / 72, float(m.group(3)) * RES / 72
        for nome, y, alt in (("topo", 0, h * .13), ("rodape", h * .92, h * .08)):
            subprocess.run(["pdftoppm", "-q", "-r", str(RES), "-gray", "-png", "-singlefile", "-f", str(i), "-l", str(i),
                            "-x", "0", "-y", str(int(y)), "-W", str(int(w)), "-H", str(int(alt)), str(pdf),
                            str(destino / f"pdf-{k}-p{i}-{nome}")], check=False)


def main():
    PUB.mkdir(parents=True, exist_ok=True)
    feitos = []
    with tempfile.TemporaryDirectory() as tmp:
        grupos = preparar.agrupar(tmp)
    for n in sorted(grupos):
        w = PUB / f"w{n:03d}"
        shutil.rmtree(w, ignore_errors=True)
        log, k = [], 0
        for pdf in sorted(a for a in grupos[n] if a.suffix.lower() == ".pdf"):
            nome = preparar.nfc(pdf.name)
            pags = paginas_texto(pdf)
            if sum(len(re.findall(r"\w+", p)) for p in pags) < 20 * len(pags):  # escaneado
                k += 1
                w.mkdir(exist_ok=True)
                recortes(pdf, w, k)
                log.append(f"pdf-{k}-p*-topo/rodape.png <- {nome} (escaneado: só cabeçalho e rodapé)")
            elif DIARIO.search(pags[0]):
                k += 1
                w.mkdir(exist_ok=True)
                txt = "".join(f"\n===== página {i} do PDF =====\n{preparar.omitir(p)}" for i, p in enumerate(pags, 1))
                (w / f"pdf-{k}.txt").write_text(txt)
                log.append(f"pdf-{k}.txt <- {nome}")
        if k:
            (w / "arquivos.txt").write_text("\n".join(log) + "\n")
            feitos.append(n)
    print(len(feitos), "decretos com PDF candidato:", " ".join(map(str, feitos)))


if __name__ == "__main__":
    main()
