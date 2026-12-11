"""Boca anatômica (opção C, aprovada pelo Caio em 11/12): EXPERIMENTO, fora do pipeline.

Trabalha numa cópia: abre o .blend oficial e salva o resultado no caminho dado depois de `--`.
A pele de fora não muda, exceto uma faixa de uns 4 cm em volta da boca, que é refeita:
  1. apaga a costura solta e a faixa de pele em volta da fenda;
  2. refaz lábio de cima e de baixo como grades densas, amostradas na superfície original;
  3. enrola cada lábio para dentro e puxa uma cavidade fechada (céu, fundo, chão), que para antes das peças do olho;
  4. costura a grade nova na pele que sobrou (faixa de triângulos) e acerta UV, pesos e normais.
Uso: blender --background kumo_v8_movimento.blend --python boca_anatomica.py -- saida.blend
"""
import bpy, bmesh, sys, math
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

OUT = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects['Kumo']; me = ob.data
gi = {g.name: g.index for g in ob.vertex_groups}
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
dl = bm.verts.layers.deform.active
uvl = bm.loops.layers.uv.active
shp = list(bm.verts.layers.shape.values())
jw = lambda v: v[dl].get(gi['jaw'], 0.0)

# ---------- superfície original (antes de mexer), para amostrar posição e UV
bvh0 = BVHTree.FromBMesh(bm)
face_uv = {f.index: ([l.vert.co.copy() for l in f.loops], [l[uvl].uv.copy() for l in f.loops]) for f in bm.faces}
vco0 = [(v.co.copy(), jw(v), {k: w for k, w in v[dl].items()}) for v in bm.verts]
kd_up = kdtree.KDTree(len(vco0)); kd_lo = kdtree.KDTree(len(vco0))
for i, (c, j, _) in enumerate(vco0):
    (kd_lo if j >= 0.5 else kd_up).insert(c, i)
kd_up.balance(); kd_lo.balance()

def ray(o, d, bvh=None):
    h = (bvh or bvh0).ray_cast(Vector(o), Vector(d).normalized(), 2.0)
    return h if h[0] is not None else None

def uv_at(p):
    loc, nrm, fi, _ = bvh0.find_nearest(p)
    cos, uvs = face_uv[fi]
    w = poly_3d_calc(cos, loc)
    return sum((uv * wi for uv, wi in zip(uvs, w)), Vector((0, 0)))

# ---------- ilhas: a costura são as ilhas pequenas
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

# ---------- linha da boca L(x): cúbica em z e y pelos pontos da costura
def polyfit(xs, ys, deg):
    n = deg + 1
    A = [[sum(x ** (i + j) for x in xs) for j in range(n)] for i in range(n)]
    b = [sum(y * x ** i for x, y in zip(xs, ys)) for i in range(n)]
    for i in range(n):  # Gauss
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
FRONT = Vector((0, 1, 0))  # raios de frente entram em +y

def front_hit(x, z):
    h = ray((x, -1.5, z), FRONT)
    return h[0] if h else None

# ---------- apagar costura e faixa em volta da fenda (formato de lente: some nos cantos)
HU, HL = 0.016, 0.040   # em cima a faixa para antes das narinas
def kx(x):
    t = min(1.0, max(0.0, (x - X0) / (X1 - X0)))
    return math.sin(math.pi * t) ** 0.5
dele = set(cost)
for v in bm.verts:
    if comp[v.index] != main: continue
    x, y, z = v.co
    if not (X0 - 0.015 <= x <= X1 + 0.015) or y > -0.55: continue
    d = z - zL(x)
    if -HL * kx(x) < d < HU * kx(x): dele.add(v); continue
    # dobra antiga do lábio (pele virada para dentro, atrás da superfície da frente)
    if -0.08 < d < HU + 0.02:
        h = front_hit(x, z)
        if h is not None and y > h.y + 0.008: dele.add(v)
