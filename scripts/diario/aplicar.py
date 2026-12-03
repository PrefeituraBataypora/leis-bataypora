"""Põe nas páginas das leis ordinárias e complementares a publicação no Diário Oficial achada nas edições baixadas (scripts/diario/indice.py).

As páginas das leis são revisadas à mão, então o script só mexe em duas coisas: o bloco "publicacao:" do front matter
e as linhas "**Publicação:** ..." logo abaixo da ementa. Pode rodar de novo: troca o que já estiver lá, sem duplicar.
(Os decretos recebem a publicação pelo scripts/decretos/montar.py.)

Uso: python3 scripts/diario/aplicar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import indice  # noqa: E402

DOCS = Path(__file__).resolve().parents[2] / "docs"
ROTULO = re.compile(r"^\*\*(Publicação|Publicação sem efeito|Republicação|Retificação|Segunda publicação|Extrato|Anulação):\*\* .*Diário Oficial")


def aplicar(pagina, pubs):
    t = pagina.read_text()
    fim_front = t.index("\n---\n", 4)
    front, corpo = t[:fim_front], t[fim_front:]
    front = re.sub(r"\npublicacao:\n(?:  .*\n?)*", "\n", front + "\n").rstrip("\n")  # tira o bloco antigo
    front = re.sub(r"\nhide:", "\n" + "\n".join(indice.yaml_front(pubs)) + "\nhide:", front, count=1) if "\nhide:" in front \
        else front + "\n" + "\n".join(indice.yaml_front(pubs))
    linhas = corpo.split("\n")
    linhas = [l for l in linhas if not ROTULO.match(l)]
    corpo = re.sub(r"\n{3,}", "\n\n", "\n".join(linhas))
    m = re.search(r"\n> .*\n\n", corpo)  # a ementa
    novo = "".join(l + "\n" for l in indice.linhas_md(pubs))
    corpo = corpo[:m.end()] + novo + corpo[m.end():]
    pagina.write_text(front + corpo)


def main():
    feitas = 0
    for (tipo, n, ano), lista in sorted(indice._indice().items()):
        if tipo == "lei":
            pagina, nome = DOCS / "leis-ordinarias" / str(ano) / f"lei-{n}-{ano}.md", f"Lei {n}/{ano}"
        elif tipo == "lei complementar":  # as LCs ficam na seção do assunto: codigo-tributario/lc-054-2021.md
            pagina = next(iter(sorted(DOCS.glob(f"*/lc-{n:03d}-{ano}.md"))), None)
            nome = f"Lei Complementar {n}/{ano}"
        else:
            continue
        if not pagina or not pagina.exists():
            print(f"sem página: {nome}")
            continue
        data = re.search(r"^data: (\S+)", pagina.read_text(), re.M)
        pubs = indice.juntar(lista, data_ato=data.group(1) if data else None, aviso=nome)
        aplicar(pagina, pubs)
        feitas += 1
        print(f"{nome}: {indice.coluna(pubs)}")
    print(feitas, "leis e leis complementares com publicação")


if __name__ == "__main__":
    main()
