"""Joelho (lado da dobra), olhar, piscada e controles que não mexem nada, em todas as ações (só leitura).
  blender -b <arquivo.blend> --python src/auditoria_45/ossos.py -- <saida.json>"""
import bpy, sys, json, math; from mathutils import Matrix
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; P = rig.pose.bones; sc = bpy.context.scene; ad = rig.animation_data; R = {}
for t in ad.nla_tracks: t.mute = True
gn = {g.index: g.name for g in ob.vertex_groups}; peso = {}
for o in bpy.data.objects:
    if o.type == 'MESH':
        g_ = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            for g in v.groups: peso[g_[g.group]] = peso.get(g_[g.group], 0) + g.weight
def usado(b): return peso.get(b.name, 0) > 0 or any(usado(f) for f in b.children)
alvo = {c.subtarget for b in P for c in b.constraints if getattr(c, 'subtarget', '')} | {t.bone_target for o in bpy.data.objects for x in (o, o.data, getattr(o.data, 'shape_keys', None)) if x and x.animation_data for d in x.animation_data.drivers for v in d.driver.variables for t in v.targets}
rep = lambda b, pai: (P[pai].bone.matrix_local.inverted() @ P[b].bone.matrix_local)
def rel(b, pai): return ((P[pai].matrix.inverted() @ P[b].matrix) @ rep(b, pai).inverted()).to_quaternion()
def cena(b, pai):   # giro contra o pai, com o eixo escrito como no corpo em pé
    m = P[b].matrix @ P[b].bone.matrix_local.inverted(); n = P[pai].matrix @ P[pai].bone.matrix_local.inverted(); q = (n.inverted() @ m).to_quaternion(); q = q if q.w >= 0 else -q; a, g = q.to_axis_angle(); return math.degrees(g) * a.x
olhos = [b.name for b in P if b.name.startswith('olho')]; print('OLHOS', olhos, [round(peso.get(o, 0), 1) for o in olhos])
for a in bpy.data.actions:
    ad.action = None
    for b in P: b.matrix_basis = Matrix()
    ad.action = a; ad.action_slot = a.slots[0]; i, f = map(int, a.frame_range); X = {k: [] for k in ('joelho E', 'joelho D', 'tornozelo E', 'tornozelo D', 'olho E', 'olho D', 'pálpebra')}; mexe = {}
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for c in cb.fcurves:
                    v = [k.co[1] for k in c.keyframe_points]
                    if max(v) - min(v) > 1e-3 and 'bones["' in c.data_path: mexe[c.data_path.split('"')[1]] = 1
    for q in range(i, f + 1):
        sc.frame_set(q)
        for l, s in (('E', 'L'), ('D', 'R')):
            X['joelho ' + l].append(round(cena(f'shin.{s}', f'thigh.{s}'), 1)); X['tornozelo ' + l].append(round(cena(f'foot.{s}', f'shin.{s}'), 1)); o = [x for x in olhos if x.endswith('.' + s)]; m = P[o[0]].matrix @ P[o[0]].bone.matrix_local.inverted(); n = P['head'].matrix @ P['head'].bone.matrix_local.inverted(); X['olho ' + l].append(round(math.degrees((n.inverted() @ m).to_quaternion().angle), 1))
    R[a.name] = {'quadros': X, 'controles sem efeito': sorted(b for b in mexe if b in P and not usado(P[b].bone) and b not in alvo), 'dobra do olho gravada': any(b.startswith('olho') for b in mexe)}
    print(a.name, {k: (min(v), max(v)) for k, v in X.items() if v}, R[a.name]['controles sem efeito'][:6], flush=True)
json.dump(R, open(sys.argv[sys.argv.index('--') + 1], 'w'), ensure_ascii=False)
