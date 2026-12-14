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
# cauda: plano inteiro girado para o eixo do corpo, raiz no meio da garupa (segunda auditoria, 14/12)
EIXO_GRAUS=0 EIXO_C=-0.09 DELTA0=62.8 S_GIRO=100 L_CURVA=101 RHO=0.16 blender -b kumo_v9.blend --python src/alinhar_cauda.py -- $T/v9_cauda.blend $T/rel_cauda.json
# cabeça girada 11,3° para seguir o tronco (marcas da boca acompanham)
GIRO=-11.3 CAUDA_DX=0 blender -b $T/v9_cauda.blend --python src/alinhar.py -- $T/v9_alin.blend estudo/boca/marcas_caio.json $T/marcas.json
# boca aberta na própria cabeça (linha e área marcadas pelo Caio), ação Boca_Abrir; depois tira triângulos da cabeça
MARCAS=$T/marcas.json blender -b $T/v9_alin.blend --python src/boca.py -- $T/v9_boca.blend $T/ficha_boca.json
blender -b $T/v9_boca.blend --python src/simplificar_cabeca.py -- $T/v9_simp.blend && cp $T/v9_simp.blend kumo_v9.blend
