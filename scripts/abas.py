"""Agrupa o menu do zensical.toml nas abas do topo do site: Início, Consulta, Leis, Decretos, Portarias e Resoluções.

scripts/converter.py gera o menu com cada categoria no primeiro nível e chama agrupar(); scripts/decretos/montar.py
troca só o bloco "Decretos", que já é uma aba. Rodar sozinho (python3 scripts/abas.py) agrupa o zensical.toml atual.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# dentro da aba Leis, estas vêm primeiro; as outras categorias seguem na ordem do menu
LEIS_PRIMEIRO = ("Lei Orgânica", "Leis Ordinárias", "Leis Complementares")
RESOLUCOES = ("Resoluções da Educação (SECEL)", "Resoluções do CMAS")
FORA_DE_LEIS = ("Início", "Consulta", "Decretos", "Portarias", "Resoluções") + RESOLUCOES


def blocos(linhas):
    """Itens do primeiro nível do nav (linhas entre "nav = [" e "]"), como (nome, linhas)."""
    itens, atual = [], None
    for l in linhas:
        if l.startswith("  { "):
            nome = re.match(r'  \{ "?(.*?)"? = ', l).group(1)
            atual = (nome, [l])
            itens.append(atual)
            if l.rstrip().endswith("},") and not l.rstrip().endswith("[ ] },") and "= [" not in l:
                atual = None
        elif atual:
            atual[1].append(l)
    return itens


def dentro(linhas):
    return ["  " + l for l in linhas]


def agrupar(nav):
    """nav: o texto "nav = [ ... ]". Devolve o nav agrupado em abas (não mexe se já estiver)."""
    if '  { "Leis" = [' in nav:
        return nav
    itens = dict(blocos(nav.strip("\n").split("\n")[1:-1]))
    leis = [n for n in LEIS_PRIMEIRO if n in itens] + [n for n in itens if n not in LEIS_PRIMEIRO + FORA_DE_LEIS]
    out = ["nav = ["]
    out += itens.get("Início", ['  { "Início" = "index.md" },'])
    out += ['  { "Consulta" = "consulta.md" },']  # docs/consulta.md, scripts/consulta/gerar.py
    out += ['  { "Leis" = [', '    "leis/index.md",']
    for n in leis:
        out += dentro(itens[n])
    out.append("  ] },")
    out += itens.get("Decretos", ['  { "Decretos" = [', '    "decretos/index.md",', "  ] },"])
    out += ['  { "Portarias" = [', '    "portarias/index.md",', "  ] },"]
    out += ['  { "Resoluções" = [', '    "resolucoes/index.md",']
    for n in RESOLUCOES:
        if n in itens:
            out += dentro(itens[n])
    out += ["  ] },", "]"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    toml = RAIZ / "zensical.toml"
    t = toml.read_text()
    a = t.index("# nav-inicio\n") + len("# nav-inicio\n")
    b = t.index("# nav-fim")
    toml.write_text(t[:a] + agrupar(t[a:b]) + t[b:])
