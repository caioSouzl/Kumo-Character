"""v9: troca a cauda grudada do corpo inteiro por um tubo feito a partir da peça Rodin "cauda_enrolada".

  blender -b <entrada.blend> --python cauda_nova.py -- <perfil_enrolada.json> <perfil_esticada.json> <tail.npy> <saida.blend> <rel.json>

Por quê: no Kumo a7ccd1c3 as voltas da espiral saíram fundidas num disco; não há como esticar.
A peça separada tem as voltas soltas. Dela vêm a linha central e o raio ao longo do comprimento.

1. Remove os vértices da cauda antiga (tail.npy) e fecha o buraco nas costas.
2. Perfil da peça: trecho reto encurtado (RETO) para a espiral ficar atrás das pernas, como na cartilha.
   Escala ESC; plano da espiral = plano YZ (normal X), igual ao v8.
3. Tubo de anéis (12 lados) ao longo da linha, ponta fechada, base enterrada nas costas.
4. 26 ossos tail_* ao longo da linha; pesos do tubo por posição (2 ossos vizinhos); a base com o quadril.
5. Guarda os ângulos de cada osso para a forma da peça "esticada" (propriedade cauda_esticada_<i>).
"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index('--') + 1:]
PE, PS, TAILV, SAIDA, REL = a[:5]
ENC = json.load(open(a[5])) if len(a) > 5 else None   # encaixe na cauda original (encaixe_cauda.py)
RETO, LADOS, N = 0.35, 12, 26
# Mesma colocação da cauda gerada (cartilha): nasce nas costas, desce pela esquerda-atrás e a espiral fica
# ao lado da perna esquerda. Plano da espiral: vertical, girado PHI graus do eixo Y para a esquerda.
BASE = Vector((-0.04, 0.15, 0.52)); PHI = math.radians(40)
D = Vector((math.sin(PHI), math.cos(PHI), 0)); NP = D.cross(Vector((0, 0, 1))).normalized()
ALVO_C = Vector((0.40, 0.45, 0.42)); ALVO_DIAM = 0.38; AFINA = 0.8   # a peça é mais grossa que a cauda do corpo
rig = bpy.data.objects['Kumo_Rig']; corpo = bpy.data.objects['Kumo']

def perfil(p):
    d = json.load(open(p)); L = np.array(d['L']); R = np.array(d['R'])
    P2 = np.stack([L[:, 0], L[:, 2]], 1)                      # plano xz da peça
    seg = np.linalg.norm(P2[1:] - P2[:-1], axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    ang = np.arctan2(P2[1:, 1] - P2[:-1, 1], P2[1:, 0] - P2[:-1, 0]); ang = np.unwrap(ang)
    return s, ang, R
def reamostra(s, ang, R, ds):
    sm = (s[1:] + s[:-1]) / 2; t = np.arange(0, s[-1], ds)
    return t, np.interp(t, sm, ang), np.interp(t, s, R)

s, ang, R = perfil(PE)
# começo da espiral: onde o ângulo passa a subir de vez
ini_esp = s[np.argmax(ang > ang[:len(ang) // 3].mean() + 0.6)]
# encurta o trecho reto: s' = RETO*s antes da espiral
def novo_s(x): return np.where(x < ini_esp, x * RETO, ini_esp * RETO + (x - ini_esp))
s2 = novo_s(s); R[:4] = R[4]                                  # tira a aba da tampa da base
t, A, RR = reamostra(s2, ang, R, 0.04)
A = A - A[0]
pts = [np.zeros(2)]
for k in range(1, len(t)):
    d = t[k] - t[k - 1]; pts.append(pts[-1] + d * np.array([math.cos(A[k]), math.sin(A[k])]))
pts0 = np.array(pts); esp = t >= ini_esp * RETO
def coloca(esc, inc):
    p2 = pts0 * esc; c, sn = math.cos(inc), math.sin(inc)
    u = c * p2[:, 0] - sn * p2[:, 1]; v = sn * p2[:, 0] + c * p2[:, 1]
    return np.array(BASE)[None] + u[:, None] * np.array(D)[None] + v[:, None] * np.array([0, 0, 1.0])[None]
melhor = None
for esc in np.arange(0.35, 0.75, 0.01):
    for incg in range(-85, 5):
        W = coloca(esc, math.radians(incg)); e = W[esp]
        cen = e.mean(0); diam = np.ptp(e @ np.array(D)) ; zmin = (W[:, 2] - RR * esc).min()
        custo = np.linalg.norm((cen - np.array(ALVO_C)) * [1, 1, 1] - np.dot(cen - np.array(ALVO_C), np.array(NP)) * np.array(NP)) \
            + abs(diam - ALVO_DIAM) + 10 * max(0, 0.08 - zmin)
        if melhor is None or custo < melhor[0]: melhor = (custo, esc, incg)
_, ESC, incg = melhor; inc = math.radians(incg)
LIN = coloca(ESC, inc); RR = RR * ESC * AFINA; t = t * ESC
if ENC:   # mesma posição da cauda do corpo inteiro
    sys.path.insert(0, __file__.rsplit('/', 1)[0]); import perfil_cauda as pc
    t, p2, A, RR, _ = pc.linha2d(PE, ENC['reto'], 0.04)
    LIN, M = pc.coloca(p2, ENC); ESC = ENC['esc']; RR = RR * ESC * ENC['afina']; t = t * ESC; inc = 0.0
    NP = Vector((-M[:, 1]).tolist()) * (-1 if ENC.get('espelho') else 1)   # normal = u x v, como antes
TOT = float(t[-1])

# ---------------- 1. tira a cauda antiga e fecha o buraco
velha = set(np.load(TAILV).tolist())
bm = bmesh.new(); bm.from_mesh(corpo.data); lt = bm.faces.layers.int.new('tampa'); lb = bm.verts.layers.int.new('borda'); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in velha], context='VERTS')
# apaga pedacos soltos da cauda antiga (ilhas pequenas)
vistos = set(); soltos = []
for v in bm.verts:
    if v in vistos: continue
    pilha = [v]; comp = [v]; vistos.add(v)
    while pilha:
        x = pilha.pop()
        for e in x.link_edges:
            w = e.other_vert(x)
            if w not in vistos: vistos.add(w); pilha.append(w); comp.append(w)
    if len(comp) < 200: soltos += comp
if soltos: bmesh.ops.delete(bm, geom=soltos, context='VERTS')
print('SOLTOS_APAGADOS', len(soltos))
borda = [e for e in bm.edges if e.is_boundary]
vb0 = set(tuple(round(c, 6) for c in v.co) for e in borda for v in e.verts)   # borda por posição (a camada int é copiada nos pontos novos)
for e in borda:
    for v in e.verts: v[lb] = 1
r = bmesh.ops.holes_fill(bm, edges=borda, sides=0); tampa = set(r['faces'])
r = bmesh.ops.triangulate(bm, faces=list(tampa), quad_method='BEAUTY', ngon_method='BEAUTY'); tampa = set(r['faces'])
for f in tampa:
    if f.is_valid: f[lt] = 1
for _ in range(2):   # pontos novos dentro da tampa, para ela poder ficar curva
    ed = list(set(e for f in bm.faces if f[lt] for e in f.edges))
    bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, use_grid_fill=True)
tampa = set(f for f in bm.faces if f[lt]); vb = set(v for v in bm.verts if tuple(round(c, 6) for c in v.co) in vb0)
dentro = set(v for f in tampa for v in f.verts) - vb
for _ in range(60):   # alisa só o miolo da tampa (borda fixa)
    novo = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in dentro}
    for v, c in novo.items(): v.co = c
uvl = bm.loops.layers.uv.active
# UV da tampa: cada face copia a UV da face de pele mais próxima (projetada no plano dela), sem cruzar costura
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
pele = [f for f in bm.faces if f not in tampa]
bvh = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in pele]) if bm.verts.index_update() is None else None
for f in tampa:
    _, _, k, _ = bvh.find_nearest(f.calc_center_median())
    g = pele[k]; gl = list(g.loops)[:3]
    a_, b_, c_ = (l.vert.co for l in gl); ua, ub, uc = (l[uvl].uv.to_3d() for l in gl)
    nrm = g.normal
    for l in f.loops:
        q = l.vert.co - nrm * (l.vert.co - a_).dot(nrm)
        l[uvl].uv = barycentric_transform(q, a_, b_, c_, ua, ub, uc).to_2d()
NTAMPA = len(tampa)
bm.verts.index_update(); miolo = [v.index for v in dentro if v.is_valid]; print("MIOLO", len(miolo), len(dentro))
bm.to_mesh(corpo.data); bm.free()
# a tampa e a pele em volta seguem o quadril, não a coxa (senão vira uma aba no pulo)
from mathutils import kdtree
RT = 0.07; kdm = kdtree.KDTree(len(miolo))
for i in miolo: kdm.insert(corpo.data.vertices[i].co, i)
kdm.balance(); gid = {g.name: g.index for g in corpo.vertex_groups}; ghip = gid['hips']
fat = {}
for v in corpo.data.vertices:
    co, j, d = kdm.find(v.co)
    if d < RT: fat[v.index] = 1.0 if v.index in set(miolo) else 1 - d / RT
def pesos(v): return {g.group: g.weight for g in v.groups}
W = {}
for i, f in fat.items():
    w = pesos(corpo.data.vertices[i]); tot = sum(w.values()) or 1
    w = {k: x / tot * (1 - f) for k, x in w.items()}; w[ghip] = w.get(ghip, 0) + f; W[i] = w
viz = {i: [] for i in W}
for e in corpo.data.edges:
    a_, b_ = e.vertices
    if a_ in viz and b_ in viz: viz[a_].append(b_); viz[b_].append(a_)
for _ in range(6):   # alisa os pesos na região
    N2 = {}
    for i, w in W.items():
        acc = dict(w); n = 1
        for j in viz[i]:
            for k, x in W[j].items(): acc[k] = acc.get(k, 0) + x
            n += 1
        N2[i] = {k: x / n for k, x in acc.items()}
    W = N2
ivg = {g.index: g for g in corpo.vertex_groups}
for i, w in W.items():
    for g in list(corpo.data.vertices[i].groups): ivg[g.group].remove([i])
    tot = sum(w.values()) or 1
    for k, x in w.items():
        if x / tot > 0.01: ivg[k].add([i], x / tot, 'REPLACE')
print('PESOS_TAMPA', len(miolo), len(W))

# ---------------- 2/3. tubo
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
X = NP; aneis = []
tang = np.gradient(LIN, axis=0); tang /= np.linalg.norm(tang, axis=1)[:, None]
for k in range(len(LIN)):
    T = Vector(tang[k]); Nn = T.cross(X).normalized(); c = Vector(LIN[k]); r = float(RR[k])
    aneis.append([bm.verts.new(c + r * (math.cos(2 * math.pi * j / LADOS) * Nn + math.sin(2 * math.pi * j / LADOS) * X)) for j in range(LADOS)])
for k in range(len(aneis) - 1):
    for j in range(LADOS):
        f = bm.faces.new((aneis[k][j], aneis[k][(j + 1) % LADOS], aneis[k + 1][(j + 1) % LADOS], aneis[k + 1][j]))
        for l, (uu, vv) in zip(f.loops, [(j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1)]):
            l[uv].uv = (uu / LADOS, vv / (len(aneis) - 1))
ponta = bm.verts.new(Vector(LIN[-1]) + Vector(tang[-1]) * float(RR[-1]))
for j in range(LADOS): bm.faces.new((aneis[-1][j], aneis[-1][(j + 1) % LADOS], ponta))
fundo = bm.verts.new(Vector(LIN[0]) - Vector(tang[0]) * float(RR[0]) * 0.5)
for j in range(LADOS): bm.faces.new((aneis[0][(j + 1) % LADOS], aneis[0][j], fundo))   # tampa da base (fica dentro das costas)
bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('Kumo_Cauda'); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
cauda = bpy.data.objects.new('Kumo_Cauda', me); bpy.context.scene.collection.objects.link(cauda)
# material: camuflagem do Kumo (procedural, mesma paleta)
m = bpy.data.materials.new('Kumo_Cauda_Camuflagem'); m.use_nodes = True; nt = m.node_tree
bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.6
tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 15
vo.feature = 'F1'; cr = nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.interpolation = 'CONSTANT'
el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = (0.05, 0.28, 0.06, 1); el[1].position = 0.55; el[1].color = (0.13, 0.48, 0.10, 1)
e3 = el.new(0.85); e3.color = (0.42, 0.64, 0.12, 1)
nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); nt.links.new(vo.outputs['Color'], cr.inputs['Fac'])
sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(vo.outputs['Color'], sep.inputs['Color'])
nt.links.new(sep.outputs['Red'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
me.materials.append(m)

# ---------------- 4. ossos e pesos
r_ = (0.012 / 0.09) ** (1 / (N - 1)); comp = 0.09 * r_ ** np.arange(N); comp *= TOT / comp.sum()
cort = np.concatenate([[0], np.cumsum(comp)])
def em(x): return Vector([float(np.interp(x, t, LIN[:, i])) for i in range(3)])
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for i in range(N):
    b = eb[f'tail_{i + 1:02d}']; b.use_connect = False
    b.head = em(cort[i]); b.tail = em(cort[i + 1])
    y = (b.tail - b.head).normalized(); b.align_roll(X.cross(y))   # eixo X do osso = normal do plano da espiral
    b.use_connect = i > 0
bpy.ops.object.mode_set(mode='OBJECT')
cauda.parent = rig
mod = cauda.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
for i in range(N): cauda.vertex_groups.new(name=f'tail_{i + 1:02d}')
gh = cauda.vertex_groups.new(name='hips')
# a raiz da cauda copia os pesos do corpo vizinho (assim não descola do quadril/coxa nas poses)
RAIZ = 0.14
from mathutils import kdtree
kd = kdtree.KDTree(len(corpo.data.vertices))
for v in corpo.data.vertices: kd.insert(v.co, v.index)
kd.balance(); gnome = {g.index: g.name for g in corpo.vertex_groups}
def copia_corpo(vi, fator):
    co = cauda.data.vertices[vi].co
    soma = {}
    for c, j, d in kd.find_n(co, 6):
        pw = 1.0 / (d + 1e-3)
        for g in corpo.data.vertices[j].groups:
            nm = gnome[g.group]
            if nm.startswith('tail_'): continue
            soma[nm] = soma.get(nm, 0) + g.weight * pw
    tot = sum(soma.values()) or 1
    if not soma: soma = {'hips': 1.0}; tot = 1
    for nm, ww in soma.items():
        if ww / tot < 0.02: continue
        vg = cauda.vertex_groups.get(nm) or cauda.vertex_groups.new(name=nm)
        vg.add([vi], ww / tot * fator, 'REPLACE')
anel_s = list(t)
NA = len(aneis); idx_aneis = [[k * LADOS + j for j in range(LADOS)] for k in range(NA)] + [[NA * LADOS]]
for k, anel in enumerate(idx_aneis):
    sv = anel_s[min(k, len(anel_s) - 1)] if k < len(aneis) else TOT
    kk = min(int(np.searchsorted(cort, sv, side='right') - 1), N - 1); centro = (cort[kk] + cort[kk + 1]) / 2
    w = {kk: 1.0}
    if sv > centro and kk + 1 < N: u = (sv - centro) / comp[kk]; w = {kk: 1 - u * .5, kk + 1: u * .5}
    elif sv < centro and kk > 0: u = (centro - sv) / comp[kk]; w = {kk: 1 - u * .5, kk - 1: u * .5}
    f = min(1.0, sv / RAIZ); f = f * f * (3 - 2 * f)
    for vi in anel:
        for kk2, ww in w.items(): cauda.vertex_groups[f'tail_{kk2 + 1:02d}'].add([vi], ww * f, 'REPLACE')
        if f < 1: copia_corpo(vi, 1 - f)
copia_corpo(NA * LADOS + 1, 1.0)   # centro da tampa da base
# o corpo perde os grupos tail_* (não há mais cauda nele)
for vg in list(corpo.vertex_groups):
    if vg.name.startswith('tail_'): corpo.vertex_groups.remove(vg)

# ---------------- 5. alvo "esticada": ângulo relativo de cada osso para a curvatura da peça esticada
s_e, a_e, R_e = perfil(PS)
def curv_por_osso(s_, a_, escala_s):
    sm = (s_[1:] + s_[:-1]) / 2 * escala_s
    return [float(np.interp(cort[i + 1], sm, a_) - np.interp(cort[i], sm, a_)) for i in range(N)]
ce = curv_por_osso(s_e, a_e, TOT / s_e[-1])
cr_ = [float(np.interp(cort[i + 1], t, A) - np.interp(cort[i], t, A)) for i in range(N)]
for i in range(N):
    pb = rig.pose.bones[f'tail_{i + 1:02d}']
    pb['curva_enrolada'] = cr_[i]; pb['curva_esticada'] = ce[i]
# no máximo 4 ossos por vértice (Godot/Roblox), pesos somando 1
for ob in (corpo, cauda):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
rep = {'comprimento_m': round(TOT, 3), 'inclinacao_graus': round(math.degrees(inc), 1), 'aneis': len(aneis),
       'tubo_triangulos': sum(len(p.vertices) - 2 for p in me.polygons),
       'corpo_triangulos': sum(len(p.vertices) - 2 for p in corpo.data.polygons),
       'raio_base_ponta': [round(float(RR[0]), 3), round(float(RR[-1]), 3)],
       'escala': round(float(ESC), 2), 'faces_tampa': NTAMPA, 'menor_z': round(float((LIN[:, 2] - RR).min()), 3), 'maior_y': round(float((LIN[:, 1] + RR).max()), 3)}
rep['total_triangulos'] = rep['tubo_triangulos'] + rep['corpo_triangulos']
json.dump(rep, open(REL, 'w'), indent=1); print(rep)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
