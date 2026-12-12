"""v9: aplica o estudo da cauda (estudo/cauda) na cauda do PRÓPRIO corpo inteiro. Nenhuma peça é colada.

  blender -b <v9_pesos.blend> --python cauda_corpo.py -- <perfil_enrolada> <perfil_esticada> <cauda_antiga_vertices.npy> <encaixe_cauda.json> <saida.blend> <rel.json>

1. Linha central = espiral da peça encaixada na cauda do corpo (encaixe_cauda.json).
2. Cada ponto da cauda ganha sua posição na linha (superfície mais próxima + continuidade pela malha).
3. Pontes: faces que ligam duas voltas grudadas são cortadas, e cada lado é fechado; pontos do disco grudado voltam para a superfície.
4. Só a ponta (a partir de 76%) é refeita em anéis; a pintura vem dos pontos antigos mais próximos.
5. 26 ossos ao longo da linha (eixo X = normal da espiral); pesos entre 2 ossos vizinhos, alisados só na mesma volta;
   a raiz mistura com os pesos do corpo, e a pele das costas em volta segue o quadril.
6. Ação Cauda_Esticar: 1 enrolada, 24 esticada (peça esticada, alinhada pela ponta), 36 toda reta.
"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector, Quaternion, kdtree
a = sys.argv[sys.argv.index('--') + 1:]
PE, PS, TAILV, ENCJ, SAIDA, REL = a
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import perfil_cauda as pc
N = 26; ZONA = 0.3; CORTE_FRAC = 0.10; PASSO = 0.022; LIM_PONTE = 0.12; MESMA_VOLTA = 0.04
rig = bpy.data.objects['Kumo_Rig']; corpo = bpy.data.objects['Kumo']
enc = json.load(open(ENCJ))
t_, p2, A_, RR, _ = pc.linha2d(PE, enc['reto'], 0.02)
L, M = pc.coloca(p2, enc); s = t_ * enc['esc']; R = RR * enc['esc'] * enc['afina']; TOT = float(s[-1])
NP = Vector((-M[:, 1]).tolist()) * (-1 if enc.get('espelho') else 1)
seg = np.linalg.norm(L[1:] - L[:-1], axis=1); a0 = L[:-1]; ab = L[1:] - a0
def proj(p):
    tt = np.clip(((p - a0) * ab).sum(1) / (ab * ab).sum(1), 0, 1); q = a0 + ab * tt[:, None]; dd = np.linalg.norm(q - p, axis=1)
    rr = np.interp(s[:-1] + tt * seg, s, R); k = int(np.argmin(np.abs(dd - rr) + 0.3 * np.maximum(0, dd - rr * 1.6)))
    return float(dd[k]), float(s[k] + tt[k] * seg[k])
def em(x): return np.array([np.interp(x, s, L[:, k]) for k in range(3)])
def afinar(R_):   # raio medido na peça enrolada tem ondas (voltas encostadas): fica só o afinamento, sempre diminuindo
    y = list(R_); blocos = [[y[0], 1]]
    for v_ in y[1:]:
        blocos.append([v_, 1])
        while len(blocos) > 1 and blocos[-2][0] < blocos[-1][0]:
            a_, b_ = blocos.pop(); c_, d_ = blocos.pop(); blocos.append([(a_ * b_ + c_ * d_) / (b_ + d_), b_ + d_])
    out = np.concatenate([[m] * n for m, n in blocos]); k_ = np.exp(-0.5 * (np.arange(-8, 9) * (s[1] - s[0]) / 0.06) ** 2); k_ /= k_.sum()
    lis = np.convolve(np.pad(out, 8, mode='edge'), k_, mode='valid'); fim = s > TOT - 0.1
    lis[fim] = np.minimum(lis[fim], R_[fim]); return lis
RL = afinar(R)
_c = TOT * CORTE_FRAC; _r0 = float(np.interp(_c, s, RL)); _u = np.clip((s - _c) / (TOT - _c), 0, 1)
RL = np.where(s > _c, _r0 * (1 - 0.5 * (3 * _u ** 2 - 2 * _u ** 3) - 0.0 * _u), RL)   # depois do corte: afina sem parar até 50% na ponta
_p = TOT - 0.07; _f = np.clip((s - _p) / 0.07, 0, 1); RL = RL * np.sqrt(np.clip(1 - _f ** 2, 0.04, 1))   # ponta arredondada
def tang(x):
    v_ = em(min(x + 0.01, TOT)) - em(max(x - 0.01, 0)); return v_ / np.linalg.norm(v_)
_curv = np.array([math.acos(float(np.clip(tang(max(x - 0.015, 0)) @ tang(min(x + 0.015, TOT)), -1, 1))) / 0.03 for x in s])
RL = np.minimum(RL, 0.5 / np.maximum(_curv, 1e-6))   # espiral fechada: raio menor que a curva, senão o lado de dentro do anel se cruza (dobra)

# ---------- 1-2. posição de cada ponto da cauda na linha
bm = bmesh.new(); bm.from_mesh(corpo.data); bm.verts.ensure_lookup_table()
lc = bm.verts.layers.int.new('cauda'); lsv = bm.verts.layers.float.new('sv')
uvl = bm.loops.layers.uv.active
for i in np.load(TAILV).tolist():
    v = bm.verts[i]; v[lc] = 1; v[lsv] = proj(np.array(v.co))[1]
cauda = [v for v in bm.verts if v[lc]]
for it in range(30):   # continuidade pela malha: ponto ligado à volta errada vai para a mediana dos vizinhos
    mud = {}
    for v in cauda:
        nb = [e.other_vert(v)[lsv] for e in v.link_edges if e.other_vert(v)[lc]]
        if nb and abs(v[lsv] - np.median(nb)) > 0.04: mud[v] = float(np.median(nb))
    for v, x in mud.items(): v[lsv] = x
    if not mud: break
print('VOLTA_ERRADA_IT', it)

# ---------- 3. pontes entre voltas grudadas
def spread(f): xs = [v[lsv] for v in f.verts]; return max(xs) - min(xs)
pontes = [f for f in bm.faces if all(v[lc] for v in f.verts) and spread(f) > LIM_PONTE]
bmesh.ops.delete(bm, geom=pontes, context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
print('PONTES_CORTADAS', len(pontes))
puxados = 0
for v in bm.verts:   # disco grudado: ponto longe da linha volta para a superfície
    if not v[lc]: continue
    x = v[lsv]; c_ = em(x); rr = np.interp(x, s, R); w_ = np.array(v.co) - c_; n_ = np.linalg.norm(w_)
    if n_ > 1.4 * rr and x > 0.15: v.co = (c_ + w_ / n_ * 1.1 * rr).tolist(); puxados += 1
print('PUXADOS', puxados)

# ---------- 4. só a ponta em anéis
CORTE = TOT * CORTE_FRAC
uv_v = {}
for f in bm.faces:
    for l in f.loops: uv_v.setdefault(l.vert, l[uvl].uv.copy())
velhos = [(np.array(v.co), uv_v.get(v), v[lsv]) for v in bm.verts if v[lc] and v[lsv] > CORTE - 0.03 and v in uv_v]
OLDT = []   # triângulos da cauda original (posição + UV de cada canto), para passar a pintura por projeção
for f in bm.faces:
    if all(v[lc] and v[lsv] > CORTE - 0.12 for v in f.verts):
        ls_ = list(f.loops)
        for k in range(1, len(ls_) - 1):
            tri = (ls_[0], ls_[k], ls_[k + 1]); OLDT.append(([Vector(l.vert.co) for l in tri], [Vector((l[uvl].uv[0], l[uvl].uv[1], 0)) for l in tri]))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lc] and v[lsv] > CORTE], context='VERTS')   # inclusive onde a ponta velha encostava no corpo
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# ilhas soltas (pedaços do disco) fora
bm.verts.ensure_lookup_table(); vistos = set(); ilhas = []
for v in bm.verts:
    if v in vistos: continue
    pilha = [v]; ilha = []; vistos.add(v)
    while pilha:
        x = pilha.pop(); ilha.append(x)
        for e in x.link_edges:
            w = e.other_vert(x)
            if w not in vistos: vistos.add(w); pilha.append(w)
    ilhas.append(ilha)
ilhas.sort(key=len)
for il in ilhas[:-1]: bmesh.ops.delete(bm, geom=il, context='VERTS')
print('ILHAS_APAGADAS', sum(len(i) for i in ilhas[:-1]))
# laços de borda (só da cauda)
usados = set(); lacos = []
for e0 in [e for e in bm.edges if e.is_boundary]:
    if e0 in usados: continue
    laco = [e0.verts[0]]; v = e0.verts[1]; usados.add(e0)
    while v != laco[0]:
        laco.append(v); prox = [x for x in v.link_edges if x.is_boundary and x not in usados]
        if not prox: break
        usados.add(prox[0]); v = prox[0].other_vert(v)
    lacos.append(laco)
# o laço da ponta é o que tem a maior posição média na linha; os outros (cortes das pontes) são fechados
print('LACOS_SV', [(len(lp), round(min(v[lsv] for v in lp) / TOT, 2), round(max(v[lsv] for v in lp) / TOT, 2), round(float(np.mean([np.linalg.norm(np.array(v.co) - em(CORTE)) for v in lp])), 3)) for lp in lacos])
lacos.sort(key=lambda lp: -np.mean([np.linalg.norm(np.array(v.co) - em(CORTE)) for v in lp]))   # o da ponta é o mais perto do corte
borda = lacos[-1]
for lp in lacos[:-1]:
    r = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and e.verts[0] in set(lp) and e.verts[1] in set(lp)], sides=0)
    bmesh.ops.triangulate(bm, faces=r['faces'])
print('LACOS', [len(lp) for lp in lacos], 'borda_ponta', len(borda), 'sv_medio', round(float(np.mean([v[lsv] for v in borda]) / TOT), 2))
c0 = em(CORTE); T0 = tang(CORTE); R0 = float(np.interp(CORTE, s, RL))
RB = float(np.mean([np.linalg.norm((np.array(v.co) - c0) - T0 * ((np.array(v.co) - c0) @ T0)) for v in borda]))   # raio real da saída do quadril
ALARGA = 0.20
def raio(x):   # raio do tubo: começa no raio da saída do quadril e vai até o perfil da cauda em ALARGA metros (sem lábio nem degrau)
    u_ = min(1.0, max(0.0, (x - CORTE) / ALARGA)); f_ = 1 - u_ * u_ * (3 - 2 * u_)
    return float(np.interp(x, s, RL)) + (RB - R0) * f_
for v in borda:
    v[lsv] = CORTE   # a borda fica onde está, colada no quadril; os anéis é que saem do formato dela
print('RAIO_SAIDA', round(RB, 3), 'raio_cauda_no_corte', round(R0, 3))
ZONA = 1e-6   # sem puxar a malha velha: a transição é feita pelos anéis   # da raiz (que segue o corpo) até o corte, a cauda velha vai virando tubo liso
sb = set(borda); perto = [v for v in bm.verts if v[lc] and CORTE - ZONA < v[lsv] < CORTE and v not in sb]
sobra = [v for v in bm.verts if v[lc] and v[lsv] < CORTE and v not in sb and not v.is_boundary]   # malha velha entre o quadril e a borda: tira pontas soltas
for _ in range(20):
    nc_ = {v: sum((e.other_vert(v).co for e in v.link_edges), v.co * 0) / len(v.link_edges) for v in sobra}
    for v, c in nc_.items(): v.co = v.co * 0.5 + c * 0.5
print('SOBRA_ALISADA', len(sobra))
for v in perto:   # aproxima do tubo perto do corte: tira as dobras que viram vinco escuro na pose reta
    x = v[lsv]; k = 1 - (CORTE - x) / ZONA; k = k * k * (3 - 2 * k); c_ = em(x); T_ = tang(x); w_ = np.array(v.co) - c_; w_ -= T_ * (w_ @ T_)
    alvo = c_ + w_ / max(np.linalg.norm(w_), 1e-6) * raio(x); v.co = (np.array(v.co) * (1 - k) + alvo * k).tolist()
for _ in range(30):
    nc = {v: sum((e.other_vert(v).co for e in v.link_edges), v.co * 0) / len(v.link_edges) for v in perto}
    for v, c in nc.items(): v.co = v.co * 0.5 + c * 0.5
ref = np.array(borda[0].co) - c0; ref -= T0 * (ref @ T0); ref /= np.linalg.norm(ref)
def ang(pnt, c_, T_, r_):
    w_ = pnt - c_; w_ -= T_ * (w_ @ T_); b_ = np.cross(T_, r_); return math.atan2(w_ @ b_, w_ @ r_)
AN = [ang(np.array(v.co), c0, T0, ref) for v in borda]
if np.mean(np.diff(np.unwrap(AN))) < 0: borda.reverse(); AN = AN[::-1]
ACT = np.unwrap(AN); AN = [AN[0] + 2 * math.pi * j / len(AN) for j in range(len(AN))]
ACT = ACT - 2 * math.pi * np.round((ACT - np.array(AN)) / (2 * math.pi))
HB = [float((np.array(v.co) - c0) @ T0) for v in borda]
RHO = [float(np.linalg.norm((np.array(v.co) - c0) - T0 * h)) for v, h in zip(borda, HB)]
def circ_suave(a, n=6):   # média circular com os vizinhos: a borda do quadril é torta (degraus de até 7 cm)
    a = np.array(a, float)
    for _ in range(n): a = 0.25 * np.roll(a, 1) + 0.5 * a + 0.25 * np.roll(a, -1)
    return a
DA = np.array(ACT) - np.array(AN); DA_s = circ_suave(DA); RHO_s = circ_suave(RHO); HB_s = circ_suave(HB)
ALARGA = 0.25
def fl(x): u_ = min(1.0, max(0.0, (x - CORTE) / ALARGA)); return 1 - u_ * u_ * (3 - 2 * u_)   # ângulos iguais: a ordem da borda volta para trás em alguns pontos e dobrava os anéis
PAR = {}; xs = np.concatenate([np.arange(CORTE + 0.03, 0.75 * TOT, 0.03), np.arange(0.75 * TOT, TOT - 0.008, PASSO)]); ant = borda;   # anéis mais juntos só na espiral da ponta
refk = ref; novos = []
for x in xs:
    Tn = tang(x); refk = refk - Tn * (refk @ Tn); refk /= np.linalg.norm(refk); c_ = em(x); bn = np.cross(Tn, refk); rr = raio(x)
    anel = []
    f_ = fl(x); r0 = float(np.interp(x, s, RL))
    for j, a0 in enumerate(AN):   # cada anel sai do formato real da borda do quadril e vira círculo em ALARGA metros
        g_ = f_ ** 4   # só bem junto da borda segue o formato torto; logo depois já é a versão alisada
        da = g_ * DA[j] + (1 - g_) * DA_s[j]; rh = g_ * RHO[j] + (1 - g_) * RHO_s[j]; hb = g_ * HB[j] + (1 - g_) * HB_s[j]
        a_ = a0 + f_ * da; r_ = r0 + f_ * (rh - R0)
        vn = bm.verts.new((c_ + r_ * (math.cos(a_) * refk + math.sin(a_) * bn) + Tn * (f_ * hb)).tolist()); vn[lc] = 1; vn[lsv] = x; PAR[vn] = (x, a0); anel.append(vn)
    for j in range(len(anel)): bm.faces.new((ant[j], ant[(j + 1) % len(anel)], anel[(j + 1) % len(anel)], anel[j]))
    ant = anel; novos += anel
emenda = [v for v in bm.verts if v[lc] and CORTE - 0.15 < v[lsv] < CORTE + 0.08]   # alisa a emenda cauda velha / anéis (sem degrau)
for _ in range(15):
    nc = {v: sum((e.other_vert(v).co for e in v.link_edges), v.co * 0) / len(v.link_edges) for v in emenda if v.link_edges}
    for v, c in nc.items(): v.co = v.co * 0.5 + c * 0.5
bico = bm.verts.new((em(TOT) + tang(TOT) * 0.006).tolist()); bico[lc] = 1; bico[lsv] = TOT; PAR[bico] = (TOT, 0.0); novos.append(bico)
for j in range(len(ant)): bm.faces.new((ant[j], ant[(j + 1) % len(ant)], bico))
bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')   # arestas soltas
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
# aba dobrada na emenda (faces viradas uma contra a outra perto da raiz): relaxa esses vértices e os vizinhos
_rc = Vector(em(0.0).tolist())
for it_ in range(15):
    bm.normal_update()
    dob = [v for v in bm.verts if (v.co - _rc).length < 0.35 and len(v.link_faces) > 1 and not v.is_boundary
           and min(f1.normal.dot(f2.normal) for f1 in v.link_faces for f2 in v.link_faces) < -0.3]
    if not dob: break
    alvo_ = set(dob) | {e.other_vert(v) for v in dob for e in v.link_edges if not e.other_vert(v).is_boundary}
    for _ in range(5):
        nc_ = {v: sum((e.other_vert(v).co for e in v.link_edges), v.co * 0) / len(v.link_edges) for v in alvo_}
        for v, c in nc_.items(): v.co = v.co * 0.4 + c * 0.6
print('ABA_DOBRADA_IT', it_, 'restam', len(dob))
# ---- UV dos anéis: projeta cada face nova na cauda original (triângulo mais próximo) e lê a UV dali: pintura exata, sem emenda
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform, closest_point_on_tri
bv = [c for tr in OLDT for c in tr[0]]; bt = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(OLDT))]
arv = BVHTree.FromPolygons([tuple(c) for c in bv], bt); sn = set(novos)
for f in bm.faces:
    if not any(v in sn for v in f.verts): continue
    def uv_em(co, i_):   # UV do ponto mais próximo dentro do triângulo i_
        P3, U3 = OLDT[i_]; return barycentric_transform(closest_point_on_tri(co, P3[0], P3[1], P3[2]), P3[0], P3[1], P3[2], U3[0], U3[1], U3[2])
    uvs = []
    for l in f.loops:   # cada canto lê a pintura do ponto mais próximo dele na cauda original
        _, _, i_, _ = arv.find_nearest(l.vert.co); uvs.append(uv_em(l.vert.co, i_))
    if max((p_ - q_).length for p_ in uvs for q_ in uvs) > 0.08:   # cantos em ilhas diferentes (costura): usa um triângulo só, por extrapolação
        cen_ = sum((v.co for v in f.verts), Vector()) / len(f.verts); _, _, i_, _ = arv.find_nearest(cen_); P3, U3 = OLDT[i_]
        uvs = [barycentric_transform(closest_point_on_tri(l.vert.co, P3[0], P3[1], P3[2]), P3[0], P3[1], P3[2], U3[0], U3[1], U3[2]) for l in f.loops]
    for l, u3 in zip(f.loops, uvs): l[uvl].uv = (u3.x, u3.y)
    f.smooth = True
print('PONTA_EM_ANEIS', len(xs), 'aneis de', len(AN))
bm.to_mesh(corpo.data); bm.free(); corpo.data.update()
me = corpo.data
EC = np.array([x.value for x in me.attributes['cauda'].data]).astype(bool); SV = np.array([x.value for x in me.attributes['sv'].data])

# ---------- 5. ossos e pesos
r_ = (0.012 / 0.09) ** (1 / (N - 1)); comp = 0.09 * r_ ** np.arange(N); comp *= TOT / comp.sum(); cort = np.concatenate([[0], np.cumsum(comp)])
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for i in range(N):
    b = eb[f'tail_{i + 1:02d}']; b.use_connect = False; b.head = Vector(em(cort[i]).tolist()); b.tail = Vector(em(cort[i + 1]).tolist())
    b.align_roll(NP.cross((b.tail - b.head).normalized())); b.use_connect = i > 0
bpy.ops.object.mode_set(mode='OBJECT')
G = {g.name: g for g in corpo.vertex_groups}
for i in range(N):
    nm = f'tail_{i + 1:02d}'
    if nm in G: corpo.vertex_groups.remove(G[nm])
G = {g.name: g for g in corpo.vertex_groups}; gidx = {g.index: g.name for g in corpo.vertex_groups}
TG = [corpo.vertex_groups.new(name=f'tail_{i + 1:02d}') for i in range(N)]
NV = len(me.vertices); Wt = np.zeros((NV, N))
cen_k = (cort[:-1] + cort[1:]) / 2; sig_k = np.array([1.1 * np.mean(comp[max(i - 1, 0):i + 2]) for i in range(N)])
for vi in np.where(EC)[0]:   # peso gaussiano: cada ponto sente 3 ossos, o tubo dobra em curva e não em quinas
    x = SV[vi]; w = np.exp(-((x - cen_k) / sig_k) ** 2); w[w < 0.02] = 0
    top = np.argsort(-w)[:4]; m = np.zeros(N); m[top] = w[top]; Wt[vi] = m / max(m.sum(), 1e-9)
viz = [[] for _ in range(NV)]
for e in me.edges:
    i_, j_ = e.vertices
    if EC[i_] and EC[j_] and abs(SV[i_] - SV[j_]) < MESMA_VOLTA: viz[i_].append(j_); viz[j_].append(i_)
for _ in range(8):
    Wn = Wt.copy()
    for vi in np.where(EC)[0]:
        if viz[vi]: Wn[vi] = 0.5 * Wt[vi] + 0.5 * Wt[viz[vi]].mean(0)
    Wt = Wn
# raiz: mistura com o corpo vizinho (não-cauda) nos primeiros RAIZ m
RAIZ = 0.22; nc_idx = np.where(~EC)[0]; kdb = kdtree.KDTree(len(nc_idx))
for i in nc_idx: kdb.insert(me.vertices[i].co, int(i))
kdb.balance()
def pesos_corpo(co):
    acc = {}
    for _, j, d in kdb.find_n(co, 6):
        for g in me.vertices[j].groups:
            nm = gidx.get(g.group, '')
            if nm.startswith('tail_') or not nm: continue
            acc[nm] = acc.get(nm, 0) + g.weight / (d + 1e-3)
    t_ = sum(acc.values()) or 1; return {k: v / t_ for k, v in acc.items()} or {'hips': 1.0}
for vi in np.where(EC)[0]:
    v = me.vertices[vi]
    for g in list(v.groups):
        nm = gidx.get(g.group, '')
        if nm and not nm.startswith('tail_'): corpo.vertex_groups[nm].remove([int(vi)])
    f = min(1.0, max(0.0, (SV[vi] - (CORTE - 0.04)) / 0.07)); f = f * f * (3 - 2 * f); w_ = Wt[vi] / max(Wt[vi].sum(), 1e-9)   # o peso da cauda começa na borda (não antes dela): sem quina de tubo rígido na emenda
    for k in np.nonzero(w_ > 0.01)[0]: TG[k].add([int(vi)], float(w_[k] * f), 'REPLACE')
    if f < 1:
        for nm, ww in pesos_corpo(v.co).items():
            if ww > 0.02: corpo.vertex_groups[nm].add([int(vi)], ww * (1 - f), 'REPLACE')
# pele das costas em volta da raiz: segue o quadril, não a coxa (senão vira aba no pulo)
raiz_c = Vector(em(0.0).tolist()); ghip = corpo.vertex_groups['hips']
for vi in nc_idx:
    v = me.vertices[vi]; d = (v.co - raiz_c).length
    if d > 0.16: continue
    f = 1 - d / 0.16
    gs = {gidx[g.group]: g.weight for g in v.groups if gidx.get(g.group)}
    tot = sum(gs.values()) or 1
    for nm, ww in gs.items(): corpo.vertex_groups[nm].add([int(vi)], ww / tot * (1 - f), 'REPLACE')
    ghip.add([int(vi)], gs.get('hips', 0) / tot * (1 - f) + f, 'REPLACE')
# raiz: alisa os pesos pela malha numa bola em volta da raiz (pele do quadril + começo da cauda), para a cauda
# não girar como tubo rígido encaixado (quina, lábio e calombo na emenda). Os vértices na borda da bola ficam fixos.
RAIO_ALISA = 0.24
gidx = {g.index: g.name for g in corpo.vertex_groups}   # inclui os tail_XX criados depois
sel = [vi for vi in range(NV) if (me.vertices[vi].co - raiz_c).length < RAIO_ALISA and (not EC[vi] or SV[vi] < float(xs[0]) - 1e-6)]
ssel = set(sel); nomes = sorted({gidx[g.group] for vi in sel for g in me.vertices[vi].groups if gidx.get(g.group)})
gi_ = {n: k for k, n in enumerate(nomes)}
viz2 = {vi: [] for vi in sel}
for e in me.edges:
    a_, b_ = e.vertices
    if a_ in ssel: viz2[a_].append(b_)
    if b_ in ssel: viz2[b_].append(a_)
todos = ssel | {j for l in viz2.values() for j in l}
Wr = {vi: np.zeros(len(nomes)) for vi in todos}
for vi in todos:
    for g in me.vertices[vi].groups:
        n = gidx.get(g.group)
        if n in gi_: Wr[vi][gi_[n]] = g.weight
MAO = np.array([n.startswith(('dedo', 'metacarpo', 'polegar', 'hand', 'mao')) for n in nomes])
for vi in todos:
    if vi in ssel: Wr[vi][MAO] = 0   # pele do quadril não segue os dedos (a mão só encosta ali)
    Wr[vi] /= max(Wr[vi].sum(), 1e-9)
def top4(w):   # já no limite de 4 ossos dentro do alisamento: cortar depois deixava pontas na emenda
    if (w > 0).sum() > 4: w = w.copy(); w[np.argsort(w)[:-4]] = 0
    return w / max(w.sum(), 1e-9)
for it_ in range(40):
    Wn = {vi: 0.5 * Wr[vi] + 0.5 * np.mean([Wr[j] for j in viz2[vi]], axis=0) if viz2[vi] else Wr[vi] for vi in sel}
    if it_ >= 30: Wn = {vi: top4(w) for vi, w in Wn.items()}
    Wr.update(Wn)
for vi in sel:
    for n, k in gi_.items():
        if Wr[vi][k] > 0.01: corpo.vertex_groups[n].add([int(vi)], float(Wr[vi][k]), 'REPLACE')
        else: corpo.vertex_groups[n].remove([int(vi)])
print('ALISA_RAIZ', len(sel), nomes)
corpo['cauda_tubo_ini'] = float(xs[0])   # onde começa o tubo da cauda (primeiro anel novo); a revisão mede o afundado só daqui para a ponta
bpy.ops.object.select_all(action='DESELECT'); corpo.select_set(True); bpy.context.view_layer.objects.active = corpo
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)

# ---------- 6. enrolar / esticar / reta
u0 = np.array(M[:, 0]); v0 = np.array(M[:, 2])
def angs(pts):
    d_ = pts[1:] - pts[:-1]; an = np.unwrap(np.arctan2(d_ @ v0, d_ @ u0)); return [0.0] + [float(an[i] - an[i - 1]) for i in range(1, N)]
pts_e = np.array([em(x) for x in cort]); ce = angs(pts_e)
Ls = np.array(json.load(open(PS))['L']) * enc['esc']; c2 = Ls.mean(0); _, _, w2 = np.linalg.svd(Ls - c2)
sl = np.concatenate([[0], np.cumsum(np.linalg.norm(Ls[1:] - Ls[:-1], axis=1))]); pos = np.clip(cort - (TOT - sl[-1]), 0, sl[-1])
q2 = np.array([np.interp(pos, sl, Ls[:, k]) for k in range(3)]).T; d2 = q2[1:] - q2[:-1]; a2 = np.unwrap(np.arctan2(d2 @ w2[1], d2 @ w2[0]))
cs = [0.0] + [float(a2[i] - a2[i - 1]) if pos[i] > 0 else 0.0 for i in range(1, N)]
if np.sign(sum(cs[-6:])) != np.sign(sum(ce[-6:])): cs = [-x for x in cs]
RETA = []
for i in range(N):
    b = rig.data.bones[f'tail_{i + 1:02d}']
    if i == 0: RETA.append(Quaternion()); continue
    rel = b.parent.matrix_local.inverted() @ b.matrix_local; y = (rel.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
    RETA.append(Vector((0, 1, 0)).rotation_difference(y))
def pose(fator, reta, sinal):
    for i in range(N):
        pb = rig.pose.bones[f'tail_{i + 1:02d}']; pb.rotation_mode = 'QUATERNION'
        q = Quaternion((1, 0, 0), (cs[i] - ce[i]) * fator * sinal); pb.rotation_quaternion = q.slerp(RETA[i], reta) if reta else q
    bpy.context.view_layer.update()
    if fator > 0: ergue()
    if reta: para_tras(reta)
def para_tras(peso, n_curva=0, incl=-5.0):
    """Pose reta: do osso n_curva+1 em diante, todos apontam numa direção só (para trás, +Y, inclinação incl graus);
    os n_curva primeiros fazem a curva de saída do quadril até essa direção. peso < 1 não mexe (quadros intermediários)."""
    if peso < 1: return
    D = Vector((0, math.cos(math.radians(incl)), math.sin(math.radians(incl))))
    for i in range(N):
        pb = rig.pose.bones[f'tail_{i + 1:02d}']
        W = (rig.matrix_world @ pb.matrix).to_3x3().normalized(); cur = W.col[1].normalized()
        t_ = min(1.0, (i + 1) / (n_curva + 1)); t_ = t_ * t_ * (3 - 2 * t_)
        alvo = cur.slerp(D, t_) if (cur - D).length > 1e-6 else D
        qw = cur.rotation_difference(alvo)
        ql = (W.inverted() @ qw.to_matrix() @ W).to_quaternion()
        pb.rotation_quaternion = pb.rotation_quaternion @ ql
        bpy.context.view_layer.update()
def menor_z():   # ponto mais baixo da superfície (cadeia de ossos menos o raio)
    zs = []
    for i in range(N):
        pb = rig.pose.bones[f'tail_{i + 1:02d}']; h = rig.matrix_world @ pb.tail
        zs.append(h.z - float(np.interp(cort[i + 1], s, R)))
    return min(zs)
CHAO = 0.06
def ergue():
    """Gira a raiz (tail_01) para cima até a cauda inteira ficar acima do chão."""
    pb = rig.pose.bones['tail_01']; base_q = pb.rotation_quaternion.copy()
    d_ = (rig.matrix_world.to_3x3() @ (pb.tail - pb.head)); eixo_m = d_.cross(Vector((0, 0, 1)))
    if eixo_m.length < 1e-6: return
    eixo_l = (pb.bone.matrix_local.to_3x3().inverted() @ (rig.matrix_world.to_3x3().inverted() @ eixo_m)).normalized()
    melhor = None
    for sg in (1, -1):
        for g in range(0, 82, 2):
            pb.rotation_quaternion = Quaternion(eixo_l, math.radians(g * sg)) @ base_q; bpy.context.view_layer.update()
            if menor_z() >= CHAO:
                if melhor is None or g < melhor[0]: melhor = (g, sg)
                break
    g, sg = melhor or (0, 1)
    pb.rotation_quaternion = Quaternion(eixo_l, math.radians(g * sg)) @ base_q; bpy.context.view_layer.update()
    ERGUER[0] = max(ERGUER[0], g)
ERGUER = [0]
def dist_ponta():
    return (rig.pose.bones['tail_26'].tail - rig.pose.bones['tail_01'].head).length
CHAO_ = CHAO; CHAO = -9; pose(1, 0, 1); d1 = dist_ponta(); pose(1, 0, -1); d2_ = dist_ponta(); CHAO = CHAO_; SINAL = 1 if d1 >= d2_ else -1
ac = bpy.data.actions.new('Cauda_Esticar'); ac.use_fake_user = True
rig.animation_data_create(); antiga = rig.animation_data.action; rig.animation_data.action = ac
for fr, f, rt in ((1, 0, 0), (24, 1, 0), (36, 1, 1)):
    pose(f, rt, SINAL)
    for i in range(N): rig.pose.bones[f'tail_{i + 1:02d}'].keyframe_insert('rotation_quaternion', frame=fr)
for i in range(N):
    pb = rig.pose.bones[f'tail_{i + 1:02d}']; pb['curva_enrolada'] = ce[i]; pb['curva_esticada'] = cs[i]
rig.animation_data.action = antiga
for i in range(N): rig.pose.bones[f'tail_{i + 1:02d}'].rotation_quaternion = Quaternion()
rep = {'comprimento_m': round(TOT, 3), 'corte_ponta_frac': CORTE_FRAC, 'aneis_ponta': len(xs), 'pontos_por_anel': len(AN),
       'pontes_cortadas': len(pontes), 'puxados': puxados, 'sinal_esticar': SINAL, 'raiz_erguida_graus': ERGUER[0],
       'triangulos': sum(len(p.vertices) - 2 for p in me.polygons), 'max_ossos_por_vertice': max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices)}
json.dump(rep, open(REL, 'w'), indent=1); print(rep)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
