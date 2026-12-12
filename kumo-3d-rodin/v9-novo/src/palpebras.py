"""Pálpebras do Kumo v9, feitas a partir da própria malha do corpo (estudo da peça olho_fechado).

Regra do Caio (12/12): a pálpebra é uma pele fina que segue a anatomia real do olho. Ela fica
encolhida em cima e desce até encontrar a de baixo, como num olho humano. Não é uma casca de uma
esfera que não existe: olho e pele são uma superfície só.

Como é feita:
  - fechada, cada ponto da pálpebra fica sobre a superfície real (o raio da malha naquela direção, a partir do
    centro do olho) mais uma folga mínima, achada para nenhum vértice do olho atravessar;
  - debaixo da sobrancelha a pálpebra passa por baixo da pele (TETO), de onde ela sai;
  - a pálpebra de cima tem linhas de vértices; cada linha tem um osso que gira no centro do olho.
    Aberta (repouso), todas as linhas sobem e ficam juntas, dobradas, escondidas debaixo da pele de cima.
    Fechando, elas descem e se abrem sobre o olho até a linha de fechamento;
  - a primeira faixa, na linha de fechamento, é preta (o traço da peça); a pálpebra de baixo sobe pouco;
  - ação Piscar: 2 quadros fechando, 1 fechado, 3 abrindo (regra do projeto).

  blender -b kumo_v9.blend --python src/palpebras.py -- <saida.blend> <ficha_aplicada.json>
"""
import bpy, bmesh, sys, json, math, os
import numpy as np
from mathutils import Vector, Matrix, kdtree
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index('--') + 1:]; OUT, FICHA = a[0], a[1]
sc = bpy.context.scene; o = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = o.data
assert not any(g.name.startswith('palpebra') for g in o.vertex_groups), 'já tem pálpebras'

# ---- perfil da linha de fechamento, medido na peça (t: 0 canto de dentro -> 1 canto de fora; h: altura na cúpula)
PERFIL_T = [0.0, 0.2, 0.4, 0.55, 0.7, 0.85, 1.0]
PERFIL_H = [0.07, 0.04, 0.05, 0.09, 0.14, 0.20, 0.29]
TETO = 0.015       # debaixo da sobrancelha a pele fica longe; a pálpebra não passa disto acima da esfera
NC = 8             # colunas da pálpebra de cima (poucas: limite de triângulos do Roblox)
NF = 3             # faixas da pálpebra de cima, acima da linha
NC_INF = 7         # colunas da pálpebra de baixo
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
_nimg = [n.image for n in o.material_slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'Non-Color' and any(l.to_node.type == 'NORMAL_MAP' for l in n.outputs[0].links)]
NRM = np.array(_nimg[0].pixels[:]).reshape(_nimg[0].size[1], _nimg[0].size[0], 4) if _nimg else None
print('MAPA_NORMAL', bool(_nimg))


def uv_liso(alvo, viz=6):
    # pele mais próxima cujo entorno na textura é verde e uniforme
    melhor = None
    for _, k, d in kd.find_n(Vector(alvo), 120):
        u, v = uv_v[pele[k]]; x = int(u % 1 * W); y = int(v % 1 * H)
        bloco = px[max(0, y - viz):y + viz + 1, max(0, x - viz):x + viz + 1, :3]
        if bloco.size == 0: continue
        vd = (bloco[..., 1] - bloco[..., 0] > 0.06).mean(); sd = float(bloco.std(axis=(0, 1)).mean())
        if NRM is not None:   # o relevo ali também tem que ser liso (normal quase reta e uniforme)
            bn = NRM[max(0, y - viz):y + viz + 1, max(0, x - viz):x + viz + 1, :3]
            sd += 4 * float(bn.std(axis=(0, 1)).mean()) + 2 * float(np.abs(bn.mean(axis=(0, 1)) - [0.5, 0.5, 1.0])[:2].sum())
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



polys = [tuple(p.vertices) for p in me.polygons]
bvh = BVHTree.FromPolygons([Vector(p) for p in P], polys)


def raio_sup(c, d):
    """raio da superfície mais de fora na direção d a partir de c (raio de fora para dentro)."""
    d = Vector(d).normalized(); org = Vector(c) + d * 0.9
    hit = bvh.ray_cast(org, -d, 0.9)
    return 0.9 - hit[3] if hit[0] is not None else None


def direcao(e, fi, te):
    return math.cos(te) * (math.cos(fi) * e['f'] + math.sin(fi) * e['h']) + math.sin(te) * e['u']


def angulos(e, q):
    D = np.atleast_2d(q) - e['c']
    return np.arctan2(D @ e['h'], D @ e['f']), np.arctan2(D @ e['u'], np.hypot(D @ e['h'], D @ e['f']))


