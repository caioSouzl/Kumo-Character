"""Alinha a raiz da cauda ao eixo longitudinal do corpo (pedido do Caio, 14/12). Correção local da raiz e do trecho proximal.

  blender -b estudo/boca/v9_antes_da_boca.blend --python src/alinhar_cauda.py -- saida.blend relatorio.json

Diagnóstico (estudo/cauda_alinhamento/DIAGNOSTICO.md): o tubo foi encaixado pela espiral (encaixe_cauda.py) e sai a +62° do
eixo do corpo (~10°), com a raiz 19 cm à esquerda do eixo. Nada nas transformações do objeto.

Correção, sem girar a cauda inteira:
  1. Linha central nova. Os tangentes velhos giram em volta da vertical por um ângulo delta(s) que vale delta0 (= rumo velho - eixo)
     até S_GIRO e cai suavemente a 0 em L_CURVA. O rumo nasce igual ao do eixo e vai se abrindo aos poucos até o rumo da espiral.
     A inclinação, o raio e o comprimento do tubo não mudam. A espiral (s >= L_CURVA) só é transladada: nenhum giro, nenhuma deformação.
  2. Cada vértice do tubo mantém o mesmo deslocamento em relação à linha central (no quadro que gira junto):
        x' = P_novo(s) + Rz(delta(s)) (x - P_velho(s)).
  3. A emenda (borda no quadril + pele até o 1º anel) vai do deslocamento lateral da borda (em cima) ao do 1º anel (embaixo); a pele do
     corpo em volta da borda acompanha com queda suave.
  4. Ossos tail_01..26 sobre a linha nova (mesmos comprimentos), pesos intactos (dependem só da posição em s).
  5. As ações Cauda_Esticar / Cauda_Onda / Cauda_Curva dependem da orientação de repouso dos ossos: são refeitas.
Variáveis: EIXO_GRAUS (9.7), EIXO_C (-0.127; plano x cos(-EIXO) + y sin(-EIXO) = C), S_GIRO (0.16), L_CURVA (0.45), RHO (0.10)."""
import bpy, bmesh, sys, os, json, math, runpy
import numpy as np
from mathutils import Vector, Quaternion, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index('--') + 1:]
SAIDA, REL = os.path.abspath(a[0]), a[1]
RAIZ_REPO = os.path.dirname(HERE)
EIXO = math.radians(float(os.environ.get('EIXO_GRAUS', '9.7')))
EIXO_C = float(os.environ.get('EIXO_C', '-0.127'))
S_GIRO = float(os.environ.get('S_GIRO', '0.16'))
L_CURVA = float(os.environ.get('L_CURVA', '0.45'))
RHO = float(os.environ.get('RHO', '0.10'))
sys.path.insert(0, HERE); import perfil_cauda as pc
PE = os.path.join(RAIZ_REPO, 'perfil_cauda_enrolada.json'); PS = os.path.join(RAIZ_REPO, 'perfil_cauda_esticada.json')
enc = json.load(open(os.path.join(RAIZ_REPO, 'encaixe_cauda.json')))
N = 26
rig = bpy.data.objects['Kumo_Rig']; corpo = bpy.data.objects['Kumo']; me = corpo.data

# ---------------- linha central velha (igual à de cauda_corpo.py)
t_, p2, A_, RR, _ = pc.linha2d(PE, enc['reto'], 0.02)
L, M = pc.coloca(p2, enc); s = t_ * enc['esc']; R = RR * enc['esc'] * enc['afina']; TOT = float(s[-1])
NP = Vector((-M[:, 1]).tolist()) * (-1 if enc.get('espelho') else 1)
def em(x): return np.array([np.interp(x, s, L[:, k]) for k in range(3)])
def tang(x):
    v_ = em(min(x + 0.01, TOT)) - em(max(x - 0.01, 0)); return v_ / np.linalg.norm(v_)