borda_buraco = {u for v in dele for f in v.link_faces for u in f.verts if u not in dele}
bmesh.ops.delete(bm, geom=list(dele), context='VERTS')
bm.verts.ensure_lookup_table()
print('apagados', len(dele))
# a borda que sobrou é serrilhada: cada vértice dela vai para a curva lisa da lente
movidos = 0
for v in borda_buraco:
    if not v.is_valid or not v.is_boundary: continue
    x = min(X1, max(X0, v.co.x))
    up = jw(v) < 0.5
    z = zL(x) + (HU if up else -HL) * kx(x)
    h = front_hit(x, z)
    if h is None or (h - v.co).length > (0.09 if not up else 0.03): continue   # em cima, perto do nariz, mexe pouco
    v.co = h
    for sl in shp: v[sl] = h.copy()
    movidos += 1
print('borda alisada', movidos)

# ---------- bordas laterais da mandíbula (a boca do Kumo abre até a dobradiça, por baixo dos anéis dos olhos)
CENTRO = Vector((0.08, -0.38, 0))
def jaw_side_chain(sign):
    xc = X0 if sign < 0 else X1
    corner = Vector((xc, 0, zL(xc))); corner.y = surf_y = (front_hit(xc, zL(xc)) or Vector((xc, -0.68, 0))).y
    cand = [v for v in bm.verts if v.is_boundary and jw(v) >= 0.5 and v.co.y < -0.1 and (v.co.x - xc) * sign >= -0.01]
    start = min(cand, key=lambda v: (v.co - corner).length)
    path = [start]; seen = {start}; L = 0.0
    while L < 0.6:
        a = path[-1]
        nxt = [e.other_vert(a) for e in a.link_edges if e.is_boundary and e.other_vert(a) not in seen and jw(e.other_vert(a)) >= 0.4]
        nxt = [q for q in nxt if q.co.y >= a.co.y - 0.012 and (q.co.x - xc) * sign >= -0.02]   # só para trás e para fora
        if not nxt: break
        b = max(nxt, key=lambda q: q.co.y)
        L += (b.co - a.co).length; path.append(b); seen.add(b)
    return path
chain_L, chain_R = jaw_side_chain(-1), jaw_side_chain(1)
print('borda lateral da mandíbula: esq', len(chain_L), 'dir', len(chain_R),
      tuple(round(c, 3) for c in chain_L[-1].co), tuple(round(c, 3) for c in chain_R[-1].co))

def resample(path, step):
    pts = [v.co.copy() for v in path]; out = []; acc = step * 0.8
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length
        while acc <= seg:
            out.append(a.lerp(b, acc / seg)); acc += step
        acc -= seg
    return out

def inward(prev, nxt):
    t = (nxt - prev); t.z = 0; t.normalize()
    n = Vector((-t.y, t.x, 0))
    c = (prev + nxt) / 2; to_c = CENTRO - Vector((c.x, c.y, 0))
    return n if n.dot(to_c) > 0 else -n
bvh_skin = BVHTree.FromBMesh(bm)   # pele que sobrou: limite para céu e chão da cavidade

# ---------- grade dos lábios
C = 26
F = [0.0, 0.14, 0.33, 0.6, 0.9]       # fração da altura da lente em cada anel do lábio
ts = [i / C for i in range(C + 1)]
xs = [X0 + (X1 - X0) * t for t in ts]
k_open = [kx(x) for x in xs]

def surf(x, z):
    p = front_hit(x, z)
    if p is None:
        p = Vector((x, -0.7, z))
    return p

# linha de contato (lábios fechados): ponto da frente na linha, levemente recuado
edge = [surf(x, zL(x)) + Vector((0, 0.003, 0)) for x in xs]
new_verts = []
def nv(co, side, role):
    v = bm.verts.new(co); new_verts.append((v, side, role)); return v

