"""Em que ângulo o joelho murcha com o pé plantado no chão? Repete o teste do manual (só o joelho gira, de 5 em 5 graus), com o pé acompanhando a canela e com o pé reto. Só leitura.
  blender -b <arq.blend> --python src/agachar/joelho_pe_plantado.py -- <pasta>   depois: python3 src/agachar/medir.py <c_versao.npz> <pasta>"""
import bpy, math, sys, os; import numpy as np; from mathutils import Matrix, Vector
P = sys.argv[-1]; os.makedirs(P, exist_ok=True); rig = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; PB = rig.pose.bones; B = rig.data.bones; rig.animation_data.action = None; X = Vector((1, 0, 0)); NV = len(ob.data.vertices); O = {}
for p in PB:
    p.rotation_mode = 'QUATERNION'
    for k in p.constraints:
        if k.type in ('IK', 'LIMIT_ROTATION') or (k.type == 'COPY_ROTATION' and p.name in ('head', 'foot.L', 'foot.R')): k.mute = True
def gira(o, g): PB[o].rotation_quaternion = Matrix.Rotation(math.radians(g), 3, B[o].matrix_local.to_3x3().inverted() @ X).to_quaternion()
for modo in ('pe_acompanha', 'pe_plantado'):
    for a in range(0, 91, 5):
        for p in PB: p.matrix_basis = Matrix()
        for s in 'LR': gira(f'shin.{s}', a); gira(f'foot.{s}', -a if modo == 'pe_plantado' else 0)
        bpy.context.view_layer.update(); m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); c = np.empty(NV * 3); m.vertices.foreach_get('co', c); O[f'{modo}_{a:02d}'] = c.reshape(-1, 3).astype(np.float32)
np.savez(f'{P}/malhas.npz', **O); print('JOELHO_OK', len(O))
