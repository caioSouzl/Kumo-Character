"""V9-O: esqueleto e pesos de braços, pernas, pés e dedos refeitos (pedido do Caio em 17/12).

  blender -b V9-O/kumo_v9_O.blend --python src/esqueleto_v9o.py -- <saida.blend> <relatorio.json>

Problemas medidos antes (conferencia/esqueleto_antes.json e fotos):
  - os pesos do corpo do v9 foram feitos no automático (calor): parte do braço ficava presa ao tronco, e a coxa
    subia até a barriga;
  - o calcanhar tinha peso da canela: com a perna dobrada ele afundava até 16 mm no chão;
  - os ossos dos dedos vieram do v8 por semelhança e não caíam nos dedos da malha; a mão quase não tinha peso.

Mesma técnica do v8 (v6-dev/bracos-originais): o peso vem da posição ao longo do membro, a transição em cada
junta tem largura proporcional à espessura local, e há suavização pelas arestas. Novo aqui:
  - qual parte é braço, perna ou tronco: cada vértice vai para o osso mais perto que ele "enxerga" (o segmento
    do osso sem a própria malha no caminho). Assim o lado de dentro do braço não fica com o tronco e o tronco
    encostado no braço não vai junto com ele;
  - pé: tudo abaixo do tornozelo é do pé (inclusive o calcanhar), com uma faixa de transição curta acima;
  - dedos: 3 dedos + polegar em cada mão, ossos no meio de cada dedo da malha (pontas achadas na malha). A mão
    esquerda do Rodin tinha 4 dedos; src/mao_esquerda_v9o.py junta os dois do meio antes deste script.
    Peso pela distância pela superfície a partir da ponta de cada dedo.
Não mexe: cauda (ossos, pesos e chaves), cabeça, rosto, pescoço, corretivos. Vértices com qualquer peso nesses
ossos ficam como estão. A malha parada não muda (só ossos e pesos).
"""
import bpy, sys, json, math, heapq
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
rig = bpy.data.objects['Kumo_Rig']; o = bpy.data.objects['Kumo']; me = o.data
REP = {}

P = np.array([v.co[:] for v in me.vertices]); NV = len(P)
viz = [[] for _ in range(NV)]
for e in me.edges:
    i, j = e.vertices; w = float(np.linalg.norm(P[i] - P[j])); viz[i].append((j, w)); viz[j].append((i, w))
bvh = BVHTree.FromPolygons([tuple(v) for v in P], [tuple(p.vertices) for p in me.polygons])
NRM = np.array([v.normal[:] for v in me.vertices])

def smooth01(x): x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)
def geo(srcs, allowed, lim=0.3):
    dist = {i: 0.0 for i in srcs}; f = [(0.0, i) for i in srcs]
    while f:
        d, i = heapq.heappop(f)
        if d > dist[i] or d > lim: continue
        for j, w in viz[i]:
            if j in allowed and d + w < dist.get(j, 9.0): dist[j] = d + w; heapq.heappush(f, (d + w, j))
    return dist

# ------------------------------------------------------------------ juntas (as do v9, ajustadas ao meio do membro)
B = rig.data.bones
J = {n: np.array(B[n].head_local) for n in ('hips', 'spine', 'chest', 'neck')}
for s in 'LR':
    for n in ('shoulder', 'upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot'):
        J[f'{n}.{s}'] = np.array(B[f'{n}.{s}'].head_local)
    J[f'toe.{s}'] = np.array(B[f'foot.{s}'].tail_local)
J0 = {k: v.copy() for k, v in J.items()}

# cotovelo, punho, joelho e tornozelo no meio do membro (no v9 vieram até 7 cm fora do centro).
# Seção do membro perpendicular a ele, na junta; centro = meio da largura nos dois sentidos da seção.
def seg_dist(p, a, b):
    ab = b - a; t = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0, 1); return np.linalg.norm(a + ab * t - p)
def do_membro(cadeia_pts, tronco_pts, raio=0.13):
    """vértices mais perto da cadeia do membro do que do tronco e da outra parte do corpo, e enxergando o osso."""
    out = []
    for i in range(NV):
        p = P[i]; d = min(seg_dist(p, a, b) for a, b in zip(cadeia_pts[:-1], cadeia_pts[1:]))
        if d > raio: continue
        dt = min(seg_dist(p, a, b) for a, b in zip(tronco_pts[:-1], tronco_pts[1:]))
        if dt < d: continue
        out.append(i)
    return out
