"""EXPERIMENTO (10/12), fora do pipeline: a limpeza sobre a malha existente não resolveu a boca (ver o fim).

Boca refeita (pedido do Caio, 10/12): lábios limpos, linha fina escura com a boca fechada (como na folha de
modelo) e espessura por dentro quando ela abre.

Como era: a fenda da boca vinha do corte do Rodin, com a borda em zigue-zague; uma costura solta de ~50 faces
fechava a fenda e encolhia ao abrir; a textura tem a boca antiga pintada em vermelho, que aparecia em pontas.
A fenda da boca e os buracos dos olhos são um buraco só na pele (os anéis dos olhos cobrem a ligação), por isso
a boca é limpa sobre a malha que existe, em vez de refeita do zero.

O que este script faz na pele (`Kumo`):
1. tira a costura solta;
2. acha a borda do lábio de cima (pesa na cabeça) e a de baixo (pesa na mandíbula) ao longo da linha da boca;
3. alinha as duas bordas numa curva suave, uma de cada lado da linha, com uma fresta de FRESTA;
4. relaxa os anéis de faces atrás de cada borda (sem sair da superfície), para não ficarem faces esticadas;
5. acerta os pesos: lábio de cima só na cabeça, o de baixo só na mandíbula, cantos meio a meio;
6. cria o lábio por dentro: uma faixa marrom (a linha que se vê com a boca fechada) e, mais fundo, o interior;
7. tira o vermelho da boca antiga pintada na textura das faces perto da linha (o UV passa ao verde vizinho).
As shape keys antigas (mão, ombros) acompanham os pontos movidos com o mesmo deslocamento.

  blender --background <entrada.blend> --python boca_nova.py -- <saída.blend> <relatório.json>

Resultado (renders de 10/12): a linha fica um pouco mais limpa na frente, mas a boca aberta continua com pontas
verdes e vermelhas. Motivos medidos: a fenda da boca é o mesmo buraco dos olhos na pele; a borda da mandíbula
corre por baixo dos anéis dos olhos dos dois lados; as faces em volta são grandes e tortas (aresta média 3 cm).
Conclusão: a boca precisa de uma malha nova para o focinho e a mandíbula, não de remendo nesta."""
import bpy, bmesh, sys, json, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
FRESTA = float(os.environ.get('BOCA_FRESTA', 0.0016))   # distância entre os lábios fechados
LINHA = 0.004                                            # largura da faixa marrom por dentro
DENTRO = 0.016                                           # profundidade do lábio por dentro
PERTO = 0.035                                            # borda a menos disso da linha conta como lábio
COR_LINHA = (0x5B / 255, 0x3A / 255, 0x2E / 255)         # marrom escuro da folha de modelo (#5B3A2E)

o = bpy.data.objects['Kumo']; me = o.data
gi = {g.name: g.index for g in o.vertex_groups}
JAW, HEAD, COST = gi['jaw'], gi['head'], gi['labio_costura']
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
dl = bm.verts.layers.deform.active; uvl = bm.loops.layers.uv.active
shape_layers = list(bm.verts.layers.shape.values())
REP = {}

# ---------- linha da boca (centro da costura, suavizado), pontas = cantos
cost_v = [v for v in bm.verts if v[dl].get(COST, 0) > 0.5]
Cm = sum((v.co for v in cost_v), Vector()) / len(cost_v)
centro = Vector((Cm.x, Cm.y + 0.18, Cm.z))
def ang(p): return math.atan2(p.x - centro.x, -(p.y - centro.y))
pts = sorted(cost_v, key=lambda v: ang(v.co)); a0, a1 = ang(pts[0].co), ang(pts[-1].co)
CURVA = []
for b in range(24):
    lo = a0 + (a1 - a0) * b / 24; hi = a0 + (a1 - a0) * (b + 1) / 24
    g = [v.co for v in pts if lo <= ang(v.co) <= hi]
    if g: CURVA.append(sum(g, Vector()) / len(g))
for _ in range(4):
    CURVA = [CURVA[0]] + [(CURVA[i - 1] + CURVA[i] * 2 + CURVA[i + 1]) / 4 for i in range(1, len(CURVA) - 1)] + [CURVA[-1]]
CL = [0.0]
for i in range(len(CURVA) - 1): CL.append(CL[-1] + (CURVA[i + 1] - CURVA[i]).length)
def projeta(p):
    """(u em [0,1] ao longo da linha, ponto da linha, distância)"""
    best = (1e9, 0, None)
    for i in range(len(CURVA) - 1):
        a, b = CURVA[i], CURVA[i + 1]; ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared))
        q = a + ab * t; d = (q - p).length
        if d < best[0]: best = (d, (CL[i] + t * ab.length) / CL[-1], q)
    return best[1], best[2], best[0]