up_rows, lo_rows = [], []
for r, f in enumerate(F):
    row = []
    for c, x in enumerate(xs):
        p = edge[c].copy() if r == 0 else surf(x, zL(x) + f * HU * k_open[c])
        if r == 0: p.z += 0.0008
        elif r <= 2: p.y -= 0.0035 * (1 if r == 1 else 0.6) * k_open[c]   # volume do lábio
        row.append(p)
    up_rows.append(row)
for r, f in enumerate(F):
    row = []
    for c, x in enumerate(xs):
        p = edge[c].copy() if r == 0 else surf(x, zL(x) - f * HL * k_open[c])
        if r == 0: p.z -= 0.0008; p.y += 0.0015
        elif r <= 2: p.y -= 0.004 * (1 if r == 1 else 0.6) * k_open[c]
        row.append(p)
    lo_rows.append(row)
S_UP = S_LO = F

# ---------- cavidade: perfil por coluna, de dentro do lábio de cima até dentro do de baixo
eye_objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('KumoOlho_', 'KumoJogo_Palpebra'))]
dg = bpy.context.evaluated_depsgraph_get()
eye_bvh = []
for o in eye_objs:
    e = o.evaluated_get(dg); m = e.to_mesh(); b = bmesh.new(); b.from_mesh(m); b.transform(e.matrix_world)
    eye_bvh.append(BVHTree.FromBMesh(b)); b.free(); e.to_mesh_clear()

def depth_free(x, y, z):
    best = 0.20
    for dz in (-0.03, 0.0, 0.03):
        for b in eye_bvh:
            h = b.ray_cast(Vector((x, y, z + dz)), FRONT, 0.3)
            if h[0] is not None: best = min(best, h[3])
    return best

def catmull(pts, n):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    seg = len(pts) - 1
    for i in range(n):
        u = i / (n - 1) * seg; k = min(int(u), seg - 1); t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out

NP = 18
import os as _os
ROLO = int(_os.environ.get('BOCA_ROLO', '0'))   # 0 = cavidade fechada própria
def depth_dir(E, n, cap=0.20):
    best = cap
    for dz in (-0.03, 0.0, 0.03):
        for b in eye_bvh:
            h = b.ray_cast(E + Vector((0, 0, dz)), n, 0.4)
            if h[0] is not None: best = min(best, h[3])
    return best

UPZ = Vector((0, 0, 1))
def grid_bvh(rows):
    V = [p for r in rows for p in r]; W = len(rows[0]); P = []
    for r in range(len(rows) - 1):
        for c in range(W - 1):
            P.append((r * W + c, r * W + c + 1, (r + 1) * W + c + 1, (r + 1) * W + c))
    return BVHTree.FromPolygons(V, P)
lip_bvh = [grid_bvh(up_rows), grid_bvh(lo_rows)]
def profile(A, B, n, k, D, hr, hf):
    """Perfil da bolsa: de A (lábio de cima ou borda do céu) até B (lábio de baixo ou borda da mandíbula)."""
    E = (A + B) / 2; Z = E.z
    ctrl = [A + n * (0.010 * k + 0.002), E + n * (0.025 * k) + UPZ * (A.z - Z + hr * 0.8),
            E + n * (0.55 * D) + UPZ * hr, E + n * (0.92 * D) + UPZ * (hr * 0.6),
            E + n * D - UPZ * (hf * 0.3), E + n * (0.85 * D) - UPZ * (hf * 0.85),
            E + n * (0.45 * D) - UPZ * (hf * 0.8), E + n * (0.035 * k) - UPZ * (Z - B.z + hf * 0.2),
            B + n * (0.010 * k + 0.002)]
    pts = catmull(ctrl, NP)
    for p in pts:   # céu abaixo da pele e dos olhos, chão acima da mandíbula
        if p.z > Z:
            lim = []
            h = ray((p.x, p.y, Z), (0, 0, 1), bvh_skin)
            if h: lim.append(h[0].z - 0.012)
            for b in eye_bvh + lip_bvh[:1]:
                h = b.ray_cast(Vector((p.x, p.y, Z)), UPZ, 0.3)
                if h[0] is not None: lim.append(h[0].z - 0.010)
            if lim and p.z > min(lim): p.z = max(Z + 0.002, min(lim))
        else:
            lim = []
            h = ray((p.x, p.y, Z), (0, 0, -1), bvh_skin)
            if h: lim.append(h[0].z + 0.012)
            h = lip_bvh[1].ray_cast(Vector((p.x, p.y, Z)), -UPZ, 0.3)
            if h[0] is not None: lim.append(h[0].z + 0.010)
            if lim and p.z < max(lim): p.z = min(Z - 0.002, max(lim))
    return pts

