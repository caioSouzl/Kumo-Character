#!/bin/sh
# Refaz o Kumo v9 do zero. Uso: sh src/refazer.sh <pasta_temporaria>   (rodar de kumo-3d-rodin/v9-novo)
set -e
T=$1; V8=../v6-dev/movimento/kumo_v8_movimento.blend
blender -b --python src/base.py -- $T/v9_base.blend
blender -b $T/v9_base.blend --python src/rig.py -- $V8 juntas.json $T/v9_rig.blend
blender -b $T/v9_rig.blend --python src/cauda_pesos.py -- $T/v9_pesos.blend $T/rel_pesos.json
blender -b $T/v9_pesos.blend --python src/cauda_nova.py -- perfil_cauda_enrolada.json perfil_cauda_esticada.json cauda_antiga_vertices.npy $T/v9_cauda.blend medicoes_cauda.json encaixe_cauda.json
blender -b $T/v9_cauda.blend --python src/cauda_textura.py -- $T/v9_base.blend cauda_antiga_vertices.npy $T/v9_tex.blend
