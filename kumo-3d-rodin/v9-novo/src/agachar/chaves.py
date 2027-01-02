"""As poses do estudo viram chaves de animação? Prova numa cópia temporária: grava, salva, reabre e compara o corpo com o das medidas. Nunca grava por cima de um arquivo que já existe.
  blender -b <oficial.blend> --python src/agachar/chaves.py -- gravar <pasta de poses.py> <copia temporaria.blend>
  blender -b <copia temporaria.blend> --python src/agachar/chaves.py -- ler <pasta de poses.py> <copia temporaria.blend>     grava <copia>.reaberto.json e, para conferir.py, <copia>.<pose>.npz"""
import bpy, sys, os, json; import numpy as np; from mathutils import Matrix, Quaternion
modo, P, COPIA = sys.argv[sys.argv.index('--') + 1:]; rig = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; sc = bpy.context.scene; PB = rig.pose.bones; O = json.load(open(f'{P}/ossos.json')); N = [n for n in O if n not in ('Em_pe', 'Hoje')]


def usar(a):
    rig.animation_data.action = None
    for b in PB: b.matrix_basis = Matrix()
    rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]


if modo == 'gravar':
    if os.path.exists(COPIA): sys.exit(f'PARE: {COPIA} já existe')
    usar(bpy.data.actions['Parado']); sc.frame_set(0); base = {b.name: b.matrix_basis.copy() for b in PB}; rig.animation_data.action = bpy.data.actions.new('Estudo')
    for i, n in enumerate(N):
        for b in PB:
            m = base[b.name]; l, q = O[n].get(b.name, (m.to_translation(), m.to_quaternion())); b.rotation_mode = 'QUATERNION'; b.location = l; b.rotation_quaternion = Quaternion(q); b.scale = (1, 1, 1)
            for c in ('location', 'rotation_quaternion'): b.keyframe_insert(c, frame=10 * i)
    bpy.ops.wm.save_as_mainfile(filepath=COPIA, copy=True); print('GRAVADO', N)
else:
    usar(bpy.data.actions['Estudo']); Z = np.load(f'{P}/malhas.npz'); R = {}
    for i, n in enumerate(N):
        sc.frame_set(10 * i); m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); R[n] = round(1000 * float(np.linalg.norm(c.reshape(-1, 3) - Z[n], axis=1).max()), 4)
        k = ob.data.shape_keys.key_blocks; np.savez(f'{COPIA}.{n}.npz', M=np.array([np.array(PB[g.name].matrix @ rig.data.bones[g.name].matrix_local.inverted()) if g.name in PB else np.eye(4) for g in ob.vertex_groups]), kn=[x.name for x in k], kb=[x.value for x in k])
    json.dump(R, open(f'{COPIA}.reaberto.json', 'w')); print('REABERTO', R)