def na_curva(u):
    alvo = u * CL[-1]
    for i in range(len(CURVA) - 1):
        if CL[i + 1] >= alvo: return CURVA[i].lerp(CURVA[i + 1], (alvo - CL[i]) / max(1e-9, CL[i + 1] - CL[i]))
    return CURVA[-1].copy()
REP['linha_comprimento_m'] = round(CL[-1], 4)

# ---------- superfície antiga, para manter os pontos sobre a pele
bm.verts.index_update()
cost_f = [f for f in bm.faces if all(v[dl].get(COST, 0) > 0.5 for v in f.verts)]
cost_set = set(cost_f)
tris = [[l.vert for l in t] for t in bm.calc_loop_triangles() if t[0].face not in cost_set]
bvh = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in t] for t in tris])

# ---------- 1. tira a costura
bmesh.ops.delete(bm, geom=cost_f, context='FACES')
bm.verts.ensure_lookup_table()
REP['costura_faces_tiradas'] = len(cost_f)

# ---------- 2. bordas dos lábios
borda = [v for v in bm.verts if v.is_boundary and projeta(v.co)[2] < PERTO]
def jw(v): return v[dl].get(JAW, 0.0)
cima = [v for v in borda if jw(v) < 0.5]; baixo = [v for v in borda if jw(v) >= 0.5]
cima.sort(key=lambda v: projeta(v.co)[0]); baixo.sort(key=lambda v: projeta(v.co)[0])
REP['borda_cima'] = len(cima); REP['borda_baixo'] = len(baixo)
co0 = {v: v.co.copy() for v in bm.verts}

# ---------- 3. alinha as bordas: espaçamento igual ao longo da linha, uma de cada lado
def normal_pele(p):
    loc, n, _, _ = bvh.find_nearest(p); return n
for lado, cadeia in ((+1, cima), (-1, baixo)):
    us = [projeta(v.co)[0] for v in cadeia]
    u0, u1 = min(us), max(us)
    for i, v in enumerate(cadeia):
        u = u0 + (u1 - u0) * i / max(1, len(cadeia) - 1)
        q = na_curva(u); n = normal_pele(q)
        cima_vec = Vector((0, 0, 1)) - n * n.z; cima_vec.normalize()
        canto = max(0.0, 1 - min(u, 1 - u) / 0.06)
        v.co = q + cima_vec * (FRESTA / 2) * lado * (1 - canto)

# ---------- 4. relaxa dois anéis atrás das bordas (na superfície)
lab = set(cima) | set(baixo)
anel1 = {e.other_vert(v) for v in lab for e in v.link_edges} - lab
anel2 = {e.other_vert(v) for v in anel1 for e in v.link_edges} - lab - anel1
for _ in range(6):
    novo = {}
    for v in anel1 | anel2:
        if v.is_boundary: continue
        m = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
        f = 0.5 if v in anel1 else 0.3
        loc, _, _, _ = bvh.find_nearest(v.co.lerp(m, f)); novo[v] = loc
    for v, p in novo.items(): v.co = p
REP['anel_relaxado'] = len(anel1) + len(anel2)

# ---------- 5. pesos
oe = gi.get('outline_espessura')
def poe(v, j):
    """lábio: só cabeça e mandíbula (outros ossos saem); j = peso da mandíbula"""
    esp = v[dl].get(oe) if oe is not None else None
    for g in list(v[dl].keys()):
        if g != oe: del v[dl][g]
    v[dl][JAW] = j; v[dl][HEAD] = 1 - j
    if esp is not None: v[dl][oe] = esp
for lado, cadeia in ((+1, cima), (-1, baixo)):
    for v in cadeia:
        u = projeta(v.co)[0]; canto = max(0.0, 1 - min(u, 1 - u) / 0.06)
        poe(v, 0.5 * canto + (0.0 if lado > 0 else 1.0) * (1 - canto))
for v in anel1:   # o primeiro anel segue o lábio do seu lado, quase todo
    lados = [w for w in (e.other_vert(v) for e in v.link_edges) if w in lab]
    if not lados: continue
    j = sum(jw(w) for w in lados) / len(lados); j0 = jw(v)
    poe(v, 0.8 * j + 0.2 * j0)

# ---------- 5b. a fenda dos lados (embaixo dos olhos) não é boca: lá a borda da mandíbula fica presa à cabeça
# (a boca da folha de modelo vai só de um olho ao outro, na frente). Some aos poucos: a borda e dois anéis.
lados = [v for v in bm.verts if v.is_boundary and jw(v) > 0.05 and v not in lab]
lados_set = set(lados)
a1l = {e.other_vert(v) for v in lados for e in v.link_edges} - lados_set - lab
a2l = {e.other_vert(v) for v in a1l for e in v.link_edges} - lados_set - lab - a1l
def dist_frente(v): return min((v.co - w.co).length for w in lab)
for grupo, fator in ((lados, 0.0), (a1l, 0.35), (a2l, 0.7)):
    for v in grupo:
        d = dist_frente(v); perto_canto = max(0.0, 1 - d / 0.06)     # perto do canto da boca, ainda abre um pouco
        j = jw(v) * max(fator, 0.5 * perto_canto)
        poe(v, j) if v in lados_set else None
        if v not in lados_set:
            esp = v[dl].get(oe) if oe is not None else None
            outros = {g: x for g, x in v[dl].items() if g not in (JAW, oe)}
            s_ = sum(outros.values()) or 1; resto = 1 - j
            for g in list(outros): v[dl][g] = outros[g] / s_ * resto
            v[dl][JAW] = j
            if HEAD not in v[dl].keys() and resto > 0 and not outros: v[dl][HEAD] = resto
