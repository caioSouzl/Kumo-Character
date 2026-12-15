#!/bin/sh
# Exporta todas as versões finais da assinatura do Kumo.
# Uso: sh exportar.sh   (precisa de node + playwright e ffmpeg)
# Saída: ../final/  (o MOV fica em ../final/mov/, fora do Git por ser pesado)
set -e
cd "$(dirname "$0")"
OUT=../final
TMP=${TMPDIR:-/tmp}/kumo-assinatura-quadros
FPS=30
rm -rf "$TMP"
mkdir -p "$OUT/webm" "$OUT/mov" "$OUT/marca-dagua"

# nome | parâmetros da URL
VIDEOS='
assinatura-1x1-preto|fundo=transparente&modo=vazado&cor=preto
assinatura-1x1-branco|fundo=transparente&modo=vazado&cor=branco
assinatura-1x1-verde|fundo=transparente&modo=vazado&cor=verde
assinatura-1x1-solido|fundo=transparente&modo=solido&cor=preto
assinatura-9x16-solido|fundo=transparente&modo=solido&formato=9:16
assinatura-16x9-solido|fundo=transparente&modo=solido&formato=16:9
marca-dagua-9x16|fundo=transparente&modo=solido&formato=9:16&posicao=sup-esq&tamanho=11&margem=10&opacidade=0.85
marca-dagua-16x9|fundo=transparente&modo=solido&formato=16:9&posicao=sup-esq&tamanho=11&margem=6&opacidade=0.85
'

echo "$VIDEOS" | while IFS='|' read -r nome params; do
  [ -z "$nome" ] && continue
  node render.cjs "$TMP/$nome" "$params" $FPS < /dev/null
  ffmpeg -nostdin -v error -y -framerate $FPS -i "$TMP/$nome/q%04d.png" -c:v libvpx-vp9 -pix_fmt yuva420p \
    -b:v 0 -crf 28 -auto-alt-ref 0 "$OUT/webm/kumo-$nome.webm"
  ffmpeg -nostdin -v error -y -framerate $FPS -i "$TMP/$nome/q%04d.png" -c:v prores_ks -profile:v 4444 \
    -pix_fmt yuva444p10le -qscale:v 9 "$OUT/mov/kumo-$nome.mov"
  case "$nome" in marca-dagua-*)
    cp "$TMP/$nome/$(ls "$TMP/$nome" | tail -1)" "$OUT/marca-dagua/kumo-$nome-estatica.png" ;;
  esac
done

node estaticos.cjs "$OUT" 6
echo "Pronto: $OUT"
