"""Simulação (não aplicar no modelo): três jeitos de tirar a dobra da garganta com o pescoço a 120°.
Trabalha numa cópia do e1e4a e grava em outro arquivo; malha, UVs e cauda ficam iguais.
  A  distribuição gradual: na frente do pescoço, chest cai entre z 1,03 e 1,10, head sobe entre 1,12 e 1,19, neck é o resto
  B  parcial: chest volta à proporção do V9-O original e o que sai vai todo para neck; head fica como está (sem vazamento)
  C  corretivo: pesos iguais ao e1e4a; uma shape key 'corr_garganta', ligada ao giro do pescoço para a frente,
     leva a garganta à posição que B dá com o pescoço a 42° (o teste de 120°)
blender -b <e1e4a.blend> --python src/simular_garganta.py -- <A|B|C> <saida.blend> <relatorio.json> <original.npz>
Só ossos chest, neck e head mudam (A, B); ombros, mandíbula e o resto ficam iguais."""
import bpy, sys, json, math
import numpy as np
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index('--') + 1:]; MODO, SAIDA, REL, ORIG = a[0], a[1], a[2], a[3]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices)
CO = np.array([v.co[:] for v in me.vertices]); gi = {g.name: g.index for g in ob.vertex_groups}
def ler(n, m=me, gidx=None):
    w = np.zeros(len(m.vertices)); i = gidx if gidx is not None else gi[n]
    for v in m.vertices:
        for g in v.groups:
            if g.group == i: w[v.index] = g.weight
    return w
def escrever(n, w, idx):
    g = ob.vertex_groups[n]
    for k in idx:
        if w[k] > 1e-5: g.add([int(k)], float(w[k]), 'REPLACE')
        else: g.remove([int(k)])
sst = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))
TODOS0 = {n: ler(n) for n in gi}
CH, NK, HD = TODOS0['chest'], TODOS0['neck'], TODOS0['head']; B = CH + NK + HD
# pesos do V9-O original (só leitura), de um npz feito por /tmp/w/sep/dump.py com o V9-O original
_o = np.load(ORIG); _n = list(_o['names'])
CHo, NKo, HDo = (_o['W'][:, _n.index(n)] for n in ('chest', 'neck', 'head'))
assert np.allclose(_o['co'], CO)

# máscara da garganta: frente do pescoço, entre o peito e o queixo, suavizada pela malha
eixo = np.array(rig.data.bones['neck'].head_local)[:2]
d = CO[:, :2] - eixo; r = np.linalg.norm(d, axis=1); frente = -d[:, 1] / np.maximum(r, 1e-6)
z = CO[:, 2]
m = sst(0.2, 0.6, frente) * sst(1.00, 1.05, z) * (1 - sst(1.15, 1.19, z)) * (r < 0.22) * (B > 1e-4)
E = np.array([e.vertices[:] for e in me.edges]); src_ = np.concatenate([E[:, 0], E[:, 1]]); dst_ = np.concatenate([E[:, 1], E[:, 0]])
deg = np.bincount(src_, minlength=NV)
for _ in range(4):
    m = 0.5 * m + 0.5 * np.bincount(src_, weights=m[dst_], minlength=NV) / np.maximum(deg, 1)
m *= (B > 1e-4) * sst(1.00, 1.05, z)

def pesos_B():
    alvo = CHo / np.maximum(CHo + NKo + HDo, 1e-6) * B
    ch = CH + m * (np.minimum(alvo, CH) - CH)
    return ch, B - ch - HD, HD.copy()
def pesos_A():
    chp = B * (1 - sst(1.03, 1.10, z)); hdp = B * sst(1.12, 1.19, z); nkp = B - chp - hdp
    return CH + m * (chp - CH), NK + m * (nkp - NK), HD + m * (hdp - HD)

R = {'modo': MODO}
if MODO in ('A', 'B'):
    ch, nk, hd = pesos_A() if MODO == 'A' else pesos_B()
    mud = np.where((np.abs(ch - CH) > 1e-4) | (np.abs(hd - HD) > 1e-4))[0]
    for n, w in (('chest', ch), ('neck', nk), ('head', hd)): escrever(n, w, mud)
