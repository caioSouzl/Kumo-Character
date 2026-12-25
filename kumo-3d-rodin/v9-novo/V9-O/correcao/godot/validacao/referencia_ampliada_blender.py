"""Verdade do Blender para as amostras do validar_ampliado.gd. Rode numa CÓPIA do e1e5.
blender -b <copia.blend> --python referencia_ampliada_blender.py -- <amostras.json> <ossos.json> <saida.npz>
Põe cada osso na pose que o Godot usou (repouso⁻¹·pose = matrix_basis), com todas as constraints
desligadas (a pose do Godot já é a final), e lê os drivers das 6 shape keys e a malha deformada."""
import bpy, sys, json, numpy as np
from mathutils import Matrix, Quaternion, Vector
a = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(a[0]))['amostras']; nomes = json.load(open(a[1])); NPZ = a[2]
NOMES = ['frente', 'tras', 'lado_E', 'lado_D', 'giro_E', 'giro_D']
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    for c in pb.constraints: c.mute = True
# drivers em canais de ossos sobrescreveriam a pose do Godot; os de shape key ficam
if rig.animation_data:
    for fc in rig.animation_data.drivers: fc.mute = True
pbs = [rig.pose.bones[n] for n in nomes]
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)
V = []; Q = []; M = {}
for i, s in enumerate(A):
    for pb, o in zip(pbs, s['ossos']):
        pb.matrix_basis = Matrix.LocRotScale(Vector(o[4:7]), Quaternion((o[3], o[0], o[1], o[2])), Vector(o[7:10]))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); k = me.shape_keys.evaluated_get(dg).key_blocks
    V.append([k['Corr_cabeca_' + n].value for n in NOMES])
    if 'malha' in s: M[str(i)] = deform().astype(np.float32)
np.savez_compressed(NPZ, valores=np.array(V), **{'malha_' + k: v for k, v in M.items()})
print('AMPLIADA_OK', len(V), 'amostras', len(M), 'malhas')
