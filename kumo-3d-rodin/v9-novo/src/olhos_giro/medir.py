"""A íris e o brilho ficam embaixo da pálpebra na piscada, com o olho em qualquer direção? E a pupila chega aonde? Só leitura.
  blender -b <copia.blend> --python src/olhos_giro/medir.py -- <saida.json>"""
import bpy, sys, json, numpy as np
from mathutils.bvhtree import BVHTree
r = bpy.data.objects['Kumo_Rig']; s = bpy.context.scene; k = bpy.data.objects['Kumo']; a = bpy.data.actions['Piscar']; r.animation_data_create(); pg = {g.index for g in k.vertex_groups if g.name.startswith('palpebra')}; pv = {v.index for v in k.data.vertices if sum(g.weight for g in v.groups if g.group in pg) > .5}; fp = [tuple(p.vertices) for p in k.data.polygons if set(p.vertices) <= pv]; fr_ = [tuple(p.vertices) for p in k.data.polygons if not pv & set(p.vertices)]
OLHAR = [(x, y) for x in (-4, -2, 0, 2, 4) for y in (-2.5, 0, 2.5)]; R = {'olhares testados (1 = 11 graus)': OLHAR, 'quadros do Piscar': [int(f) for f in a.frame_range], 'maior quanto fura a pálpebra (mm)': {}, 'pontos que furam a pálpebra': {}, 'giro do olho nesses olhares (graus)': {}, 'forma da íris: maior mudança ao girar (mm)': 0}; base = {}
for fr in range(int(a.frame_range[0]), int(a.frame_range[1]) + 1):
    r.animation_data.action = a; r.animation_data.action_slot = a.slots[0]; s.frame_set(fr); M = {b.name: b.matrix_basis.copy() for b in r.pose.bones}; r.animation_data.action = None
    for q, m in M.items(): r.pose.bones[q].matrix_basis = m
    for x, y in OLHAR:
        r.pose.bones['controle_olhar'].location = (x, y, 0); bpy.context.view_layer.update(); d = bpy.context.evaluated_depsgraph_get(); e = k.evaluated_get(d).to_mesh(); bv = BVHTree.FromPolygons([v.co for v in e.vertices], fp)
        for ob in [n for n in ('Kumo_Iris', 'Kumo_Brilho', 'Kumo_Cornea') if n in bpy.data.objects]:
            O = bpy.data.objects[ob]; i = O.evaluated_get(d).to_mesh(); g = {n.index: n.name[-1] for n in O.vertex_groups}; w, n = 0, 0; P = np.array([v.co for v in i.vertices]); lado = np.array([g[v.groups[0].group] if g[v.groups[0].group] in 'LR' else ('L' if v.co.x > -.108 else 'R') for v in O.data.vertices])
            for v, sd in zip(i.vertices, lado):
                c = r.pose.bones['olho.' + sd].head; u = v.co - c; h = bv.ray_cast(c, u.normalized(), .5)
                if h[0] and (f := u.length - (h[0] - c).length) > 1e-4: w = max(w, f * 1000); n += 1
            R['maior quanto fura a pálpebra (mm)'][ob] = round(max(w, R['maior quanto fura a pálpebra (mm)'].get(ob, 0)), 2); R['pontos que furam a pálpebra'][ob] = R['pontos que furam a pálpebra'].get(ob, 0) + n
            if ob == 'Kumo_Iris' and fr == a.frame_range[0]:
                for sd in 'LR': Q = P[lado == sd]; D = np.linalg.norm(Q[:, None] - Q[None, ::7], axis=2); base.setdefault(sd, D); R['forma da íris: maior mudança ao girar (mm)'] = max(R['forma da íris: maior mudança ao girar (mm)'], round(float(abs(D - base[sd]).max()) * 1000, 4)); p = r.pose.bones['olho.' + sd]; h = r.pose.bones['head']; R['giro do olho nesses olhares (graus)'].setdefault(sd, []).append(round(float(np.degrees((p.parent.matrix.inverted() @ p.matrix @ (p.parent.bone.matrix_local.inverted() @ p.bone.matrix_local).inverted()).to_quaternion().angle)), 1))
json.dump(R, open(sys.argv[-1], 'w'), indent=1, ensure_ascii=False); print('MEDIR_OK', json.dumps(R, ensure_ascii=False))
