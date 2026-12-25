"""Boca do Kumo v9, aberta na própria malha do corpo (estudo da peça boca_aberta).

Etapa 1: corta a malha na linha dos lábios e separa o lábio de cima do de baixo.
  - a linha é o vinco que o próprio v9 já tem entre os lábios, achado pela concavidade e
    alisado como uma curva z(u) (u = distância ao meio da cabeça): z = A + B u² + C u⁴;
  - o corte passa onde f = z - z_linha(u) troca de sinal, entre os cantos (|u| < U_CANTO),
    como um corte por plano, mas seguindo a curva;
  - os vértices novos da linha são duplicados para as faces de baixo (exceto nos cantos):
    vira uma abertura com o lábio de cima e o de baixo.

  blender -b kumo_v9.blend --python src/boca.py -- <saida.blend> <ficha.json>
"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]; OUT, FICHA = a[0], a[1]
o = bpy.data.objects['Kumo']; me = o.data; rig = bpy.data.objects['Kumo_Rig']; sc = bpy.context.scene

# ---- linha dos lábios (vinco do v9; ajuste em estudo/boca)
XC = -0.0917
LINHA = (1.3745, -1.4444, 7.1898)        # z = A + B u² + C u⁴
U_CANTO = 0.37                            # meia largura da boca até o canto
REG_Y = -0.05                             # só a frente do rosto
REG_Z = (1.12, 1.50)


def z_linha(u): return LINHA[0] + LINHA[1] * u * u + LINHA[2] * u ** 4


# ---- marcação do Caio na Central (aba Kumo v9 → Marcar a boca), salva em JSON:
#   MARCAS=estudo/boca/marcas_caio.json  (linha: pontos de um canto ao outro; area: contorno; coordenadas do Blender)
# a linha marcada substitui a curva: z na linha = interpolação dos pontos por x; os cantos são o 1º e o último ponto.
# a área limita o corte e a mandíbula: fora dela (vista de frente, em x-z) nada se mexe.
import os
MARCAS = None
if os.environ.get('MARCAS'):
    MARCAS = json.load(open(os.environ['MARCAS']))
AREA = None
if MARCAS and len(MARCAS.get('linha') or []) >= 3:
    _L = sorted(MARCAS['linha'], key=lambda q: q[0])
    _xs = [q[0] for q in _L]; _zs = [q[2] for q in _L]
    XC = (_xs[0] + _xs[-1]) / 2; U_CANTO = (_xs[-1] - _xs[0]) / 2
    def z_linha(u):
        return float(np.interp(XC + u, _xs, _zs))
    print('MARCAS linha', len(_L), 'xc', round(XC, 4), 'u_canto', round(U_CANTO, 4))
if MARCAS and len(MARCAS.get('area') or []) >= 4:
    AREA = [(q[0], q[2]) for q in MARCAS['area']]
    print('MARCAS area', len(AREA))
def na_area(p):
    if AREA is None: return True
    x, z = p.x, p.z; dentro = False; n = len(AREA)
    for i in range(n):
        (x1, z1), (x2, z2) = AREA[i], AREA[(i + 1) % n]
        if (z1 > z) != (z2 > z) and x < x1 + (z - z1) * (x2 - x1) / (z2 - z1): dentro = not dentro
    return dentro
def dist_area(p):
    # 0 dentro da área; fora, a distância até a borda (plano x-z)
    if AREA is None or na_area(p): return 0.0
    x, z = p.x, p.z; n = len(AREA); best = 1e9
    for i in range(n):
        (x1, z1), (x2, z2) = AREA[i], AREA[(i + 1) % n]
        dx, dz = x2 - x1, z2 - z1; L = dx * dx + dz * dz or 1e-12
        t = max(0.0, min(1.0, ((x - x1) * dx + (z - z1) * dz) / L))
        best = min(best, ((x - x1 - t * dx) ** 2 + (z - z1 - t * dz) ** 2) ** 0.5)
    return best
def perto_area(p, m=0.03):
    # dentro da área ou a menos de m dela (no plano x-z): a linha marcada fica na própria borda de cima da área
    if AREA is None or na_area(p): return True
    x, z = p.x, p.z; n = len(AREA)
    for i in range(n):
        (x1, z1), (x2, z2) = AREA[i], AREA[(i + 1) % n]
        dx, dz = x2 - x1, z2 - z1; L = dx * dx + dz * dz or 1e-12
        t = max(0.0, min(1.0, ((x - x1) * dx + (z - z1) * dz) / L))
        if (x - x1 - t * dx) ** 2 + (z - z1 - t * dz) ** 2 < m * m: return True
    return False


mw = o.matrix_world; mwi = mw.inverted()
# normais personalizadas por vértice (o corte cria laços novos; no fim são refeitas)
cn_v = {}
for l in me.loops: cn_v.setdefault(l.vertex_index, Vector()); cn_v[l.vertex_index] += Vector(me.corner_normals[l.index].vector)
NV0 = len(me.vertices)

bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
def W(v): return mw @ v.co
def f(v):
    p = W(v); return p.z - z_linha(p.x - XC)
# a pálpebra de baixo (guardada sob a pele) desce até perto da linha: não entra no corte
gpal = {g.index for g in o.vertex_groups if g.name.startswith('palpebra')}
PAL = {v.index for v in me.vertices if any(e.group in gpal and e.weight > 0.01 for e in v.groups)}
PALV = {bm.verts[i] for i in PAL}
fila_ = list(PALV)                       # a ilha inteira de cada pálpebra (fileiras fixas também)
while fila_:
    v = fila_.pop()
    for e in v.link_edges:
        w = e.other_vert(v)
        if w not in PALV: PALV.add(w); fila_.append(w)
print('PALPEBRAS vertices', len(PALV))
# (a pálpebra não é mexida: afundar a parte escondida dela muda o piscar)
def na_regiao(v):
    if not perto_area(W(v)): return False
    if v in PALV: return False
    p = W(v); return p.y < REG_Y and REG_Z[0] < p.z < REG_Z[1] and abs(p.x - XC) < U_CANTO + 0.08

# 1) corta as arestas que cruzam a linha
cortar = []
for e in bm.edges:
    v1, v2 = e.verts
    if not (na_regiao(v1) and na_regiao(v2)): continue
    f1, f2 = f(v1), f(v2)
    if f1 * f2 >= 0: continue
    t = f1 / (f1 - f2); pc = W(v1).lerp(W(v2), t)
    if abs(pc.x - XC) < U_CANTO: cortar.append((e, v1, t))
novos = set(); NL = {}          # normal de cada ponto novo da linha = a das pontas da aresta
for e, v1, t in cortar:
    v2 = e.other_vert(v1); n1 = cn_v.get(v1.index, Vector()).normalized(); n2 = cn_v.get(v2.index, Vector()).normalized()
    ne, nv = bmesh.utils.edge_split(e, v1, t); novos.add(nv); NL[nv] = n1.lerp(n2, t)
# 2) liga os pontos novos dentro de cada face (vira uma linha de arestas)
for fc in list(bm.faces):
    vs = [v for v in fc.verts if v in novos]
    if len(vs) == 2: bmesh.ops.connect_verts(bm, verts=vs)
linha = list(novos)
# cantos: os 2 vértices da linha mais longe do meio (não se separam)
us = sorted(linha, key=lambda v: W(v).x)
cantos = {us[0], us[-1]}
print('LINHA', len(linha), 'cantos', [tuple(round(x, 3) for x in W(v)) for v in cantos])

# 3) separa: as faces de baixo (centro abaixo da linha) recebem cópias dos vértices da linha
dl = bm.verts.layers.deform.active
copia = {}
for v in linha:
    if v in cantos: continue
    nv = bm.verts.new(v.co); copia[v] = nv; NL[nv] = NL.get(v, Vector())
    if dl: nv[dl] = v[dl]
uvl = bm.loops.layers.uv.active
for fc in list(bm.faces):
    if not any(v in copia for v in fc.verts): continue
    fora = [v for v in fc.verts if v not in novos]      # o lado da face vem dos vértices que não estão na linha
    if fora: lado = sum(f(v) for v in fora) / len(fora)
    else: cen = sum((W(v) for v in fc.verts), Vector()) / len(fc.verts); lado = cen.z - z_linha(cen.x - XC)
    if lado >= 0: continue          # face de cima: fica
    vs = [copia.get(v, v) for v in fc.verts]; uvs = [l[uvl].uv.copy() for l in fc.loops]
    smooth = fc.smooth; mat = fc.material_index
    bm.faces.remove(fc)
    nf = bm.faces.new(vs); nf.smooth = smooth; nf.material_index = mat
    for l, uv in zip(nf.loops, uvs): l[uvl].uv = uv
bm.verts.index_update()
# ---- 4) pesos da mandíbula: lábio de baixo e queixo vão para o osso jaw
def suave(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
copias = set(copia.values())
gid = {g.name: g.index for g in o.vertex_groups}
if 'jaw' not in gid: gid['jaw'] = o.vertex_groups.new(name='jaw').index
J, Hh = gid['jaw'], gid['head']
n_jaw = 0
# mandíbula em cunha (desenho do Caio, 14/12): a articulação fica nos cantos da boca, não atrás deles.
# o queixo gira inteiro em volta dela; atrás e abaixo da articulação o peso some aos poucos,
# então a parte de baixo desce em rampa da ponta do queixo até a garganta (sem degrau).
_cc = [W(v) for v in cantos]
PIVO_DY = float(os.environ.get('PIVO_DY', '0.13'))   # atrás dos cantos
PIVO = Vector((XC, sum(q.y for q in _cc) / len(_cc) + PIVO_DY, float(os.environ.get('PIVO_Z', '1.24'))))
print('PIVO', tuple(round(c, 3) for c in PIVO))
Z_AREA_MIN = min(q[1] for q in AREA) if AREA else -1e9
# lábio de baixo = o que está ligado às cópias sem passar pelo corte nem pelos cantos.
# (não dá para usar só "abaixo da linha": a beira do lábio de cima dobra para baixo da linha)
baixo = set(copias); fila = list(copias)
while fila:
    v = fila.pop()
    for e in v.link_edges:
        w = e.other_vert(v)
        if w in baixo or w in cantos or w in copia: continue      # copia (chaves) = vértices de cima da linha
        p = W(w)
        if f(w) > -0.002 and abs(W(w).x - XC) > 0.5 * U_CANTO: continue   # perto dos cantos, acima da linha (o corte não separou ali): é lábio de cima
        if abs(p.x - XC) < U_CANTO - 0.005 and p.y < 0.02 and p.z > 1.02: baixo.add(w); fila.append(w)
print('LABIO_BAIXO', len(baixo))
for v in bm.verts:
    if dl is None or Hh not in v[dl] or v in PALV: continue
    p = W(v); u = abs(p.x - XC)
    # abertura anatômica: o queixo desce inteiro (mandíbula rígida) e a beira do lábio de baixo segue um arco,
    # cheia no meio e indo a zero nos cantos (a comissura estica): a boca abre em forma de lente, não de retângulo
    if v in baixo:
        w_borda = max(0.0, 1.0 - (u / U_CANTO) ** 2) ** 0.5
        s1 = w_borda + (1.0 - w_borda) * suave(-f(v) / 0.07); s2 = 1.0
    else:
        s1 = suave((-f(v) - 0.04) / 0.03) if u >= U_CANTO - 0.005 else 0.0    # bochecha além dos cantos, só bem abaixo da linha
        s2 = suave((U_CANTO + 0.04 - u) / 0.12)
    s3 = suave((PIVO.y + 0.03 - p.y) / 0.12)                  # atrás da articulação vai para a garganta
    s4 = suave((p.z - (PIVO.z - 0.12)) / 0.10)                # bem abaixo dela fica o pescoço
    ga = 1.0 if v in copias else 1.0 - suave(dist_area(p) / (0.10 if p.z < Z_AREA_MIN + 0.01 else 0.03))   # abaixo da área: rampa larga
    sh = s1 * s2 * s3 * s4 * ga
    if sh <= 0.001: continue
    hw = v[dl][Hh]; v[dl][J] = hw * sh; v[dl][Hh] = hw * (1 - sh)
    if v[dl][Hh] < 1e-4: del v[dl][Hh]
    n_jaw += 1
print('JAW vertices', n_jaw)
# Roblox: no máximo 4 ossos por vértice (tira o menor e redistribui)
n_cort = 0
for v in bm.verts:
    if dl is None: break
    d = v[dl]
    if len(d) <= 4: continue
    while len(d) > 4:
        k = min(d.keys(), key=lambda g: d[g]); del d[k]; n_cort += 1
    tot = sum(d.values())
    if tot > 0:
        for g in list(d.keys()): d[g] = d[g] / tot
print('PESOS cortados', n_cort)
ficha = {'jaw_vertices': n_jaw, 'linha': {'xc': XC, 'z_coef': LINHA, 'u_canto': U_CANTO}, 'vertices_linha': len(linha), 'separados': len(copia)}

# ---- 5) bolsa da boca: céu da boca, fundo (garganta) e chão com a língua, presa aos lábios
# linha em ordem, de um canto ao outro (cadeia de arestas da linha)
lset = set(linha)
ini = us[0]; ordem = [ini]; vist = {ini}
while True:
    nx = [e.other_vert(ordem[-1]) for e in ordem[-1].link_edges if e.other_vert(ordem[-1]) in lset and e.other_vert(ordem[-1]) not in vist]
    if not nx: break
    ordem.append(nx[0]); vist.add(nx[0])
print('ORDEM', len(ordem), 'fim é canto', ordem[-1] in cantos)
cima = ordem; baixo_l = [copia.get(v, v) for v in ordem]
K = Vector((XC, 0.02, sum(W(v).z for v in cima) / len(cima) - 0.015))   # para onde a boca afunda: atrás dos cantos, na altura da linha
# (abaixo dela, a costura do céu da boca cruzava o lábio de baixo e aparecia como pontinhos com a boca fechada)
M = 18                                 # colunas da bolsa
def reamostra(vs, m):
    P_ = [W(v) for v in vs]; d = [0.0]
    for i in range(1, len(P_)): d.append(d[-1] + (P_[i] - P_[i - 1]).length)
    out = []
    for k in range(m + 1):
        t = d[-1] * k / m; i = max(1, next((j for j in range(1, len(d)) if d[j] >= t), len(d) - 1))
        f_ = (t - d[i - 1]) / max(d[i] - d[i - 1], 1e-9); out.append(P_[i - 1].lerp(P_[i], f_))
    return out
base = reamostra(cima, M)
def fila(frac, dz):
    pts = []
    for k, p in enumerate(base):
        borda = min(k, M - k) / (M / 2)      # 0 nos cantos, 1 no meio
        r = 1 - (1 - borda) ** 2                # perfil redondo (cúpula / língua abaulada), não em V
        q = p.lerp(K, frac * (0.35 + 0.65 * r)); q.z += dz * r; pts.append(q)
    return pts
F_U1, F_U2 = fila(0.45, 0.035), fila(0.85, 0.045)          # céu da boca em cúpula
F_L3 = fila(0.95, -0.08)                                     # fundo da garganta, mais baixo que a língua
F_T2, F_T1 = fila(0.65, -0.012), fila(0.32, -0.018)          # dorso e ponta da língua (abaulada)
F_L1 = fila(0.10, -0.035)                                    # sulco atrás do lábio de baixo
# nos lados o fundo do olho chega perto da linha da boca: a pálpebra de baixo (escondida sob a pele) e
# as bordas soltas da órbita ficam logo acima ou abaixo da linha. O céu da boca passa por baixo delas,
# com a altura alisada entre colunas (senão vira dobra).
teto_pts = [W(v) for v in bm.verts if (v in PALV or (v.is_boundary and v not in copias)) and W(v).y < -0.05 and 1.15 < W(v).z < 1.42]
def teto(q):
    zs = [p.z for p in teto_pts if abs(p.x - q.x) < 0.05 and abs(p.y - q.y) < 0.08]
    return min(zs) - 0.012 if zs else None
def abaixo(pts, base_pts):
    zt = [teto(q) for q in pts]
    novo = [q.copy() for q in pts]
    for k, q in enumerate(novo):
        if zt[k] is not None and zt[k] < q.z: q.z = zt[k]
    for _ in range(2):                    # alisa
        zz = [q.z for q in novo]
        for k in range(1, len(novo) - 1):
            novo[k].z = min(zz[k], (zz[k - 1] + 2 * zz[k] + zz[k + 1]) / 4)
    return novo
F_U0 = abaixo(fila(0.12, 0.008), base); F_U1 = abaixo(F_U1, base); F_U2 = abaixo(F_U2, base)
F_T2 = [l if l.z < u.z - 0.02 else Vector((l.x, l.y, u.z - 0.02)) for l, u in zip(F_T2, F_U2)]
F_T1 = [l if l.z < u.z - 0.02 else Vector((l.x, l.y, u.z - 0.02)) for l, u in zip(F_T1, F_U1)]
F_L3 = [l if l.z < u.z - 0.04 else Vector((l.x, l.y, u.z - 0.04)) for l, u in zip(F_L3, F_U2)]
def alisa(pts, n=3):
    for _ in range(n):
        zz = [q.z for q in pts]
        for k in range(1, len(pts) - 1): pts[k].z = (zz[k - 1] + 2 * zz[k] + zz[k + 1]) / 4
    return pts
F_T2, F_T1, F_L3 = alisa(F_T2), alisa(F_T1), alisa(F_L3)
print('TETO pontos', len(teto_pts), 'U0 z', [round(q.z, 3) for q in F_U0], 'U1 z', [round(q.z, 3) for q in F_U1])
# vértices (os cantos são os mesmos da linha)
gJ, gH = J, Hh
def vnovo(p, wj):
    v = bm.verts.new(mwi @ p)
    if wj > 0.001: v[dl][gJ] = wj
    if wj < 0.999: v[dl][gH] = 1 - wj
    return v
def fila_vs(pts, jaw):
    # perto dos cantos o chão da boca acompanha o lábio de baixo, que ali vai passando da mandíbula para a cabeça;
    # no fundo (atrás da articulação) o chão fica com a cabeça: é a garganta
    def wj(k, p):
        borda = min(1.0, (1.0 - (1.0 - min(k, M - k) / (M / 2)) ** 2) ** 0.5 * 1.25)
        return borda * (1.0 - suave((p.y - PIVO.y + 0.03) / 0.22))
    vs = [cantos_o[0]] + [vnovo(p, wj(k, p) if jaw else 0.0) for k, p in enumerate(pts) if 0 < k < M] + [cantos_o[1]]; return vs
cantos_o = (ordem[0], ordem[-1])
U0 = fila_vs(F_U0, False)
U1, U2 = fila_vs(F_U1, False), fila_vs(F_U2, False)
L3, T2, T1, L1 = fila_vs(F_L3, True), fila_vs(F_T2, True), fila_vs(F_T1, True), fila_vs(F_L1, True)
# cor: céu e fundo vermelho escuro, chão rosa (língua). Pontos de UV no canto livre da textura (pintado abaixo)
UV_VERM, UV_ROSA = (40 / 2048, 14 / 2048), (230 / 2048, 14 / 2048)
bolsa = []
def face(vs, uvp):
    vs2 = []
    for v in vs:
        if v not in vs2: vs2.append(v)
    if len(vs2) < 3: return
    try: fc = bm.faces.new(vs2)
    except ValueError: return
    for i, l in enumerate(fc.loops): l[uvl].uv = (uvp[0] + 0.0004 * (i % 2), uvp[1] + 0.0004 * (i // 2))
    fc.smooth = True; bolsa.append(fc)
def faixa(A, B, uvp):
    for k in range(len(A) - 1): face((A[k], A[k + 1], B[k + 1], B[k]), uvp)
def ziper(A, B, uvp):
    """costura uma linha densa A (lábio) a uma linha rala B (M+1), por triângulos, em ordem."""
    PA = [W(v) for v in A]; dA = [0.0]
    for i in range(1, len(PA)): dA.append(dA[-1] + (PA[i] - PA[i - 1]).length)
    ta = [x / dA[-1] for x in dA]; tb = [k / (len(B) - 1) for k in range(len(B))]
    i = j = 0
    while i < len(A) - 1 or j < len(B) - 1:
        if j >= len(B) - 1 or (i < len(A) - 1 and ta[i + 1] <= tb[j + 1]):
            face((A[i], A[i + 1], B[j]), uvp); i += 1
        else:
            face((A[i], B[j + 1], B[j]), uvp); j += 1
ziper(cima, U0, UV_VERM); faixa(U0, U1, UV_VERM); faixa(U1, U2, UV_VERM); faixa(U2, L3, UV_VERM)
faixa(L3, T2, UV_VERM); faixa(T2, T1, UV_ROSA); faixa(T1, L1, UV_ROSA); ziper(baixo_l, L1, UV_ROSA)
# normais da bolsa para dentro da boca (para o meio dela)
Kb = sum((W(v) for fc in bolsa for v in fc.verts), Vector()) / sum(len(fc.verts) for fc in bolsa)
for fc in bolsa:
    fc.normal_update(); cen = sum((W(v) for v in fc.verts), Vector()) / len(fc.verts)
    if (mw.to_3x3() @ fc.normal).dot(Kb - cen) < 0: fc.normal_flip()
print('BOLSA faces', len(bolsa))
nl_idx = bm.verts.layers.int.new('nl')
NLL = [Vector()]
for v, n in NL.items():
    if v.is_valid and n.length > 1e-6: NLL.append(n.normalized()); v[nl_idx] = len(NLL) - 1
bm.to_mesh(me); bm.free(); me.update()
NLV = [a.value for a in me.attributes['nl'].data]; me.attributes.remove(me.attributes['nl'])

# ---- osso jaw: base no pivô (atrás dos cantos), ponta para a frente, X local = X do mundo
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones; mi = rig.matrix_world.inverted(); j = eb['jaw']
for ch in j.children: pass
j.head = mi @ PIVO; j.tail = mi @ (PIVO + Vector((0, -0.12, 0))); j.align_roll(mi.to_3x3() @ Vector((0, 0, 1)))
bpy.ops.object.mode_set(mode='OBJECT')
GRAUS = float(os.environ.get('BOCA_GRAUS', '45'))
for c in rig.pose.bones['jaw'].constraints:
    if c.type == 'LIMIT_ROTATION': c.min_x = math.radians(-(GRAUS + 5))
ac = bpy.data.actions.get('Boca_Abrir')
if ac:
    fcs = [fc for l in ac.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves if fc.data_path == 'pose.bones["jaw"].rotation_quaternion']
    fw, fx = [fc for fc in fcs if fc.array_index == 0], [fc for fc in fcs if fc.array_index == 1]
    if fw and fx:
        for kw, kx in zip(fw[0].keyframe_points, fx[0].keyframe_points):
            ang = 2 * math.atan2(-kx.co[1], kw.co[1])
            if abs(ang) > 1e-4:
                novo = math.radians(GRAUS) * ang / abs(ang) if abs(ang) > math.radians(20) else ang
                kw.co[1] = math.cos(novo / 2); kx.co[1] = -math.sin(novo / 2)
                for k in (kw, kx): k.handle_left[1] = k.co[1]; k.handle_right[1] = k.co[1]
        print('BOCA_ABRIR graus', GRAUS)
ficha['pivo_mandibula'] = list(PIVO); ficha['graus_abertura'] = GRAUS

# normais: os vértices antigos mantêm as suas; os novos usam a média das faces
me.update()
cn = []
for l in me.loops:
    vi = l.vertex_index
    if vi < NV0 and vi in cn_v: cn.append(cn_v[vi].normalized())
    elif NLV[vi]: cn.append(NLL[NLV[vi]])
    else: cn.append(Vector(me.vertices[vi].normal))
me.normals_split_custom_set(cn); me.update()
# ---- 6) pinta o canto livre da textura (u 0-0,15, v 0-0,015 não é usado por nenhuma face do corpo)
mat = o.material_slots[0].material
for n in mat.node_tree.nodes:
    if n.type != 'TEX_IMAGE' or not n.image: continue
    img = n.image; Wi, Hi = img.size; px = np.array(img.pixels[:]).reshape(Hi, Wi, 4)
    normal = img.colorspace_settings.name == 'Non-Color' and any(l.to_node.type == 'NORMAL_MAP' for l in n.outputs[0].links)
    if normal: px[0:30, 0:300, :3] = (0.5, 0.5, 1.0)
    elif img.colorspace_settings.name != 'Non-Color':
        px[0:30, 0:140, :3] = (0.33, 0.07, 0.06)      # vermelho escuro da peça (cavidade)
        px[0:30, 160:300, :3] = (0.80, 0.42, 0.42)    # rosa da língua
    else: continue
    img.pixels[:] = px.ravel(); img.update(); img.pack()
tri = sum(len(p.vertices) - 2 for p in me.polygons); ficha['triangulos'] = tri; print('TRIANGULOS', tri)
json.dump(ficha, open(FICHA, 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