def rot(e, ang):
    return Matrix.Rotation(ang, 3, Vector(e['h']))


grupos = {}
mw_inv = o.matrix_world.inverted()
ficha = {'perfil_t': PERFIL_T, 'perfil_h': PERFIL_H, 'regra': 'pele real do olho, dobrada em cima quando aberta', 'olhos': {}}
cabeca = o.vertex_groups['head'].index
bm = bmesh.new(); bm.from_mesh(me); uvb = bm.loops.layers.uv.active; dl = bm.verts.layers.deform.verify()
ossos = {}
ROT, PFECH = [], []
FECH_DE = {}
for lado, e in olhos.items():
    c = e['c']; Q = P[e['idx']]; fiv, tev = angulos(e, Q); rv = np.linalg.norm(Q - c, axis=1)
    marg = math.radians(8); fis = np.linspace(e['fmin'] - marg, e['fmax'] + marg, NC + 1)

    def local(fi, lado_):
        s = np.abs(fiv - fi) < 0.25
        if s.sum() < 3: s = np.argsort(np.abs(fiv - fi))[:5]
        return float(tev[s].max()) if lado_ == 'top' else float(tev[s].min())

    def linha_local(fi):
        t = (fi - e['fmin']) / (e['fmax'] - e['fmin'])
        if e['dentro'] == 'max': t = 1 - t
        hrel = float(np.interp(np.clip(t, 0, 1), PERFIL_T, PERFIL_H))
        a, b = local(fi, 'bot'), local(fi, 'top'); return a + hrel * (b - a)

    tops = [local(fi, 'top') + math.radians(6) for fi in fis]
    bots = [local(fi, 'bot') - math.radians(6) for fi in fis]
    lin = [linha_local(fi) for fi in fis]
    # a linha de fechamento é um arco liso (na peça é um traço contínuo): suaviza por uma parábola em phi
    lin = list(np.polyval(np.polyfit(fis, lin, 2), fis))
    lw = math.radians(LINHA_GRAUS)
    # linhas de theta (fechada): sup[0]=linha, sup[1]=fim do traço preto, ..., sup[-1]=topo (fixo, debaixo da sobrancelha)
    th_sup = [lin] + [[l + lw + (t - l - lw) * k / NF for l, t in zip(lin, tops)] for k in range(NF + 1)]
    fis_i = np.linspace(fis[0], fis[-1], NC_INF + 1)
    pl = np.polyfit(fis, lin, 2)
    th_inf = [[local(fi, 'bot') - math.radians(6) for fi in fis_i], list(np.polyval(pl, fis_i) + math.radians(2))]

    Ud = (Q - c) / rv[:, None]
    cel = max(fis[1] - fis[0], max(np.max(np.array(tops) - np.array(lin)) / (NF + 1), 0.0)) * 0.75

    def pontos(fis_, ths, folga):
        # envelope local: a superfície real naquela direção, ou o vértice do olho mais alto ali perto
        # (assim a face plana entre dois pontos não corta o olho), mais a folga
        out = []
        for fi, te in zip(fis_, ths):
            d = direcao(e, fi, te); rs = raio_sup(c, d) or e['r']
            perto = Ud @ d > math.cos(cel); rl = float(rv[perto].max()) if perto.any() else 0.0
            out.append(c + d * (max(min(rs, e['r'] + TETO), rl) + folga))
        return np.array(out)

    def malha_fechada(folga):
        L = [pontos(fis, th, folga) for th in th_sup] + [pontos(fis_i, th, folga - 0.002) for th in th_inf]
        V = []; F = []
        for a, b in ((k, k + 1) for k in range(len(th_sup) - 1)):
            off = len(V)
            for p in L[a]: V.append(Vector(p))
            for p in L[b]: V.append(Vector(p))
            n = NC + 1; F += [(off + j, off + j + 1, off + n + j + 1, off + n + j) for j in range(NC)]
        off = len(V); n = NC_INF + 1
        for p in L[-2]: V.append(Vector(p))
        for p in L[-1]: V.append(Vector(p))
        F += [(off + j, off + j + 1, off + n + j + 1, off + n + j) for j in range(NC_INF)]
        return L, BVHTree.FromPolygons(V, F)

    # folga mínima: nenhum vértice do olho pode ficar fora da pálpebra fechada
    for folga in np.arange(0.001, 0.04, 0.001):
        L, bl = malha_fechada(folga); fura = 0
        for q, r_ in zip(Q, rv):
            d = Vector(q - c).normalized(); hit = bl.ray_cast(Vector(c), d, 1.0)
            if hit[0] is not None and hit[3] < r_ - 0.001: fura += 1

        if fura == 0: break
    folga += 0.001; L, bl = malha_fechada(folga)   # 1 mm a mais de margem
    print('FOLGA', lado, round(float(folga), 3), 'furos', fura)
    if os.environ.get('DEP'):
        L4, bl4 = malha_fechada(0.004)
        for q, r_ in zip(Q, rv):
            d = Vector(q - c).normalized(); hit = bl4.ray_cast(Vector(c), d, 1.0)
            if hit[0] is None or hit[3] < r_ + 0.001:
                fi_, te_ = angulos(e, q); lt = linha_local(float(fi_[0]))
                print('  FURO phi %.0f theta %.0f linha %.0f topo %.0f prof %s' % (math.degrees(fi_[0]), math.degrees(te_[0]), math.degrees(lt), math.degrees(local(float(fi_[0]), 'top')), None if hit[0] is None else round(r_ - hit[3], 3)))

    # abrir: cada linha sobe (gira no eixo h) até a dobra em cima, escondida debaixo da pele
    sinal = 1 if (rot(e, 0.3) @ Vector(e['f'])).dot(Vector(e['u'])) > 0 else -1

    def escondida(pts, ang):
        M = rot(e, sinal * ang)
        for p in pts:
            q = Vector(c) + M @ Vector(p - c); rq = (q - Vector(c)).length; rs = raio_sup(c, q - Vector(c))
            if rs is None or rs < rq + 0.002: return False
        return True

    th_topo_c = float(np.mean(tops)); angs = []
    moveis = len(L[:len(th_sup)]) - 1
    for k in range(moveis):
        alvo = th_topo_c + math.radians(2 + (moveis - k))      # dobra: as linhas de baixo ficam um pouco mais acima
        a = max(0.0, alvo - float(np.mean(th_sup[k])))
        while not escondida(L[k], a) and a < math.radians(150): a += math.radians(1)
        angs.append(a)
    a_inf = max(0.0, float(np.mean(th_inf[1])) - (float(np.mean(th_inf[0])) - math.radians(2)))
    while not escondida(L[-1], -a_inf) and a_inf < math.radians(90): a_inf += math.radians(1)
    print('ABRIR', lado, [round(math.degrees(x)) for x in angs], 'baixo', round(math.degrees(a_inf)))

    # vértices na posição aberta (repouso); cada linha no seu osso, a do topo e a de baixo presas na cabeça
    def linha_vs(pts, ang, osso, uvx):
        M = rot(e, sinal * ang); vs = []
        if osso not in grupos and osso != 'head': grupos[osso] = o.vertex_groups.new(name=osso).index
        g = cabeca if osso == 'head' else grupos[osso]
        for p in pts:
            v = bm.verts.new(mw_inv @ (Vector(c) + M @ Vector(p - c))); v[dl][g] = 1.0; vs.append(v)
            ROT.append(M.copy()); PFECH.append(Vector(p)); FECH_DE[v] = Vector(p)   # giro de abrir e posição fechada, na ordem de criação
        return vs

    def faixa(A, B, uvv, k=0):
        # UV num quadradinho minúsculo em volta do ponto: a cor fica a mesma, mas as tangentes existem
        # (com todos os cantos no mesmo ponto o mapa de normais fica sem direção e mancha a pálpebra lisa)
        du = 0.0002 / max(len(A) - 1, 1)
        for j in range(len(A) - 1):
            f_ = bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
            for l, (a_, b_) in zip(f_.loops, ((j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1))):
                l[uvb].uv = (uvv[0] + a_ * du, uvv[1] + b_ * 0.00005)
            # o lado de fora é decidido na forma FECHADA (aberta, as linhas estão dobradas e a face pode virar)
            q = [FECH_DE[v] for v in f_.verts]; cen = sum(q, Vector()) / 4
            if (q[2] - q[0]).cross(q[3] - q[1]).dot(cen - Vector(c)) < 0: f_.normal_flip()

    gs, gi = f'palpebra_sup.{lado}', f'palpebra_inf.{lado}'
    UV_LISO[gs] = uv_liso(L[len(th_sup) - 1][NC // 2]); UV_LISO[gi] = uv_liso(L[-2][NC_INF // 2])
    nomes = [f'palpebra_sup_{k}.{lado}' for k in range(moveis)]
    rows = [linha_vs(L[k], angs[k], nomes[k], None) for k in range(moveis)] + [linha_vs(L[moveis], 0, 'head', None)]
    faixa(rows[0], rows[1], UV_PRETO)
    for k in range(1, moveis): faixa(rows[k], rows[k + 1], UV_LISO[gs], k)
    rb = linha_vs(L[-2], 0, 'head', None); rt = linha_vs(L[-1], -a_inf, gi, None)
    faixa(rb, rt, UV_LISO[gi])
    ossos[lado] = [(n_, sinal * a) for n_, a in zip(nomes, angs)] + [(gi, -sinal * a_inf)]
    ficha['olhos'][lado] = {'centro': [round(float(x), 4) for x in c], 'raio': round(e['r'], 4), 'folga_m': round(float(folga), 3),
                            'abrir_graus': [round(math.degrees(a), 1) for a in angs], 'abrir_baixo_graus': round(math.degrees(a_inf), 1),
                            'canto_de_dentro': e['dentro']}
    e['L'] = L

bm.to_mesh(me); bm.free(); me.update()
# pálpebra lisa (sombreamento suave, sem triângulos a mais), pedido do Caio
for p in me.polygons:
    if all(v >= NV for v in p.vertices): p.use_smooth = True
me.update()
# a malha tem normais personalizadas (do Rodin): as faces novas precisam das suas, lisas
# (média das normais das faces da pálpebra em cada vértice); as do corpo ficam como estavam
cn = [Vector(n.vector) for n in me.corner_normals]
# normais calculadas na forma FECHADA (aberta, as linhas estão dobradas) e giradas de volta para o repouso:
# o osso gira a normal junto com o vértice, então fechada ela fica a normal lisa da pálpebra
acc = {}
for p in me.polygons:
    if all(v >= NV for v in p.vertices):
        q = [PFECH[v - NV] for v in p.vertices]
        n = (q[2] - q[0]).cross(q[3] - q[1]) if len(q) == 4 else (q[1] - q[0]).cross(q[2] - q[0])
        if n.dot(sum(q, Vector()) / len(q) - Vector(olhos['L' if (sum(q, Vector()) / len(q) - Vector(olhos['L']['c'])).length < (sum(q, Vector()) / len(q) - Vector(olhos['R']['c'])).length else 'R']['c'])) < 0: n = -n
        for v in p.vertices: acc[v] = acc.get(v, Vector()) + n
mw3i = o.matrix_world.to_3x3().inverted()
for p in me.polygons:
    if all(v >= NV for v in p.vertices):
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; cn[li] = (mw3i @ (ROT[vi - NV] @ acc[vi].normalized())).normalized()
me.normals_split_custom_set(cn); me.update()

# ---- ossos (um por linha da pálpebra), base no centro do olho, eixo h
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones; mi = rig.matrix_world.inverted()
for lado, e in olhos.items():
    for n_, _ in ossos[lado]:
        b = eb.new(n_); b.head = mi @ Vector(e['c']); b.tail = mi @ (Vector(e['c']) + Vector(e['h']) * 0.08)
        b.align_roll(mi.to_3x3() @ Vector(e['u'])); b.parent = eb['head']; b.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')

# ---- ação Piscar: fechar = desfazer o giro de abrir
rig.animation_data_create(); ant = rig.animation_data.action
ac = bpy.data.actions.new('Piscar'); ac.use_fake_user = True; rig.animation_data.action = ac
for lado in olhos:
    for n_, a in ossos[lado]:
        pb = rig.pose.bones[n_]; pb.rotation_mode = 'QUATERNION'
        for fr, k in ((1, 0), (3, 1), (4, 1), (7, 0)):
            pb.rotation_quaternion = Matrix.Rotation(-a * k, 4, 'Y').to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=fr)

# ---- conferência: aberto escondido, fechado cobrindo, meio sem furar demais
def avaliado(fr):
    rig.animation_data.action = ac; sc.frame_set(fr); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).to_mesh()
    Pe = np.array([(o.matrix_world @ v.co)[:] for v in ev.vertices]); o.evaluated_get(dg).to_mesh_clear(); return Pe
novos = np.arange(NV, len(me.vertices))
for fr in (1, 2, 3):
    Pe = avaliado(fr); fora = 0
    for i in novos:
        lado = 'L' if np.linalg.norm(Pe[i] - olhos['L']['c']) < np.linalg.norm(Pe[i] - olhos['R']['c']) else 'R'
        c = olhos[lado]['c']; rs = raio_sup(c, Pe[i] - c)
        if rs is not None and np.linalg.norm(Pe[i] - c) > rs + 0.0005: fora += 1
    print('QUADRO', fr, 'vertices da palpebra fora da pele original', fora, 'de', len(novos))
    ficha[f'fora_da_pele_q{fr}'] = fora
rig.animation_data.action = ant; sc.frame_set(1)
# sem ação, a pose fica a do último quadro avaliado (fechado): volta os ossos para o repouso (aberto)
for lado in olhos:
    for n_, _ in ossos[lado]: rig.pose.bones[n_].rotation_quaternion = (1, 0, 0, 0)
tri = sum(len(p.vertices) - 2 for p in me.polygons)
ficha['triangulos'] = tri; print('TRIANGULOS', tri)
json.dump(ficha, open(FICHA, 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