# direção de profundidade nos cantos = a mesma do primeiro trecho lateral
SL = resample(chain_L, 0.025); SR = resample(chain_R, 0.025)
nL = inward(SL[0], SL[1]) if len(SL) > 1 else Vector((0, 1, 0))
nR = inward(SR[0], SR[1]) if len(SR) > 1 else Vector((0, 1, 0))
cav = []      # por coluna: lista de pontos (Vector) do perfil, cima -> baixo
cav_jaw = []  # peso de mandíbula por ponto
for c, x in enumerate(xs):
    E = edge[c]; k = max(k_open[c], 0.5); t = ts[c]
    w = max(0.0, 1 - min(t, 1 - t) / 0.18)
    n = Vector((0, 1, 0)).lerp(nL if t < 0.5 else nR, w).normalized()
    D = max(0.05, depth_dir(E, n) - 0.03) * (0.25 + 0.75 * k)
    cav.append(profile(E + Vector((0, 0, 0.002)), E - Vector((0, 0, 0.003)), n, k, D, 0.028 * k, 0.085 * k))
# alisar entre colunas: os limites (pele, olhos) deixavam o céu em degraus
for _ in range(3):
    novo = [[p.copy() for p in col] for col in cav]
    for c in range(1, C):
        for i in range(1, NP - 1):
            novo[c][i] = (cav[c - 1][i] + cav[c][i] * 2 + cav[c + 1][i]) / 4
    cav = novo
# peso pela posição no perfil: céu na cabeça, chão na mandíbula, fundo em transição
cav_jaw = [[min(1.0, max(0.0, (i / (NP - 1) - 0.42) / 0.2)) for i in range(NP)] for _ in cav]

# ---------- criar vértices
V_up = [[nv(p, 'up', 'pele') for p in row] for row in up_rows]
V_lo = [[nv(p, 'lo', 'pele') for p in row] for row in lo_rows]
V_cav = []
for c in range(C + 1):
    col = []
    for i, p in enumerate(cav[c]):
        col.append(nv(p, 'cav', cav_jaw[c][i]))
    V_cav.append(col)

mat_names = [m.name for m in me.materials]
if 'Kumo_Boca_Interior' not in mat_names:
    me.materials.append(bpy.data.materials['Kumo_Boca_Interior'])
MI_BOCA = [m.name for m in me.materials].index('Kumo_Boca_Interior')
if 'Kumo_Boca_Fundo' not in [m.name for m in me.materials]:
    me.materials.append(bpy.data.materials['Kumo_Boca_Fundo'])
MI_FUNDO = [m.name for m in me.materials].index('Kumo_Boca_Fundo')

new_faces = []
def quad(a, b, c_, d, mat=0):
    try:
        f = bm.faces.new((a, b, c_, d))
    except ValueError:
        return None
    f.material_index = mat; f.smooth = True; new_faces.append(f); return f

