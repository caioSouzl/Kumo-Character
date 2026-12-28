"""Anima o Comemorar a partir das poses principais e grava numa CÓPIA do oficial e1e11. Nada existente é gravado por cima.
  blender -b <kumo_v9_O_corrigido_e1e11.blend> --python src/comemorar/animar.py -- <poses.json> <peso.npz> <pasta temporária> <copia nova.blend>
Só acrescenta a ação Comemorar_2. Não toca em pesos, ossos, malha, formas nem nas 44 ações. Para sem gravar se a base não for o e1e11 (md5) ou se a saída já existir.
  Quadril: empurra o chão, voa com 70% da gravidade (uma parábola só, sem empurrão no ar) e amortece. Pés: presos no chão, saem e chegam pela ponta; no ar, seguem o quadril.
  Corpo e braços: cada parte passa pelas poses no seu tempo (quadril, coluna, peito, cabeça; ombro, cotovelo, mão)."""
import bpy, sys, os, json, math, copy, hashlib, runpy, numpy as np; from mathutils import Matrix, Vector, Quaternion
CFG, PESO, P, OUT = sys.argv[sys.argv.index('--') + 1:]; OUT = os.path.realpath(OUT); md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); NOME = 'Comemorar_2'; MD = '227e64d64007f1b7341c12524e50d42b'
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
if md5(bpy.data.filepath) != MD: para('a base não é o e1e11')
if os.path.lexists(OUT): para('a saída já existe')
if NOME in bpy.data.actions: para('a ação já existe')
os.makedirs(P, exist_ok=True); C = json.load(open(CFG)); json.dump({}, open(f'{P}/_v.json', 'w')); sys.argv = ['x', '--', f'{P}/_v.json', PESO, f'{P}/_v']; G = runpy.run_path('src/agachar/poses.py'); PB, RB, ob, rig, up, BASE, M0, V0, malha, montar = (G[k] for k in ('PB', 'RB', 'ob', 'rig', 'up', 'BASE', 'M0', 'V0', 'malha', 'montar')); rad = math.radians
for n, f in (('Vibra1', 1), ('Vibra2', .65)):   # o punho desce e sobe de novo: vibra duas vezes, a segunda mais fraca
    b = C[n] = copy.deepcopy(C['Vibra']); b['desce'] += 24 * f; b['do_ombro']['D'] = [v + f * d for v, d in zip(b['do_ombro']['D'], (-20, 35, -105))]; b['do_ombro']['E'][2] += 25 * f; b['tomba'][3] -= 6 * f; b['cabeca'] += 7 * f
FIM = 60; T = {'Em_pe': 0, 'Encolhe': 7, 'Encolhe_': 9, 'Pula': 17, 'Pula_': 20, 'Cai': 28, 'Cai_': 29, 'Vibra': 35, 'Vibra1': 38, 'Vibra_': 41, 'Vibra2': 44, 'Vibra__': 47, 'Assenta': 53, 'Em_pe_': 60}   # quadro de cada pose, a 24 por segundo
ATRASO = {'recua': 0, 'lado': 0, 'joelhoE': 0, 'joelhoD': 0, 'bacia': 0, 'tomba0': 0, 'coluna': .7, 'tomba1': .7, 'peito': 1.2, 'tomba2': 1.2, 'pescoco': 2, 'cabeca': 2, 'tomba3': 2, 'cauda0': 2, 'cauda1': 3.5, 'boca': -1}