r_ = (0.012 / 0.09) ** (1 / (N - 1)); comp = 0.09 * r_ ** np.arange(N); comp *= TOT / comp.sum(); cort = np.concatenate([[0], np.cumsum(comp)])
for i in range(N):   # a linha reconstruída tem de bater com os ossos que existem
    b = rig.data.bones[f'tail_{i + 1:02d}']
    assert np.linalg.norm(np.array(b.head_local) - em(cort[i])) < 1e-4, ('osso fora da linha', i)

# ---------------- geometria do eixo do corpo
n_lat = np.array([math.cos(EIXO), -math.sin(EIXO), 0.0])          # + = lado esquerdo do Kumo, perpendicular ao eixo
n_pl = np.array([math.cos(-EIXO), math.sin(-EIXO), 0.0])          # normal do plano de simetria
def dlat(p): return np.asarray(p) @ n_pl - EIXO_C                  # distância assinada ao plano (m)
def Rz(a_):
    c, sn = math.cos(a_), math.sin(a_); return np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1.0]])
def rumo(T): return math.atan2(T[0], T[1])                          # 0 = reto para trás (+y), positivo para +x
def suave(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)

# ---------------- lê a malha
V0 = np.array([tuple(v.co) for v in me.vertices]); NV = len(V0)
CA = np.array([x.value for x in me.attributes['cauda'].data]).astype(bool); SV = np.array([x.value for x in me.attributes['sv'].data])
INI = float(corpo['cauda_tubo_ini'])
tubo = CA & (SV >= INI - 1e-6); baixo = CA & (SV < INI - 1e-6)
topo = CA & (SV == 0.0)                                              # borda da cauda no quadril (em cima)
ANEL0 = CA & (abs(SV - INI) < 1e-4)

# ---------------- linha central nova
delta0 = math.radians(float(os.environ['DELTA0'])) if 'DELTA0' in os.environ else rumo(tang(0.0)) - EIXO   # DELTA0: giro do plano da cauda (graus)
def delta(x): return delta0 * (1 - suave((x - S_GIRO) / (L_CURVA - S_GIRO))) if x > S_GIRO else delta0
DS = 0.005; ss = np.arange(0, TOT + 1e-9, DS)
def linha_nova(c_lat):
    P = [em(0.0) + c_lat * n_lat]
    for k in range(1, len(ss)):
        x = ss[k] - DS / 2; P.append(P[-1] + Rz(delta(x)) @ tang(x) * DS)
    return np.array(P)
def pn_de(P):
    return lambda x: np.array([np.interp(x, ss, P[:, k]) for k in range(3)])
# deslocamento lateral c: o 1º anel do tubo fica no plano de simetria (centro do anel em d = 0)
cen0 = V0[ANEL0].mean(0); x0 = INI
P_ = linha_nova(0.0); pn = pn_de(P_)
cen1 = pn(x0) + Rz(delta(x0)) @ (cen0 - em(x0))
c_lat = -dlat(cen1) / (n_lat @ n_pl)
PN = linha_nova(c_lat); pn = pn_de(PN)
def W(x, x_s): return pn(x_s) + Rz(delta(x_s)) @ (x - em(x_s))     # deslocamento rígido no quadro da linha
Delta = pn(TOT) - em(TOT)                                             # translação da espiral
print('LINHA_NOVA c_lat %.3f  delta0 %.1f°  translação da espiral %s' % (c_lat, math.degrees(delta0), Delta.round(3)))

