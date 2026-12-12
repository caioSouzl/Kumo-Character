#!/bin/sh
# Refaz o Kumo v9 do zero. Uso: sh src/refazer.sh <pasta_temporaria>   (rodar de kumo-3d-rodin/v9-novo)
set -e
T=$1; V8=../v6-dev/movimento/kumo_v8_movimento.blend
blender -b --python src/base.py -- $T/v9_base.blend
blender -b $T/v9_base.blend --python src/rig.py -- $V8 juntas.json $T/v9_rig.blend
blender -b $T/v9_rig.blend --python src/cauda_pesos.py -- $T/v9_pesos.blend $T/rel_pesos.json
blender -b $T/v9_pesos.blend --python src/cauda_corpo.py -- perfil_cauda_enrolada.json perfil_cauda_esticada.json cauda_antiga_vertices.npy encaixe_cauda.json $T/v9_cc.blend medicoes_cauda_corpo.json
cp $T/v9_cc.blend kumo_v9.blend
# controles da cauda (onda por driver + curva Spline IK), assados em chaves
blender -b kumo_v9.blend --python src/cauda_controles.py -- $T/v9_ctrl.blend estudo/cauda/controles_cauda.blend && cp $T/v9_ctrl.blend kumo_v9.blend
# pálpebras feitas da própria cabeça (estudo da peça olho_fechado), ação Piscar
blender -b kumo_v9.blend --python src/palpebras.py -- $T/v9_palp.blend estudo/palpebra/ficha_palpebra.json && cp $T/v9_palp.blend kumo_v9.blend
