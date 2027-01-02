"""Do Parado até a pose, em N passos, como o Blender faria entre duas chaves. Só leitura: o .blend aberto não é salvo.
  blender -b <oficial.blend> --python src/agachar/fundo/caminho.py -- <ossos.json> <pose> <passos> <saida.npz>"""
import bpy, sys, json; import numpy as np; from mathutils import Matrix, Vector, Quaternion
CFG, NOME, N, OUT = sys.argv[sys.argv.index('--') + 1:][:4]; N = int(N); rig = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; PB = rig.pose.bones; RB = rig.data.bones; NV = len(ob.data.vertices); up = lambda: bpy.context.view_layer.update()
a = bpy.data.actions['Parado']; rig.animation_data.action = None
for b in PB: b.matrix_basis = Matrix()
rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(0); up(); B0 = {b.name: b.matrix_basis.copy() for b in PB}; rig.animation_data.action = None; F = json.load(open(CFG))[NOME]
def malha(): e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); c = np.empty(NV * 3); m.vertices.foreach_get('co', c); e.to_mesh_clear(); return c.reshape(-1, 3)
D = [b.name for b in RB]; Ms, Vs, Hs = [], [], []
for k in range(N + 1):
    t = k / N
    for b in PB:
        q = B0[b.name]
        if b.name in F: l, r = Vector(F[b.name][0]), Quaternion(F[b.name][1]); r0 = q.to_quaternion(); r = r if r.dot(r0) >= 0 else -r; b.matrix_basis = Matrix.LocRotScale(q.to_translation().lerp(l, t), r0.slerp(r, t), q.to_scale())
        else: b.matrix_basis = q
    for _ in range(3): up()
    Ms.append([np.array(PB[n].matrix @ RB[n].matrix_local.inverted()) for n in D]); Vs.append(malha()); Hs.append([np.array(PB[n].head) for n in D])
np.savez(OUT, M=np.array(Ms), V=np.array(Vs, np.float32), cab=np.array(Hs), nomes=np.array(D), rep=np.array([v.co[:] for v in ob.data.vertices])); print('CAMINHO_OK', NOME, len(Ms), 'fim', [round(1000 * x) for x in PB['hips'].head])
