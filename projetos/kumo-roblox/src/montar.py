"""Etapa 2: da metade limpa (corpo.py) ao corpo inteiro para o Avatar Setup do Roblox: olhos, pálpebras, boca, ossos R15, ossos do rosto e expressões.
   blender -b <metade.blend> --python montar.py -- <kumo.npz> <pecas.npz> <pasta das texturas originais> <pasta de saida>"""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector, Matrix
ent, pec, TEX, OUT = sys.argv[-4:]; os.makedirs(OUT, exist_ok=True); z = np.load(ent); q = np.load(pec); J = {k[2:]: q[k] for k in q.files if k.startswith('J.')}; P, P0 = q['P'], q['P0']; T = z['Kumo.tri']; rad = math.radians
ESC = 2.75   # studs por metro: cabeça com menos de 3 studs, corpo com cerca de 5,4
CABECA_META, TRONCO_META = 1150, 640   # triângulos da pele por metade
C, EIXO, LADO, CIMA, RAIO, CF = J['olho.L'], J['eixo'], J['lado'], J['cima'], float(J['raio']), J['borda']
base = lambda f: np.stack([np.ones_like(f)] + [g(k * f) for k in (1, 2, 3) for g in (np.cos, np.sin)], 1); BORDA = lambda f: base(np.atleast_1d(np.asarray(f, float))) @ CF + .6
dire = lambda a, f: np.cos(a) * EIXO + np.sin(a) * (np.cos(f) * LADO + np.sin(f) * CIMA)
_i = bpy.data.images.load(f'{TEX}/texture_diffuse.png'); _a = np.empty(len(_i.pixels), np.float32); _i.pixels.foreach_get(_a); dif = _a.reshape(_i.size[1], _i.size[0], -1)[::-1, :, :3].astype(float); bpy.data.images.remove(_i); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
o = bpy.data.objects['metade']; GN = [g.name for g in o.vertex_groups]; bpy.context.view_layer.objects.active = o

# 1. simplifica a pele: cabeça e tronco, protegendo borda do olho, boca e meio do corpo
def grupo_de(v): return GN[max(v.groups, key=lambda g: g.weight).group]
def conta(sel):
    o.data.calc_loop_triangles(); d = [grupo_de(v) for v in o.data.vertices]; return sum(max(set(x := [d[i] for i in t.vertices]), key=x.count) in sel for t in o.data.loop_triangles)
def simplifica(sel, meta):
    for _ in range(3):
        n = conta(sel); tot = len(o.data.loop_triangles)
        if n <= meta * 1.01: break
        vg = o.vertex_groups.new(name='_livre'); bm = bmesh.new(); bm.from_mesh(o.data); borda = {v.index for e in bm.edges if e.is_boundary for v in e.verts}; bm.free()
        for v in o.data.vertices:
            d = grupo_de(v); w = 1. if d in sel else 0.
            if v.index in borda: w = 0.
            elif 'Jaw' in sel: r = abs(np.linalg.norm(np.array(v.co) - C) - RAIO); boca = v.co.y < -.34 and 1.24 < v.co.z < 1.42 and v.co.x < .25; w *= .08 if boca else 1
            vg.add([v.index], w, 'REPLACE')
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = (tot - (n - meta)) / tot; m.vertex_group = '_livre'; m.vertex_group_factor = 10; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.remove(o.vertex_groups['_livre'])
print('MONTAR antes', {k: conta(s) for k, s in (('cabeca', ('Head', 'Jaw')), ('tronco', ('UpperTorso', 'LowerTorso')), ('braco', ('LeftUpperArm', 'LeftLowerArm', 'LeftHand')), ('perna', ('LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot')))})
simplifica(('Head', 'Jaw'), CABECA_META); simplifica(('UpperTorso', 'LowerTorso'), TRONCO_META)

