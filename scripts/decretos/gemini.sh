#!/bin/bash
# gemini.sh ANO N... — roda o Gemini (agy) na pasta de trabalho de cada decreto, 3 por vez; saída em trabalho/saidaNNN.json
# MODO=publicacao gemini.sh ANO N... — busca a publicação no Diário Oficial (pastas de publicacoes.py); saída em
# publicacao/saidaNNN.json
D=$(cd "$(dirname "$0")"; pwd); ANO=$1; shift
if [ "$MODO" = publicacao ]; then
  T=~/Documents/leis-bataypora-fontes/decretos/$ANO/publicacao; PEDIDO=$D/pedido-publicacao.txt; SCHEMA=$D/schema-publicacao.json
else
  T=~/Documents/leis-bataypora-fontes/decretos/$ANO/trabalho; PEDIDO=$D/pedido.txt; SCHEMA=$D/schema.json
fi
AGY=${AGY:-$HOME/.local/bin/agy}
for n in "$@"; do
  w=$T/w$(printf %03d "$n")
  if [ "$MODO" = publicacao ]; then
    [ -f "$w/arquivos.txt" ] || continue
  else
    [ -f "$w/texto.md" ] || ls "$w"/pg-*.png >/dev/null 2>&1 || { echo "sem texto $n"; continue; }
  fi
  ( cd "$w" && "$AGY" -p "$(cat "$PEDIDO")" --model gemini-4-hydrogen-high --output-format json \
      --json-schema "$SCHEMA" --mode plan --add-dir "$w" > "$T/saida$(printf %03d "$n").json" 2> "$T/erro$n.log"
    echo "fim $n $(python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(d.get('status'),d['usage']['total_tokens'])" "$T/saida$(printf %03d "$n").json" 2>&1 | tail -1)" ) &
  while [ "$(jobs -r | wc -l)" -ge 3 ]; do sleep 5; done
done
wait
