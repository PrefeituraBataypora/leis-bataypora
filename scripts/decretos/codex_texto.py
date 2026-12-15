"""Formata em Markdown, com o Codex (ou o Gemini: MOTOR=gemini), os decretos recortados do Diário Oficial por do_diario.py,
e grava FONTES/decretos/AAAA/trabalho/wNNN/revisado.md, que do_diario.py usa no lugar da transcrição automática.

Útil em 2019, quando o Diário tinha duas colunas por página: as linhas curtas e as tabelas quebradas confundem a junção
automática de parágrafos. O pedido e a conferência são os de scripts/portarias/codex_texto.py (as mesmas letras e
números, na mesma ordem; nas tabelas, as mesmas palavras). O título vai no padrão do site ("**Decreto nº 1, de 7 de
janeiro de 2019.**"), fora da conferência. O que não confere fica em wNNN/revisado.conferir.md.

Uso: python3 scripts/decretos/codex_texto.py 2019            (só os que ainda não têm revisado.md)
     MOTOR=gemini python3 scripts/decretos/codex_texto.py 2019
Depois: python3 scripts/decretos/do_diario.py 2019 e python3 scripts/decretos/montar.py 2019
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "portarias"))
import codex_texto as ct  # noqa: E402
import do_diario as dd  # noqa: E402  (lê o ano de sys.argv[1])

PEDIDO = (ct.PEDIDO.replace("das portarias abaixo", "dos decretos abaixo")
          .replace("O texto das portarias", "O texto dos decretos")
          .replace("- Primeira linha: o título do ato inteiro em negrito, terminado em ponto: **Portaria nº. 63, de 02 de "
                   "março de 2020.** e, na linha seguinte, { .centro }\n",
                   "- O título do decreto não vem no texto (ele é posto depois): comece pela ementa.\n")
          .replace("- RESOLVE em negrito, sozinho no parágrafo: **RESOLVE:** (com os dois-pontos só se o texto tiver).",
                   "- DECRETA em negrito, sozinho no parágrafo: **DECRETA:** (com os dois-pontos só se o texto tiver). "
                   "CONSIDERANDO: um parágrafo cada, sem negrito.")
          .replace("Colunas (nome / matrícula / cargo / período ...)", "Colunas (nome / cargo / valores ...)")
          .replace("um item por portaria", "um item por decreto"))


class Destino:
    """fazer() grava destino/<id>.md; aqui o id é wNNN e o arquivo vai para wNNN/revisado.md."""

    def __truediv__(self, nome):
        w, ext = nome.split(".", 1)
        return dd.TRAB / w / ("revisado." + ext)


def titulo(c):
    return f"**Decreto nº {c['n']}, de {c['dia']} de {c['mes']} de {dd.ANO}.**\n{{ .centro }}\n\n"


def main():
    ultimos = {}
    for c in dd.recortes():
        ultimos[c["n"]] = c
    lote = []
    for n, c in sorted(ultimos.items()):
        w = f"w{n:03d}"
        if (dd.TRAB / w / "revisado.md").exists():
            continue
        if dd.baixar.omitir("\n".join(c["l"])) != "\n".join(c["l"]):
            raise SystemExit(f"Decreto {n}: número de documento pessoal no texto; não envio")
        lote.append((w, c["l"]))
    print(len(lote), "decretos", flush=True)
    lotes, tam = [[]], 0
    for i, l in lote:
        if lotes[-1] and tam + sum(map(len, l)) > ct.LOTE:
            lotes.append([])
            tam = 0
        lotes[-1].append((i, l))
        tam += sum(map(len, l))
    with ThreadPoolExecutor(3) as p:
        list(p.map(lambda x: ct.fazer(x, Destino(), PEDIDO), [x for x in lotes if x]))
    # o título no padrão do site, antes do texto conferido
    for n, c in ultimos.items():
        for nome in ("revisado.md", "revisado.conferir.md"):
            f = dd.TRAB / f"w{n:03d}" / nome
            if f.exists() and not f.read_text().startswith("**Decreto nº"):
                f.write_text(titulo(c) + f.read_text())


if __name__ == "__main__":
    main()
