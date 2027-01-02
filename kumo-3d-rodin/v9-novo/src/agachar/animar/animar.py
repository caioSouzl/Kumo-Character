"""Anima o agachar a partir das poses principais e grava numa CÓPIA do oficial e1e10. Nada existente é gravado por cima.
  blender -b <kumo_v9_O_corrigido_e1e10.blend> --python src/agachar/animar/animar.py -- <poses.json> <peso.npz> <pasta temporária> <copia nova.blend>
Só acrescenta a ação O_Agachar_2, com os canais da O_Agachar e a direção dos joelhos. Não toca em pesos, ossos, malha, formas nem nas 43 ações.
Para sem gravar se a base não for o e1e10 (md5) ou se a saída já existir.
  Corpo: cada parte passa pelas poses no seu tempo (o quadril primeiro, depois coluna, peito e cabeça). Pés: presos no chão.
  Mãos: enquanto apoiadas, seguem a pele da perna onde encostam; antes e depois, o braço se move livre, e a troca é gradual."""
import bpy, sys, os, json, math, hashlib, runpy, numpy as np; from mathutils import Matrix, Vector, Quaternion; from mathutils.bvhtree import BVHTree; from mathutils.geometry import barycentric_transform
CFG, PESO, P, OUT = sys.argv[sys.argv.index('--') + 1:]; OUT = os.path.realpath(OUT); md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); NOME = 'O_Agachar_2'
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
if md5(bpy.data.filepath) != 'ba29a7ba9d5db93b85820846bfa25f55': para('a base não é o e1e10')
if os.path.lexists(OUT): para('a saída já existe')
if NOME in bpy.data.actions: para('a ação já existe')
C = json.load(open(CFG)); json.dump({}, open(f'{P}/_v.json', 'w')); sys.argv = ['x', '--', f'{P}/_v.json', PESO, f'{P}/_v']; G = runpy.run_path('src/agachar/poses.py'); PB, RB, ob, rig, up, BASE, M0, malha = (G[k] for k in ('PB', 'RB', 'ob', 'rig', 'up', 'BASE', 'M0', 'malha')); montar, mao_ate, mundo = G['montar'], G['mao_ate'], G['mundo']; rad = math.radians
FIM = 60; T = {'Em_pe': 0, 'Prepara': 6, 'Desce': 12, 'Chega': 18, 'Fica': 25, 'Fica_': 36, 'Empurra': 43, 'Sobe': 50, 'Em_pe_': 57}   # quadro de cada pose, a 24 por segundo
ATRASO = {'desce': 0, 'recua': 0, 'lado': 0, 'giro0': 0, 'joelhoE': 0, 'joelhoD': 0, 'bacia': 0, 'coluna': 1, 'giro1': 1, 'peito': 1.5, 'giro2': 1.5, 'pescoco': 2.5, 'cabeca': 2.5, 'cauda': 2}