else:
    # C: alvo = posição que B dá com o pescoço a 42°, só nos vértices da máscara
    chB, nkB, hdB = pesos_B(); sel = np.where(m > 1e-3)[0]
    def girar_pescoco(graus):
        for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        bpy.context.view_layer.update(); p0 = (rig.matrix_world @ rig.pose.bones['neck'].tail).copy(); melhor = None
        for s in (1, -1):
            rig.pose.bones['neck'].rotation_quaternion = Matrix.Rotation(math.radians(30 * s), 4, 'X').to_quaternion(); bpy.context.view_layer.update()
            dd = ((rig.matrix_world @ rig.pose.bones['neck'].tail) - p0).normalized().y * -1
            if not melhor or dd > melhor[0]: melhor = (dd, s)
        rig.pose.bones['neck'].rotation_quaternion = Matrix.Rotation(math.radians(graus * melhor[1]), 4, 'X').to_quaternion()
        bpy.context.view_layer.update(); return melhor[1]
    sinal = girar_pescoco(42.0)
    Mi = {n: np.array(rig.matrix_world @ rig.pose.bones[n].matrix @ rig.data.bones[n].matrix_local.inverted() @ rig.matrix_world.inverted()) for n in ('chest', 'neck', 'head')}
    # matriz de cada vértice com os pesos atuais (e4a) e com os de B; as outras influências são iguais nos dois
    gnome = {g.index: g.name for g in ob.vertex_groups}
    delta = np.zeros((NV, 3))
    for k in sel:
        v = me.vertices[k]; A4 = np.zeros((4, 4)); Bw = np.zeros((4, 4))
        for g in v.groups:
            n = gnome[g.group]
            if n in Mi or not rig.data.bones.get(n) or not rig.data.bones[n].use_deform: continue
            Mn = np.array(rig.matrix_world @ rig.pose.bones[n].matrix @ rig.data.bones[n].matrix_local.inverted() @ rig.matrix_world.inverted())
            A4 += g.weight * Mn; Bw += g.weight * Mn
        A4 += CH[k] * Mi['chest'] + NK[k] * Mi['neck'] + HD[k] * Mi['head']
        Bw += chB[k] * Mi['chest'] + nkB[k] * Mi['neck'] + hdB[k] * Mi['head']
        p = np.append(CO[k], 1.0); alvo = Bw @ p; atual = A4 @ p
        delta[k] = np.linalg.solve(A4[:3, :3], (alvo - atual)[:3])
    if not me.shape_keys: ob.shape_key_add(name='Basis', from_mix=False)
    sk = ob.shape_key_add(name='corr_garganta', from_mix=False)
    for k in sel: sk.data[k].co = Vector(CO[k] + delta[k])
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
    fc = sk.driver_add('value'); drv = fc.driver; drv.type = 'SCRIPTED'
    var = drv.variables.new(); var.name = 'r'; var.type = 'TRANSFORMS'
    var.targets[0].id = rig; var.targets[0].bone_target = 'neck'; var.targets[0].transform_type = 'ROT_X'
    var.targets[0].transform_space = 'LOCAL_SPACE'; var.targets[0].rotation_mode = 'SWING_TWIST_Y'
    drv.expression = f'max(0, min(1.5, {sinal}*r/{math.radians(42.0):.5f}))'
    mud = sel
    R['shape_key'] = {'vertices': int(len(sel)), 'deslocamento_max_mm': round(float(np.linalg.norm(delta, axis=1).max() * 1000), 2),
                      'liga_com': f'giro do pescoço para a frente (X local), 1 = 42°'}

TODOS1 = {n: ler(n) for n in gi}
CH2, NK2, HD2 = TODOS1['chest'], TODOS1['neck'], TODOS1['head']
soma = sum(TODOS1.values()); nos = sum((w > 1e-4).astype(int) for w in TODOS1.values())
R.update({
    'vertices_mudados': int(len(mud)),
    'so_chest_neck_head_mudaram': all(np.array_equal(TODOS0[n], TODOS1[n]) for n in gi if n not in ('chest', 'neck', 'head')),
    'cauda_igual': all(np.array_equal(TODOS0[n], TODOS1[n]) for n in gi if n.startswith('tail_')),
    'soma_min_max': [round(float(soma.min()), 4), round(float(soma.max()), 4)], 'max_ossos': int(nos.max()),
    'vazamento_head': {
        'abaixo_do_pescoco_z<1.06': {'original': int((HDo > 0.01)[z < 1.06].sum()), 'e1e4a': int((HD > 0.01)[z < 1.06].sum()), 'depois': int((HD2 > 0.01)[z < 1.06].sum())},
        'no_tronco_z<1.00': int((HD2 > 0.01)[z < 1.0].sum()),
        'em_vertices_com_ombro': int(((HD2 > 0.01) & ((TODOS1['shoulder.L'] > 0.01) | (TODOS1['shoulder.R'] > 0.01))).sum())},
    'garganta_14': {}})
P = [958, 959, 960, 962, 963, 1039, 2615, 2616, 2617, 2618, 2619, 2620, 2621, 2622]
for nome, w0, w1 in (('chest', CH, CH2), ('neck', NK, NK2), ('head', HD, HD2)):
    R['garganta_14'][nome] = {'original': round(float(np.mean([CHo, NKo, HDo][['chest', 'neck', 'head'].index(nome)][P])), 3),
                              'e1e4a': round(float(w0[P].mean()), 3), 'depois': round(float(w1[P].mean()), 3)}
assert R['cauda_igual'] and R['so_chest_neck_head_mudaram'] and abs(soma.min() - 1) < 0.01 and abs(soma.max() - 1) < 0.01 and R['max_ossos'] <= 4, R
json.dump({'indices': [int(k) for k in mud], 'mascara': [round(float(m[k]), 3) for k in mud]}, open(REL.replace('.json', '_vertices.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(R, open(REL, 'w'), indent=1); print('GARGANTA_OK', json.dumps(R))