# ---------------- nova posição de cada vértice
V1 = V0.copy()
for i in np.nonzero(tubo)[0]: V1[i] = W(V0[i], SV[i])
# emenda: borda de cima (translação até o plano), laço de baixo (acompanha o 1º anel, mesma regra do tubo)
nbr = [set() for _ in range(NV)]
for e in me.edges: nbr[e.vertices[0]].add(e.vertices[1]); nbr[e.vertices[1]].add(e.vertices[0])
laco = sorted({j for i in np.nonzero(ANEL0)[0] for j in nbr[i] if not (CA[j] and SV[j] >= INI - 1e-4)})   # 26 vértices ligados ao 1º anel
assert len(laco) == 26, len(laco)
cen_topo = V0[topo].mean(0); D_B = -dlat(cen_topo) / (n_lat @ n_pl) * n_lat
z_t = cen_topo[2]; z_r = cen0[2]
ANG = np.zeros(NV)                                                    # ângulo de giro usado em cada vértice (para as normais)
for i in np.nonzero(tubo)[0]: ANG[i] = delta(SV[i])
seg_ = set(laco)
for i in np.nonzero(baixo)[0]:
    w = 1.0 if i in seg_ else suave((z_t - V0[i][2]) / (z_t - z_r))
    V1[i] = V0[i] + (1 - w) * D_B + w * (W(V0[i], x0) - V0[i]); ANG[i] = w * delta(x0)
for i in laco:
    if not CA[i]: V1[i] = W(V0[i], x0); ANG[i] = delta(x0)
# pele do corpo em volta
from mathutils import kdtree
mv = [i for i in range(NV) if baixo[i] or i in seg_]; kd = kdtree.KDTree(len(mv))
for i in mv: kd.insert(Vector(V0[i]), int(i))
kd.balance()
n_pele = 0
for i in np.nonzero(~CA)[0]:
    if i in seg_: continue
    co, j, d = kd.find(Vector(V0[i]))
    if d < RHO:
        f = suave(1 - d / RHO); V1[i] = V0[i] + f * (V1[j] - V0[j]); ANG[i] = f * ANG[j]; n_pele += 1
# suaviza só a emenda (funil + laço + pele em volta): 4 passos de Laplaciano, tubo e anel 0 ficam fixos
liv = np.array([i for i in range(NV) if (baixo[i] or i in seg_ or (not CA[i] and np.linalg.norm(V1[i]-V0[i]) > 1e-6)) and not tubo[i]])
for _ in range(4):
    VN = V1.copy()
    for i in liv:
        nb = list(nbr[i])
        VN[i] = 0.5 * V1[i] + 0.5 * V1[nb].mean(0)
    V1 = VN
mov = np.linalg.norm(V1 - V0, axis=1)
print('MOVIDOS tubo %d emenda %d pele %d  | deslocamento máx %.3f m' % (tubo.sum(), baixo.sum(), n_pele, mov.max()))

# ---------------- grava posições e normais (o tubo é suave; as normais próprias giram junto)
for i, v in enumerate(me.vertices): v.co = V1[i].tolist()
if me.has_custom_normals:
    cn = np.array([tuple(c.vector) for c in me.corner_normals])
    lv = np.zeros(len(me.loops), dtype=int); me.loops.foreach_get('vertex_index', lv)
    for k in np.nonzero(abs(ANG[lv]) > 1e-9)[0]: cn[k] = Rz(ANG[lv[k]]) @ cn[k]
    me.normals_split_custom_set([Vector(x / max(np.linalg.norm(x), 1e-9)) for x in cn])
print('NORMAIS_PROPRIAS', me.has_custom_normals)
me.update()

# ---------------- ossos sobre a linha nova (mesmos comprimentos, mesma regra de rolagem)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for i in range(N):
    b = eb[f'tail_{i + 1:02d}']; b.use_connect = False
    b.head = Vector(pn(cort[i]).tolist()); b.tail = Vector(pn(cort[i + 1]).tolist())
    b.align_roll(Vector((Rz(delta(cort[i])) @ np.array(NP)).tolist()).cross((b.tail - b.head).normalized())); b.use_connect = i > 0
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- ações Cauda_*: dependem da orientação de repouso; refeitas
for nm in ('Cauda_Esticar', 'Cauda_Onda', 'Cauda_Curva'):
    if nm in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions[nm])
rig.animation_data_create(); rig.animation_data.action = None
for i in range(N):
    pb = rig.pose.bones[f'tail_{i + 1:02d}']; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Quaternion()
bpy.context.view_layer.update()

