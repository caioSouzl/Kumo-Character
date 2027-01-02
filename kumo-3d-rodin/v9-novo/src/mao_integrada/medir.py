"""Quanto as mãos entram no corpo, em todos os quadros das 44 ações. Só leitura.
  blender -b <arquivo.blend> --python src/mao_integrada/medir.py -- <saida.json> <parte> <de quantas>
  Para cada quadro: o ponto da mão (abaixo do pulso, dedos incluídos) que mais entra no resto do corpo (sem os braços), em mm, e a área das faces da mão esmagadas ou esticadas."""
import bpy, sys, json, numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
sys.path[:0] = ['src/agachar/animar']; from dentro import fabrica, aneis
SAI, PT, DE = sys.argv[sys.argv.index('--') + 1:]; PT, DE = int(PT), int(DE); sc = bpy.context.scene; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; ad = rig.animation_data; me = ob.data; gn = [g.name for g in ob.vertex_groups]
for t in list(ad.nla_tracks): t.mute = True
W = [{gn[g.group]: g.weight for g in v.groups} for v in me.vertices]; so = lambda w, *p: sum(x for n, x in w.items() if n.startswith(p)); MAO = {l: [i for i, w in enumerate(W) if sum(x for n, x in w.items() if n.endswith('.' + l) and n.startswith(('hand', 'dedo', 'polegar'))) > .5] for l in 'LR'}; braco = {i for i, w in enumerate(W) if so(w, 'upper_arm', 'forearm', 'hand', 'dedo', 'polegar') > .3}
F = [tuple(p.vertices) for p in me.polygons]; corpo = [f for f in F if not any(i in braco for i in f)]; usa = sorted({i for f in corpo for i in f}); nv = {i: k for k, i in enumerate(usa)}; CF = [tuple(nv[i] for i in f) for f in corpo]; AN = aneis(CF); FM = {l: [f for f in F if all(i in set(MAO[l]) for i in f)] for l in 'LR'}
for l in 'LR': s = set(MAO[l]); FM[l] = [f for f in F if all(i in s for i in f)]
area = lambda c, fs: np.array([np.linalg.norm(sum(np.cross(c[f[k]] - c[f[0]], c[f[k + 1]] - c[f[0]]) for k in range(1, len(f) - 1))) / 2 for f in fs])
def quadro():
    dg = bpy.context.evaluated_depsgraph_get(); o = ob.evaluated_get(dg); m = o.to_mesh(); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); o.to_mesh_clear(); return c.reshape(-1, 3)
base = np.empty(len(me.vertices) * 3); me.shape_keys.key_blocks[0].data.foreach_get('co', base); base = base.reshape(-1, 3); A0 = {l: area(base, FM[l]) for l in 'LR'}; R = {}
acs = sorted(bpy.data.actions, key=lambda a: -(a.frame_range[1] - a.frame_range[0]))
for a in acs[PT::DE]:
    ad.action = a; ad.action_slot = a.slots[0]; i, f = (int(round(x)) for x in a.frame_range); r = {l: [] for l in 'LR'}
    for b in rig.pose.bones: b.matrix_basis.identity()
    for q in range(i, f + 1):
        sc.frame_set(q); c = quadro(); V = [Vector(c[k]) for k in usa]; T = BVHTree.FromPolygons(V, CF); dn = fabrica(V, CF, AN); lo, hi = c[usa].min(0), c[usa].max(0)
        for l in 'LR':
            P = c[MAO[l]]; pior = 0.
            for p in P[((P > lo) & (P < hi)).all(1)]:
                v = Vector(p); d = T.find_nearest(v)[3]
                if d > pior and dn(v): pior = d
            k = area(c, FM[l]) / np.maximum(A0[l], 1e-9); r[l].append([round(pior * 1000, 1), int(((k < .25) | (k > 3)).sum())])
    R[a.name] = r
json.dump(R, open(SAI, 'w')); print('MEDIR_OK', len(R))