def suave(x, y):   # curva pelos pontos sem passar deles (Fritsch-Carlson): parte e chega devagar
    x, y = np.array(x, float), np.array(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    def f(t): t = min(max(t, x[0]), x[-1]); i = min(np.searchsorted(x, t, 'right') - 1, len(h) - 1); s = (t - x[i]) / h[i]; return float((1 + 2 * s) * (1 - s) ** 2 * y[i] + s * (1 - s) ** 2 * h[i] * m[i] + s * s * (3 - 2 * s) * y[i + 1] + s * s * (s - 1) * h[i] * m[i + 1])
    return f


pose = lambda k: C[k.rstrip('_')]; pj = [math.degrees(math.atan2(s * d.x, -d.y)) for l, s in (('L', 1), ('R', -1)) for d in [M0[f'joelho.{l}'].translation - (M0[f'thigh.{l}'].translation + M0[f'pe_ik.{l}'].translation) / 2]]   # joelhos do Parado
def canal(k, n):
    p = pose(k)
    if n[:6] == 'joelho': return pj['ED'.index(n[-1])] if 'acao' in p else p['joelhos']['ED'.index(n[-1])]
    if 'acao' in p: return 0
    if n[:5] in ('tomba', 'cauda'): return p.get(n[:5], [0] * 4)[int(n[5])]
    return p.get(n, 0)
F = {n: suave([0] + [T[k] + a for k in T if k != 'Em_pe'], [canal(k, n) for k in T]) for n, a in ATRASO.items()}

# quadril, em mm acima da pose em pé: chão até SAI, parábola até TOCA, depois amortece
g = .7 * 9810 / 24 ** 2; SAI, H0, ALTO, H1, FUNDO = 13, 28, -pose('Pula')['desce'], 5, 28; v0 = math.sqrt(2 * g * (ALTO - H0)); TOPO = SAI + v0 / g; TOCA = TOPO + math.sqrt(2 * g * (ALTO - H1)) / g; v1 = -g * (TOCA - TOPO)
def herm(t, a, b, ya, yb, ma, mb): h = b - a; s = (t - a) / h; return (1 + 2 * s) * (1 - s) ** 2 * ya + s * (1 - s) ** 2 * h * ma + s * s * (3 - 2 * s) * yb + s * s * (s - 1) * h * mb
antes = suave([0, T['Encolhe'], 9], [0, -.94 * C['Encolhe']['desce'], -C['Encolhe']['desce']]); depois = suave([FUNDO] + [T[k] for k in list(T)[7:]], [-pose('Cai')['desce']] + [-canal(k, 'desce') for k in list(T)[7:]])
def quadril(t): return antes(t) if t <= 9 else herm(t, 9, SAI, -C['Encolhe']['desce'], H0, 0, v0) if t < SAI else ALTO - g * (t - TOPO) ** 2 / 2 if t < TOCA else herm(t, TOCA, FUNDO, H1, -pose('Cai')['desce'], v1, 0) if t < FUNDO else depois(t)
print(f'gravidade {g:.1f} mm/quadro²; sai {SAI}, topo {TOPO:.1f}, toca {TOCA:.1f}; no ar {TOCA - SAI:.1f} quadros')

# pés: no chão giram pela ponta da sola; no ar, o joelho segue uma curva de ângulo, e a altura do pé sai dela
SOLA = {l: [i for i in G['Z']['pes'] if V0[i, 2] < .015 and (V0[i, 0] > M0['hips'].translation.x) == (l == 'L')] for l in 'LR'}; PE = {l: [i for i in G['Z']['pes'] if (V0[i, 0] > M0['hips'].translation.x) == (l == 'L')] for l in 'LR'}; ponta = {l: Vector(V0[min(SOLA[l], key=lambda i: V0[i, 1])]) for l in 'LR'}
FI = suave([0, 10, 12, SAI, 14, 19, 23, TOCA, 26.4, FIM], [0, 0, 13, 25, 27, 0, 0, 14, 0, 0]); pp = pose('Pula')['pes']   # ângulo da sola no chão; no meio do voo vale o da pose
JOELHO = {'L': suave([SAI, 18, 20.5, TOCA], [80, 102, 102, 71]), 'R': suave([SAI, 16.5, 20.5, TOCA], [36, 22, 22, 41])}
def pela_ponta(l, fi): a = M0[f'pe_ik.{l}'].translation; d = Matrix.Rotation(rad(fi), 3, 'X') @ (a - ponta[l]) + ponta[l] - a; return d.z * 1000, -d.y * 1000
PEV = {}
for l, k in (('L', 0), ('R', 1)):
    z0, y0 = pela_ponta(l, FI(SAI)); z1, y1 = pela_ponta(l, FI(TOCA))
    PEV[l] = suave([SAI, 18, 20.5, TOCA], [y0, pp['frente'][k], pp['frente'][k], y1]), suave([SAI, 14, 18, 20.5, TOCA], [FI(SAI), 27, pp['ponta'][k], pp['ponta'][k], FI(TOCA)])
def pes(t):
    r = {'sobe': [], 'frente': [], 'ponta': []}
    for l in 'LR':
        if SAI < t < TOCA: f, a = (h(t) for h in PEV[l]); z = ALTURA.get((l, t), 200)
        else: a = FI(t); z, f = pela_ponta(l, a)
        r['sobe'].append(z + SOBE.get((l, t), 0)); r['frente'].append(f); r['ponta'].append(a)
    return r
SOBE, ALTURA = {}, {}
vel = lambda t: quadril(max(t - .5, 0)) - quadril(max(t + .5, 0))   # positivo descendo
def corpo(t): v = {n: F[n](t) for n in ATRASO}; return {'desce': -quadril(t), 'recua': v['recua'], 'lado': v['lado'], 'bacia': v['bacia'], 'coluna': v['coluna'], 'peito': v['peito'], 'pescoco': v['pescoco'], 'cabeca': v['cabeca'], 'tomba': [v[f'tomba{i}'] for i in range(4)], 'joelhos': [v['joelhoE'], v['joelhoD']], 'boca': max(v['boca'], 0), 'pes': pes(t), 'cauda': [v['cauda0'] + 5 * math.tanh(vel(t - 2) / 30), v['cauda1'] + 14 * math.tanh(vel(t - 4) / 30)]}

# braços: giros de cada pose, no espaço do osso de cima
BR = [f'{n}.{l}' for l in 'LR' for n in ('upper_arm', 'forearm', 'hand', 'dedo1_1', 'dedo1_2', 'dedo2_1', 'dedo2_2', 'dedo3_1', 'dedo3_2', 'polegar_1', 'polegar_2')]; Q = {}; TB = {**T, **{'Pula': 16, 'Cai': 27}}
if 'Sai' in C: TB = dict(sorted({**TB, 'Sai': SAI}.items(), key=lambda x: x[1]))
for k in C: montar(C[k]); Q[k] = {n: PB[n].matrix_basis.to_quaternion() for n in BR}
CG = {}
def giro(n, t, a):
    if (n, a) not in CG:
        q = [Q[k.rstrip('_')][n].copy() for k in TB]
        for i in range(1, len(q)): q[i].negate() if q[i].dot(q[i - 1]) < 0 else None
        CG[n, a] = [suave([0] + [TB[k] + a for k in TB if k != 'Em_pe'], [x[c] for x in q]) for c in range(4)]
    return Quaternion([f(t) for f in CG[n, a]]).normalized()
def no_limite(n, q):   # guarda o giro já dentro do limite da junta
    c = next(c for c in PB[n].constraints if c.type == 'LIMIT_ROTATION'); e = q.to_euler(c.euler_order); [setattr(e, k, min(max(getattr(e, k), getattr(c, 'min_' + k)), getattr(c, 'max_' + k))) for k in 'xyz']; return e.to_quaternion()

# olhos 2 quadros antes da cabeça; fecham em 2 quadros e abrem em 3
OLHAR = suave([0, 3, 7, 10, 15, 21, 28, 34, 47, FIM], [0, 0, -.22, -.18, .16, .14, -.10, 0, 0, 0]); PALP = lambda t: float(np.interp(t, [31, 34, 47, 50], [0, 1, 1, 0]))
cv = lambda n: {(c.data_path, c.array_index): c for l in bpy.data.actions[n].layers for s in l.strips for b in s.channelbags for c in b.fcurves}; FC = {**cv('Comemorar'), **cv('O_Agachar_2')}; PROPS = [k for k in FC if not k[0].startswith('pose.bones')]; OSSOS = {}
for dp, _ in FC:
    if dp.startswith('pose.bones'): OSSOS.setdefault(dp.split('"')[1], set()).add(dp.split('.')[-1])
QD = []; LONGE = []
for t in range(FIM + 1):
    if t in (0, FIM): montar(C['Em_pe']); QD.append({b.name: BASE[b.name].copy() for b in PB}); continue
    if SAI < t < TOCA:
        montar(corpo(t))
        for l in 'LR': a, b = RB[f'thigh.{l}'].length, RB[f'shin.{l}'].length; h, q = PB[f'thigh.{l}'].head, PB[f'pe_ik.{l}'].head; ALTURA[l, t] = 1000 * (h.z - math.sqrt(a * a + b * b + 2 * a * b * math.cos(rad(JOELHO[l](t))) - (h.x - q.x) ** 2 - (h.y - q.y) ** 2) - M0[f'pe_ik.{l}'].translation.z)
    for _ in range(3):   # a sola inclinada nunca entra no chão nem flutua enquanto está apoiada
        montar({**corpo(t), 'palpebras': [PALP(t)] * 2}); X = malha(); erro = {l: 1000 * (X[PE[l], 2].min() - V0[PE[l], 2].min()) for l in 'LR'}; ar = SAI < t < TOCA
        if all(e > -.05 if ar else abs(e) < .05 for e in erro.values()): break
        for l, e in erro.items(): SOBE[l, t] = SOBE.get((l, t), 0) - (min(e, 0) if ar else e)
    for l, a0 in (('L', .5), ('R', 0)):
        for n in BR:
            if n.endswith(l):
                q = giro(n, t, a0 + (.7 if 'forearm' in n else 1.4 if 'hand' in n else 1.4 if n[0] in 'dp' else 0)); q = no_limite(n, q) if n[:4] == 'hand' else q; PB[n].matrix_basis = Matrix.LocRotScale(PB[n].matrix_basis.to_translation(), q, None)
    PB['controle_olhar'].matrix_basis = Matrix.Translation((0, OLHAR(t), 0)); LONGE.append((round(max((PB[f'foot.{l}'].head - PB[f'pe_ik.{l}'].head).length * 1000 for l in 'LR'), 1), t)); QD.append({b.name: b.matrix_basis.copy() for b in PB})
print('tornozelo longe do alvo (perna esticada demais), mm', sorted(LONGE)[-4:])
print('correção da sola, mm', {f'{l}{t}': round(float(v), 1) for (l, t), v in SOBE.items() if abs(v) > .5})
sobra = {n: {p for p, i in (('location', 0), ('rotation_quaternion', 1), ('scale', 2)) if max(max(abs(x) for x in (Vector(q[n].decompose()[i]) - Vector(QD[0][n].decompose()[i])) ) for q in QD) > 1e-5} - OSSOS.get(n, set()) for n in (b.name for b in PB)}; sobra = {n: v for n, v in sobra.items() if v}
if sobra: para(f'canais que faltam: {sobra}')

CV, ant = {}, {}
for d in QD:
    for n, ps in OSSOS.items():
        L, R, E = d[n].decompose()
        if n in ant and ant[n].dot(R) < 0: R = -R
        ant[n] = R
        for p, v in (('location', L), ('rotation_quaternion', R), ('scale', E)):
            if p in ps: [CV.setdefault((f'pose.bones["{n}"].{p}', i), []).append(float(x)) for i, x in enumerate(v)]
PAR = cv('Parado')
for k in PROPS:
    v = {round(PAR[k].evaluate(q), 5) for q in range(49)}
    if len(v) != 1: para('propriedade que varia: ' + k[0])
    CV[k] = [v.pop()] * len(QD)
GR = {k: c.group.name if c.group else '' for k, c in FC.items()}; orig = bpy.data.filepath; bpy.ops.wm.open_mainfile(filepath=orig); rig = bpy.data.objects['Kumo_Rig']; ad = rig.animation_data; antes = (ad.action, ad.action_slot) if ad else None   # reabre limpo e acrescenta só a ação
a = bpy.data.actions.new(NOME); a.use_fake_user = True; rig.animation_data_create().action = a
for (dp, i), v in CV.items():
    c = a.fcurve_ensure_for_datablock(rig, dp, index=i, group_name=GR.get((dp, i)) or dp.split('"')[1]); c.keyframe_points.add(len(v)); c.keyframe_points.foreach_set('co', [x for q, y in enumerate(v) for x in (q, y)])
    for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    c.update()
if antes and antes[0]: rig.animation_data.action, rig.animation_data.action_slot = antes
elif rig.animation_data: rig.animation_data.action = None
json.dump({'fim': FIM, 'poses': T, 'gravidade_mm_por_quadro2': g, 'sai': SAI, 'topo': TOPO, 'toca': TOCA, 'altura_do_quadril_mm': ALTO}, open(f'{P}/animar.json', 'w'))
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True); assert md5(orig) == MD; print('ANIMAR_OK', len(QD), 'quadros')
