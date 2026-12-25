"""Shape key corretiva da cabeça, passo 1 (Blender): para cada direção da cabeça a 40° (pescoço parado, constraints
desligadas), grava a pele posada P e a matriz de pele A de cada vértice (posado = A·repouso + t; A por diferença finita,
exata no armature linear). Não salva o .blend.
blender -b <e1e4b.blend> --python src/corretiva_dump.py -- <saida.npz>"""
import bpy, sys, math, numpy as np
from mathutils import Quaternion, Vector
OUT = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices)
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    for c in pb.constraints: c.mute = True
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)
assert me.shape_keys is None
REST = np.empty(NV * 3); me.vertices.foreach_get('co', REST); REST = REST.reshape(-1, 3)
ob.shape_key_add(name='Basis'); kd = ob.shape_key_add(name='d', from_mix=False); kd.slider_min = -1; kd.value = 0
EPS = 1e-3
hb = rig.pose.bones['head']
# direções no espaço local do osso head (X dobra frente/trás, Z inclina p/ o lado, Y gira)
def girar(eixo, g):
    zerar(); hb.rotation_quaternion = Quaternion(Vector(eixo), math.radians(g)); bpy.context.view_layer.update()
t0 = np.array(rig.matrix_world @ hb.tail)
girar((1, 0, 0), 20); sx = 1 if np.array(rig.matrix_world @ hb.tail)[1] < t0[1] else -1   # +X leva a cabeça p/ a frente?
girar((0, 0, 1), 20); sz = 1 if np.array(rig.matrix_world @ hb.tail)[0] > t0[0] else -1   # +Z leva p/ a esquerda do Kumo (+x)?
girar((0, 1, 0), 20); fr = np.array(rig.matrix_world @ hb.head) + np.array(rig.matrix_world.to_3x3() @ (hb.matrix.to_3x3() @ Vector((0, 0, 1))))   # +Z local = rosto
sy = 1 if fr[0] > t0[0] else -1                                                                          # +Y vira o rosto p/ a esquerda?
DIRS = {'frente': ((1, 0, 0), sx), 'tras': ((1, 0, 0), -sx), 'lado_E': ((0, 0, 1), sz), 'lado_D': ((0, 0, 1), -sz),
        'giro_E': ((0, 1, 0), sy), 'giro_D': ((0, 1, 0), -sy)}
G = 40
out = {'rest': REST, 'edges': np.array([e.vertices[:] for e in me.edges]), 'G': G,
       'sinais': np.array([sx, sy, sz])}
for nome, (eixo, s) in DIRS.items():
    girar(eixo, s * G); kd.value = 0; P = deform(); A = np.zeros((NV, 3, 3))
    for k in range(3):
        d = np.zeros((NV, 3)); d[:, k] = EPS; kd.data.foreach_set('co', (REST + d).ravel()); kd.value = 1
        bpy.context.view_layer.update(); A[:, :, k] = (deform() - P) / EPS; kd.value = 0
    kd.data.foreach_set('co', REST.ravel())
    out['P_' + nome] = P; out['A_' + nome] = A
zerar(); np.savez(OUT, **out); print('DUMP_OK sinais', sx, sy, sz)