# 2. peças novas, na metade esquerda
bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.active; uv = bm.loops.layers.uv['velha']; tn = bm.faces.layers.int['tinta']; uo = bm.loops.layers.uv.new('olho'); cor = bm.loops.layers.float_color.new('cor'); EXTRA = []
def gr(n):
    if n not in GN: GN.append(n); EXTRA.append(n)
    return GN.index(n)
cen = P[T].mean(1); cu = z['Kumo.uv'].mean(1); crgb = dif[(2047 - cu[:, 1] * 2047).astype(int).clip(0, 2047), (cu[:, 0] * 2047).astype(int).clip(0, 2047)]; pele = np.linalg.norm(cen - C, axis=1) > RAIO * 1.02
def cor_pele(p): d = np.linalg.norm(cen - p, axis=1) + 9 * ~pele; i = np.argsort(d)[:4]; return lin(crgb[i].mean(0))
def face(vs, cores=None, t=1, uvs=None):
    f = bm.faces.new(vs); f[tn] = t; f.smooth = True
    for i, l in enumerate(f.loops):
        if cores is not None: l[cor] = (*cores[i], 1)
        if uvs is not None: l[uo].uv = uvs[i]
    return f
for f in bm.faces:
    if f[tn] == 1:
        for l in f.loops: l[cor] = (*cor_pele(np.array([abs(l.vert.co.x), .12, l.vert.co.z + .04])), 1)
# pálpebras: a borda do olho ganha 4 anéis guardados atrás dela. Cada osso gira um tanto fixo em volta do olho, e cada ponto usa os dois ossos mais próximos do ângulo de que precisa.
e0 = next(e for e in bm.edges if e.is_boundary and e.verts[0].co.z > 1.2 and min(v.co.x for v in e.verts) > .02); L, e, v = [e0.verts[0]], e0, e0.verts[1]
while v != L[0]: L.append(v); e = next(x for x in v.link_edges if x.is_boundary and x != e); v = e.other_vert(v)
pr = np.array([v.co[:] for v in L]) - C; dr = pr / np.linalg.norm(pr, axis=1)[:, None]; fi = np.arctan2(dr @ CIMA, dr @ LADO)
if ((np.diff(np.unwrap(fi))).mean()) < 0: L, pr, dr, fi = L[::-1], pr[::-1], dr[::-1], fi[::-1]
N, NA = len(L), 4; u = np.arcsin(np.clip(dr @ LADO, -1, 1)); vt = np.arctan2(dr @ CIMA, dr @ EIXO)   # lado e altura do ponto, em ângulo
ie, id_ = np.argmin(u), np.argmax(u); cima = vt > np.interp(u, [u[ie], u[id_]], [vt[ie], vt[id_]])
def perfil(s): i = np.where(s)[0]; i = np.r_[i, ie, id_]; i = i[np.argsort(u[i])]; return lambda x: np.interp(x, u[i], vt[i])
alto, baixo = perfil(cima), perfil(~cima); fecha = lambda x: baixo(x) + .24 * (alto(x) - baixo(x)); DV = fecha(u) - vt; DV[[ie, id_]] = 0
FOLGA = rad(3.4) * np.sign(DV) * np.clip(np.abs(DV) / rad(8), 0, 1); DV = DV + FOLGA   # cada pálpebra passa um pouco da linha de encontro
BC, BB = [f * DV.min() for f in (.25, .5, .75, 1)], [f * DV.max() for f in (.5, 1)]; print('MONTAR palpebra gira (graus) cima', round(math.degrees(DV.min()), 1), 'baixo', round(math.degrees(DV.max()), 1))
def pesos_palp(v, ang):
    B, nome = (BC, 'LeftUpperLid') if ang < 0 else (BB, 'LeftLowerLid'); g = [0.] + list(B); k = next((i for i in range(1, len(g)) if abs(ang) <= abs(g[i]) + 1e-9), len(g) - 1); t = (ang - g[k - 1]) / (g[k] - g[k - 1])
    for n, w in ((('Head' if k == 1 else f'{nome}{k - 1}'), 1 - t), (f'{nome}{k}', t)):
        if w > .01: v[dl][gr(n)] = w
