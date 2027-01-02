"""Etapa 1: do Kumo oficial (npz de extrair.py) à metade esquerda limpa, endireitada e em pose A, e à cauda solta.
   Não abre o arquivo oficial.   blender -b --python corpo.py -- <kumo.npz> <saida.blend>"""
import bpy, bmesh, sys, numpy as np
from mathutils import Vector, Matrix
ent, sai = sys.argv[-2:]; z = np.load(ent); W = z['Kumo.W']; gn = list(z['Kumo.gn']); T = z['Kumo.tri']; UV = z['Kumo.uv']; osso = {n: i for i, n in enumerate(z['ossos'])}
GIRO, ABRE = -11., 28.   # graus que o corpo estava girado (medido pela simetria) e quanto o braço abre para a pose A
t = np.radians(GIRO); ax, ay = np.array([np.cos(t), np.sin(t), 0]), np.array([-np.sin(t), np.cos(t), 0])
meio = lambda Z: np.interp(Z, [.35, .5, 1.0, 1.16], [-.126, -.118, -.116, -.092])   # o meio do corpo em cada altura
def reto(p): p = np.atleast_2d(p); return np.c_[p @ ax - meio(p[:, 2]), p @ ay, p[:, 2]]
P = reto(z['Kumo.co']); peso = lambda *p: W[:, [i for i, n in enumerate(gn) if n.startswith(p)]].sum(1); cab = lambda n: reto(z['cab'][osso[n]])[0]
OLHO = np.array([.165, -.08, 1.452]); print('CORPO olho medido', cab('olho.L').round(3))
# pesos nos nomes do Roblox (lado esquerdo; o direito nasce do espelho)
G = {'LowerTorso': ('hips', 'tail', 'corr_lombar'), 'UpperTorso': ('spine', 'chest', 'shoulder', 'corr_trap', 'corr_nuca', 'corr_garg'), 'Head': ('neck', 'head', 'olho', 'labio', 'corr_borda', 'palp', 'brilho'), 'Jaw': ('jaw',), 'LeftUpperArm': ('upper_arm',), 'LeftLowerArm': ('forearm',), 'LeftHand': ('hand', 'meta', 'dedo', 'pole'), 'LeftUpperLeg': ('thigh', 'joelho'), 'LeftLowerLeg': ('shin',), 'LeftFoot': ('foot',)}
WN = np.stack([peso(*v) for v in G.values()], 1); WN /= WN.sum(1, keepdims=True)
# pose A
om = cab('upper_arm.L'); k = WN[:, [list(G).index(n) for n in ('LeftUpperArm', 'LeftLowerArm', 'LeftHand')]].sum(1) * (P[:, 0] > 0); R = np.array(Matrix.Rotation(np.radians(-ABRE), 3, 'Y')); P0 = P.copy(); P += k[:, None] * ((P - om) @ R.T + om - P)
J = {n: cab(n) for n in ('hips', 'spine', 'neck', 'jaw', 'thigh.L', 'shin.L', 'foot.L')}; J['fim_pe'] = reto(z['pon'][osso['foot.L']])[0]
for n in ('upper_arm.L', 'forearm.L', 'hand.L'): J[n] = (R @ (cab(n) - om)) + om
J['fim_mao'] = R @ (reto(z['pon'][osso['hand.L']])[0] - om) + om; J['olho.L'] = OLHO; J['tail'] = cab('tail_01')
viz0 = {}
for f in T:
    for i in f: viz0.setdefault(i, set()).update(f)
palp = peso('palp') > .5; pilha = list(np.where(palp)[0])
while pilha:   # as peças inteiras das pálpebras antigas
    for j in viz0[pilha.pop()]:
        if not palp[j]: palp[j] = True; pilha.append(j)
cauda = peso('tail') > .5; r = np.linalg.norm(P - OLHO, axis=1); naesfera = (np.abs(r - .2565) < .0075) & (P[:, 0] > 0) & (P[:, 2] > 1.2) & ~palp


def malha(nome, faces, co):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('velha'); dl = bm.verts.layers.deform.verify(); nova = bm.faces.layers.int.new('tinta'); vs = {}
    for i in np.unique(T[faces]):
        v = vs[i] = bm.verts.new(co[i])
        for j in np.argsort(-WN[i])[:4]:
            if WN[i, j] > .01: v[dl][int(j)] = float(WN[i, j])
    for f in faces:
        try: q = bm.faces.new([vs[i] for i in T[f]])
        except ValueError: continue
        q.smooth = True
        for l, c in zip(q.loops, UV[f]): l[uv].uv = c
    return bm
def objeto(bm, nome):
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o)
    for n in G: o.vertex_groups.new(name=n)
    return o


