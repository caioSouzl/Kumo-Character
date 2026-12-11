"""Boca anatômica (opção C, aprovada pelo Caio em 11/12): EXPERIMENTO, fora do pipeline.

Trabalha numa cópia: abre o .blend oficial e salva o resultado no caminho dado depois de `--`.
A pele de fora não muda, exceto uma faixa de poucos cm em volta da fenda da frente.

O que o Kumo tem (medido, v4):
  - a fenda da boca é de sapo: corre da frente até as dobradiças da mandíbula, dos dois lados;
  - nos lados, acima da borda da mandíbula não há pele: só as peças dos olhos (anel, tampa, globo);
  - as tampas dos olhos descem até quase a linha da boca, então o céu da boca é baixo;
  - a cabeça é oca, e o interior antigo (Kumo_Boca) tinha um buraco entre céu e chão.

O que este script faz:
  1. apaga a costura solta da fenda e uma faixa em lente em volta dela, na frente;
  2. refaz os lábios como grades densas; a última fileira de cada grade vai até a borda real
     que sobrou (sem triângulos compridos nem frestas);
  3. deixa a borda da mandíbula nos lados como está (encaixa nas peças dos olhos);
  4. faz UMA bolsa fechada de dobradiça a dobradiça: presa nos lábios na frente e na borda da
     mandíbula nos lados; ela começa fina e vai "inflando" até encostar (com folga) na pele,
     nos olhos e na mandíbula; céu preso à cabeça, chão preso à mandíbula;
  5. esconde o interior antigo; acerta orientação, pesos, UV.
Uso: blender --background kumo_v8_movimento.blend --python boca_anatomica.py -- saida.blend
"""
import bpy, bmesh, sys, math, os
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

OUT = sys.argv[sys.argv.index('--') + 1]
DEBUG = os.environ.get('BOCA_DEBUG')
ob = bpy.data.objects['Kumo']; me = ob.data
gi = {g.name: g.index for g in ob.vertex_groups}
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
dl = bm.verts.layers.deform.active
uvl = bm.loops.layers.uv.active
shp = list(bm.verts.layers.shape.values())
jw = lambda v: v[dl].get(gi['jaw'], 0.0)
UPZ = Vector((0, 0, 1)); FRONT = Vector((0, 1, 0))

def mover(v, p):
    """Move um vértice que já existe, levando junto as chaves de forma (mantém as diferenças delas)."""
    d = p - v.co
    v.co = p.copy()
    for s in shp: v[s] = v[s] + d

# ---------- 1. costura solta (ilhas pequenas) e linha da boca zL(x)
comp = {}; cid = 0
for v in bm.verts:
    if v.index in comp: continue
    st = [v]; comp[v.index] = cid
    while st:
        a = st.pop()
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in comp: comp[b.index] = cid; st.append(b)
    cid += 1
sizes = {}
for c in comp.values(): sizes[c] = sizes.get(c, 0) + 1
main = max(sizes, key=sizes.get)
cost = [v for v in bm.verts if comp[v.index] != main]

