"""Boca refeita, versão 2 (pedido do Caio, 10/12): as fileiras de faces em volta da fenda da boca são trocadas por
faixas novas, organizadas, com a borda do lábio lisa.

O que a malha mostrou: a mandíbula do Kumo é uma peça grande com faces regulares; o que estraga é a borda
(zigue-zague do corte do Rodin) e as duas últimas fileiras de faces, tortas. Nos lados, a borda da mandíbula fica
por baixo dos anéis dos olhos (não há pele da cabeça ali); na frente, o lábio de cima é pele da cabeça.

Para cada lábio (o de baixo, na mandíbula, de um lado ao outro; o de cima, na frente):
1. acha a cadeia da borda e tira as FILEIRAS fileiras de faces atrás dela;
2. a nova borda é uma curva lisa: na frente, a linha da boca (centro da costura antiga), meio milímetro para cada
   lado; nos lados, a borda antiga suavizada;
3. liga a borda nova à fileira de pele que ficou com faixas de quadrados (mesmo número de pontos), sobre a
   superfície antiga;
4. faz o lábio por dentro: uma faixa marrom fina (a linha da boca fechada) e o interior, mais fundo;
5. pesos e UV vêm da pele antiga (ponto mais próximo); o lábio de baixo segue a mandíbula e o de cima, a cabeça;
6. o vermelho da boca antiga pintada na textura sai das faces novas (o UV vai para o verde vizinho).
A costura solta (faixa que fechava a fenda) sai. As shape keys antigas ficam paradas nos pontos novos.

  blender --background <entrada.blend> --python boca_v2.py -- <saída.blend> <relatório.json>"""
import bpy, bmesh, sys, json, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
FILEIRAS = int(os.environ.get('BOCA_FILEIRAS', 2))
FRESTA = 0.0012           # entre os lábios fechados, na frente
LINHA = 0.0035            # faixa marrom do lábio por dentro
DENTRO = 0.016            # profundidade do interior do lábio
INTER = 2                 # anéis intermediários entre a borda nova e a pele que ficou
COR_LINHA = (0x5B / 255, 0x3A / 255, 0x2E / 255)

o = bpy.data.objects['Kumo']; me = o.data
gi = {g.name: g.index for g in o.vertex_groups}
JAW, HEAD, COST = gi['jaw'], gi['head'], gi['labio_costura']; OE = gi.get('outline_espessura')
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
dl = bm.verts.layers.deform.active; uvl = bm.loops.layers.uv.active
shape_layers = list(bm.verts.layers.shape.values())
REP = {}
def jw(v): return v[dl].get(JAW, 0.0)

# ---------- superfície antiga (cópia: posição, pesos e UV por triângulo)
cost_f = [f for f in bm.faces if all(v[dl].get(COST, 0) > 0.5 for v in f.verts)]; cost_set = set(cost_f)
cost_v = {v for f in cost_f for v in f.verts}
bm.verts.index_update()
tris = [t for t in bm.calc_loop_triangles() if t[0].face not in cost_set]
T_CO = [[l.vert.co.copy() for l in t] for t in tris]
T_PESO = [[dict(l.vert[dl].items()) for l in t] for t in tris]
T_UV = [[l[uvl].uv.copy().to_3d() for l in t] for t in tris]
bvh = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[l.vert.index for l in t] for t in tris])
def amostra(p):
    loc, n, k, _ = bvh.find_nearest(p)
    w = barycentric_transform(loc, *T_CO[k], Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    pesos = {}
    for pc, wi in zip(T_PESO[k], w):
        for g, x in pc.items(): pesos[g] = pesos.get(g, 0) + x * max(0.0, wi)
    s = sum(x for g, x in pesos.items() if g != OE) or 1
    return loc, n, k, {g: (x if g == OE else x / s) for g, x in pesos.items()}

# ---------- linha da boca na frente (centro da costura, suavizada)
Cm = sum((v.co for v in cost_v), Vector()) / len(cost_v); centro = Vector((Cm.x, Cm.y + 0.18, Cm.z))
def ang(p): return math.atan2(p.x - centro.x, -(p.y - centro.y))
pts = sorted(cost_v, key=lambda v: ang(v.co)); a0, a1 = ang(pts[0].co), ang(pts[-1].co)
LB = []
for b in range(20):
    lo = a0 + (a1 - a0) * b / 20; hi = a0 + (a1 - a0) * (b + 1) / 20
    g = [v.co for v in pts if lo <= ang(v.co) <= hi]
    if g: LB.append(sum(g, Vector()) / len(g))
for _ in range(4): LB = [LB[0]] + [(LB[i - 1] + LB[i] * 2 + LB[i + 1]) / 4 for i in range(1, len(LB) - 1)] + [LB[-1]]
def perto_linha(p):
    best = (1e9, None)
    for i in range(len(LB) - 1):
        a, b = LB[i], LB[i + 1]; ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)); q = a + ab * t
        d = (q - p).length
        if d < best[0]: best = (d, q)
    return best

