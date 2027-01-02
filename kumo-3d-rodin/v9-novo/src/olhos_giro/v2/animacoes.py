"""As ações que já têm olhar gravado, com o olho novo: giro de cada olho, pupila à mostra e pálpebra. Só leitura.
  blender -b <copia.blend> --python src/olhos_giro/v2/animacoes.py -- <v2.npz> <saida.json>"""
import bpy, sys, json, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
z = np.load(sys.argv[-2]); r, k, s = bpy.data.objects['Kumo_Rig'], bpy.data.objects['Kumo'], bpy.context.scene; pg = {g.index for g in k.vertex_groups if g.name.startswith('palpebra')}; pv = {v.index for v in k.data.vertices if sum(g.weight for g in v.groups if g.group in pg) > .5}; fp = [tuple(p.vertices) for p in k.data.polygons if set(p.vertices) <= pv]; R = {}; t = np.radians(np.arange(0, 360, 12)); P = {}
fc = lambda a: [f for l in a.layers for st in l.strips for c in st.channelbags for f in c.fcurves]
for q in 'LR': I = z[q + '_I']; rp = z[q + '_rp'][np.arange(0, 360, 12)]; a = (np.sqrt((np.arange(6) + .5) / 6)[:, None] * rp).ravel(); f = np.tile(t, 6); w = np.tile(rp ** 2, 6); P[q] = (np.cos(a)[:, None] * I[0] + (np.sin(a) * np.cos(f))[:, None] * I[1] + (np.sin(a) * np.sin(f))[:, None] * I[2], w / w.sum())
r.animation_data_create()
for a in sorted(bpy.data.actions, key=lambda a: a.name):
    olha = any(f.data_path == 'pose.bones["controle_olhar"].location' and max(abs(p.co[1]) for p in f.keyframe_points) > 1e-4 for f in fc(a))
    if not olha: continue
    r.animation_data.action = a; r.animation_data.action_slot = a.slots[0]; o = {'giro máximo [esquerdo, direito] (graus)': [0, 0], 'menor parte da pupila fora da pele [esquerdo, direito] (%)': [100, 100], 'pontos da íris ou do reflexo que furam a pálpebra': 0, 'quadros': 0}
    for fr in range(int(a.frame_range[0]), int(a.frame_range[1]) + 1, 2):
        s.frame_set(fr); d = bpy.context.evaluated_depsgraph_get(); e = k.evaluated_get(d).to_mesh(); co = [v.co.copy() for v in e.vertices]; bl = BVHTree.FromPolygons(co, fp); bp = BVHTree.FromPolygons(co, [tuple(p.vertices) for p in k.data.polygons if not pv & set(p.vertices)]); o['quadros'] += 1
        for i, q in enumerate('LR'):
            b = r.pose.bones['olho.' + q]; M = b.matrix @ b.bone.matrix_local.inverted(); h = r.pose.bones['head']; H = h.matrix @ h.bone.matrix_local.inverted(); g = float(np.degrees((H.inverted() @ M).to_quaternion().angle)); c = M @ Vector(z[q + '_c']); Q = M.to_3x3(); liv = []
            for v in P[q][0]: v = (Q @ Vector(v)).normalized(); x = bp.ray_cast(c + v * (float(z[q + '_R']) + .0013), v); liv.append(x[0] is None or (x[3] > .15 and x[1].dot(v) < 0))
            o['giro máximo [esquerdo, direito] (graus)'][i] = max(o['giro máximo [esquerdo, direito] (graus)'][i], round(g, 1)); o['menor parte da pupila fora da pele [esquerdo, direito] (%)'][i] = min(o['menor parte da pupila fora da pele [esquerdo, direito] (%)'][i], round(100 * float((np.array(liv) * P[q][1]).sum())))
            for n in ('Kumo_Iris', 'Kumo_Brilho'):
                O = bpy.data.objects.get(n)
                if not O: continue
                gn = {x.index: x.name[-1] for x in O.vertex_groups}; m = O.evaluated_get(d).to_mesh()
                for v, v0 in zip(m.vertices, O.data.vertices):
                    if gn[v0.groups[0].group] == q: u = v.co - c; x = bl.ray_cast(c, u.normalized(), .5); o['pontos da íris ou do reflexo que furam a pálpebra'] += bool(x[0] and u.length > (x[0] - c).length + 1e-4)
    R[a.name] = o; print('ANI', a.name, *o.values())
json.dump(R, open(sys.argv[-1], 'w'), indent=1, ensure_ascii=False)