def suave(x, y):   # curva pelos pontos sem passar deles (Fritsch-Carlson): parte e chega devagar
    x, y = np.array(x, float), np.array(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    def f(t): t = min(max(t, x[0]), x[-1]); i = min(np.searchsorted(x, t, 'right') - 1, len(h) - 1); s = (t - x[i]) / h[i]; return float((1 + 2 * s) * (1 - s) ** 2 * y[i] + s * (1 - s) ** 2 * h[i] * m[i] + s * s * (3 - 2 * s) * y[i + 1] + s * s * (s - 1) * h[i] * m[i + 1])
    return f


pose = lambda k: C[k.strip('_')]
# joelhos do Parado, para as pernas saírem e voltarem exatamente à pose em pé
pj = [math.degrees(math.atan2(s * d.x, -d.y)) for l, s in (('L', 1), ('R', -1)) for d in [M0[f'joelho.{l}'].translation - (M0[f'thigh.{l}'].translation + M0[f'pe_ik.{l}'].translation) / 2]]
def canal(k, n):
    p = pose(k)
    if 'acao' in p: return pj['ED'.index(n[-1])] if n[:6] == 'joelho' else 0
    if n[:6] == 'joelho': return p['joelhos']['ED'.index(n[-1])]
    if n[:4] == 'giro': return p.get('gira', [0, 0, 0])[int(n[4])]
    return p['cauda'][0] if n == 'cauda' else p.get(n, 0)
F = {}
for n, a in ATRASO.items(): F[n] = suave([0] + [T[k] + a for k in T if k != 'Em_pe'], [canal(k, n) for k in T])
VD = [F['desce'](t + .5) - F['desce'](t - .5) for t in range(-8, FIM + 9)]; vel = lambda t: float(np.interp(t, range(-8, FIM + 9), VD))
sino = lambda t, a, b: 0 if t <= a or t >= b else math.sin(math.pi * (t - a) / (b - a)) ** 2; rampa = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(min(max((t - a) / (b - a), 0), 1))


def corpo(t):
    r = .5 * sino(t, 24, 36)   # respira enquanto fica
    return {'desce': F['desce'](t) - 3 * r, 'recua': F['recua'](t), 'lado': F['lado'](t), 'gira': [F[f'giro{i}'](t) for i in range(3)], 'bacia': F['bacia'](t), 'coluna': F['coluna'](t) - 1.2 * r, 'peito': F['peito'](t) - 1.6 * r, 'pescoco': F['pescoco'](t) + 1.5 * r, 'cabeca': F['cabeca'](t) - r, 'joelhos': [F['joelhoE'](t), F['joelhoD'](t)], 'pes': {'abre': 0, 'vira': [0, 0]}, 'cauda': [F['cauda'](t), 22 * vel(t - 4) / 25]}


# 1. braços: giros de cada pose, no espaço do osso de cima
BR = [f'{n}.{l}' for l in 'LR' for n in ('upper_arm', 'forearm', 'hand', 'dedo1_1', 'dedo1_2', 'dedo2_1', 'dedo2_2', 'dedo3_1', 'dedo3_2', 'polegar_1', 'polegar_2')]; Q = {}
for k in C: montar(C[k]); Q[k] = {n: PB[n].matrix_basis.to_quaternion() for n in BR}
CH = {k: i for i, k in enumerate(T)}
def giro(n, t, atraso):   # curva suave por cada componente, com o quatérnio sempre do mesmo lado
    if (n, atraso) not in F:
        q = [Q[k.strip('_')][n].copy() for k in T]
        for i in range(1, len(q)): q[i].negate() if q[i].dot(q[i - 1]) < 0 else None
        F[n, atraso] = [suave([0] + [T[k] + atraso for k in T if k != 'Em_pe'], [x[c] for x in q]) for c in range(4)]
    return Quaternion([f(t) for f in F[n, atraso]]).normalized()


# 2. apoio: onde cada mão encosta na perna, na pose Fica
gn = {g.index: g.name for g in ob.vertex_groups}; dono = [max(((g.weight, gn[g.group]) for g in v.groups if gn[g.group] in PB), default=(0, ''))[1] for v in ob.data.vertices]; montar(C['Fica']); VF = malha(); AP = {}
for l in 'LR':
    mao = [i for i, d in enumerate(dono) if d.endswith('.' + l) and d.split('_')[0].split('.')[0] in ('hand', 'dedo1', 'dedo2', 'dedo3', 'metacarpo')]; perna = [i for i, d in enumerate(dono) if d in (f'thigh.{l}', f'shin.{l}', f'joelho_extra.{l}')]
    pf = [q for f in ob.data.polygons if all(v in set(perna) for v in f.vertices) for q in [(f.vertices[0], f.vertices[i], f.vertices[i + 1]) for i in range(1, len(f.vertices) - 1)]]; bv = BVHTree.FromPolygons([Vector(v) for v in VF], pf); z = []
    for d, i, a, k in sorted((bv.find_nearest(Vector(VF[i]))[3], i, bv.find_nearest(Vector(VF[i]))[0], bv.find_nearest(Vector(VF[i]))[2]) for i in mao)[:24]: z.append((pf[k], barycentric_transform(a, *[Vector(VF[v]) for v in pf[k]], Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))))
    tri = np.array([q for q, _ in z]); bc = np.array([b[:] for _, b in z]); pele = lambda X, tri=tri, bc=bc: np.einsum('ij,ijk->ik', bc, X[tri]); AP[l] = (pele, pele(VF), PB[f'hand.{l}'].matrix.copy(), mao, pf); print('apoio', l, 'até', round(d * 1000), 'mm da mão')
