"""SIMULAÇÃO (não autorizada como correção): nas KQ de sentar, levantar e pousar, a bacia gira menos para a frente e a coluna compensa,
como em O_Agachar. O peito fica com o mesmo giro no mundo. Grava só num arquivo temporário indicado, fora do projeto.
    blender -b <copia_e1.blend> --python src/pernas/sim_bacia.py -- <temporario.blend> [giro_max_em_graus]"""
import bpy, sys
import numpy as np
from mathutils import Quaternion, Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; GM = float(a[1]) if len(a) > 1 else 30.; assert '/scratchpad/' in a[0]
rig = bpy.data.objects['Kumo_Rig']; sc = bpy.context.scene; P = rig.pose.bones; D = rig.data.bones; R3 = lambda b: D[b].matrix_local.to_3x3()
curvas = lambda ac: [f for l in ac.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]
mundo = lambda b: P[b].matrix.to_3x3() @ R3(b).inverted()
print('limites', [(b, c.type, c.mute) for b in ('hips', 'spine', 'chest') for c in P[b].constraints])
for n in ('KQ_Sentar', 'KQ_Sentado', 'KQ_Levantar', 'KQ_Pousar'):
    ac = bpy.data.actions[n]; rig.animation_data.action = None
    for p in P: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)
    rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; fc = {(f.data_path.split('"')[1], f.array_index): f for f in curvas(ac) if f.data_path.endswith('rotation_quaternion')}
    qs = [int(k.co[0]) for k in fc['hips', 0].keyframe_points]; H, C, g = [], [], []
    for q in qs:
        sc.frame_set(q); h = mundo('hips'); H.append(h.copy()); C.append(mundo('spine').copy()); fl = []
        for s in 'LR': v = h.inverted() @ (P['shin.' + s].head - P['thigh.' + s].head); fl.append(np.degrees(np.arctan2(-v.y, -v.z)))
        u = np.clip((max(fl) - 35) / 45, 0, 1); g.append(GM * u * u * (3 - 2 * u))
    ant = {}; 
    for i, q in enumerate(qs):
        lat = H[i] @ Vector((1, 0, 0)); h2 = Matrix.Rotation(np.radians(-g[i]), 3, lat) @ H[i]
        for b, W, pai in (('hips', h2, None), ('spine', C[i], h2)):   # giro local = repouso^-1 . pai^-1 . mundo . repouso
            r = R3(b); L = (r.inverted() @ (pai.inverted() if pai else Matrix.Identity(3)) @ W @ r).to_quaternion()
            if b in ant and L.dot(ant[b]) < 0: L.negate()
            if b not in ant and L.w * fc[b, 0].keyframe_points[0].co[1] < 0: L.negate()
            ant[b] = L
            for k in range(4):
                kp = fc[b, k].keyframe_points[i]; d = L[k] - kp.co[1]; kp.co[1] += d; kp.handle_left[1] += d; kp.handle_right[1] += d
    for f in fc.values(): f.update()
    print('BACIA', n, 'giro para trás', [round(float(x)) for x in g[::3]])
bpy.ops.wm.save_as_mainfile(filepath=a[0], copy=True); print('SIM_OK')
