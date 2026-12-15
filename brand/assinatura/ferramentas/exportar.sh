#!/bin/sh
# Exporta todas as versões finais da assinatura do Kumo.
# Uso: sh exportar.sh [icone]   (padrão: 6; precisa de node + playwright e ffmpeg)
# Saída: ícone 6 (principal) em ../final/; os outros em ../final/outros-icones/icone-NN/
# Os MOV ficam na subpasta mov/, fora do Git por serem pesados.
set -e
cd "$(dirname "$0")"
ICONE=${1:-6}
NN=$(printf '%02d' "$ICONE")
if [ "$ICONE" = 6 ]; then OUT=../final; PREF=kumo; else OUT=../final/outros-icones/icone-$NN; PREF=kumo-icone$NN; fi
TMP=${TMPDIR:-/tmp}/kumo-assinatura-quadros-$NN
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
  node render.cjs "$TMP/$nome" "icone=$ICONE&$params" $FPS < /dev/null
  ffmpeg -nostdin -v error -y -framerate $FPS -i "$TMP/$nome/q%04d.png" -c:v libvpx-vp9 -pix_fmt yuva420p \
    -b:v 0 -crf 28 -auto-alt-ref 0 "$OUT/webm/$PREF-$nome.webm"
  ffmpeg -nostdin -v error -y -framerate $FPS -i "$TMP/$nome/q%04d.png" -c:v prores_ks -profile:v 4444 \
    -pix_fmt yuva444p10le -qscale:v 9 "$OUT/mov/$PREF-$nome.mov"
  case "$nome" in marca-dagua-*)
    cp "$TMP/$nome/$(ls "$TMP/$nome" | tail -1)" "$OUT/marca-dagua/$PREF-$nome-estatica.png" ;;
  esac
done

node estaticos.cjs "$OUT" "$ICONE" "$PREF-assinatura"
rm -rf "$TMP"
echo "Pronto: $OUT"