# pele de cima: linhas r -> r+1 (subindo); de baixo: idem descendo
for c in range(C):
    for r in range(len(S_UP) - 1):
        quad(V_up[r][c], V_up[r][c + 1], V_up[r + 1][c + 1], V_up[r + 1][c])
    for r in range(len(S_LO) - 1):
        quad(V_lo[r + 1][c], V_lo[r + 1][c + 1], V_lo[r][c + 1], V_lo[r][c])
    # borda do lábio de cima -> primeiro ponto da cavidade (dentro); último -> borda de baixo
    quad(V_cav[c][0], V_cav[c + 1][0], V_up[0][c + 1], V_up[0][c], MI_BOCA)
    for i in range(NP - 1):
        if ROLO and ROLO <= i < NP - 1 - ROLO: continue   # só o rolo do lábio; o fundo fica com a bolsa larga
        quad(V_cav[c][i + 1], V_cav[c + 1][i + 1], V_cav[c + 1][i], V_cav[c][i], MI_BOCA)
    quad(V_lo[0][c], V_lo[0][c + 1], V_cav[c + 1][NP - 1], V_cav[c][NP - 1], MI_BOCA)

# cantos: fundir a coluna da cavidade e as bordas dos lábios num ponto só
for c in (0, C):
    corner = (V_up[0][c].co + V_lo[0][c].co) / 2
    grp = [V_up[r][c] for r in range(len(F))] + [V_lo[r][c] for r in range(len(F))]
    for v in grp: v.co = corner.copy()
    bmesh.ops.pointmerge(bm, verts=grp, merge_co=corner)
bm.verts.ensure_lookup_table()
new_faces = [f for f in new_faces if f.is_valid]
alive = [(v, s, r) for v, s, r in new_verts if v.is_valid]

# ---------- costurar a grade na pele que sobrou (faixa de triângulos)
newset = {v for v, _, _ in alive}
def hole_chain(side):
    zs = 1 if side == 'up' else -1
    cand = []
    for v in bm.verts:
        if v in newset or not v.is_boundary or v not in borda_buraco: continue
        x, y, z = v.co
        if y > -0.5 or not (X0 - 0.06 <= x <= X1 + 0.06): continue
        d = z - zL(x)
        if side == 'up' and jw(v) >= 0.5: continue
        if side == 'lo' and jw(v) < 0.5: continue
        cand.append(v)
    cs = set(cand)
    adj = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) in cs] for v in cand}
    # maior componente, percorrida a partir de uma ponta
    seen = set(); best = []
    for v in cand:
        if v in seen: continue
        comp_ = []; st = [v]; seen.add(v)
        while st:
            a = st.pop(); comp_.append(a)
            for b in adj[a]:
                if b not in seen: seen.add(b); st.append(b)
        if len(comp_) > len(best): best = comp_
    ends = [v for v in best if len(adj[v]) <= 1] or [min(best, key=lambda q: q.co.x)]
    start = min(ends, key=lambda q: q.co.x)
    path = [start]; prev = None
    while True:
        nxt = [b for b in adj[path[-1]] if b is not prev and b not in path]
        if not nxt: break
        prev = path[-1]; path.append(nxt[0])
    if path[0].co.x > path[-1].co.x: path.reverse()
    return path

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
        if len(set(tri)) == 3:
            try:
                f = bm.faces.new(tri); f.material_index = mat; f.smooth = True; new_faces.append(f)
            except ValueError:
                pass

up_out = [V_up[0][0]] + V_up[-1][1:C] + [V_up[0][C]]
lo_out = [V_lo[0][0]] + V_lo[-1][1:C] + [V_lo[0][C]]
up_out = [v for v in up_out if v.is_valid]; lo_out = [v for v in lo_out if v.is_valid]
hu, hl = hole_chain('up'), hole_chain('lo')
print('bordas do buraco: cima', len(hu), 'baixo', len(hl))
if _os.environ.get('DEBUG_CAV'):
    import json
    json.dump({'up_out':[list(v.co) for v in up_out],'lo_out':[list(v.co) for v in lo_out],'hu':[list(v.co) for v in hu],'hl':[list(v.co) for v in hl],
               'bnd':[[list(e.verts[0].co),list(e.verts[1].co)] for e in bm.edges if e.is_boundary and e.verts[0].co.y<-0.45 and 1.0<e.verts[0].co.z<1.4]},open(_os.environ['DEBUG_CAV']+'.z.json','w'))
