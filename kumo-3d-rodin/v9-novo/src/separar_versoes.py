"""Separa o Kumo v9 em duas versões a partir do arquivo de animações (mesma malha, mesmo esqueleto):

  blender -b estudo/animacoes_rapidas/kumo_v9_animacoes.blend --python src/separar_versoes.py -- <V9-R|V9-O> <saida.blend>

  V9-R (Roblox): segue os limites do jogo. Só ossos deformadores e chaves vão para o FBX, no máximo 4 ossos por
       vértice e 10.742 triângulos. Exportação: src/exportar_roblox.py.
  V9-O (Oficial, mídia social): sem os limites do Roblox. Pode usar restrições e drivers ao vivo, shape keys,
       ossos de controle extras e render em Cycles. Nunca é exportado para o Roblox (exportar_roblox.py recusa).

Nos dois, o Kumo parado fica igual ao kumo_v9.blend (a regra de não mudar a aparência vale para as duas).
O kumo_v9.blend não é alterado.
"""
import bpy, sys
A = sys.argv[sys.argv.index('--') + 1:]; VERSAO, SAIDA = A[0], A[1]
assert VERSAO in ('V9-R', 'V9-O'), VERSAO
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']
sc['versao'] = VERSAO
# valor parado igual ao oficial (as ações de corpo gravam o próprio valor; este é o do Kumo sem ação)
rig.animation_data.action = None; rig['cabeca_estavel'] = 0.8
for b in rig.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0); b.scale = (1, 1, 1)
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
print('VERSAO_OK', VERSAO, SAIDA)