REP['lados_presos'] = len(lados); REP['lados_aneis'] = len(a1l) + len(a2l)

# ---------- 6. lábio por dentro: faixa marrom e interior
if 'Kumo_Labio' not in bpy.data.materials:
    m = bpy.data.materials.new('Kumo_Labio'); m.use_nodes = True
    pr = m.node_tree.nodes.get('Principled BSDF'); pr.inputs['Base Color'].default_value = (0, 0, 0, 1)
    pr.inputs['Emission Color'].default_value = COR_LINHA + (1,); pr.inputs['Emission Strength'].default_value = 1.0
for nome in ('Kumo_Labio', 'Kumo_Boca_Interior'):
    if nome not in [x.name for x in me.materials]: me.materials.append(bpy.data.materials[nome])
M_LINHA = me.materials.find('Kumo_Labio'); M_DENTRO = me.materials.find('Kumo_Boca_Interior')
def novo_vert(p, ref):
    v = bm.verts.new(p)
    for g, x in ref[dl].items(): v[dl][g] = x
    for sl in shape_layers: v[sl] = p.copy()
    return v
novas = []
for lado, cadeia in ((+1, cima), (-1, baixo)):
    A_, B_ = {}, {}
    for v in cadeia:
        dentro = -normal_pele(v.co)
        A_[v] = novo_vert(v.co + dentro * LINHA + Vector((0, 0, 0.0008 * lado)), v)
        B_[v] = novo_vert(v.co + dentro * DENTRO + Vector((0, 0, 0.004 * lado)), v)
    for v, w in zip(cadeia, cadeia[1:]):
        if not any(e.other_vert(v) is w for e in v.link_edges): continue      # só onde a borda é contínua
        for quad, mat in (((v, w, A_[w], A_[v]), M_LINHA), ((A_[v], A_[w], B_[w], B_[v]), M_DENTRO)):
            try:
                f = bm.faces.new(quad); f.material_index = mat; f.smooth = True; novas.append(f)
            except ValueError: pass
REP['faces_labio_dentro'] = len(novas)
# a faixa nova tem de seguir o sentido da pele vizinha (a aresta comum aparece em sentidos opostos)
novas_set = set(novas); votos = 0
for f in novas:
    for l in f.loops:
        for g in l.edge.link_faces:
            if g in novas_set: continue
            for l2 in g.loops:
                if l2.edge == l.edge: votos += 1 if l2.vert == l.vert else -1
if votos > 0:
    for f in novas: f.normal_flip()
REP['votos_orientacao'] = votos

# ---------- 7. tira o vermelho da boca pintada na textura perto da linha
im = bpy.data.images.get('kumo_quad_diffuse')
if im: im.filepath = '/home/user/Kumo-Character/kumo-3d-rodin/textures/kumo_quad_diffuse.png'; im.reload()
W, H = im.size; px = np.array(im.pixels[:]).reshape(H, W, 4)
def cor(uv): return px[min(H - 1, max(0, int(uv.y * H))), min(W - 1, max(0, int(uv.x * W))), :3]
def vermelho(c): return c[0] > 0.18 and c[0] > c[1] * 1.35
trocados = 0
perto = [f for f in bm.faces if f not in novas_set and min(projeta(v.co)[2] for v in f.verts) < 0.06]
for _ in range(3):
    for f in perto:
        ruins = [l for l in f.loops if vermelho(cor(l[uvl].uv))]
        if not ruins: continue
        bons = [l2[uvl].uv.copy() for v in f.verts for g in v.link_faces if g not in novas_set
                for l2 in g.loops if l2.vert is v and not vermelho(cor(l2[uvl].uv))]
        bons += [l[uvl].uv.copy() for l in f.loops if l not in ruins]
        if not bons: continue
        for l in ruins:   # o UV bom mais perto (sem cruzar emenda de textura)
            l[uvl].uv = min(bons, key=lambda b: (b - l[uvl].uv).length); trocados += 1
REP['uv_tirados_do_vermelho'] = trocados

# ---------- shape keys: os pontos movidos levam o mesmo deslocamento
for v, p0 in co0.items():
    if not v.is_valid: continue
    d = v.co - p0
    if d.length > 1e-7:
        for sl in shape_layers: v[sl] = v[sl] + d
bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False); print('BOCA', json.dumps(REP, ensure_ascii=False))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA, copy=True)