def aparar(A, B):
    # a grade só costura onde há pele do lado de fora; além disso a borda dá para o buraco do olho
    lo_x, hi_x = B[0].co.x - 0.012, B[-1].co.x + 0.012
    return [v for v in A if lo_x <= v.co.x <= hi_x]
APARAR = _os.environ.get('BOCA_APARAR', '1') == '1'
zipper(aparar(up_out, hu) if APARAR else up_out, hu); zipper(aparar(lo_out, hl) if APARAR else lo_out, hl)

# ---------- bolsas laterais: continuam a cavidade da frente até a dobradiça
side_new = []
def side_pocket(col0, chain, S):
    cols = [col0]; n_st = len(S); Bs = []
    for i, J in enumerate(S):
        prev = S[max(0, i - 1)]; nxt = S[min(n_st - 1, i + 1)]
        n = inward(prev, nxt) if (nxt - prev).length > 1e-6 else Vector((0, 1, 0))
        f = 1 - i / max(1, n_st - 1)
        k = 0.18 + 0.32 * f ** 0.7
        A = J + UPZ * 0.014 + n * 0.004; B = J + n * 0.003
        D = max(0.04, depth_dir((A + B) / 2, n, 0.14) - 0.025) * (0.3 + 0.7 * k / 0.5)
        pts = profile(A, B, n, k, D, 0.028 * k / 0.5 * 0.7, 0.06 * k / 0.5)
        col = [nv(p, 'cav', min(1.0, max(0.0, (j / (NP - 1) - 0.42) / 0.2))) for j, p in enumerate(pts)]
        cols.append(col); Bs.append(col[-1])
    for a, b in zip(cols, cols[1:]):
        for j in range(NP - 1):
            f = quad(a[j], b[j], b[j + 1], a[j + 1], MI_BOCA)
            if f: side_new.append(f)
    # tampa no fim (dobradiça)
    last = cols[-1]; cen = sum((v.co for v in last), Vector()) / len(last)
    cv = nv(cen, 'cav', 0.5)
    for j in range(NP - 1):
        try:
            f = bm.faces.new((last[j], last[j + 1], cv)); f.material_index = MI_BOCA; f.smooth = True; new_faces.append(f)
        except ValueError: pass
    # chão preso na borda da mandíbula
    zipper(Bs, [v for v in chain if v.is_valid], MI_BOCA)
LADOS = _os.environ.get('BOCA_LADOS', 'tampa')   # 'bolsa' = bolsas novas; 'folha' = folha antiga aparada
if LADOS == 'bolsa':
    if len(SL) > 1: side_pocket(V_cav[0], chain_L, SL)
    if len(SR) > 1: side_pocket(V_cav[C], chain_R, SR)
if LADOS == 'tampa':
    # fecha as duas pontas da cavidade com um leque preso ao canto da boca (sem interior antigo)
    for c in (0, C):
        ap = V_up[0][c] if V_up[0][c].is_valid else V_lo[0][c]
        col = [v for v in V_cav[c] if v.is_valid]
        for a, b in zip(col, col[1:]):
            try:
                f = bm.faces.new((ap, a, b)); f.material_index = MI_BOCA; f.smooth = True; new_faces.append(f)
            except ValueError: pass
alive = [(v, sd, r) for v, sd, r in new_verts if v.is_valid]
print('bolsas laterais: faces', len(side_new))

# ---------- orientação: herdar o sentido da pele vizinha (busca em largura)
newf = set(new_faces)
def edge_dir(f, a, b):
    for l in f.loops:
        if l.vert is a and l.link_loop_next.vert is b: return 1
        if l.vert is b and l.link_loop_next.vert is a: return -1
    return 0
