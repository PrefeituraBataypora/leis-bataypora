#!/bin/bash
# gemini-atos.sh ANO NOME... — lista os atos de Batayporã de cada edição com o Gemini (agy), 3 por vez, no lugar da Haiku.
# Usa o mesmo pedido (pedido-atos.txt), trocando ENTRADA pelo texto.txt da pasta da edição e a gravação em SAIDA pela
# resposta estruturada (schema-atos.json). Cada edição roda numa pasta só com o seu texto (FONTES/diario/ANO/gemini/NOME);
# a resposta vai para atos/NOME.json. Sem NOME, roda as edições com texto/ e sem atos/
# (ou com a lista provisória, só de decretos e leis achados pelo título: "origem": "titulos").
D=$(cd "$(dirname "$0")"; pwd); ANO=$1; shift
F=~/Documents/leis-bataypora-fontes/diario/$ANO
AGY=${AGY:-$HOME/.local/bin/agy}
PEDIDO=$(python3 - "$D/pedido-atos.txt" <<'PY'
import re, sys
t = open(sys.argv[1]).read()
t = t.replace("o arquivo de texto ENTRADA", "o arquivo texto.txt (nesta pasta)")
t = re.sub(r"6\. Não execute comandos\..*", "6. Não execute comandos. Só leia texto.txt.", t)
t = t[:t.index("Grave em SAIDA")] + "Responda com o JSON do esquema pedido: {\"edicao\", \"data\", \"atos\": [...]}, um item por ato.\n"
print(t)
PY
)
nomes=("$@")
[ ${#nomes[@]} -eq 0 ] && for t in "$F"/texto/*.txt; do n=$(basename "$t" .txt); { [ -f "$F/atos/$n.json" ] && ! grep -q '"origem": "titulos"' "$F/atos/$n.json"; } || nomes+=("$n"); done
for n in "${nomes[@]}"; do
  w=$F/gemini/$n; mkdir -p "$w"; cp "$F/texto/$n.txt" "$w/texto.txt"
  ( cd "$w" && "$AGY" -p "$PEDIDO" --model gemini-4-hydrogen-high --output-format json \
      --json-schema "$D/schema-atos.json" --mode plan --add-dir "$w" > "$w/saida.json" 2> "$w/erro.log"
    python3 - "$w/saida.json" "$F/atos/$n.json" "$n" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
r = d.get("structured_output")
if d.get("status") != "SUCCESS" or not r:
    print(f"ERRO {sys.argv[3]}: {d.get('status')}"); sys.exit()
json.dump(r, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(f"ok {sys.argv[3]}: {len(r['atos'])} atos, {d.get('usage', {}).get('total_tokens')} tokens")
PY
  ) &
  while [ "$(jobs -r | wc -l)" -ge 3 ]; do sleep 5; done
done
wait