# ---------- cadeias de borda
def cadeia_da_borda(sel):
    """ordena vértices de borda (conjunto) andando pelas arestas de borda; devolve a maior cadeia"""
    viz = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) in sel] for v in sel}
    pontas = [v for v in sel if len(viz[v]) == 1] or list(sel)
    feitas = set(); cadeias = []
    for p in pontas:
        if p in feitas: continue
        c = [p]; feitas.add(p); ant = None
        while True:
            prox = [u for u in viz[c[-1]] if u is not ant and u not in feitas]
            if not prox: break
            ant = c[-1]; c.append(prox[0]); feitas.add(prox[0])
        cadeias.append(c)
    return max(cadeias, key=len)

bmesh.ops.delete(bm, geom=cost_f, context='FACES')          # a costura sai
bm.verts.ensure_lookup_table()
borda = {v for v in bm.verts if v.is_boundary}
baixo_sel = {v for v in borda if jw(v) >= 0.5}
cima_sel = {v for v in borda if jw(v) < 0.5 and v.co.z < 1.32 and perto_linha(v.co)[0] < 0.05}
LAB = {'baixo': cadeia_da_borda(baixo_sel), 'cima': cadeia_da_borda(cima_sel)}
REP['cadeia_baixo'] = len(LAB['baixo']); REP['cadeia_cima'] = len(LAB['cima'])

# ---------- materiais
if 'Kumo_Labio' not in bpy.data.materials:
    m = bpy.data.materials.new('Kumo_Labio'); m.use_nodes = True
    pr = m.node_tree.nodes.get('Principled BSDF'); pr.inputs['Base Color'].default_value = (0, 0, 0, 1)
    pr.inputs['Emission Color'].default_value = COR_LINHA + (1,); pr.inputs['Emission Strength'].default_value = 1.0
for nome in ('Kumo_Labio', 'Kumo_Boca_Interior'):
    if nome not in [x.name for x in me.materials]: me.materials.append(bpy.data.materials[nome])
M_PELE = me.materials.find('Kumo_Quad_Toon'); M_LINHA = me.materials.find('Kumo_Labio'); M_DENTRO = me.materials.find('Kumo_Boca_Interior')

def novo_vert(p, pesos):
    v = bm.verts.new(p)
    ossos = {g: x for g, x in pesos.items() if g != OE and x > 1e-4}
    top = dict(sorted(ossos.items(), key=lambda kv: -kv[1])[:4]); s = sum(top.values()) or 1
    for g, x in top.items(): v[dl][g] = x / s
    if OE is not None and OE in pesos: v[dl][OE] = pesos[OE]
    for sl in shape_layers: v[sl] = p.copy()
    return v
def comp(ps): return [0] + [sum((ps[i + 1] - ps[i]).length for i in range(j)) for j in range(1, len(ps))]
def reamostra(ps, n):
    L = comp(ps); out = []
    for k in range(n):
        alvo = L[-1] * k / max(1, n - 1)
        for i in range(len(ps) - 1):
            if L[i + 1] >= alvo - 1e-12: out.append(ps[i].lerp(ps[i + 1], (alvo - L[i]) / max(1e-12, L[i + 1] - L[i]))); break
    return out

novas = []
def face(vs, mat):
    try:
        f = bm.faces.new(vs); f.material_index = mat; f.smooth = True; novas.append(f); return f
    except ValueError: return None

