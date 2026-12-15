#!/bin/sh
# Refaz tudo do lettering a partir da referência aprovada:
# vetores -> mapas -> SVG -> vídeo 4K -> vídeo 1080p -> PNG final.
#
# Uso (dentro de ferramentas/): sh exportar.sh <referencia.png> [pasta-temporaria]
# Precisa de: python3 com opencv, numpy e potracer; node com playwright; ffmpeg.
set -e
REF="$1"
TMP="${2:-${TMPDIR:-/tmp}}"
[ -f "$REF" ] || { echo "uso: sh exportar.sh <referencia.png> [pasta-temporaria]"; exit 1; }
cd "$(dirname "$0")/.."
mkdir -p final/mp4 final/png final/svg

# 1. letras em vetor ("o" sem espiral) e mapas de cor e distância
python3 -I ferramentas/vetorizar.py "$REF" dados/letras.json
python3 -I ferramentas/mapas.py "$REF" dados/letras.json dados
rm -f dados/letras-prova.png dados/mapas-prova.png

# 2. logo estático em SVG
python3 -I ferramentas/svg.py dados/letras.json final/svg/kumo-lettering.svg

# 3. vídeo 4K (30 fps, 10 s); os quadros PNG ficam guardados para o 1080p
cd ferramentas
node render.cjs --w 3840 --h 2160 --video ../final/mp4/kumo-lettering-4k.mp4 \
  --fps 30 --dur 10 --trabalhadores 2 --crf 16 --tmp "$TMP" --manter sim | tee "$TMP/kumo-render.log"
QUADROS=$(sed -n 's/^quadros em //p' "$TMP/kumo-render.log" | tail -1)
cd ..

# 4. 1080p a partir dos quadros 4K (reduzidos, mais nítidos que um render direto)
ffmpeg -y -loglevel error -framerate 30 -i "$QUADROS/q_%04d.png" \
  -vf "scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv" \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -x264-params aq-mode=3:deblock=-1,-1 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart \
  final/mp4/kumo-lettering-1080p.mp4

# 5. quadro final (composição parada) em 4K e em 1920 px
cp "$QUADROS/q_0299.png" final/png/kumo-lettering-final-4k.png
ffmpeg -y -loglevel error -i "$QUADROS/q_0299.png" -vf scale=1920:1080:flags=lanczos \
  final/png/kumo-lettering-final-1080p.png

rm -rf "$QUADROS"
echo "pronto: final/mp4, final/png, final/svg"