def no_limite(n, q):   # guarda o giro já dentro do limite da junta: a pose não muda, porque o esqueleto já corta aí
    c = next(c for c in PB[n].constraints if c.type == 'LIMIT_ROTATION'); e = q.to_euler(c.euler_order); [setattr(e, k, min(max(getattr(e, k), getattr(c, 'min_' + k)), getattr(c, 'max_' + k))) for k in 'xyz']; return e.to_quaternion()
def segue(A, X):   # movimento rígido que leva a pele A até X
    a, x = A.mean(0), X.mean(0); U, _, Vt = np.linalg.svd((A - a).T @ (X - x)); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); R = Vt.T @ D @ U.T; return Matrix.Translation(Vector(x)) @ Matrix(R.tolist()).to_4x4() @ Matrix.Translation(-Vector(a))
SOLTA = {'L': (40, 48), 'R': (43, 52)}; PEGA = {'L': (11, 18), 'R': (11, 18)}; DEDOS = 2   # os dedos soltam 2 quadros depois do punho
vd = lambda q, s: Vector((s * q[0], -q[1], q[2])); CT = {l: pose('Fica')['cotovelos'][k] for l, k in (('L', 'E'), ('R', 'D'))}


# 3. olhos e piscada: os olhos saem 2 quadros antes da cabeça; a piscada usa a pálpebra fechada da O_Agachar
FC = {(c.data_path, c.array_index): c for l in bpy.data.actions['O_Agachar'].layers for s in l.strips for b in s.channelbags for c in b.fcurves}; OSSOS = {}
PROPS = {k: c for k, c in FC.items() if not k[0].startswith('pose.bones')}   # propriedades do esqueleto (a trava da cabeça), iguais às do Parado
for dp, _ in FC:
    if dp.startswith('pose.bones'): OSSOS.setdefault(dp.split('"')[1], set()).add(dp.split('.')[-1])
OSSOS['joelho.L'] = OSSOS['joelho.R'] = {'location'}   # a direção do joelho, que a O_Agachar não grava
OLHAR = suave([0, 2, 6, 14, 20, 24, 36, 40, 48, FIM], [0, 0, -.30, -.34, -.12, 0, 0, .10, 0, 0]); PISCA = 8; FECHA = [0, .4, .8, 1, .66, .33, 0]   # 2 quadros fechando, 1 fechado, 3 abrindo
def folga(t, l):   # na subida a pele da perna muda de forma: aproxima a mão o que faltar para continuar encostada
    return ENC.get((l, t), Vector())
ENC = {}
QD = []; falta = {'L': 0., 'R': 0.}
for t in range(FIM + 1):
    if t in (0, FIM): montar(C['Em_pe']); QD.append({b.name: BASE[b.name].copy() for b in PB}); continue
    for volta in range(3 if 36 < t <= SOLTA['R'][0] + 1 else 1):
        montar(corpo(t)); X = malha()
        for l, k, s in (('L', 'E', 1), ('R', 'D', -1)):
            a0 = 0 if l == 'L' else 1; livre = {n: giro(n, t, a0 + (1 if 'forearm' in n else 2 if 'hand' in n else 3 if n[0] in 'dp' else 0)) for n in BR if n.endswith(l)}; w = rampa(t, *PEGA[l]) * (1 - rampa(t, *SOLTA[l])); wd = rampa(t, *PEGA[l]) * (1 - rampa(t - DEDOS, *SOLTA[l])); preso = None
            if w > 0:
                pele, A, h, mao, pf = AP[l]; M = segue(A, pele(X)) @ h; M.translation += folga(t, l); R = M.to_3x3() @ h.to_3x3().inverted()
                for n in ('upper_arm', 'forearm', 'hand'): PB[f'{n}.{l}'].matrix_basis = BASE[f'{n}.{l}'].copy()
                up(); f, c = vd(C['Fica']['dedos'][k], s), vd(C['Fica']['palmas'][k], s); mao_ate(l, s, M.translation, R @ f, R @ c, CT[l]); up(); e = 1000 * (PB[f'hand.{l}'].head - M.translation).length; falta[l] = max(falta[l], e if w > .99 else 0); preso = {n: PB[n].matrix_basis.to_quaternion() for n in livre}
                for n in livre:
                    if n[0] in 'dp': preso[n] = Q['Fica'][n]
            for n, q in livre.items():
                r = preso[n] if preso else Q['Fica'][n]; r = -r if r.dot(q) < 0 else r; q = q.slerp(r, wd if n[0] in 'dp' else w)
                if n[:4] == 'hand': q = no_limite(n, q)
                m = PB[n].matrix_basis.copy(); PB[n].matrix_basis = Matrix.LocRotScale(m.to_translation(), q, None)
            up()
        if not 36 < t <= SOLTA['R'][0] + 1: break
        Y = malha(); bp = BVHTree.FromPolygons([Vector(v) for v in Y], AP['R'][4]); d = sorted((bp.find_nearest(Vector(Y[i]))[3], i) for i in AP['R'][3])[:6]
        if d[2][0] > .001: g = sum((bp.find_nearest(Vector(Y[i]))[0] - Vector(Y[i]) for _, i in d), Vector()) / len(d); ENC['R', t] = folga(t, 'R') + g
    PB['controle_olhar'].matrix_basis = Matrix.Translation((0, OLHAR(t), 0)); d = {b.name: b.matrix_basis.copy() for b in PB}
    for n in OSSOS:
        if n.startswith('palpebra'):
            k = FECHA[t - PISCA] if 0 <= t - PISCA < 7 else 0; v = [{p: [FC[f'pose.bones["{n}"].{p}', i].evaluate(q) for i in range(4 if p == 'rotation_quaternion' else 3)] for p in OSSOS[n]} for q in (30, 40)]   # aberta e fechada
            l, e = (Vector(v[0][p]).lerp(Vector(v[1][p]), k) if p in OSSOS[n] else None for p in ('location', 'scale')); d[n] = Matrix.LocRotScale(l, Quaternion(v[0]['rotation_quaternion']).slerp(Quaternion(v[1]['rotation_quaternion']), k), e)
    QD.append(d)