GRUPOS = {}
for nome, cadeia in LAB.items():
    lado = -1 if nome == 'baixo' else +1
    ini = len(novas)
    # ---- 1. tira FILEIRAS fileiras de faces atrás da borda
    zona = set(cadeia); tirar = set()
    for _ in range(FILEIRAS):
        fs = {f for v in zona for f in v.link_faces if f not in tirar and f not in novas}
        tirar |= fs; zona = {v for f in fs for v in f.verts}
    velhos = [v.co.copy() for v in cadeia]
    bmesh.ops.delete(bm, geom=list(tirar), context='FACES')
    bm.verts.ensure_lookup_table()
    soltos = [v for v in bm.verts if not v.link_edges]
    bmesh.ops.delete(bm, geom=soltos, context='VERTS')
    # ---- a pele que ficou: a nova borda dela, perto da zona tirada, ordenada
    cand = {v for v in bm.verts if v.is_valid and v.is_boundary and min((v.co - p).length for p in velhos) < 0.12 and v not in cost_v}
    if nome == 'baixo': cand = {v for v in cand if jw(v) >= 0.3}
    else: cand = {v for v in cand if jw(v) < 0.3}
    fica = cadeia_da_borda(cand)
    if (fica[0].co - velhos[0]).length > (fica[-1].co - velhos[0]).length: fica = fica[::-1]
    REP[f'{nome}_fileira_que_fica'] = len(fica); REP[f'{nome}_faces_tiradas'] = len(tirar)
    # ---- 2. borda nova lisa: suaviza a borda velha; na frente, a linha da boca
    lis = velhos[:]
    for _ in range(8): lis = [lis[0]] + [(lis[i - 1] + lis[i] * 2 + lis[i + 1]) / 4 for i in range(1, len(lis) - 1)] + [lis[-1]]
    ajust = []
    for p in lis:
        d, q = perto_linha(p)
        t = max(0.0, 1 - d / 0.04)                           # perto da frente: segue a linha da boca
        alvo = q + Vector((0, 0, FRESTA / 2 * lado)) if q is not None else p
        ajust.append(p.lerp(alvo, t))
    n = len(fica); borda_nova = reamostra(ajust, n)
    # ---- 3. anéis: borda nova (k=0), fim da linha marrom (k=1)... pele que ficou (k=INTER+2)
    aneis = []
    for k in range(INTER + 2):
        anel = []
        for i in range(n):
            P = borda_nova[i]; Q = fica[i].co
            if k == 0: p = P
            elif k == 1: p = P + (Q - P).normalized() * min(LINHA, (Q - P).length * 0.3)
            else: p = P.lerp(Q, (k - 1) / (INTER + 1))
            loc, nrm, _, pesos = amostra(p)
            if k <= 1:   # o lábio segue só o seu osso (cantos de trás: o que a pele já tinha)
                j = pesos.get(JAW, 0); jl = 1.0 if lado < 0 else 0.0
                f_ = 1.0 if perto_linha(p)[0] < 0.06 else 0.6
                jn = j * (1 - f_) + jl * f_
                pesos = {g: x for g, x in pesos.items() if g in (OE,)}; pesos[JAW] = jn; pesos[HEAD] = 1 - jn
            anel.append(novo_vert(loc if k else p, pesos))
        aneis.append(anel)
    aneis.append(fica)
    for k in range(len(aneis) - 1):
        for i in range(n - 1):
            face([aneis[k][i], aneis[k][i + 1], aneis[k + 1][i + 1], aneis[k + 1][i]], M_LINHA if k == 0 else M_PELE)
    # ---- 4. lábio por dentro (marrom fino, depois interior)
    A_, B_ = [], []
    for i in range(n):
        p = aneis[0][i].co; _, nrm, _, _ = amostra(p)
        pes = dict(aneis[0][i][dl].items())
        A_.append(novo_vert(p - nrm * LINHA + Vector((0, 0, 0.0008 * lado)), pes))
        B_.append(novo_vert(p - nrm * DENTRO + Vector((0, 0, 0.004 * lado)), pes))
    for i in range(n - 1):
        face([aneis[0][i + 1], aneis[0][i], A_[i], A_[i + 1]], M_LINHA)
        face([A_[i + 1], A_[i], B_[i], B_[i + 1]], M_DENTRO)
    GRUPOS[nome] = novas[ini:]

REP['faces_novas'] = len(novas)
# ---------- orientação: cada lábio segue a pele vizinha (aresta comum em sentidos opostos)
novas_set = set(novas)
for nome, grupo in GRUPOS.items():
    votos = 0; gset = set(grupo)
    for f in grupo:
        for l in f.loops:
            for g in l.edge.link_faces:
                if g in novas_set: continue
                for l2 in g.loops:
                    if l2.edge == l.edge: votos += 1 if l2.vert == l.vert else -1
    if votos > 0:
        for f in grupo: f.normal_flip()
    REP[f'votos_{nome}'] = votos

# ---------- UV das faces de pele novas (face antiga mais perto, sem cruzar emenda) e fora do vermelho
im = bpy.data.images.get('kumo_quad_diffuse')
if im: im.filepath = '/home/user/Kumo-Character/kumo-3d-rodin/textures/kumo_quad_diffuse.png'; im.reload()
W, H = im.size; px = np.array(im.pixels[:]).reshape(H, W, 4)
def cor(uv): return px[min(H - 1, max(0, int(uv.y * H))), min(W - 1, max(0, int(uv.x * W))), :3]
def vermelho(c): return c[0] > 0.18 and c[0] > c[1] * 1.35
for f in novas:
    if f.material_index != M_PELE: continue
    _, _, k, _ = amostra(f.calc_center_median())
    for l in f.loops:
        q, _, _, _ = amostra(l.vert.co)
        l[uvl].uv = barycentric_transform(q, *T_CO[k], *T_UV[k]).to_2d()
troc = 0
for _ in range(3):
    for f in novas:
        if f.material_index != M_PELE: continue
        ruins = [l for l in f.loops if vermelho(cor(l[uvl].uv))]
        if not ruins: continue
        bons = [l2[uvl].uv.copy() for v in f.verts for g in v.link_faces if g.material_index == M_PELE
                for l2 in g.loops if l2.vert is v and not vermelho(cor(l2[uvl].uv))]
        if not bons: continue
        for l in ruins: l[uvl].uv = min(bons, key=lambda b: (b - l[uvl].uv).length); troc += 1
REP['uv_tirados_do_vermelho'] = troc

bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False); print('BOCA2', json.dumps(REP, ensure_ascii=False))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA, copy=True)
