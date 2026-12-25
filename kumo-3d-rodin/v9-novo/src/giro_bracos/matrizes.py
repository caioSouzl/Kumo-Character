"""Como src/pernas/matrizes_limpas.py, com duas opções (só na memória): 'semlimite' ignora os limites de rotação dos braços; 'meio' mede também os meios quadros.
blender -b <arquivo.blend> --python src/pernas/matrizes_limpas.py -- <saida.npz> [semfk]
  'semfk': simula, só na memória, as ações sem as chaves de coxa e canela (o IK parte do repouso).
  Substitui juntas_ombro/matrizes.py, que não zerava: um osso sem chaves numa ação ficava com o giro que a ação anterior
  deixou (as KQ_* têm chaves de coxa e canela; as que vêm depois delas, não), e o IK dobrava o joelho para o lado errado.
  Mesma ordem de quadros de conferir_pescoco_peito.py (ações na ordem do arquivo, quadro a quadro), rig como está.
  Grava, para cada grupo de vértices que é osso: pose.matrix @ matrix_local⁻¹ (o que o modificador Armature aplica),
  e a malha com as shape keys avaliadas antes do Armature (as corretivas da cabeça), só nos quadros em que mudam."""
import bpy, sys
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1:][0]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; sc = bpy.context.scene
nomes = [g.name for g in ob.vertex_groups if g.name in rig.pose.bones]
arm = [m for m in ob.modifiers if m.type == 'ARMATURE'][0]
if 'semlimite' in sys.argv:
    for pb in rig.pose.bones:
        for c in pb.constraints:
            if c.type == 'LIMIT_ROTATION' and pb.name[:-2] in ('upper_arm', 'forearm', 'hand'): c.mute = True
act0 = rig.animation_data.action
MS, FA, SKV = [], [], []
inv = {n: rig.data.bones[n].matrix_local.inverted() for n in nomes}
for act in bpy.data.actions:
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    rig.animation_data.action = act
    if 'semfk' in sys.argv:
        for fc in [f for l in act.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]:
            if any(f'"{b}.{s}"' in fc.data_path for b in ('thigh', 'shin') for s in 'LR'): fc.mute = True
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    f0, f1 = (int(x) for x in act.frame_range)
    for f in [x/2 for x in range(2*f0, 2*f1+1)] if 'meio' in sys.argv else range(f0, f1 + 1):
        sc.frame_set(int(f), subframe=f-int(f))
        MS.append(np.array([np.array(rig.pose.bones[n].matrix @ inv[n]) for n in nomes], np.float32)); FA.append(act.name)
        SKV.append(np.array([kb.value for kb in me.shape_keys.key_blocks] if me.shape_keys else [1.0], np.float32))
rig.animation_data.action = act0
KB = me.shape_keys.key_blocks if me.shape_keys else None   # sem shape keys: só a malha
np.savez_compressed(OUT, nomes=np.array(nomes), M=np.stack(MS), fac=np.array(FA), skv=np.stack(SKV),
                    sk=np.array([[k.co[:] for k in kb.data] for kb in KB] if KB else [[v.co[:] for v in me.vertices]], np.float32),
                    skrel=np.array([kb.relative_key.name for kb in KB] if KB else ['Basis']), sknome=np.array([kb.name for kb in KB] if KB else ['Basis']))
print('MATRIZES_OK', len(MS), len(nomes))