# borda da pele presa só na cabeça
for v in L: v[dl].clear(); v[dl][GN.index('Head')] = 1.
ant, ca = L, [cor_pele(C + RAIO * 1.1 * dire(rad(float(BORDA(f)[0]) + 5), f)) for f in fi]; suave = lambda c: [sum(np.array(c[(i + d) % N]) for d in range(-4, 5)) / 9 for i in range(N)]; RP = RAIO * np.where(np.abs(DV) < .05, 1.016, np.where(DV < 0, 1.021, 1.012))   # a de cima fecha por fora da de baixo
for k in range(1, NA + 1):
    nv = []; cn = []
    for i in range(N):
        a = rad(float(BORDA(fi[i])[0]) + .5 + .35 * k); v = bm.verts.new(C + RP[i] * dire(a, fi[i])); pesos_palp(v, DV[i] * k / NA) if abs(DV[i]) > .01 else v[dl].__setitem__(GN.index('Head'), 1.); nv.append(v); cn.append(cor_pele(C + RAIO * 1.1 * dire(rad(float(BORDA(fi[i])[0]) + 5 + 2.5 * k), fi[i])) * (.70 if k == NA else 1))
    cn = suave(cn)
    for i in range(N):   # UV própria: a pálpebra aberta, e não a dobra guardada
        j = (i + 1) % N; x0, x1 = i / N, (i + 1) / N; y0, y1 = (k - 1) / NA * .30, k / NA * .30; face((ant[i], ant[j], nv[j], nv[i]), (ca[i], ca[j], cn[j], cn[i]), 4, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
    ant, ca = nv, cn
# bolsa atrás do olho
fundo = lin(np.array([.20, .13, .08]))
for g_, rr in ((None, 1.02), (71, 1.03), (71, .72), (35, .50)):   # passa por fora da esfera e fecha atrás dela
    nv = [bm.verts.new(C + RAIO * rr * dire(rad(float(BORDA(f)[0]) + 9 if g_ is None else g_), f)) for f in fi]
    for v in nv: v[dl][GN.index('Head')] = 1.
    for i in range(N): j = (i + 1) % N; face((ant[i], ant[j], nv[j], nv[i]), [fundo] * 4)
    ant = nv
m = bm.verts.new(C + RAIO * .48 * EIXO); m[dl][GN.index('Head')] = 1.
for i in range(N): face((ant[i], ant[(i + 1) % N], m), [fundo] * 3)
# olho: calota de esfera com fundo, mapeada em disco
NS, ABRE, UVM = 18, rad(67), rad(70); RO = RAIO * .998; gE = gr('LeftEye'); uvd = lambda a, f: (.5 + .5 * a / UVM * math.cos(f), .5 + .5 * a / UVM * math.sin(f)); t0 = bm.verts.new(C + RO * EIXO); t0[dl][gE] = 1.; ant, ua = None, None
for k, a in enumerate((rad(14), rad(29), rad(47), ABRE)):
    fs = [2 * math.pi * i / NS for i in range(NS)]; nv = [bm.verts.new(C + RO * dire(a, f)) for f in fs]; un = [uvd(a, f) for f in fs]
    for v in nv: v[dl][gE] = 1.
    for i in range(NS):
        j = (i + 1) % NS
        face((t0, nv[i], nv[j]), t=2, uvs=((.5, .5), un[i], un[j])) if k == 0 else face((ant[i], nv[i], nv[j], ant[j]), t=2, uvs=(ua[i], un[i], un[j], ua[j]))
    ant, ua = nv, un
m = bm.verts.new(C + RO * .60 * EIXO); m[dl][gE] = 1.
for i in range(NS): face((ant[i], m, ant[(i + 1) % NS]), [fundo] * 3)
# língua e gengivas (metade esquerda; fecham no espelho)
gJ, gD = GN.index('Jaw'), gr('DynamicHead'); rosa, gengiva = lin(np.array([.80, .36, .40])), lin(np.array([.55, .22, .24]))
def barra(pts, secao, g, c):   # tubo que segue os pontos, do meio (x=0) até a ponta fechada
    ant = None
    for k, (p, s) in enumerate(pts):
        nv = [bm.verts.new((p[0] + (0 if k == 0 else a[0] * 0), p[1] + a[0] * s, p[2] + a[1] * s)) for a in secao]
        for v in nv: v[dl][g] = 1.
        if ant:
            for i in range(len(nv)): j = (i + 1) % len(nv); face((ant[i], ant[j], nv[j], nv[i]), [c] * 4)
        ant = nv
    m = bm.verts.new(Vector(pts[-1][0]) + Vector((.006, .004, 0))); m[dl][g] = 1.
    for i in range(len(ant)): face((ant[i], ant[(i + 1) % len(ant)], m), [c] * 3)
sec = [(math.cos(a) * .010, math.sin(a) * .008) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
barra([((0, -.468, 1.350), 1), ((.05, -.455, 1.343), 1), ((.09, -.425, 1.330), .9), ((.115, -.39, 1.318), .6)], sec, gD, gengiva)
barra([((0, -.452, 1.330), .7), ((.03, -.447, 1.328), .7), ((.055, -.435, 1.325), .6), ((.072, -.42, 1.322), .45)], sec, gJ, gengiva)
ys = [(-.425, .0, 0), (-.41, .030, .010), (-.36, .046, .013), (-.30, .042, .012), (-.25, .028, .009)]; ant = None; ponta = bm.verts.new((0, -.43, 1.318)); ponta[dl][gJ] = 1.   # língua: lâmina arredondada
for k, (y, l, h) in enumerate(ys[1:]):
    zc = 1.316 - .004 * k; nv = [bm.verts.new(x) for x in ((0, y, zc + h), (l * .75, y, zc + h * .8), (l, y, zc), (l * .75, y, zc - h * .8), (0, y, zc - h))]
    for v in nv: v[dl][gJ] = 1.
    for i in range(4): face((ponta, nv[i], nv[i + 1]), [rosa] * 3) if k == 0 else face((ant[i], nv[i], nv[i + 1], ant[i + 1]), [rosa] * 4)
    ant = nv
m = bm.verts.new((0, -.235, 1.302)); m[dl][gJ] = 1.
for i in range(4): face((ant[i], m, ant[i + 1]), [rosa] * 3)

# 3. espelho
meio = [v for v in bm.verts if abs(v.co.x) < 1e-5]; troca = {}
for i, n in enumerate(GN):
    if n.startswith('Left') and 'Right' + n[4:] not in GN: gr('Right' + n[4:])
troca = {i: GN.index(('Right' + n[4:]) if n.startswith('Left') else n) for i, n in enumerate(GN)}
r = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:]); nv = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]; nf = [x for x in r['geom'] if isinstance(x, bmesh.types.BMFace)]
for v in nv:
    v.co.x *= -1; w = dict(v[dl].items()); v[dl].clear()
    for g, a in w.items(): v[dl][troca[g]] = a
