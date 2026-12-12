"""Pálpebras do Kumo v9, feitas a partir da própria malha do corpo (estudo da peça olho_fechado, 12/12).

O que a peça ensinou (estudo/palpebra/ficha_palpebra.json):
  - fechada, a pele cobre a cúpula inteira do olho; a linha de fechamento fica perto da base
    (4-9% da altura no canto de dentro) e sobe até 29% no canto de fora, num arco;
  - por isso a pálpebra de cima faz quase todo o trabalho; a de baixo sobe pouco.
Como foi aplicado (nada da peça é colado):
  - a cúpula de cada olho do corpo (a parte pintada de olho) é achada pela cor e ajustada por uma esfera;
  - cada pálpebra é uma casca esférica um pouco acima da cúpula, com a pintura da pele mais próxima;
  - aberta (pose de repouso), a casca fica girada para dentro da testa/bochecha, escondida pela pele;
  - um osso por pálpebra, com a base no centro da esfera do olho, gira a casca no próprio eixo (Y do osso);
  - ação Piscar: 2 quadros fechando, 1 fechado, 3 abrindo (regra do projeto).

  blender -b kumo_v9.blend --python src/palpebras.py -- <saida.blend> <ficha_aplicada.json>
"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector, Matrix, kdtree

a = sys.argv[sys.argv.index('--') + 1:]; OUT, FICHA = a[0], a[1]
sc = bpy.context.scene; o = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = o.data
assert not any(g.name.startswith('palpebra') for g in o.vertex_groups), 'já tem pálpebras'

# ---- perfil da linha de fechamento, medido na peça (t: 0 canto de dentro -> 1 canto de fora; h: altura na cúpula)
PERFIL_T = [0.0, 0.2, 0.4, 0.55, 0.7, 0.85, 1.0]
PERFIL_H = [0.07, 0.04, 0.05, 0.09, 0.14, 0.20, 0.29]
FOLGA = 0.005      # casca acima do ponto mais alto da cúpula (a cúpula foge até ~1,8 cm da esfera)
ESPESSURA = 0.006  # beira da pálpebra
NC = 4             # colunas da pálpebra de cima (poucas: limite de triângulos do Roblox)
NF = 3             # faixas da pálpebra de cima, acima da linha
NC_INF = 3         # colunas da pálpebra de baixo
LINHA_GRAUS = 4.0  # largura da linha escura de fechamento (na peça: 5 a 6 graus)

# ---- cor da textura em cada vértice
img = next(n.image for n in o.material_slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE')
W, H = img.size; px = np.array(img.pixels[:]).reshape(H, W, 4)
uvl = me.uv_layers.active.data; NV = len(me.vertices)
col = np.zeros((NV, 3)); cnt = np.zeros(NV); uv_v = [None] * NV
for l in me.loops:
    u, v = uvl[l.index].uv; col[l.vertex_index] += px[int(np.clip(v % 1 * H, 0, H - 1)), int(np.clip(u % 1 * W, 0, W - 1)), :3]
    cnt[l.vertex_index] += 1
    if uv_v[l.vertex_index] is None: uv_v[l.vertex_index] = (u, v)
col /= np.maximum(cnt, 1)[:, None]
P = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])
viz = [set() for _ in range(NV)]
for e in me.edges: i, j = e.vertices; viz[i].add(j); viz[j].add(i)
verde = (col[:, 1] - col[:, 0]) > 0.06; escuro = col.mean(1) < 0.12
semente = np.where(escuro & (P[:, 2] > 1.3) & (P[:, 1] < -0.1))[0]
meio = float(np.mean([P[semente][P[semente, 0] > np.median(P[semente, 0])][:, 0].mean(), P[semente][P[semente, 0] <= np.median(P[semente, 0])][:, 0].mean()]))

olhos = {}
for lado, sel in (('L', P[semente, 0] > meio), ('R', P[semente, 0] <= meio)):
    reg = set(semente[sel].tolist()); fila = list(reg)
    while fila:
        v = fila.pop()
        for w in viz[v]:
            if w not in reg and not verde[w] and P[w, 2] > 1.25: reg.add(w); fila.append(w)
    idx = np.array(sorted(reg)); Q = P[idx]
    A = np.c_[2 * Q, np.ones(len(Q))]; x = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]; c = x[:3]; r = float(np.sqrt(x[3] + c @ c))
    f = Q.mean(0) - c; f /= np.linalg.norm(f)
    h = np.cross([0, 0, 1], f); h /= np.linalg.norm(h); u = np.cross(f, h)
    if u[2] < 0: h, u = -h, -u
    D = Q - c; fi = np.arctan2(D @ h, D @ f); te = np.arctan2(D @ u, np.hypot(D @ h, D @ f))
    # lado de dentro (do nariz): o extremo em phi mais perto do meio da cabeça
    p_min = Q[np.argmin(fi)]; p_max = Q[np.argmax(fi)]
    dentro = 'min' if abs(p_min[0] - meio) < abs(p_max[0] - meio) else 'max'
    olhos[lado] = dict(idx=idx, c=c, r=r, f=f, h=h, u=u, fmin=float(fi.min()), fmax=float(fi.max()), tmin=float(te.min()), tmax=float(te.max()), dentro=dentro)
    print('CUPULA', lado, len(idx), 'c', c.round(3), 'r', round(r, 3), 'phi', round(math.degrees(fi.min())), round(math.degrees(fi.max())), 'theta', round(math.degrees(te.min())), round(math.degrees(te.max())))

cupula = set(np.concatenate([e['idx'] for e in olhos.values()]).tolist())
pele = [i for i in range(NV) if i not in cupula and P[i, 2] > 1.2 and verde[i] and col[i].mean() > 0.25]   # só pele verde (a borda pintada do olho fica de fora)
kd = kdtree.KDTree(len(pele))
for k, i in enumerate(pele): kd.insert(P[i], k)
kd.balance()


def ponto(e, fi, te, R):
    return e['c'] + R * (math.cos(te) * (math.cos(fi) * e['f'] + math.sin(fi) * e['h']) + math.sin(te) * e['u'])


def theta_linha(e, fi):
    t = (fi - e['fmin']) / (e['fmax'] - e['fmin'])
    if e['dentro'] == 'max': t = 1 - t
    hrel = float(np.interp(np.clip(t, 0, 1), PERFIL_T, PERFIL_H))
    return e['tmin'] + hrel * (e['tmax'] - e['tmin'])


UV_LISO = {}


def uv_liso(alvo, viz=6):
    # pele mais próxima cujo entorno na textura é verde e uniforme
    melhor = None
    for _, k, d in kd.find_n(Vector(alvo), 40):
        u, v = uv_v[pele[k]]; x = int(u % 1 * W); y = int(v % 1 * H)
        bloco = px[max(0, y - viz):y + viz + 1, max(0, x - viz):x + viz + 1, :3]
        if bloco.size == 0: continue
        vd = (bloco[..., 1] - bloco[..., 0] > 0.06).mean(); sd = float(bloco.std(axis=(0, 1)).mean())
        if vd > 0.98 and (melhor is None or sd < melhor[0]): melhor = (sd, (u, v))
    if melhor is None: _, k, _ = kd.find(Vector(alvo)); return uv_v[pele[k]]
    return melhor[1]


def uv_preto(viz=4):
    # pixel preto uniforme: o da pupila (vértice mais escuro da cúpula), conferindo o entorno
    melhor = None
    for i in sorted(cupula, key=lambda i: col[i].mean())[:30]:
        u, v = uv_v[i]; x = int(u % 1 * W); y = int(v % 1 * H)
        bloco = px[max(0, y - viz):y + viz + 1, max(0, x - viz):x + viz + 1, :3]
        m = float(bloco.mean())
        if melhor is None or m < melhor[0]: melhor = (m, (u, v))
    print('UV_PRETO media', round(melhor[0], 3)); return melhor[1]


UV_PRETO = uv_preto()


bm = bmesh.new(); bm.from_mesh(me); uvb = bm.loops.layers.uv.active
dl = bm.verts.layers.deform.verify()
grupos = {}
for lado in olhos:
    for p_ in ('sup', 'inf'):
        nm = f'palpebra_{p_}.{lado}'; grupos[nm] = o.vertex_groups.new(name=nm).index
mw_inv = o.matrix_world.inverted()
ficha = {'perfil_t': PERFIL_T, 'perfil_h': PERFIL_H, 'olhos': {}}
for lado, e in olhos.items():
    R = float(np.linalg.norm(P[e['idx']] - e['c'], axis=1).max()) + FOLGA; marg = math.radians(8)
    fis = np.linspace(e['fmin'] - marg, e['fmax'] + marg, NC + 1)
    tl = [theta_linha(e, fi) for fi in fis]
    topo = e['tmax'] + math.radians(18); base = e['tmin'] - math.radians(18)
    # com poucas colunas a face plana corta a esfera: sobe o raio para a corda passar por fora
    dfi = fis[1] - fis[0]; dth = max(topo - min(tl), max(tl) - base) / NF
    R = R / (math.cos(dfi / 2) * math.cos(dth / 2))
    # casca de cima: da linha até acima do topo (3 faixas) + beira grossa na linha
    lw = math.radians(LINHA_GRAUS)
    linhas_sup = [[ponto(e, fi, t0 + lw + (topo - t0 - lw) * k / NF, R) for fi, t0 in zip(fis, tl)] for k in range(NF + 1)]
    beira = [ponto(e, fi, t0, R) for fi, t0 in zip(fis, tl)]   # faixa escura: da linha até lw acima
    fis_i = np.linspace(fis[0], fis[-1], NC_INF + 1); tl_i = [theta_linha(e, fi) for fi in fis_i]
    linhas_inf = [[ponto(e, fi, base, R - 0.003) for fi in fis_i], [ponto(e, fi, t0 + math.radians(2), R - 0.003) for fi, t0 in zip(fis_i, tl_i)]]
    # abrir: gira a casca para dentro da pele (de cima para cima, de baixo para baixo)
    ang_sup = (e['tmax'] + math.radians(6)) - min(tl)
    ang_inf = max(tl) + math.radians(2) - (e['tmin'] - math.radians(4))
    ax = Vector(e['h']); c = Vector(e['c'])

    def gira(pts, ang):
        Mr = Matrix.Rotation(ang, 3, ax)
        tst = Mr @ Vector(e['u'])   # sinal: o giro positivo tem que levar f na direção de +u para "abrir para cima"
        return Mr, tst

    Mp = Matrix.Rotation(ang_sup, 3, ax)
    if (Mp @ Vector(e['f'])).dot(Vector(e['u'])) < 0: Mp = Matrix.Rotation(-ang_sup, 3, ax); s_sup = -1
    else: s_sup = 1
    Mi = Matrix.Rotation(-s_sup * ang_inf, 3, ax)

    def novo(p, M, grupo, uvx=None):
        q = c + M @ (Vector(p) - c); v = bm.verts.new(mw_inv @ q); v[dl][grupos[grupo]] = 1.0
        return v, (uvx or UV_LISO[grupo])

    def tira(A, B, M, grupo, uvx=None):
        va = [novo(p, M, grupo, uvx) for p in A]; vb = [novo(p, M, grupo, uvx) for p in B]
        for j in range(len(A) - 1):
            fc = bm.faces.new((va[j][0], va[j + 1][0], vb[j + 1][0], vb[j][0]))
            for l, (_, uvv) in zip(fc.loops, (va[j], va[j + 1], vb[j + 1], vb[j])): l[uvb].uv = uvv
        return va, vb

    gs, gi = f'palpebra_sup.{lado}', f'palpebra_inf.{lado}'
    # UV: um ponto só por pálpebra, num trecho liso de pele verde (UV por vértice cruzava ilhas e pegava a tinta do olho)
    for g_, alvo in ((gs, linhas_sup[NF][NC // 2]), (gi, linhas_inf[0][NC // 2])):
        UV_LISO[g_] = uv_liso(alvo)
    prev = None
    for k in range(NF):   # faixas de cima (vértices repetidos nas emendas são soldados depois)
        tira(linhas_sup[k], linhas_sup[k + 1], Mp, gs)
    tira(beira, linhas_sup[0], Mp, gs, UV_PRETO)   # linha de fechamento escura, como o traço da peça
    tira(linhas_inf[0], linhas_inf[1], Mi, gi)
    ficha['olhos'][lado] = {'centro': [round(float(x), 4) for x in e['c']], 'raio': round(e['r'], 4), 'frente': [round(float(x), 3) for x in e['f']],
                            'eixo': [round(float(x), 3) for x in e['h']], 'abrir_sup_graus': round(math.degrees(ang_sup), 1),
                            'abrir_inf_graus': round(math.degrees(ang_inf), 1), 'sinal_fechar_sup': -s_sup, 'canto_de_dentro': e['dentro']}
    e['ang_sup'] = ang_sup; e['ang_inf'] = ang_inf; e['s_sup'] = s_sup

novos = [v for v in bm.verts if not v.link_faces or v.index < 0]
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.index >= NV or v.index < 0], dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if any(v.index >= NV for v in f.verts)])
bm.to_mesh(me); bm.free(); me.update()
# normais para fora da esfera (casca vista de fora)
for p in me.polygons:
    if all(v >= NV for v in p.vertices):
        lado = 'L' if any(f'.L' in o.vertex_groups[g.group].name for g in me.vertices[p.vertices[0]].groups) else 'R'
        cc = Vector(olhos[lado]['c'])
        if p.normal.dot((o.matrix_world @ p.center) - cc) < 0: p.flip()
me.update()

# ---- ossos
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones; mi = rig.matrix_world.inverted()
for lado, e in olhos.items():
    for p_ in ('sup', 'inf'):
        b = eb.new(f'palpebra_{p_}.{lado}'); b.head = mi @ Vector(e['c']); b.tail = mi @ (Vector(e['c']) + Vector(e['h']) * 0.08)
        b.align_roll(mi.to_3x3() @ Vector(e['u'])); b.parent = eb['head']; b.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')

# ---- ação Piscar (2 quadros fechando, 1 fechado, 3 abrindo)
rig.animation_data_create(); ant = rig.animation_data.action
ac = bpy.data.actions.new('Piscar'); ac.use_fake_user = True; rig.animation_data.action = ac
for lado, e in olhos.items():
    for p_, ang, sg in (('sup', e['ang_sup'], -e['s_sup']), ('inf', e['ang_inf'], e['s_sup'])):
        pb = rig.pose.bones[f'palpebra_{p_}.{lado}']; pb.rotation_mode = 'QUATERNION'
        # eixo do osso = h no mundo; girar no Y local do osso
        for fr, k in ((1, 0), (3, 1), (4, 1), (7, 0)):
            pb.rotation_quaternion = Matrix.Rotation(sg * ang * k, 4, 'Y').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=fr)
# confere: no quadro 3 a beira de cima tem que estar na linha (fechado)
rig.animation_data.action = ac; sc.frame_set(3); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).to_mesh()
Pe = np.array([(o.matrix_world @ v.co)[:] for v in ev.vertices])
for lado, e in olhos.items():
    gi_ = o.vertex_groups[f'palpebra_sup.{lado}'].index
    ids = [v.index for v in me.vertices if any(g.group == gi_ for g in v.groups)]
    D = Pe[ids] - e['c']; te = np.degrees(np.arctan2(D @ e['u'], np.hypot(D @ e['h'], D @ e['f'])))
    print('FECHADO', lado, 'theta da casca de cima', round(te.min(), 1), 'a', round(te.max(), 1), '(cúpula', round(math.degrees(e['tmin']), 1), 'a', round(math.degrees(e['tmax']), 1), ')')
    ficha['olhos'][lado]['fechado_theta_min'] = round(float(te.min()), 1)
o.evaluated_get(dg).to_mesh_clear()
rig.animation_data.action = ant; sc.frame_set(1)
tri = sum(len(p.vertices) - 2 for p in me.polygons)
ficha['triangulos'] = tri; print('TRIANGULOS', tri)
json.dump(ficha, open(FICHA, 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