def polyfit(xs, ys, deg):
    n = deg + 1
    A = [[sum(x ** (i + j) for x in xs) for j in range(n)] for i in range(n)]
    b = [sum(y * x ** i for x, y in zip(xs, ys)) for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i])); A[i], A[p] = A[p], A[i]; b[i], b[p] = b[p], b[i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            for c in range(i, n): A[r][c] -= f * A[i][c]
            b[r] -= f * b[i]
    c = [0] * n
    for i in reversed(range(n)): c[i] = (b[i] - sum(A[i][k] * c[k] for k in range(i + 1, n))) / A[i][i]
    return lambda x: sum(ci * x ** i for i, ci in enumerate(c))

cx = [v.co.x for v in cost]
zL = polyfit(cx, [v.co.z for v in cost], 3)
X0, X1 = min(cx) + 0.006, max(cx) - 0.006
# ---------- 2. superfície original, ainda com a costura (raios de frente não passam pela fenda)
bvh0 = BVHTree.FromBMesh(bm)
face_uv = {f.index: ([l.vert.co.copy() for l in f.loops], [l[uvl].uv.copy() for l in f.loops]) for f in bm.faces}
vco0 = [(v.co.copy(), jw(v), {k: w for k, w in v[dl].items()}) for v in bm.verts]
kd_up = kdtree.KDTree(len(vco0)); kd_lo = kdtree.KDTree(len(vco0))
cost_ix = {v.index for v in cost}
for i, (c, j, _) in enumerate(vco0):
    if i in cost_ix: continue   # a costura tem osso próprio (labio_costura): não herdar
    (kd_lo if j >= 0.5 else kd_up).insert(c, i)
kd_up.balance(); kd_lo.balance()

bmesh.ops.delete(bm, geom=cost, context='VERTS')
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
print('costura apagada', len(cost), 'X0 X1', round(X0, 3), round(X1, 3))

def ray(o, d, bvh=None):
    h = (bvh or bvh0).ray_cast(Vector(o), Vector(d).normalized(), 2.0)
    return h if h[0] is not None else None

def front_hit(x, z):
    # só vale a superfície da frente: se o raio passa por um furo e bate na nuca, procura acima/abaixo
    for dz in (0, 0.003, -0.003, 0.006, -0.006, 0.01, -0.01):
        h = ray((x, -1.5, z + dz), FRONT)
        if h and h[0].y < -0.4:
            p = h[0].copy(); p.z = z; return p
    return None

def surf(x, z):
    p = front_hit(x, z)
    return p if p is not None else Vector((x, -0.7, z))

# ---------- 3. apagar a faixa em lente em volta da fenda (na frente)
HU, HL = 0.016, 0.040   # em cima a faixa para antes das narinas
def kx(x):
    t = min(1.0, max(0.0, (x - X0) / (X1 - X0)))
    return math.sin(math.pi * t) ** 0.5
dele = set()
for v in bm.verts:
    x, y, z = v.co
    if not (X0 - 0.015 <= x <= X1 + 0.015) or y > -0.55: continue
    d = z - zL(x)
    if -HL * kx(x) < d < HU * kx(x): dele.add(v); continue
    if -0.08 < d < HU + 0.02:   # dobra antiga do lábio, atrás da superfície da frente
        h = front_hit(x, z)
        if h is not None and y > h.y + 0.008: dele.add(v)
borda_buraco = {u for v in dele for f in v.link_faces for u in f.verts if u not in dele}
bmesh.ops.delete(bm, geom=list(dele), context='VERTS')
bm.verts.ensure_lookup_table()
movidos = 0
for v in borda_buraco:   # borda que sobrou vai para a curva lisa da lente, quando está perto
    if not v.is_valid or not v.is_boundary: continue
    x = min(X1, max(X0, v.co.x))
    up = jw(v) < 0.5
    z = zL(x) + (HU if up else -HL) * kx(x)
    h = front_hit(x, z)
    if h is None or (h - v.co).length > (0.09 if not up else 0.03): continue
    mover(v, h); movidos += 1
print('faixa apagada', len(dele), 'borda alisada', movidos)

# ---------- 4. bordas do buraco
def bnext(v, ok):
    return [e.other_vert(v) for e in v.link_edges if e.is_boundary and ok(e.other_vert(v))]

def walk(start, ok, stop=None):
    """Anda pela borda a partir de start nas duas direções; devolve o caminho inteiro (esq -> dir)."""
    sides = []
    for first in bnext(start, ok)[:2]:
        path = [first]; prev = start
        while True:
            if stop and stop(prev, path[-1]): path.pop(); break
            nx = [b for b in bnext(path[-1], ok) if b is not prev and b is not start and b not in path]
            if not nx: break
            prev = path[-1]; path.append(nx[0])
        sides.append(path)
    while len(sides) < 2: sides.append([])
    a, b = sides
    full = list(reversed(a)) + [start] + b
    if full[0].co.x > full[-1].co.x: full.reverse()
    return full

XM = (X0 + X1) / 2
def nearest_boundary(p, ok):
    c = [v for v in bm.verts if v.is_boundary and ok(v)]
    return min(c, key=lambda v: (v.co - p).length)

# lábio de cima: só a borda da frente (para quando a borda vira para cima, subindo o focinho)
ok_up = lambda v: jw(v) < 0.5 and v.co.y < -0.5 and v.co.z - zL(min(X1, max(X0, v.co.x))) < 0.06
s_up = nearest_boundary(Vector((XM, -0.72, zL(XM) + HU)), ok_up)
hu = walk(s_up, ok_up, stop=lambda a, b: abs(b.co.x - a.co.x) < 0.25 * abs(b.co.z - a.co.z) and abs(b.co.x - XM) > 0.09)
# mandíbula: a borda inteira, de dobradiça a dobradiça
ok_lo = lambda v: jw(v) >= 0.4
s_lo = nearest_boundary(Vector((XM, -0.72, zL(XM) - HL)), ok_lo)
jaw_path = walk(s_lo, ok_lo)
def d_xz(v, x):   # distância no plano da frente, só para a borda da frente (y < -0.5)
    return math.hypot(v.co.x - x, v.co.z - zL(x)) + (1.0 if v.co.y > -0.5 else 0.0)
iL = min(range(len(jaw_path)), key=lambda i: d_xz(jaw_path[i], X0))
iR = min(range(len(jaw_path)), key=lambda i: d_xz(jaw_path[i], X1))
hl = jaw_path[iL:iR + 1]
side_L = list(reversed(jaw_path[:iL]))   # do canto para a dobradiça
side_R = jaw_path[iR + 1:]
print('borda de cima', len(hu), 'mandíbula', len(jaw_path), 'frente', len(hl), 'lados', len(side_L), len(side_R))
print('  dobradiças', tuple(round(c, 3) for c in jaw_path[0].co), tuple(round(c, 3) for c in jaw_path[-1].co))

# borda de cima: todos os vértices na curva lisa da lente (sem dentes de serra)
for v in hu:
    x = min(X1, max(X0, v.co.x))
    h = front_hit(x, zL(x) + HU * kx(x))
    if h is not None and (h - v.co).length < 0.06: mover(v, h)

# a borda da mandíbula nos lados NÃO é alisada: o serrilhado dela se encaixa no das peças
# dos olhos; alisar abria frestas e mostrava a tampa interna do olho (triângulos vermelhos)

def z_of(chain, x):
    """z da borda na posição x (interpolado ao longo da cadeia, ordenada por x)."""
    pts = sorted((v.co.x, v.co.z) for v in chain)
    if x <= pts[0][0]: return pts[0][1]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        if xa <= x <= xb: return za + (zb - za) * (x - xa) / max(1e-9, xb - xa)
    return pts[-1][1]

# ---------- 5. grades dos lábios: da linha de contato até a borda real
C = 26
F = [0.0, 0.14, 0.33, 0.6, 0.88]
ts = [i / C for i in range(C + 1)]
xs = [X0 + (X1 - X0) * t for t in ts]
edge = [surf(x, zL(x)) + Vector((0, 0.003, 0)) for x in xs]
new_verts = []
def nv(co, side, role):
    v = bm.verts.new(co); new_verts.append((v, side, role)); return v

up_rows, lo_rows = [], []
for r, f in enumerate(F):
    row = []
    for c, x in enumerate(xs):
        hgt = max(0.004, z_of(hu, x) - zL(x)) * kx(x)
        p = edge[c].copy() if r == 0 else surf(x, zL(x) + f * hgt)
        if r == 0: p.z += 0.0008
        elif r <= 2: p.y -= 0.0035 * (1 if r == 1 else 0.6) * kx(x)   # volume do lábio
        row.append(p)
    up_rows.append(row)
for r, f in enumerate(F):
    row = []
    for c, x in enumerate(xs):
        hgt = max(0.004, zL(x) - z_of(hl, x)) * kx(x)
        p = edge[c].copy() if r == 0 else surf(x, zL(x) - f * hgt)
        if r == 0: p.z -= 0.0008; p.y += 0.0015
        elif r <= 2: p.y -= 0.004 * (1 if r == 1 else 0.6) * kx(x)
        row.append(p)
    lo_rows.append(row)

V_up = [[nv(p, 'up', 'pele') for p in row] for row in up_rows]
V_lo = [[nv(p, 'lo', 'pele') for p in row] for row in lo_rows]

mat_names = [m.name for m in me.materials]
if 'Kumo_Boca_Interior' not in mat_names:
    me.materials.append(bpy.data.materials['Kumo_Boca_Interior'])
MI_BOCA = [m.name for m in me.materials].index('Kumo_Boca_Interior')

new_faces = []
PARTE = {}   # face -> 1 lábio, 2 bolsa, 3 costura com a pele
def face(vs, mat, parte):
    u = []
    for v in vs:
        if v not in u: u.append(v)
    if len(u) < 3: return None
    try:
        f = bm.faces.new(u)
    except ValueError:
        return None
    f.material_index = mat; f.smooth = True; new_faces.append(f); PARTE[f] = parte; return f

for c in range(C):
    for r in range(len(F) - 1):
        face((V_up[r][c], V_up[r][c + 1], V_up[r + 1][c + 1], V_up[r + 1][c]), 0, 1)
        face((V_lo[r + 1][c], V_lo[r + 1][c + 1], V_lo[r][c + 1], V_lo[r][c]), 0, 1)

def zipper(A, B, mat=0):
    """Triângulos entre duas polilinhas na mesma direção, pelo comprimento relativo."""
    def params(P):
        L = [0.0]
        for i in range(1, len(P)): L.append(L[-1] + (P[i].co - P[i - 1].co).length)
        return [l / (L[-1] or 1) for l in L]
    ua, ub = params(A), params(B)
    i = j = 0
    while i < len(A) - 1 or j < len(B) - 1:
        if j == len(B) - 1 or (i < len(A) - 1 and ua[i + 1] <= ub[j + 1]):
            tri = (A[i], A[i + 1], B[j]); i += 1
        else:
            tri = (A[i], B[j + 1], B[j]); j += 1
        face(tri, mat, 3)

# cantos: o lábio de baixo termina no canto da borda da mandíbula (vai com a mandíbula);
# o de cima termina num vértice próprio no mesmo lugar (fica com a cabeça). Ao abrir,
# os dois se separam e a bolsa preenche o meio, como na dobra da boca de um sapo.
corner, corner_up = {}, {}
for c, jv in ((0, hl[0]), (C, hl[-1])):
    co = jv.co.copy()
    lo = [V_lo[r][c] for r in range(len(F))]
    bmesh.ops.pointmerge(bm, verts=lo + [jv], merge_co=co)
    corner[c] = [v for v in lo + [jv] if v.is_valid][0]
    up = [V_up[r][c] for r in range(len(F))]
    bmesh.ops.pointmerge(bm, verts=up, merge_co=co + Vector((0, 0, 0.0015)))
    corner_up[c] = [v for v in up if v.is_valid][0]
for r in range(len(F)):
    V_lo[r][0] = corner[0]; V_lo[r][C] = corner[C]
    V_up[r][0] = corner_up[0]; V_up[r][C] = corner_up[C]
hl[0], hl[-1] = corner[0], corner[C]
side_L = [v for v in side_L if v.is_valid]; side_R = [v for v in side_R if v.is_valid]

up_out = [V_up[-1][c] for c in range(C + 1)]
lo_out = [V_lo[-1][c] for c in range(C + 1)]
zipper(up_out, [corner_up[0]] + [v for v in hu if v.is_valid] + [corner_up[C]])
zipper(lo_out, [v for v in hl if v.is_valid])

# ---------- 6. bolsa da boca, de dobradiça a dobradiça
CENTRO = Vector((0.08, -0.38, 0))
NP = 18
st_top, st_bot, st_kind = [], [], []
for v in reversed(side_L): st_top.append(None); st_bot.append(v); st_kind.append('L')
for c in range(C + 1): st_top.append(V_up[0][c]); st_bot.append(V_lo[0][c]); st_kind.append('F')
for v in side_R: st_top.append(None); st_bot.append(v); st_kind.append('R')
S = len(st_bot)
Bp = [v.co.copy() for v in st_bot]
# direção para dentro: horizontal, perpendicular à fenda, apontando para o centro da cabeça
G, N = [], []
for s in range(S):
    a, b = Bp[max(0, s - 1)], Bp[min(S - 1, s + 1)]
    g = b - a; g.z = 0
    g = g.normalized() if g.length > 1e-6 else Vector((1, 0, 0))
    n = Vector((-g.y, g.x, 0))
    if n.dot(CENTRO - Vector((Bp[s].x, Bp[s].y, 0))) < 0: n = -n
    G.append(g); N.append(n)
# profundidade máxima: funda na frente, afina até a dobradiça
arc = [0.0]
for s in range(1, S): arc.append(arc[-1] + (Bp[s] - Bp[s - 1]).length)
sF0 = st_kind.index('F'); sF1 = S - 1 - st_kind[::-1].index('F')
DMAX = []
for s in range(S):
    if st_kind[s] == 'F': DMAX.append(0.11); continue
    if st_kind[s] == 'L': u = (arc[sF0] - arc[s]) / max(1e-6, arc[sF0] - arc[0])
    else: u = (arc[s] - arc[sF1]) / max(1e-6, arc[-1] - arc[sF1])
    DMAX.append(0.11 * max(0.0, 1 - u) ** 0.8)
Tp = [st_top[s].co.copy() if st_top[s] else Bp[s] + UPZ * 0.004 + N[s] * 0.006 for s in range(S)]
M = [(Tp[s] + Bp[s]) / 2 for s in range(S)]

# obstáculos: pele (com os lábios novos), peças dos olhos
skin_obst = BVHTree.FromBMesh(bm)
dg = bpy.context.evaluated_depsgraph_get()
OBST = [skin_obst]
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(('KumoOlho_', 'KumoJogo_Palpebra')):
        e = o.evaluated_get(dg); m = e.to_mesh(); b = bmesh.new(); b.from_mesh(m); b.transform(e.matrix_world)
        OBST.append(BVHTree.FromBMesh(b)); b.free(); e.to_mesh_clear()
MARGEM = 0.006
def livre(p):
    for b in OBST:
        if b.find_nearest(p, MARGEM)[0] is not None: return False
    return True

def dentro(p):
    # atrás da pele original (que ainda tinha a costura fechando a fenda)
    hit, nrm, _, _ = bvh0.find_nearest(p)
    return hit is None or (p - hit).dot(nrm) < -0.002

VISTAS = [Vector(d).normalized() for d in ((0, -1, 0.05), (0.75, -0.65, 0.1), (-0.75, -0.65, 0.1),
                                          (0.15, -0.75, -0.55), (0, -0.7, 0.7))]
def oculto(p):
    # com a boca fechada, nenhuma vista de fora pode enxergar a bolsa (frestas entre a pele e os olhos)
    for d in VISTAS:
        o = p + d * 0.002
        if all(b.ray_cast(o, d, 2.0)[0] is None for b in OBST): return False
    return True

def ok(p, s, i):
    d = (p - M[s]).dot(N[s])
    if d < 0.003 or d > DMAX[s] + 1e-6: return False
    h = p.z - M[s].z
    if h > 0.07 or h < -0.10: return False
    if 2 <= i <= NP - 3 and not livre(p): return False
    if 1 <= i <= NP - 2 and not dentro(p): return False
    if 2 <= i <= NP - 3 and not oculto(p): return False
    return True

collapsed = [s for s in (0, S - 1) if st_kind[s] != 'F']
P = []
for s in range(S):
    col = []
    for i in range(NP):
        t = i / (NP - 1)
        if s in collapsed: col.append(Bp[s].copy()); continue
        a = min(0.02, DMAX[s] * 0.6); bz = 0.008 * min(1.0, DMAX[s] / 0.11)
        p = Tp[s].lerp(Bp[s], t) + N[s] * (a * math.sin(math.pi * t)) + UPZ * (bz * math.sin(2 * math.pi * t))
        col.append(p)
    P.append(col)

PASSO = 0.003
for it in range(90):
    for s in range(S):
        if s in collapsed: continue
        cen = sum(P[s], Vector()) / NP
        for i in range(1, NP - 1):
            r = P[s][i] - cen
            r -= G[s] * r.dot(G[s])
            dn = r.dot(N[s])
            if dn < 0: r -= N[s] * dn
            if r.length < 1e-6: continue
            c = P[s][i] + r.normalized() * PASSO
            if ok(c, s, i): P[s][i] = c
    for s in range(S):   # alisar (ao longo do perfil e entre estações)
        if s in collapsed: continue
        for i in range(1, NP - 1):
            nb = [P[s][i - 1], P[s][i + 1]]
            if 0 < s < S - 1: nb += [P[s - 1][i], P[s + 1][i]]
            avg = sum(nb, Vector()) / len(nb)
            c = P[s][i] + (avg - P[s][i]) * 0.5
            if ok(c, s, i): P[s][i] = c
# o que ainda aparece por fora é puxado para dentro, rumo ao fundo da estação
puxados = 0
for s in range(S):
    if s in collapsed: continue
    fundo = M[s] + N[s] * max(0.01, DMAX[s] * 0.6)
    for i in range(1, NP - 1):
        if i == 1 and st_kind[s] == 'F': continue
        k = 0
        while k < 40 and not oculto(P[s][i]):
            P[s][i] = P[s][i].lerp(fundo, 0.08); k += 1
        puxados += k > 0
print('bolsa: estações', S, 'perfil', NP, 'puxados para dentro', puxados)

# vértices e faces da bolsa
PV = []
for s in range(S):
    col = []
    for i in range(NP):
        if s in collapsed: col.append(st_bot[s]); continue
        if i == 0: col.append(st_top[s] or nv(Tp[s], 'teto', 0.0)); continue
        if i == NP - 1: col.append(st_bot[s]); continue
        t = i / (NP - 1)
        jmax = min(1.0, max(0.0, jw(st_bot[s]))) if st_kind[s] != 'F' else 1.0
        j = jmax * min(1.0, max(0.0, (t - 0.40) / 0.2))
        col.append(nv(P[s][i], 'cav', j))
    PV.append(col)
for s in range(S - 1):
    for i in range(NP - 1):
        face((PV[s][i], PV[s + 1][i], PV[s + 1][i + 1], PV[s][i + 1]), MI_BOCA, 2)

# ---------- 7. orientação: herdar o sentido da pele vizinha (busca em largura)
newf = set(f for f in new_faces if f.is_valid)
new_faces = list(newf)
def edge_dir(f, a, b):
    for l in f.loops:
        if l.vert is a and l.link_loop_next.vert is b: return 1
        if l.vert is b and l.link_loop_next.vert is a: return -1
    return 0
done = set(f for f in bm.faces if f not in newf)
queue = [f for f in new_faces if any(g in done for e in f.edges for g in e.link_faces)]
flipped = 0; known = set()
while queue:
    f = queue.pop(0)
    if f in known: continue
    okd = None
    for e in f.edges:
        for g in e.link_faces:
            if g is f or (g not in done and g not in known): continue
            a, b = e.verts
            okd = edge_dir(f, a, b) != edge_dir(g, a, b)
            break
        if okd is not None: break
    if okd is False:
        bmesh.ops.reverse_faces(bm, faces=[f]); flipped += 1
    known.add(f)
    for e in f.edges:
        for g in e.link_faces:
            if g in newf and g not in known: queue.append(g)
print('faces novas', len(new_faces), 'viradas', flipped, 'sem vizinho', len(newf - known))

# ---------- 8. pesos, chaves de forma, UV
cut = gi['outline_cut']; head = gi['head']; jaw = gi['jaw']
alive = [(v, sd, r) for v, sd, r in new_verts if v.is_valid]
for v, side, role in alive:
    dv = v[dl]
    for k in list(dv.keys()): del dv[k]
    if side in ('up', 'lo'):
        kd = kd_up if side == 'up' else kd_lo
        _, i, _ = kd.find(v.co)
        for k, w in vco0[i][2].items(): dv[k] = w
        dv[cut] = 1.0 if abs(v.co.z - zL(v.co.x)) < 0.015 else dv.get(cut, 0.0)
    else:
        # a bolsa segue a pele em volta: pesos do vizinho de cima e do de baixo, misturados por j
        j = float(role); mix = {}
        for kd, f in ((kd_up, 1.0 - j), (kd_lo, j)):
            if f <= 0: continue
            _, i, _ = kd.find(v.co)
            for k, w in vco0[i][2].items(): mix[k] = mix.get(k, 0.0) + w * f
        for k, w in mix.items(): dv[k] = w
        dv[cut] = 1.0
    for s_ in shp: v[s_] = v.co.copy()
for v in corner.values():
    v[dl][cut] = 1.0

lado = {v: sd for v, sd, _ in alive}
def uv_pt(v):
    p = v.co; sd = lado.get(v)
    if sd not in ('up', 'lo'): return p
    d = p.z - zL(p.x)   # cor de pele limpa, longe da linha pintada antiga (e abaixo das narinas)
    z = zL(p.x) + 0.012 + 0.3 * max(d, 0) if sd == 'up' else zL(p.x) - (0.045 + 0.4 * max(-d, 0))
    return surf(p.x, z)
def uv_face(f):
    # todos os cantos da face pelo mesmo triângulo original: não atravessa costura de UV
    Q = [uv_pt(l.vert) for l in f.loops]
    cen = sum(Q, Vector()) / len(Q)
    _, _, fi, _ = bvh0.find_nearest(cen)
    cos, uvs = face_uv[fi]
    no = (cos[1] - cos[0]).cross(cos[2] - cos[0]).normalized()
    for l, p in zip(f.loops, Q):
        q = p - no * no.dot(p - cos[0])
        w = poly_3d_calc(cos, q)
        l[uvl].uv = sum((uv * wi for uv, wi in zip(uvs, w)), Vector((0, 0)))
for f in new_faces:
    if f.is_valid: uv_face(f)


if DEBUG:
    import json
    json.dump({'P': [[list(p) for p in col] for col in P], 'kind': st_kind, 'B': [list(p) for p in Bp], 'T': [list(p) for p in Tp],
               'N': [list(n) for n in N], 'hu': [list(v.co) for v in hu if v.is_valid], 'jaw': [list(v.co) for v in jaw_path if v.is_valid]},
              open(DEBUG, 'w'))

bm.faces.index_update()
PARTE_IDX = {f.index: k for f, k in PARTE.items() if f.is_valid}
bm.to_mesh(me); bm.free(); me.update()
pa = me.attributes.new('parte', 'INT', 'FACE')
for i, k in PARTE_IDX.items(): pa.data[i].value = k

# ---------- 9. interior antigo sai (a bolsa nova cobre a fenda toda)
o = bpy.data.objects.get('Kumo_Boca')
if o: o.hide_render = True; o.hide_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
print('SALVO', OUT, 'verts', len(me.vertices), 'faces', len(me.polygons))