sobra = sorted(n for n in (b.name for b in PB) if n not in OSSOS and max(abs(x) for q in QD for l in q[n] - QD[0][n] for x in l) > 1e-5)
if sobra: para(f'ossos que mexem e não têm canal na O_Agachar: {sobra}')

# 4. grava: reabre o e1e10 limpo e acrescenta só as curvas da ação
CV, ant = {}, {}
for d in QD:
    for n, ps in OSSOS.items():
        L, R, E = d[n].decompose()
        if n in ant and ant[n].dot(R) < 0: R = -R
        ant[n] = R
        for p, v in (('location', L), ('rotation_quaternion', R), ('scale', E)):
            if p in ps: [CV.setdefault((f'pose.bones["{n}"].{p}', i), []).append(float(x)) for i, x in enumerate(v)]
PAR = {(c.data_path, c.array_index): c for l in bpy.data.actions['Parado'].layers for s in l.strips for b in s.channelbags for c in b.fcurves}
for k in PROPS:
    v = {round(PAR[k].evaluate(q), 5) for q in range(49)}; print('propriedade', k[0], v)
    if len(v) != 1: para('propriedade que varia: ' + k[0])
    CV[k] = [v.pop()] * len(QD)
GR = {k: c.group.name if c.group else '' for k, c in FC.items()}; orig = bpy.data.filepath; bpy.ops.wm.open_mainfile(filepath=orig); rig = bpy.data.objects['Kumo_Rig']; ad = rig.animation_data; antes = (ad.action, ad.action_slot) if ad else None
a = bpy.data.actions.new(NOME); a.use_fake_user = True; rig.animation_data_create().action = a
for (dp, i), v in CV.items():
    c = a.fcurve_ensure_for_datablock(rig, dp, index=i, group_name=GR.get((dp, i)) or dp.split('"')[1]); c.keyframe_points.add(len(v)); c.keyframe_points.foreach_set('co', [x for q, y in enumerate(v) for x in (q, y)])
    for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    c.update()
if antes and antes[0]: rig.animation_data.action, rig.animation_data.action_slot = antes
elif rig.animation_data: rig.animation_data.action = None
json.dump({'fim': FIM, 'poses': T, 'solta': SOLTA, 'pega': PEGA, 'punho_longe_do_apoio_mm': falta}, open(f'{P}/animar.json', 'w')); print('punho longe do apoio, mm', falta)
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True); assert md5(orig) == 'ba29a7ba9d5db93b85820846bfa25f55'; print('ANIMAR_OK', len(QD), 'quadros')
