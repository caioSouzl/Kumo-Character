"""Segunda auditoria da cauda. Não salva nada no .blend.
  blender -b modelo.blend --python auditar.py -- saida_prefixo
Desliga a deformação (modificador ARMATURE fora, rig em REST, sem ação) e mede a malha crua em repouso.
Grava <prefixo>.json (medidas) e <prefixo>.npz (vértices crus, faces, classes)."""
import bpy, bmesh, sys, json, numpy as np
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]
o = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']
R = {}
# 1. deformações desligadas (só nesta sessão)
R['modificadores'] = [(m.name, m.type, m.show_viewport, m.show_render) for m in o.modifiers]
for m in o.modifiers: m.show_viewport = False; m.show_render = False
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
R['shape_keys'] = [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
R['restricoes_rig'] = sum(len(pb.constraints) for pb in rig.pose.bones)
bpy.context.view_layer.update()
# 8. origem e transformações dos objetos
def tr(ob):
    return dict(location=list(ob.location), rotation=list(ob.rotation_euler) if ob.rotation_mode != 'QUATERNION' else list(ob.rotation_quaternion),
                rotation_mode=ob.rotation_mode, scale=list(ob.scale), delta_loc=list(ob.delta_location),
                delta_rot=list(ob.delta_rotation_euler), parent=ob.parent.name if ob.parent else None,
                parent_type=ob.parent_type, matrix_world=[list(r) for r in ob.matrix_world],
                matrix_parent_inverse=[list(r) for r in ob.matrix_parent_inverse])
R['obj_Kumo'] = tr(o); R['obj_rig'] = tr(rig)
R['outros_objetos'] = [(ob.name, ob.type, list(ob.location), ob.parent.name if ob.parent else None) for ob in bpy.data.objects if ob not in (o, rig)]
me = o.data; M = o.matrix_world
P = np.array([tuple(M @ v.co) for v in me.vertices])   # coordenadas cruas (sem armature)
Pl = np.array([tuple(v.co) for v in me.vertices])
R['bbox_mundo'] = [P.min(0).tolist(), P.max(0).tolist()]; R['centro_bbox'] = ((P.min(0) + P.max(0)) / 2).tolist()
R['origem_objeto'] = list(o.matrix_world.translation)
# classes
CA = np.array([int(a.value) for a in me.attributes['cauda'].data]) if 'cauda' in me.attributes else np.zeros(len(P), int)
SV = np.array([a.value for a in me.attributes['sv'].data]) if 'sv' in me.attributes else np.zeros(len(P))
INI = float(o.get('cauda_tubo_ini', 0.1624589248826833))
gn = {g.index: g.name for g in o.vertex_groups}
dom = []
for v in me.vertices:
    w = {gn[g.group]: g.weight for g in v.groups if g.weight > 0}; dom.append(max(w, key=w.get) if w else '')
dom = np.array(dom)
# 6. conectividade: partes soltas, a cauda faz parte da peça do corpo?
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
comp = -np.ones(len(P), int); c = 0
for v0 in bm.verts:
    if comp[v0.index] >= 0: continue
    pilha = [v0]; comp[v0.index] = c
    while pilha:
        v = pilha.pop()
        for e in v.link_edges:
            u = e.other_vert(v)
            if comp[u.index] < 0: comp[u.index] = c; pilha.append(u)
    c += 1
tam = np.bincount(comp)
R['pecas_soltas'] = sorted(tam.tolist(), reverse=True)
tubo = (CA > 0) & (SV >= INI - 1e-4)
R['cauda_na_peca_do_corpo'] = bool(len(set(comp[tubo]) | set(comp[CA == 0])) == 1)
R['pecas_com_cauda'] = sorted(set(comp[tubo].tolist()))
R['arestas_soltas_borda'] = sum(1 for e in bm.edges if e.is_boundary)
R['arestas_nao_manifold'] = sum(1 for e in bm.edges if not e.is_manifold)
# vértices duplicados (coincidentes e não ligados)
from mathutils import kdtree
kd = kdtree.KDTree(len(P))
for i, p in enumerate(P): kd.insert(Vector(p), i)
kd.balance()
dup = 0
for i in np.nonzero(CA > 0)[0]:
    for (co, j, d) in kd.find_range(Vector(P[i]), 0.001):
        if j != i: dup += 1
R['vertices_coincidentes_na_cauda'] = dup
# anéis da cauda (centros das seções)
ss = np.unique(np.round(SV[tubo], 5))
cen, rad, nring = [], [], []
for s in ss:
    m = tubo & (np.abs(SV - s) < 2e-5)
    if m.sum() >= 20:
        q = P[m]; cc = q.mean(0); cen.append(cc); rad.append(float(np.linalg.norm(q - cc, axis=1).mean())); nring.append(int(m.sum()))
cen = np.array(cen)
R['aneis'] = len(cen); R['anel0_centro'] = cen[0].tolist(); R['anel0_raio'] = rad[0]
# pele do corpo dentro do tubo (peça sobreposta / superfície escondida)?
dentro = 0
corpo = np.nonzero(CA == 0)[0]
for k in range(min(8, len(cen) - 1)):
    t = cen[k + 1] - cen[k]; L = np.linalg.norm(t); t /= L
    d = P[corpo] - cen[k]; ax = d @ t; rr = np.linalg.norm(d - np.outer(ax, t), axis=1)
    dentro += int(((ax > 0) & (ax < L) & (rr < 0.6 * rad[k])).sum())
R['vertices_do_corpo_dentro_do_tubo'] = dentro
# 3. centro da região posterior do tronco e plano médio do tronco
tronco = (CA == 0) & np.isin(dom, ['hips', 'spine', 'chest'])
pts = []
for z0 in np.arange(0.50, 0.96, 0.03):
    mz = tronco & (np.abs(P[:, 2] - z0) < 0.015)
    if mz.sum() < 12: continue
    q = P[mz]
    for y0 in np.arange(q[:, 1].min(), q[:, 1].max(), 0.02):
        my = np.abs(q[:, 1] - y0) < 0.01
        if my.sum() >= 2 and np.ptp(q[my, 0]) > 0.08:
            pts.append((q[my, 0].min() + q[my, 0].max()) / 2 * 0 + (q[my, 0].min() + q[my, 0].max()) / 2)
            pts[-1] = (pts[-1], y0, z0)
pts = np.array(pts)
A = np.c_[np.ones(len(pts)), pts[:, 1], pts[:, 2]]
coef, *_ = np.linalg.lstsq(A, pts[:, 0], rcond=None)   # x = a + b*y + c*z  (plano médio do tronco)
R['plano_medio_tronco'] = dict(a=coef[0], b=coef[1], c=coef[2], rumo_graus=float(np.degrees(np.arctan(coef[1]))),
                               residuo_cm=float(np.std(pts[:, 0] - A @ coef) * 100), n=len(pts))
def xmid(y, z): return coef[0] + coef[1] * y + coef[2] * z
def lat(p):   # deslocamento lateral até o plano médio (+ = esquerda do Kumo, +x)
    nrm = np.array([1, -coef[1], -coef[2]]); nrm /= np.linalg.norm(nrm)
    return float((p[0] - xmid(p[1], p[2])) * nrm[0])
# centro posterior: tronco nas alturas da raiz, metade de trás
zr = cen[0][2]
post = tronco & (np.abs(P[:, 2] - 0.62) < 0.08) & (P[:, 1] > np.median(P[tronco, 1]))
cp = P[post]
R['centro_posterior_tronco'] = [float((cp[:, 0].min() + cp[:, 0].max()) / 2), float(cp[:, 1].mean()), float(cp[:, 2].mean())]
R['deslocamento_lateral_cm'] = dict(
    anel0=lat(cen[0]) * 100,
    media_3_primeiros_aneis=float(np.mean([lat(c) for c in cen[:3]]) * 100),
    anel0_menos_centro_posterior_x=float((cen[0][0] - R['centro_posterior_tronco'][0]) * 100))
# 7. direção inicial da cauda e eixos
t = cen[3] - cen[0]; t /= np.linalg.norm(t)
R['direcao_inicial'] = dict(vetor=t.tolist(), rumo_graus=float(np.degrees(np.arctan2(t[0], t[1]))),
                            inclinacao_graus=float(np.degrees(np.arcsin(t[2]))),
                            rumo_relativo_ao_tronco=float(np.degrees(np.arctan2(t[0], t[1])) - np.degrees(np.arctan(coef[1]))))
# rumo ao longo da cauda (vista superior) por distância
dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))]
tg = np.gradient(cen, axis=0)
R['perfil'] = [dict(s=round(float(dist[k]), 3), lat_cm=round(lat(cen[k]) * 100, 1), z=round(float(cen[k][2]), 3),
                    rumo_rel=round(float(np.degrees(np.arctan2(tg[k][0], tg[k][1])) - np.degrees(np.arctan(coef[1]))), 1))
               for k in range(0, len(cen), 3)]
R['ponta'] = dict(lat_cm=lat(cen[-1]) * 100)
R['centroide_cauda_lat_cm'] = lat(P[tubo].mean(0)) * 100
# eixos locais dos ossos
def eixos(n):
    b = rig.data.bones[n]; Mb = rig.matrix_world @ b.matrix_local
    return dict(head=list(rig.matrix_world @ b.head_local), y=list(Mb.col[1][:3]), x=list(Mb.col[0][:3]), z=list(Mb.col[2][:3]))
R['ossos'] = {n: eixos(n) for n in ['root', 'hips', 'spine', 'chest', 'tail_01', 'tail_02', 'tail_03'] if n in rig.data.bones}
R['ossos_meio_x'] = {n: lat(np.array(R['ossos'][n]['head'])) * 100 for n in ['hips', 'spine', 'chest', 'tail_01']}
np.savez(OUT + '.npz', P=P, CA=CA, SV=SV, dom=dom, comp=comp, cen=cen, pts=pts, coef=coef,
         F=np.array([list(p.vertices) + [-1] * (4 - len(p.vertices)) for p in me.polygons]))
json.dump(R, open(OUT + '.json', 'w'), indent=1, default=float)
print('AUDIT_OK', OUT)