bpy.ops.wm.read_factory_settings(use_empty=True); F = np.arange(len(T)); fc = cauda[T].all(1); fp = palp[T].any(1)
# branco do olho: as faces coladas na esfera, ligadas entre si a partir do centro
fe = naesfera[T].all(1); viz = {}
for f in np.where(fe)[0]:
    for i in T[f]: viz.setdefault(i, []).append(f)
cen = P[T[fe]].mean(1); d = (cen - OLHO) / np.linalg.norm(cen - OLHO, axis=1)[:, None]; ini = np.where(fe)[0][np.argmax(d @ np.array([.72, -.68, .05]))]; olho, pilha = {ini}, [ini]
while pilha:
    for i in T[pilha.pop()]:
        for f in viz[i]:
            if f not in olho: olho.add(f); pilha.append(f)
olho = np.array(sorted(olho)); iv = np.unique(T[olho]); A = np.c_[2 * P[iv], np.ones(len(iv))]
for _ in range(4): sol = np.linalg.lstsq(A, (P[iv] ** 2).sum(1), rcond=None)[0]; OLHO = sol[:3]; r = np.linalg.norm(P[iv] - OLHO, axis=1); RAIO = np.median(r); ok = np.abs(r - RAIO) < .003; iv, A = iv[ok], A[ok]
d = cen = P[T].mean(1) - OLHO; r = np.linalg.norm(cen, axis=1); d = cen / r[:, None]; EIXO = d[olho].mean(0); EIXO /= np.linalg.norm(EIXO); LADO = np.cross([0, 0, 1], EIXO); LADO /= np.linalg.norm(LADO); CIMA = np.cross(EIXO, LADO); ang = lambda d: (np.degrees(np.arccos(np.clip(d @ EIXO, -1, 1))), np.arctan2(d @ CIMA, d @ LADO))
# a borda do olho vira uma curva limpa (ângulo a partir do eixo, em função da volta)
an, fi = ang(d); fo = np.arange(-180, 180, 10.); bo = []
for q in fo: m = np.abs((np.degrees(fi[olho]) - q + 180) % 360 - 180) < 8; bo.append(np.percentile(an[olho][m], 90) if m.any() else np.nan)
fo, bo = np.radians(fo), np.array(bo); base = lambda f: np.stack([np.ones_like(f)] + [g(k * f) for k in (1, 2, 3) for g in (np.cos, np.sin)], 1); ok = ~np.isnan(bo)
for _ in range(5): cf = np.linalg.lstsq(base(fo[ok]), bo[ok], rcond=None)[0]; ok = ~np.isnan(bo) & (bo - base(fo) @ cf > -1.5)
BORDA = lambda f: base(np.atleast_1d(np.asarray(f, float))) @ cf + .6; olho = np.where((an < BORDA(fi) - .4) & (r < .275) & (r > .2) & (P[T][:, :, 0].min(1) > 0))[0]
J['olho.L'] = OLHO; J.update(eixo=EIXO, lado=LADO, cima=CIMA, raio=np.array(RAIO), borda=cf); print('CORPO olho centro', OLHO.round(3), 'raio', round(RAIO, 4), 'borda', BORDA(np.radians([0, 90, 180, 270])).round(1)); print('CORPO faces do branco do olho', len(olho))
np.savez(sai.replace('.blend', '_pecas.npz'), P=P, P0=P0, olho=olho, **{f'J.{k}': v for k, v in J.items()})
bm = malha('corpo', np.setdiff1d(F[~fp], olho), P)
def laco(e0, bm):   # segue uma borda aberta
    L, e, v = [e0.verts[0]], e0, e0.verts[1]
    while v != L[0]: L.append(v); e = next(x for x in v.link_edges if x.is_boundary and x != e); v = e.other_vert(v)
    return L
def limpar(bm):   # tira bicos da borda (face presa por uma aresta só, ou por um ponto)
    while True:
        ruins = {f for f in bm.faces if sum(e.is_boundary for e in f.edges) >= 2}
        for v in bm.verts:
            if sum(e.is_boundary for e in v.link_edges) > 2:
                fs = set(v.link_faces); leques = []
                while fs:
                    q = [fs.pop()]; l = {q[0]}
                    while q:
                        for e in q.pop().edges:
                            if v in e.verts:
                                for f in e.link_faces:
                                    if f in fs: fs.discard(f); l.add(f); q.append(f)
                    leques.append(l)
                if len(leques) > 1: ruins |= min(leques, key=len)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        if not ruins: return
        bmesh.ops.delete(bm, geom=list(ruins), context='FACES')
