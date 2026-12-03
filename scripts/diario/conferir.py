"""Confere os atos que a Haiku listou (FONTES/diario/AAAA/atos/*.json) contra o texto das páginas (texto/*.txt).

- Decreto no formato do sistema da contabilidade ("DECRETO Nº 000007/21", "DECRETO/CRÉDITOS ADICIONAIS Nº 000001/21"):
  é a série dos decretos de crédito, com numeração própria; o tipo vira "decreto de créditos adicionais" (corrige).
  Também "DECRETO Nº 002/2026" (zeros à esquerda, sistema Betha) quando a ementa é de crédito/remanejamento: em 2026 a
  contabilidade numera esses decretos à parte (o "DECRETO Nº 014/2026" de remanejamento não é o Decreto nº 14/2026,
  que cancela restos a pagar).
- Decreto, lei ou portaria cujo número não aparece na página onde o ato começa: avisa.
- Decreto cujo ano não bate com o da publicação nem com o anterior: avisa (erro no original, como "de 22 de março
  de 2020" num decreto de 2021); a correção vai em correcoes.json.

correcoes.json (opcional, na pasta do ano): [{"arquivo": "2812-24-03-21", "tipo": "decreto", "numero": "42",
"campo": "ano", "valor": 2021, "motivo": "..."}] — aplicado aqui (com "pagina": N, só no ato que começa nessa página), sobre o que a Haiku respondeu.

Uso: python3 scripts/diario/conferir.py 2021
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import baixar  # noqa: E402

PASTA = baixar.FONTES / sys.argv[1]
TIPOS = ("decreto", "lei", "lei complementar", "portaria")


def paginas(nome):
    txt = (PASTA / "texto" / f"{nome}.txt").read_text()
    return {m.group(1): m.group(2) for m in
            re.finditer(r"===== página (\S+) do Diário.*?=====\n(.*?)(?======|\Z)", txt, re.S)}


def main():
    corr = json.loads((PASTA / "correcoes.json").read_text()) if (PASTA / "correcoes.json").exists() else []
    avisos, corrigidos = [], 0
    for f in sorted((PASTA / "atos").glob("*.json")):
        d = json.loads(f.read_text())
        pags = paginas(f.stem)
        mudou = False
        for a in d["atos"]:
            for c in corr:
                if c["arquivo"] == f.stem and a["tipo"] == c["tipo"] and str(a.get("numero")) == str(c["numero"]) \
                        and c.get("pagina", a["pagina_inicial"]) == a["pagina_inicial"] and a.get(c["campo"]) != c["valor"]:
                    a[c["campo"]] = c["valor"]
                    mudou = True
            if a["tipo"] not in TIPOS or not str(a.get("numero") or "").isdigit():
                continue
            n = int(a["numero"])
            p = pags.get(str(a["pagina_inicial"]), "")
            credito = re.search(r"cr[ée]dito|remanejamento|suplementa|transposi[çc]", a.get("ementa") or "", re.I)
            if a["tipo"] == "decreto" and (
                    re.search(rf"DECRETO(?:/CR[ÉE]DITOS ADICIONAIS)?\s+N[º°o.]*\s*0{{3,}}{n}/\d\d", p, re.I)
                    # 2026: "DECRETO Nº 002/2026, de 14 de Janeiro" (remanejamento), série diferente de "DECRETO Nº 2"
                    or credito and (re.search(rf"DECRETO\s+N[º°o.]*\s*0+{n}/\d{{2,4}}", p, re.I) or "Betha" in p)):
                a["tipo"] = "decreto de créditos adicionais"
                mudou = True
                corrigidos += 1
                continue
            fmt = f"{n:,}".replace(",", ".")
            if not re.search(rf"{a['tipo'][:4]}\w*[^\n]{{0,30}}?\b0*(?:{n}|{re.escape(fmt)})\b", p, re.I):
                avisos.append(f"{f.stem}: {a['tipo']} {n} não aparece na pág. {a['pagina_inicial']}")
            ano_pub = int(d["data"][:4])
            if a["tipo"] == "decreto" and a.get("ano") and a["ano"] not in (ano_pub, ano_pub - 1):
                avisos.append(f"{f.stem}: decreto {n} com ano {a['ano']} (publicado em {d['data']})")
            if a["tipo"] == "decreto" and a.get("ano") == ano_pub - 1 and d["data"][5:7] > "02":
                avisos.append(f"{f.stem}: decreto {n}/{a['ano']} publicado em {d['data']}: confira o ano")
        if mudou:
            f.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    print(f"decretos da contabilidade reclassificados: {corrigidos}")
    print(f"avisos: {len(avisos)}")
    print("\n".join(avisos))


if __name__ == "__main__":
    main()