done = set(f for f in bm.faces if f not in newf)
front = [f for f in new_faces if any(g in done for e in f.edges for g in e.link_faces)]
queue = list(front); flipped = 0
known = set()
while queue:
    f = queue.pop(0)
    if f in known: continue
    ok = None
    for e in f.edges:
        for g in e.link_faces:
            if g is f or (g not in done and g not in known): continue
            a, b = e.verts
            ok = edge_dir(f, a, b) != edge_dir(g, a, b)
            break
        if ok is not None: break
    if ok is False:
        bmesh.ops.reverse_faces(bm, faces=[f]); flipped += 1
    known.add(f)
    for e in f.edges:
        for g in e.link_faces:
            if g in newf and g not in known: queue.append(g)
print('faces novas', len(new_faces), 'viradas', flipped, 'sem vizinho', len(newf - known))

# ---------- pesos, chaves de forma, UV
cut, esp, shell = gi['outline_cut'], gi['outline_espessura'], gi['outline_shell']
head = gi['head']; jaw = gi['jaw']
for v, side, role in alive:
    if not v.is_valid: continue
    dv = v[dl]
    for k in list(dv.keys()): del dv[k]
    if side in ('up', 'lo'):
        kd = kd_up if side == 'up' else kd_lo
        _, i, _ = kd.find(v.co)
        for k, w in vco0[i][2].items(): dv[k] = w
        dist = abs(v.co.z - zL(v.co.x))
        dv[cut] = 1.0 if dist < 0.015 else dv.get(cut, 0.0)
    else:
        j = float(role)
        dv[head] = 1.0 - j; dv[jaw] = j; dv[cut] = 1.0
    for s in shp: v[s] = v.co.copy()
# cantos: metade/metade
for c in (0, C):
    v = V_up[0][c] if V_up[0][c].is_valid else V_lo[0][c]
    if v.is_valid:
        v[dl][head] = 0.5; v[dl][jaw] = 0.5; v[dl][cut] = 1.0
lado = {v: sd for v, sd, _ in alive}
def uv_pt(v):
    p = v.co; sd = lado.get(v)
    if sd not in ('up', 'lo'): return p
    d = p.z - zL(p.x)   # cor de pele limpa, longe da linha pintada antiga (e abaixo das narinas)
    z = zL(p.x) + 0.012 + 0.3 * max(d, 0) if sd == 'up' else zL(p.x) - (0.045 + 0.4 * max(-d, 0))
    return surf(p.x, z)
def uv_face(f):
    # todos os cantos da face pelo mesmo triângulo original: não atravessa costura de UV (risca no meio do lábio)
    P = [uv_pt(l.vert) for l in f.loops]
    cen = sum(P, Vector()) / len(P)
    _, _, fi, _ = bvh0.find_nearest(cen)
    cos, uvs = face_uv[fi]
    no = (cos[1] - cos[0]).cross(cos[2] - cos[0]).normalized()
    for l, p in zip(f.loops, P):
        q = p - no * no.dot(p - cos[0])          # projeta no plano da face original
        w = poly_3d_calc(cos, q)
        l[uvl].uv = sum((uv * wi for uv, wi in zip(uvs, w)), Vector((0, 0)))
for f in new_faces:
    if not f.is_valid: continue
    uv_face(f)

bm.to_mesh(me); bm.free(); me.update()

# ---------- interior antigo: sai inteiro, ou fica só nos lados (a frente é a cavidade nova)
o = bpy.data.objects.get('Kumo_Boca')
if o and LADOS == 'folha':
    b2 = bmesh.new(); b2.from_mesh(o.data); Mw = o.matrix_world
    tira = []
    for f in b2.faces:
        c = Mw @ f.calc_center_median()
        if X0 - 0.03 <= c.x <= X1 + 0.03:
            t = min(1.0, max(0.0, (c.x - X0) / (X1 - X0)))
            ey = edge[min(C, round(t * C))].y
            if c.y < ey + 0.10: tira.append(f)
    bmesh.ops.delete(b2, geom=tira, context='FACES')
    b2.to_mesh(o.data); b2.free(); print('folha antiga: faces tiradas da frente', len(tira))
elif o:
    o.hide_render = True; o.hide_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
print('SALVO', OUT, 'verts', len(me.vertices), 'faces', len(me.polygons))