pc, pn = Vector((0, .155, .435)), Vector((0, .9, -.44)).normalized(); dl = bm.verts.layers.deform.active; rab = [f for f in bm.faces if abs(f.calc_center_median().x) < .1 and f.calc_center_median().y > .09 and .15 < f.calc_center_median().z < .72 and all(abs(v.co.x) < .1 for v in f.verts) and f.calc_center_median().z > .25]
bmesh.ops.bisect_plane(bm, geom=list({v for f in rab for v in f.verts}) + list({e for f in rab for e in f.edges}) + rab, dist=.002, plane_co=pc, plane_no=pn); bm.normal_update()
fora = {f for f in bm.faces for m in [f.calc_center_median()] if (m - pc).dot(pn) > 1e-4 and .15 < m.z < .72 and (m.y > .2 or (m.y > .09 and abs(m.x) < .1 and m.z > .25))}
bm.faces.index_update(); fica = {f.index for f in fora}; bt = bm.copy(); bt.faces.ensure_lookup_table(); bmesh.ops.delete(bt, geom=[f for f in bt.faces if f.index not in fica], context='FACES')   # a cauda solta é o que sai do corpo, cortada no mesmo plano
pilha = [max(bt.verts, key=lambda v: v.co.y)]; rabo = {pilha[0]}
while pilha:
    for e in pilha.pop().link_edges:
        for v in e.verts:
            if v not in rabo: rabo.add(v); pilha.append(v)
bmesh.ops.delete(bt, geom=[v for v in bt.verts if v not in rabo], context='VERTS'); limpar(bt); print('CORPO borda da cauda', sum(e.is_boundary for e in bt.edges))
bmesh.ops.delete(bm, geom=list(fora), context='FACES'); limpar(bm); ab = [e for e in bm.edges if e.is_boundary]; grupos = []; vis = set()
for e in ab:
    if e in vis: continue
    L = laco(e, bm); grupos.append(L); vis |= {x for v in L for x in v.link_edges if x.is_boundary}
for L in grupos: c = sum((v.co for v in L), Vector()) / len(L); print('CORPO borda', len(L), [round(x, 3) for x in c])
RABO = max(grupos, key=lambda L: sum(v.co.y for v in L) / len(L))
# borda do olho: junta pontos próximos até 30 e assenta na curva
def borda_olho():
    vs = {v for e in bm.edges if e.is_boundary for v in e.verts if v.co.x > .02 and v.co.z > 1.2}; return vs
while True:
    ee = [e for e in bm.edges if e.is_boundary and e.verts[0].co.z > 1.2]
    if len(ee) <= 30: break
    e = min(ee, key=lambda e: e.calc_length()); bmesh.ops.pointmerge(bm, verts=list(e.verts), merge_co=(e.verts[0].co + e.verts[1].co) / 2)
q = borda_olho(); ps = np.array([v.co[:] for v in q]); _, f_ = ang((ps - OLHO) / np.linalg.norm(ps - OLHO, axis=1)[:, None]); orde = np.argsort(f_); q = [list(q)[i] for i in orde]; f_ = np.sort(f_); alvo = f_[0] + np.arange(len(q)) * 2 * np.pi / len(q); alvo += (f_ - alvo).mean(); f_ = .35 * f_ + .65 * alvo; B_ = np.radians(BORDA(f_))
for v, a, f in zip(q, B_, f_): v.co = Vector(OLHO + (RAIO * 1.012) * (np.cos(a) * EIXO + np.sin(a) * (np.cos(f) * LADO + np.sin(f) * CIMA)))
print('CORPO pontos na borda do olho', len(q))
# tampa da cauda: borda alisada, dois anéis e um centro, em cúpula baixa
tn = bm.faces.layers.int['tinta']; L = RABO; tam = lambda L: [v.co.copy() for v in L]
for _ in range(6): q = tam(L); [setattr(v, 'co', q[i] * .5 + (q[i - 1] + q[(i + 1) % len(L)]) * .25) for i, v in enumerate(L)]
c = sum(tam(L), Vector()) / len(L); ant = L
for s, h in ((.7, .014), (.35, .024)):
    nv = [bm.verts.new(c + (v.co - c) * s + pn * h) for v in L]
    for a, v in zip(nv, L): a[dl][0] = 1.
    for i in range(len(L)): j = (i + 1) % len(L); f = bm.faces.new((ant[i], ant[j], nv[j], nv[i])); f[tn] = 1; f.smooth = True
    ant = nv
m = bm.verts.new(c + pn * .027); m[dl][0] = 1.
for i in range(len(L)): f = bm.faces.new((ant[i], ant[(i + 1) % len(L)], m)); f[tn] = 1; f.smooth = True
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
# metade esquerda
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=.0015, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
for v in bm.verts:
    if abs(v.co.x) < .002: v.co.x = 0
objeto(bm, 'metade'); objeto(bt, 'cauda'); bpy.ops.wm.save_as_mainfile(filepath=sai)
print('CORPO_OK metade', len(bm.faces), 'faces; cauda', len(bt.faces))