for f in nf:
    if f[tn] in (2, 4): f[tn] = 3 if f[tn] == 2 else 5
bmesh.ops.reverse_faces(bm, faces=nf); vm = r['vert_map']; bmesh.ops.weld_verts(bm, targetmap={vm[v]: v for v in meio}); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
# malha fechada: tira lascas do eixo, dobras e pontos colados
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(v.co.x) < 1e-6 for v in f.verts)], context='FACES')
for _ in range(20):
    ruim = next((e for e in bm.edges if len(e.link_faces) > 2), None)
    if not ruim: break
    bmesh.ops.delete(bm, geom=sorted(ruim.link_faces, key=lambda f: f.calc_area())[:2], context='FACES')
bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
ab = [e for e in bm.edges if e.is_boundary]; print('MONTAR arestas abertas antes de tampar', len(ab))
if ab: bmesh.ops.holes_fill(bm, edges=ab, sides=8)
for v in [v for v in bm.verts if not v.is_manifold and all(e.is_manifold for e in v.link_edges)]:
    fs = set(v.link_faces); q = [fs.pop()]
    while q:
        for e in q.pop().edges:
            if v in e.verts: q += [f for f in e.link_faces if f in fs]; fs -= set(e.link_faces)
    n = bm.verts.new(v.co, v)   # o segundo leque ganha um ponto só dele
    for f in list(fs):
        h = bm.faces.new([n if x == v else x for x in f.verts], f)
        for a, b in zip(h.loops, f.loops): a.copy_from(b)
        bm.faces.remove(f)
bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
print('MONTAR arestas ruins', sum(not e.is_manifold for e in bm.edges), 'pontos ruins', sum(not v.is_manifold for v in bm.verts))
# suaviza o lugar da cauda
ra = [v for v in bm.verts if abs(v.co.x) < .13 and v.co.y > .07 and .33 < v.co.z < .66]
for _ in range(14): bmesh.ops.smooth_vert(bm, verts=ra, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# pontos diferentes no mesmo lugar (lábio de cima e de baixo): separa por um fio, senão o jogo pode colar
juntos = {}
for v in bm.verts: juntos.setdefault(tuple(round(x, 5) for x in v.co), []).append(v)
juntos = [q for q in juntos.values() if len(q) > 1]
for q in juntos:
    q.sort(key=lambda v: v[dl].get(GN.index('Jaw'), 0))
    for i, v in enumerate(q): v.co.z -= .0012 * (i - (len(q) - 1) / 2)
print('MONTAR pontos separados', len(juntos), [[round(x, 3) for x in q[0].co] for q in juntos[:4]])

# 4. ossos: posições (Blender, metros). Lado direito = espelho.
LT = np.array([0, .0, .47]); ossos = {'Root': (None, LT), 'HumanoidRootNode': ('Root', LT), 'LowerTorso': ('HumanoidRootNode', LT), 'UpperTorso': ('LowerTorso', np.array([0, -.01, .60])), 'Head': ('UpperTorso', np.array([0, -.02, 1.06])), 'DynamicHead': ('Head', np.array([0, -.03, 1.30])),
    'LeftUpperArm': ('UpperTorso', J['upper_arm.L']), 'LeftLowerArm': ('LeftUpperArm', J['forearm.L']), 'LeftHand': ('LeftLowerArm', J['hand.L']), 'LeftUpperLeg': ('LowerTorso', np.array([.15, .012, .42])), 'LeftLowerLeg': ('LeftUpperLeg', J['shin.L']), 'LeftFoot': ('LeftLowerLeg', J['foot.L']),
    'Jaw': ('DynamicHead', np.array([0, -.25, 1.29])), 'Chin': ('Jaw', np.array([0, -.42, 1.255])), 'LeftEye': ('DynamicHead', C), 'LeftLipCorner': ('DynamicHead', np.array([.155, -.425, 1.315])), 'LeftUpperLip': ('DynamicHead', np.array([.06, -.52, 1.345])), 'LeftLowerLip': ('Jaw', np.array([.06, -.51, 1.325])), 'LeftCheek': ('DynamicHead', np.array([.27, -.30, 1.29])), 'LeftInnerBrow': ('DynamicHead', np.array([.10, -.33, 1.64])),
    **{f'LeftUpperLid{i}': ('DynamicHead', C) for i in (1, 2, 3, 4)}, **{f'LeftLowerLid{i}': ('DynamicHead', C) for i in (1, 2)}}
for n, (p, c) in list(ossos.items()):
    if n.startswith('Left'): ossos['Right' + n[4:]] = (('Right' + p[4:]) if p.startswith('Left') else p, c * [-1, 1, 1])
# pesos do rosto: cada osso puxa a pele perto dele, com queda suave
FACE = {'LipCorner': (.13, None), 'UpperLip': (.09, 0), 'LowerLip': (.09, 1), 'Cheek': (.16, 0), 'InnerBrow': (.13, 0)}
gH = GN.index('Head')
for v in bm.verts:
    w = dict(v[dl].items())
    if any(GN[g].endswith(('Eye', 'Lid1', 'Lid2', 'Lid3', 'Lid4')) for g in w) or v.co.z < 1.19: continue
    jaw = w.get(gJ, 0); p = np.array(v.co); d_olho = np.linalg.norm(np.abs(p) * [1, 0, 0] + p * [0, 1, 1] - C)
    if not v.link_faces or all(f[tn] for f in v.link_faces): continue
    add = {}
    for s in ('Left', 'Right'):
        for n, (r, m) in FACE.items():
            d = np.linalg.norm(p - ossos[s + n][1]) / r
            if d < 1: k = (1 - d * d) ** 2 * (1 if m is None else (1 - jaw) if m == 0 else jaw); add[gr(s + n)] = k
    d = np.linalg.norm(p - ossos['Chin'][1]) / .10
    if d < 1: add[gr('Chin')] = (1 - d * d) ** 2 * jaw
    t = sum(add.values())
    if t < .01: continue
    f = min(1, .92 / t); tot = t * f; v[dl].clear()
    for g, a in {**{g: a * (1 - tot) for g, a in w.items()}, **{g: a * f for g, a in add.items()}}.items(): v[dl][g] = v[dl].get(g, 0) + a
for v in bm.verts:   # até 4 ossos por ponto, somando 1
    w = sorted(v[dl].items(), key=lambda x: -x[1])[:4]; t = sum(a for _, a in w); v[dl].clear()
    for g, a in w:
        if a / t > .01: v[dl][g] = a / t
    t = sum(v[dl].values())
    for g in list(v[dl].keys()): v[dl][g] /= t
# escala e origem do Roblox: quadril na origem, em studs
for v in bm.verts: v.co = (v.co - Vector(LT)) * ESC
me = bpy.data.meshes.new('Body_Geo'); bm.to_mesh(me); corpo = bpy.data.objects.new('Body_Geo', me); bpy.context.collection.objects.link(corpo)
for n in GN: corpo.vertex_groups.new(name=n)
arm = bpy.data.armatures.new('Joints'); rig = bpy.data.objects.new('Joints', arm); bpy.context.collection.objects.link(rig); rig.rotation_euler.x = math.pi / 2; bpy.context.view_layer.update(); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for n, (p, c) in ossos.items():
    b = arm.edit_bones.new(n); h = (np.array(c) - LT) * ESC; h = Vector((h[0], h[2], -h[1])); b.head = h; b.tail = h + Vector((0, .01 if n in ('Root', 'HumanoidRootNode') else .35, 0)); b.roll = 0
    if p: b.parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); corpo.parent = rig; corpo.matrix_parent_inverse = rig.matrix_world.inverted(); corpo.modifiers.new('Armature', 'ARMATURE').object = rig
for n in ('metade',): bpy.data.objects.remove(bpy.data.objects[n])
np.savez(f'{OUT}/olho.npz', BC=BC, BB=BB, LADO=LADO, EIXO=EIXO, CIMA=CIMA, C=C, LT=LT, ESC=ESC, RAIO=RAIO, UVM=UVM)
me.calc_loop_triangles(); d = [max(v.groups, key=lambda g: g.weight).group for v in me.vertices]; print('MONTAR_OK', len(me.vertices), 'v', len(me.loop_triangles), 't; dimensões', [round(x, 2) for x in corpo.dimensions]); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/montado.blend')