u0 = Rz(delta0) @ np.array(M[:, 0]); v0 = Rz(delta0) @ np.array(M[:, 2])   # plano da cauda girado
def angs(pts):
    d_ = pts[1:] - pts[:-1]; an = np.unwrap(np.arctan2(d_ @ v0, d_ @ u0)); return [0.0] + [float(an[i] - an[i - 1]) for i in range(1, N)]
pts_e = np.array([pn(x) for x in cort]); ce = angs(pts_e)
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
    if peso < 1: return
    D = Vector((0, math.cos(math.radians(incl)), math.sin(math.radians(incl))))
    for i in range(N):
        pb = rig.pose.bones[f'tail_{i + 1:02d}']
        W_ = (rig.matrix_world @ pb.matrix).to_3x3().normalized(); cur = W_.col[1].normalized()
        t__ = min(1.0, (i + 1) / (n_curva + 1)); t__ = t__ * t__ * (3 - 2 * t__)
        alvo = cur.slerp(D, t__) if (cur - D).length > 1e-6 else D
        qw = cur.rotation_difference(alvo)
        ql = (W_.inverted() @ qw.to_matrix() @ W_).to_quaternion()
        pb.rotation_quaternion = pb.rotation_quaternion @ ql
        bpy.context.view_layer.update()
def menor_z():
    zs = []
    for i in range(N):
        pb = rig.pose.bones[f'tail_{i + 1:02d}']; h = rig.matrix_world @ pb.tail
        zs.append(h.z - float(np.interp(cort[i + 1], s, R)))
    return min(zs)
CHAO = 0.06
ERGUER = [0]
def ergue():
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
def dist_ponta(): return (rig.pose.bones['tail_26'].tail - rig.pose.bones['tail_01'].head).length
CHAO_ = CHAO; CHAO = -9; pose(1, 0, 1); d1 = dist_ponta(); pose(1, 0, -1); d2_ = dist_ponta(); CHAO = CHAO_; SINAL = 1 if d1 >= d2_ else -1
ac = bpy.data.actions.new('Cauda_Esticar'); ac.use_fake_user = True
antiga = rig.animation_data.action; rig.animation_data.action = ac
for fr, f, rt in ((1, 0, 0), (24, 1, 0), (36, 1, 1)):
    pose(f, rt, SINAL)
    for i in range(N): rig.pose.bones[f'tail_{i + 1:02d}'].keyframe_insert('rotation_quaternion', frame=fr)
for i in range(N):
    pb = rig.pose.bones[f'tail_{i + 1:02d}']; pb['curva_enrolada'] = ce[i]; pb['curva_esticada'] = cs[i]
rig.animation_data.action = antiga
for i in range(N): rig.pose.bones[f'tail_{i + 1:02d}'].rotation_quaternion = Quaternion()
bpy.context.view_layer.update()

# Cauda_Onda e Cauda_Curva (mesmo script de antes; controles descartados em /tmp)
sys.argv = [sys.argv[0], '--', SAIDA, '/tmp/controles_cauda_alinhada.blend']
runpy.run_path(os.path.join(HERE, 'cauda_controles.py'), run_name='__main__')

# ---------------- relatório
me = corpo.data
EC = np.array([x.value for x in me.attributes['cauda'].data]).astype(bool)
P1 = np.array([tuple(v.co) for v in me.vertices])
rep = {'eixo_graus': math.degrees(EIXO), 'eixo_c': EIXO_C, 'S_GIRO': S_GIRO, 'L_CURVA': L_CURVA, 'rho': RHO,
       'delta0_graus': round(math.degrees(delta0), 2), 'c_lateral_m': round(float(c_lat), 4), 'translacao_espiral_m': [round(float(x), 4) for x in Delta],
       'raiz_erguida_graus': ERGUER[0], 'sinal_esticar': SINAL,
       'triangulos': sum(len(p.vertices) - 2 for p in me.polygons), 'max_ossos_por_vertice': max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices)}
json.dump(rep, open(REL, 'w'), indent=1); print('RESULTADO', rep)