def centro_secao(idx, p0, ax, larg=0.012):
    q = P[idx]; t = (q - p0) @ ax; sl = q[np.abs(t) < larg]
    if len(sl) < 6: return p0
    u = np.cross(ax, [0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.cross(ax, [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u)
    a = (sl - p0) @ u; b = (sl - p0) @ v
    return p0 + u * (a.min() + a.max()) / 2 + v * (b.min() + b.max()) / 2
TR = [J['hips'], J['spine'], J['chest'], J['neck']]
REP['juntas_movidas_mm'] = {}
for s in 'LR':
    for _ in range(3):
        cad = [J[f'upper_arm.{s}'], J[f'forearm.{s}'], J[f'hand.{s}'], J0[f'hand.{s}'] + (J0[f'hand.{s}'] - J0[f'forearm.{s}']) * 0.3]
        idx = do_membro(cad, TR + [J['hips'], J[f'thigh.{s}']])
        for n, a_, b_ in ((f'forearm.{s}', f'upper_arm.{s}', f'hand.{s}'), (f'hand.{s}', f'forearm.{s}', None)):
            p0 = J[n]; d1 = p0 - J[a_]; d1 /= np.linalg.norm(d1)
            if b_: d2 = J[b_] - p0; d2 /= np.linalg.norm(d2); ax = d1 + d2; ax /= np.linalg.norm(ax)
            else: ax = d1
            J[n] = centro_secao(idx, p0, ax)
        cad = [J[f'thigh.{s}'], J[f'shin.{s}'], J[f'foot.{s}']]
        idx = do_membro(cad, [J['hips'], J['spine'], J['chest']], 0.15)
        p0 = J[f'shin.{s}']; ax = (p0 - J[f'thigh.{s}']) / np.linalg.norm(p0 - J[f'thigh.{s}']) + (J[f'foot.{s}'] - p0) / np.linalg.norm(J[f'foot.{s}'] - p0)
        ax /= np.linalg.norm(ax); J[f'shin.{s}'] = centro_secao(idx, p0, ax)
        # tornozelo: x e y do meio da perna logo acima do pé; a altura fica
        pz = J[f'foot.{s}'].copy(); c = centro_secao(idx, pz + np.array([0, 0, 0.05]), np.array([0, 0, 1.0]))
        J[f'foot.{s}'] = np.array([c[0], c[1], pz[2]])
    # o joelho precisa ficar um pouco à frente da linha quadril-tornozelo: centrado, ele caía 1 a 4 cm atrás dela
    # (perna dobrada para trás no repouso) e o IK dobrava o joelho para trás ao agachar
    A_, K_, T_ = J[f'thigh.{s}'], J[f'shin.{s}'], J[f'foot.{s}']
    u_ = np.clip((A_[2] - K_[2]) / (A_[2] - T_[2]), 0, 1); y_linha = A_[1] + (T_[1] - A_[1]) * u_
    REP.setdefault('joelho_a_frente_mm', {})[s] = round(float((y_linha - K_[1]) * 1000), 1)
    if K_[1] > y_linha - 0.02: J[f'shin.{s}'] = np.array([K_[0], y_linha - 0.02, K_[2]])
    for n in (f'forearm.{s}', f'hand.{s}', f'shin.{s}', f'foot.{s}'):
        REP['juntas_movidas_mm'][n] = round(float(np.linalg.norm(J[n] - J0[n]) * 1000), 1)
    J[f'toe.{s}'] = J0[f'toe.{s}'] + (J[f'foot.{s}'] - J0[f'foot.{s}'])
print('JUNTAS', REP['juntas_movidas_mm'])

# ------------------------------------------------------------------ dedos: pontas na malha
# pontas = mínimos locais de altura dentro da caixa de cada mão (os dedos do Kumo pendem dobrados para baixo).
CAIXA = {'L': ((0.08, 0.34), (-0.28, 0.05), (0.42, 0.70)), 'R': ((-0.62, -0.36), (-0.08, 0.24), (0.42, 0.70))}
def aneis(i, k):
    S = {i}; F = {i}
    for _ in range(k): F = {y for x in F for y, _ in viz[x]} - S; S |= F
    return S
MAO = {}; PONTAS = {}
centro_x = float(J['hips'][0])
for s, (bx, by, bz) in CAIXA.items():
    m = (P[:, 0] > bx[0]) & (P[:, 0] < bx[1]) & (P[:, 1] > by[0]) & (P[:, 1] < by[1]) & (P[:, 2] > bz[0]) & (P[:, 2] < bz[1])
    # a mão esquerda encosta no quadril: abaixo do polegar, o que fica junto ao corpo é quadril, não mão
    lado_corpo = np.abs(P[:, 0] - centro_x) < 0.20
    m &= ~(lado_corpo & (P[:, 2] < 0.53))
    # só a parte ligada à mão (a caixa pega pedaços da coxa)
    cand = set(np.where(m)[0].tolist()); W = J[f'hand.{s}']
    seed = min(cand, key=lambda i: np.linalg.norm(P[i] - W)); comp = {seed}; st = [seed]
    while st:
        x = st.pop()
        for y, _ in viz[x]:
            if y in cand and y not in comp: comp.add(y); st.append(y)
    MAO[s] = comp
    REP.setdefault('mao_vertices', {})[s] = len(comp)
    mins = [i for i in comp if P[i, 2] < W[2] - 0.03 and all(P[j, 2] >= P[i, 2] for j in aneis(i, 3) if j in comp)]
    # o polegar é a ponta mais alta (fica na frente, mais curto); os dedos vão da frente para trás
    # o dedo do meio da esquerda é feito de dois dedos fundidos (src/mao_esquerda_v9o.py): pode ter duas pontas
    # a menos de 2 cm; fica a mais baixa
    mins = sorted(mins, key=lambda i: P[i, 2]); uni = []
    for i in mins:
        if all(np.linalg.norm(P[i] - P[j]) > 0.02 for j in uni): uni.append(i)
    pol = max(uni, key=lambda i: P[i, 2]); dd = sorted([i for i in uni if i != pol], key=lambda i: P[i, 1])
    assert len(dd) == 3, f'mão {s}: esperava 3 dedos + polegar, achei {len(dd)} dedos (rode antes src/mao_esquerda_v9o.py)'
    PONTAS[s] = dd + [pol]
REP['pontas_dos_dedos'] = {s: [np.round(P[i], 3).tolist() for i in v] for s, v in PONTAS.items()}

L_DEDO, L_POL = 0.075, 0.085          # comprimento de cada dedo pela superfície, da ponta até a junta da mão
DEDOS_NOVOS = {}
for s in 'LR':
    tips = PONTAS[s]; G = [geo([t], MAO[s], 0.2) for t in tips]
    dono = {}
    for i in MAO[s]:
        ds = [g.get(i, 9.0) for g in G]; k = int(np.argmin(ds)); dono[i] = (k, ds[k])
    lado = []
    for k, t in enumerate(tips):
        Lk = L_POL if k == len(tips) - 1 else L_DEDO
        pts = []; ws = []
        for b in np.arange(0.01, Lk + 0.001, 0.005):
            q = [i for i, (kk, d) in dono.items() if kk == k and abs(d - b) < 0.006]
            if len(q) >= 3: pts.append(P[q].mean(0)); ws.append(b)
        pts = np.array(pts); c = pts.mean(0); u = np.linalg.svd(pts - c)[2][0]
        if np.dot(u, P[t] - c) < 0: u = -u                       # u: da base para a ponta
        tt = (pts - c) @ u
        base = c + u * tt.min(); ponta = c + u * ((P[t] - c) @ u - 0.008)
        meio = base + (ponta - base) * (0.5 if k < len(tips) - 1 else 0.55)
        lado.append(dict(base=base, meio=meio, ponta=ponta, k=k, L=Lk))
    DEDOS_NOVOS[s] = (lado, G, dono)

NOMES = {s: ['dedo1', 'dedo2', 'dedo3', 'polegar'] for s in 'LR'}     # o Kumo tem 3 dedos + polegar em cada mão
centro_corpo_x = float(J['hips'][0])

bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
# juntas novas nos ossos (o eixo de dobra de cada osso fica o mais perto possível do antigo)
for s in 'LR':
    for n, a_, b_ in ((f'upper_arm.{s}', f'upper_arm.{s}', f'forearm.{s}'), (f'forearm.{s}', f'forearm.{s}', f'hand.{s}'),
                      (f'thigh.{s}', f'thigh.{s}', f'shin.{s}'), (f'shin.{s}', f'shin.{s}', f'foot.{s}'), (f'foot.{s}', f'foot.{s}', f'toe.{s}')):
        z = eb[n].z_axis.copy(); eb[n].head = Vector(J[a_]); eb[n].tail = Vector(J[b_]); eb[n].align_roll(z)
    h = eb[f'hand.{s}']; z = h.z_axis.copy(); h.head = Vector(J[f'hand.{s}']); h.align_roll(z)
    # o alvo do IK fica igual ao pé (o pé copia a rotação dele: no repouso a cópia tem de ser exata)
    pk = eb[f'pe_ik.{s}']; ft = eb[f'foot.{s}']; pk.head = ft.head.copy(); pk.tail = ft.tail.copy(); pk.roll = ft.roll
    jk = eb[f'joelho.{s}']; d = jk.tail - jk.head; jk.head = Vector(J[f'shin.{s}']) + Vector((0, -0.4, 0)); jk.tail = jk.head + d
def rolar(b, n):
    """eixo X local = eixo da dobra: girar +X leva a ponta do osso na direção n (o eixo Z local fica em n)."""
    y = (b.tail - b.head).normalized(); n = Vector(n); z = (n - y * n.dot(y)).normalized(); b.align_roll(z)
for s in 'LR':
    lado = DEDOS_NOVOS[s][0]
    nomes = NOMES[s]
    # mão: do punho até o meio das bases dos dedos
    bases = np.array([d['base'] for d in lado[:-1]]).mean(0)
    h = eb[f'hand.{s}']; h.tail = Vector(bases)
    dentro = Vector((-1.0 if s == 'L' else 1.0, 0.0, 0.0))            # a palma fica virada para o corpo
    mc = eb[f'metacarpo.{s}']; mc.use_connect = False; mc.head = Vector(J[f'hand.{s}']) + (Vector(bases) - Vector(J[f'hand.{s}'])) * 0.3
    mc.tail = Vector(lado[-2]['base']); rolar(mc, dentro)
    for d, nome in zip(lado, nomes):
        for seg, (a_, b_) in ((1, ('base', 'meio')), (2, ('meio', 'ponta'))):
            n = f'{nome}_{seg}.{s}'
            if n not in eb:
                nb = eb.new(n); nb.use_deform = True
            b = eb[n]; b.use_connect = False
            b.head = Vector(d[a_]); b.tail = Vector(d[b_])
            if seg == 1: b.parent = eb[f'hand.{s}']
            else: b.parent = eb[f'{nome}_1.{s}']; b.use_connect = True
            if nome == 'polegar':
                alvo = Vector(np.array([x['base'] for x in lado[:-1]]).mean(0)) - b.head   # o polegar fecha em direção aos dedos
                rolar(b, alvo.normalized())
            else:
                rolar(b, dentro)
bpy.ops.object.mode_set(mode='OBJECT')
B = rig.data.bones
REP['ossos_dos_dedos'] = {b.name: [np.round(b.head_local, 3).tolist(), np.round(b.tail_local, 3).tolist()]
                         for b in B if b.name.startswith(('dedo', 'polegar', 'metacarpo', 'hand'))}

# ------------------------------------------------------------------ quais vértices refazer
gi = {g.index: g.name for g in o.vertex_groups}
DEF = {b.name for b in B if b.use_deform}
FIXOS = ('head', 'neck', 'jaw', 'corr_', 'tail_', 'palpebra', 'lingua', 'olho', 'labio')
TRONCO = ('hips', 'spine', 'chest', 'shoulder.L', 'shoulder.R')
Wv = [dict() for _ in range(NV)]
for v in me.vertices:
    for g in v.groups:
        n = gi[g.group]
        if n in DEF and g.weight > 0: Wv[v.index][n] = g.weight
S = [i for i in range(NV) if Wv[i] and sum(w for n, w in Wv[i].items() if n.startswith(FIXOS)) < 1e-3]
SS = set(S)
REP['vertices_refeitos'] = len(S)

# ------------------------------------------------------------------ rótulo: osso mais perto que o vértice enxerga
def cadeia(*pts): return [(np.array(pts[k]), np.array(pts[k + 1])) for k in range(len(pts) - 1)]
SEG = {'tronco': cadeia(J['hips'], J['spine'], J['chest'], J['neck'])}
for s in 'LR':
    SEG[f'braco.{s}'] = cadeia(J[f'upper_arm.{s}'], J[f'forearm.{s}'], J[f'hand.{s}'], np.array(B[f'hand.{s}'].tail_local))
    SEG[f'ombro.{s}'] = cadeia(J[f'shoulder.{s}'], J[f'upper_arm.{s}'])
    SEG[f'perna.{s}'] = cadeia(J[f'thigh.{s}'], J[f'shin.{s}'], J[f'foot.{s}'], J[f'toe.{s}'])
    SEG[f'quadril.{s}'] = cadeia(J['hips'], J[f'thigh.{s}'])
def mais_perto(p, segs):
    best = (9.0, None, -1)
    for k, (a, b) in enumerate(segs):
        ab = b - a; t = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0, 1); q = a + ab * t; d = np.linalg.norm(p - q)
        if d < best[0]: best = (d, q, k if t > 0 else k - 1)
    return best
# caminho pela superfície a partir do punho: a mão encosta no quadril, mas pela malha o quadril fica longe
TODOS = set(range(NV))
DW = {}
for s in 'LR':
    W = J[f'hand.{s}']; s0 = min(MAO[s], key=lambda i: np.linalg.norm(P[i] - W))
    DW[s] = geo([s0], TODOS, 0.9)
def solto_do_braco(i, s):
    """um vértice do corpo encostado na mão: perto do punho em linha reta, longe dele pela malha"""
    e = float(np.linalg.norm(P[i] - J[f'hand.{s}'])); return DW[s].get(i, 9.0) > 2.0 * e + 0.08
REP['solto_do_braco'] = {}
rotulo = {}
for i in S:
    p = P[i]; cands = []
    for k, segs in SEG.items():
        d, q, sg = mais_perto(p, segs)
        # a mão pende encostada no quadril: um vértice do corpo nunca é da mão (só os vértices da peça da mão)
        if k.startswith('braco') and sg >= 2 and i not in MAO[k[-1]]: continue
        if k.startswith('braco') and sg >= 1 and solto_do_braco(i, k[-1]):
            REP['solto_do_braco'][k] = REP['solto_do_braco'].get(k, 0) + 1; continue
        cands.append((d, k, q))
    cands.sort(key=lambda x: x[0])
    esc = cands[0][1]
    for d, k, q in cands:
        if d > 2.5 * cands[0][0]: break                          # longe demais: fica o mais perto
        dirv = Vector(q - p); L = dirv.length
        if L < 1e-6: esc = k; break
        hit = bvh.ray_cast(Vector(p) + dirv.normalized() * 2e-3, dirv.normalized(), L - 4e-3)
        if hit[0] is None: esc = k; break
    rotulo[i] = esc
for s in 'LR':                                                   # a mão inteira (dedos dobrados) é do braço
    for i in MAO[s]:
        if i in rotulo: rotulo[i] = f'braco.{s}'
grupo = {i: ('tronco' if k.startswith(('tronco', 'ombro', 'quadril')) else k) for i, k in rotulo.items()}
from collections import Counter
REP['rotulos'] = dict(Counter(grupo.values()))

# pertencimento suave (só se espalha pelas arestas: o braço encosta no tronco sem estar ligado a ele)
MEMB = ['braco.L', 'braco.R', 'perna.L', 'perna.R']
m = {k: np.array([1.0 if grupo.get(i) == k else 0.0 for i in range(NV)]) for k in MEMB}
for _ in range(3):
    for k in MEMB:
        x = m[k]; y = x.copy()
        for i in S:
            nb = [j for j, _ in viz[i] if j in SS]
            if nb: y[i] = 0.5 * x[i] + 0.5 * np.mean(x[nb])
        m[k] = y

# ------------------------------------------------------------------ pesos ao longo de cada membro
def parametro(p, pts):
    best = None; acc = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a; l = np.linalg.norm(ab); t = np.clip(np.dot(p - a, ab) / (l * l), 0, 1); d = np.linalg.norm(a + ab * t - p)
        if best is None or d < best[0]: best = (d, acc + t * l)
        acc += l
    return best
def raio_em(idx, pts, s0):
    r = [parametro(P[i], pts)[0] for i in idx if abs(parametro(P[i], pts)[1] - s0) < 0.02]
    return float(np.median(r)) if r else 0.06
REP['juntas'] = {}
novo = {i: {} for i in S}
def junta(peso_dic, i, fator, nomes_val):
    for n, w in nomes_val:
        if w * fator > 0: peso_dic[i][n] = peso_dic[i].get(n, 0.0) + w * fator

for s in 'LR':
    # braço: úmero | antebraço | mão
    pts = [J[f'upper_arm.{s}'], J[f'forearm.{s}'], J[f'hand.{s}'], np.array(B[f'hand.{s}'].tail_local)]
    Ls = [np.linalg.norm(pts[k + 1] - pts[k]) for k in range(3)]; sE, sW = Ls[0], Ls[0] + Ls[1]
    idx = [i for i in S if m[f'braco.{s}'][i] > 0]
    rE, rW = raio_em(idx, pts, sE), raio_em(idx, pts, sW)
    EW = min(1.0 * rE, 0.45 * min(Ls[0], Ls[1])); WW = min(0.8 * rW, 0.45 * Ls[1])
    REP['juntas'][f'braco.{s}'] = dict(raio_cotovelo=round(rE, 3), raio_punho=round(rW, 3), janela_cotovelo=round(EW, 3), janela_punho=round(WW, 3))
    sp = {i: parametro(P[i], pts)[1] for i in idx}
    e = {i: float(smooth01((sp[i] - (sE - EW)) / (2 * EW))) for i in idx}
    h = {i: float(smooth01((sp[i] - (sW - WW)) / (1.5 * WW))) for i in idx}
    for _ in range(6):
        e = {i: 0.5 * e[i] + 0.5 * np.mean([e.get(j, e[i]) for j, _ in viz[i]]) for i in idx}
        h = {i: 0.5 * h[i] + 0.5 * np.mean([h.get(j, h[i]) for j, _ in viz[i]]) for i in idx}
    # dedos: peso pela distância pela superfície a partir da ponta de cada dedo
    lado, G, dono = DEDOS_NOVOS[s]
    for i in idx:
        # a transição suave entre braço e corpo só existe no ombro: do cotovelo para baixo o braço solta do corpo
        if (grupo.get(i) != f'braco.{s}' and sp[i] > 0.6 * sE) or (sp[i] > 0.6 * sE and solto_do_braco(i, s)):
            m[f'braco.{s}'][i] = 0.0; continue
        mm = m[f'braco.{s}'][i]
        w = {f'upper_arm.{s}': 1 - e[i], f'forearm.{s}': e[i] * (1 - h[i]), f'hand.{s}': e[i] * h[i]}
        if i in dono:
            k, d = dono[i]; dd = lado[k]; nome = NOMES[s][k]
            fd = float(smooth01((dd['L'] + 0.012 - d) / 0.03))          # 1 no dedo, 0 na mão
            f2 = float(smooth01((dd['L'] * 0.5 + 0.01 - d) / 0.02))     # falange da ponta
            wh = w[f'hand.{s}']
            w[f'hand.{s}'] = wh * (1 - fd); w[f'{nome}_1.{s}'] = wh * fd * (1 - f2); w[f'{nome}_2.{s}'] = wh * fd * f2
        for n, x in w.items():
            if x > 0: novo[i][n] = novo[i].get(n, 0.0) + mm * x

    # perna: coxa | canela | pé (o pé pela altura: tudo abaixo do tornozelo, calcanhar inclusive)
    pts = [J[f'thigh.{s}'], J[f'shin.{s}'], J[f'foot.{s}']]
    Ls = [np.linalg.norm(pts[1] - pts[0]), np.linalg.norm(pts[2] - pts[1])]; sK = Ls[0]
    idx = [i for i in S if m[f'perna.{s}'][i] > 0]
    rK = raio_em(idx, pts, sK); KW = min(0.9 * rK, 0.45 * min(Ls))
    zA = float(J[f'foot.{s}'][2])
    REP['juntas'][f'perna.{s}'] = dict(raio_joelho=round(rK, 3), janela_joelho=round(KW, 3), tornozelo_z=round(zA, 3))
    sp = {i: parametro(P[i], pts)[1] for i in idx}
    k_ = {i: float(smooth01((sp[i] - (sK - KW)) / (2 * KW))) for i in idx}
    pe = {i: float(smooth01((zA + 0.03 - P[i, 2]) / 0.045)) for i in idx}
    # o peito do pé do Kumo é alto: o que fica à frente da canela, até 8 cm acima do tornozelo, também é pé
    xA, yA = float(J[f'foot.{s}'][0]), float(J[f'foot.{s}'][1])
    rA = float(np.median([np.hypot(P[i, 0] - xA, P[i, 1] - yA) for i in idx if zA + 0.05 < P[i, 2] < zA + 0.07]))
    REP.setdefault('raio_tornozelo', {})[s] = round(rA, 3)
    for i in idx:
        if P[i, 2] < zA + 0.08:
            frente = yA - P[i, 1]                                     # o Kumo olha para -y
            pe[i] = max(pe[i], float(smooth01((frente - rA) / 0.03)) * float(smooth01((zA + 0.08 - P[i, 2]) / 0.03)))
    for _ in range(6):
        k_ = {i: 0.5 * k_[i] + 0.5 * np.mean([k_.get(j, k_[i]) for j, _ in viz[i]]) for i in idx}
    for _ in range(2):
        pe = {i: 0.5 * pe[i] + 0.5 * np.mean([pe.get(j, pe[i]) for j, _ in viz[i]]) for i in idx}
    for i in idx:
        mm = m[f'perna.{s}'][i]
        if P[i, 2] < zA - 0.015: pe[i] = 1.0                       # sola e calcanhar: só o pé
        w = {f'thigh.{s}': (1 - k_[i]) * (1 - pe[i]), f'shin.{s}': k_[i] * (1 - pe[i]), f'foot.{s}': pe[i]}
        for n, x in w.items():
            if x > 0: novo[i][n] = novo[i].get(n, 0.0) + mm * x

# tronco: os pesos antigos só nos ossos do tronco (sem braço e perna); onde não havia, o osso do tronco mais perto
TCH = [('hips', J['hips'], J['spine']), ('spine', J['spine'], J['chest']), ('chest', J['chest'], J['neck'])]
for i in S:
    mt = 1.0 - sum(m[k][i] for k in MEMB)
    if mt <= 1e-6: continue
    w = {n: x for n, x in Wv[i].items() if n in TRONCO}
    if sum(w.values()) < 0.05:
        d = [(mais_perto(P[i], [(a, b)])[0], n) for n, a, b in TCH]; w = {min(d)[1]: 1.0}
    t = sum(w.values())
    for n, x in w.items(): novo[i][n] = novo[i].get(n, 0.0) + mt * x / t

# ------------------------------------------------------------------ grava: até 4 ossos, soma 1
for n in {n for d in novo.values() for n in d}:
    if n not in o.vertex_groups: o.vertex_groups.new(name=n)
vg = {g.name: g for g in o.vertex_groups}
CORPO = set(TRONCO) | {n for d in novo.values() for n in d} | {b.name for b in B if b.name.startswith(('upper_arm', 'forearm', 'hand', 'metacarpo', 'dedo', 'polegar', 'thigh', 'shin', 'foot'))}
for i in S:
    w = sorted(novo[i].items(), key=lambda x: -x[1])[:4]; t = sum(x for _, x in w)
    for n in CORPO:
        if n in vg: vg[n].remove([i])
    for n, x in w:
        if x / t > 1e-4: vg[n].add([i], x / t, 'REPLACE')

rig.data.pose_position = 'POSE'
# o joelho mudou de lugar: o ângulo do polo do IK é refeito para a perna ficar parada no repouso
for b in rig.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0); b.rotation_euler = (0, 0, 0)
rig.animation_data.action = None
def desvio(s):
    bpy.context.view_layer.update(); d = 0.0
    for n in (f'thigh.{s}', f'shin.{s}'):
        d = max(d, rig.pose.bones[n].matrix.to_quaternion().rotation_difference(rig.data.bones[n].matrix_local.to_quaternion()).angle)
    return d
REP['polo_ik_graus'] = {}
for s in 'LR':
    ik = [c for c in rig.pose.bones[f'shin.{s}'].constraints if c.type == 'IK'][0]
    melhor = (9, ik.pole_angle)
    for g in range(-180, 181, 2):
        ik.pole_angle = math.radians(g); d = desvio(s)
        if d < melhor[0]: melhor = (d, ik.pole_angle)
    a0 = melhor[1]
    for g in np.arange(-2, 2.001, 0.05):
        ik.pole_angle = a0 + math.radians(g); d = desvio(s)
        if d < melhor[0]: melhor = (d, ik.pole_angle)
    ik.pole_angle = melhor[1]; REP['polo_ik_graus'][s] = [round(math.degrees(melhor[1]), 2), round(math.degrees(melhor[0]), 4)]
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False, default=lambda x: x.tolist() if hasattr(x, 'tolist') else float(x))
print('ESQUELETO_OK', REP['rotulos'], REP['juntas'])
