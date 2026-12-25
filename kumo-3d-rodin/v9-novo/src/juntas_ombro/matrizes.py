"""SUBSTITUÍDO por ../pernas/matrizes_limpas.py: este não zera a pose entre ações e contamina ossos sem chaves.
Matrizes de deformação dos ossos em todos os quadros das 43 animações (só leitura).
blender -b <arquivo.blend> --python src/juntas_ombro/matrizes.py -- <saida.npz>
  Mesma ordem de quadros de conferir_pescoco_peito.py (ações na ordem do arquivo, quadro a quadro), rig como está.
  Grava, para cada grupo de vértices que é osso: pose.matrix @ matrix_local⁻¹ (o que o modificador Armature aplica),
  e a malha com as shape keys avaliadas antes do Armature (as corretivas da cabeça), só nos quadros em que mudam."""
import bpy, sys
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1:][0]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; sc = bpy.context.scene
nomes = [g.name for g in ob.vertex_groups if g.name in rig.pose.bones]
arm = [m for m in ob.modifiers if m.type == 'ARMATURE'][0]
act0 = rig.animation_data.action
MS, FA, SKV = [], [], []
inv = {n: rig.data.bones[n].matrix_local.inverted() for n in nomes}
for act in bpy.data.actions:
    rig.animation_data.action = act
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    f0, f1 = (int(x) for x in act.frame_range)
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        MS.append(np.array([np.array(rig.pose.bones[n].matrix @ inv[n]) for n in nomes], np.float32)); FA.append(act.name)
        SKV.append(np.array([kb.value for kb in me.shape_keys.key_blocks] if me.shape_keys else [1.0], np.float32))
rig.animation_data.action = act0
KB = me.shape_keys.key_blocks if me.shape_keys else None   # sem shape keys: só a malha
np.savez_compressed(OUT, nomes=np.array(nomes), M=np.stack(MS), fac=np.array(FA), skv=np.stack(SKV),
                    sk=np.array([[k.co[:] for k in kb.data] for kb in KB] if KB else [[v.co[:] for v in me.vertices]], np.float32),
                    skrel=np.array([kb.relative_key.name for kb in KB] if KB else ['Basis']), sknome=np.array([kb.name for kb in KB] if KB else ['Basis']))
print('MATRIZES_OK', len(MS), len(nomes))
