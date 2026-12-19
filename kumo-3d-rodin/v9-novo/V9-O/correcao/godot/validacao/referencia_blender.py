"""Valores esperados (Blender) para validar o e1e5 no Godot. Rode numa CÓPIA do e1e5.
blender -b <copia.blend> --python referencia_blender.py -- <estab: on|off> <saida.npz>
on  = como o arquivo está (estabilizador da cabeça ligado, influência do arquivo)
off = só a constraint COPY_ROTATION da cabeça desligada (a cabeça segue o pescoço)"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; MODO, NPZ = a[0], a[1]
NOMES = ['frente', 'tras', 'lado_E', 'lado_D', 'giro_E', 'giro_D']
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
if MODO == 'off':
    for c in rig.pose.bones['head'].constraints:
        if c.type == 'COPY_ROTATION': c.mute = True
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)
def valores():
    dg = bpy.context.evaluated_depsgraph_get(); k = me.shape_keys.evaluated_get(dg).key_blocks
    return [k['Corr_cabeca_' + n].value for n in NOMES]
if rig.animation_data: rig.animation_data.action = None
zerar(); A = {'repouso': deform().astype(np.float32), 'matriz_kumo': np.array(ob.matrix_world)}
nomes = []
for ac in bpy.data.actions:
    if not any(fc.data_path.startswith('pose.bones') for fc in getattr(ac, 'fcurves', [])) and not ac.layers: continue
    zerar(); rig.animation_data_create(); rig.animation_data.action = ac
    if hasattr(rig.animation_data, 'action_slot') and ac.slots: rig.animation_data.action_slot = ac.slots[0]
    f0, f1 = (int(x) for x in ac.frame_range); V = []
    for fr in range(f0, f1 + 1):
        bpy.context.scene.frame_set(fr); V.append(valores())
    V = np.array(V); A[f'{ac.name}__val'] = V
    # quadros para comparar a malha inteira: o de correção mais forte e mais 2
    i = int(V.sum(1).argmax()); esc = sorted({0, len(V) // 2, i})
    P = []
    for j in esc:
        bpy.context.scene.frame_set(f0 + j); P.append(deform())
    A[f'{ac.name}__quadros'] = np.array(esc); A[f'{ac.name}__malha'] = np.array(P, np.float32)
    nomes.append(ac.name)
rig.animation_data.action = None
A['acoes'] = np.array(nomes); np.savez_compressed(NPZ, **A); print('REF_OK', MODO, len(nomes), 'ações')
