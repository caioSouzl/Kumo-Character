"""Etapa 1 da correção do V9-O: pivô do ombro e eixo do braço no centro da malha, eixos de dobra do braço direito
espelhados do esquerdo, e animações re-assadas para os ossos do braço manterem a mesma orientação no mundo.
Não toca na malha, nos pesos nem na cauda.
blender -b <entrada.blend> --python src/correcao_e1_ombros.py -- <saida.blend> <relatorio.json>"""
import bpy, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras import anim_utils

a = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = a[0], a[1]
sc = bpy.context.scene; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
ORD = ('shoulder', 'upper_arm', 'forearm', 'hand')
ARM = [f'{b}.{s}' for s in 'LR' for b in ORD]
R = {}

def zerar():
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
def malha():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); eo.to_mesh_clear(); return co.reshape(-1, 3)
def cb_de(ac): return anim_utils.action_get_channelbag_for_slot(ac, ac.slots[0])
def wq(n): return (rig.matrix_world @ rig.pose.bones[n].matrix).to_quaternion()

# ---------- 0. antes: malha parada, orientação dos ossos do braço em cada quadro de cada ação
rig.animation_data.action = None; zerar(); REST0 = malha()
PESOS0 = {g.name: [(v.index, gg.weight) for v in me.vertices for gg in v.groups if gg.group == g.index] for g in ob.vertex_groups}
GEO0 = np.array([v.co[:] for v in me.vertices])
REC, ACOES = {}, []
for ac in bpy.data.actions:
    cb = cb_de(ac)
    if not cb or not any(fc.data_path.split('"')[1] in ARM for fc in cb.fcurves if fc.data_path.startswith('pose.bones')): continue
    ACOES.append(ac.name); zerar(); rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]
    f0, f1 = int(ac.frame_range[0]), int(ac.frame_range[1]); REC[ac.name] = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); REC[ac.name][f] = {n: wq(n) for n in ARM}
rig.animation_data.action = None; zerar()

# ---------- 1. centro da malha ao longo do braço
bvh = BVHTree.FromPolygons([Vector(c) for c in GEO0], [p.vertices[:] for p in me.polygons])
def centro(p, ax):
    ax = ax.normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); hs = []
    for i in range(24):
        t = 2 * math.pi * i / 24; h = bvh.ray_cast(p, u * math.cos(t) + w * math.sin(t), 0.4)
        if h[0] is not None: hs.append(h[0])
    return sum(hs, Vector()) / len(hs)
def centro_it(p, ax):
    for _ in range(4): p = centro(p, ax)
    return p
def desvio_braco(s):
    """distância média do osso upper_arm ao centro da malha (50–100% do comprimento), em mm"""
    b = rig.data.bones[f'upper_arm.{s}']; H, T = b.head_local, b.tail_local; ax = T - H; ds = []
    for f in (0.5, 0.7, 0.85, 1.0):
        p = H.lerp(T, f); ds.append((centro_it(p, ax) - p).length * 1000)
    return round(sum(ds) / len(ds), 1)
R['antes'] = {s: {'desvio_braco_mm': desvio_braco(s), 'pivo': [round(x, 3) for x in rig.data.bones[f'upper_arm.{s}'].head_local],
                  'cotovelo': [round(x, 3) for x in rig.data.bones[f'forearm.{s}'].head_local]} for s in 'LR'}

bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for s in 'LR':
    ua, fa, sh = eb[f'upper_arm.{s}'], eb[f'forearm.{s}'], eb[f'shoulder.{s}']
    H, T = ua.head.copy(), ua.tail.copy(); ax = T - H
    cs = [centro_it(H.lerp(T, f), ax) for f in (0.5, 0.7, 0.85, 1.0)]
    P = np.array([c[:] for c in cs]); m = P.mean(0); d = np.linalg.svd(P - m)[2][0]
    if d[2] > 0: d = -d                                     # aponta para o cotovelo (para baixo)
    E = Vector(cs[-1])                                       # cotovelo no centro da malha
    t = (H.z - m[2]) / d[2]; piv = Vector(m + d * t)         # pivô: na reta do braço, na altura do ombro atual
    sh.tail = piv; ua.head = piv; ua.tail = E; fa.head = E
# eixos de dobra: o lado direito vira o espelho do esquerdo (roll), com os limites espelhados
M = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))
for b in ORD:
    eb[f'{b}.R'].align_roll(M @ eb[f'{b}.L'].z_axis)
bpy.ops.object.mode_set(mode='OBJECT')
for b in ('upper_arm', 'forearm', 'hand'):
    cL = next(c for c in rig.pose.bones[f'{b}.L'].constraints if c.type == 'LIMIT_ROTATION')
    cR = next(c for c in rig.pose.bones[f'{b}.R'].constraints if c.type == 'LIMIT_ROTATION')
    cR.min_x, cR.max_x = cL.min_x, cL.max_x; cR.min_y, cR.max_y = -cL.max_y, -cL.min_y; cR.min_z, cR.max_z = -cL.max_z, -cL.min_z
R['depois'] = {s: {'desvio_braco_mm': desvio_braco(s), 'pivo': [round(x, 3) for x in rig.data.bones[f'upper_arm.{s}'].head_local],
                   'cotovelo': [round(x, 3) for x in rig.data.bones[f'forearm.{s}'].head_local]} for s in 'LR'}
esp = {}
for b in ORD:
    mL = rig.data.bones[f'{b}.L'].matrix_local.to_3x3(); mR = rig.data.bones[f'{b}.R'].matrix_local.to_3x3()
    xL, xR = mL.col[0], M @ mR.col[0]; esp[b] = round(min(math.degrees(xL.angle(xR)), math.degrees(xL.angle(-xR))), 1)
R['depois']['eixo_dobra_LR_graus'] = esp

# ---------- 2. animações: mesma orientação no mundo para os 8 ossos do braço
def reassar():
    for nome in ACOES:
        ac = bpy.data.actions[nome]; cb = cb_de(ac)
        for fc in [fc for fc in cb.fcurves if fc.data_path.startswith('pose.bones') and fc.data_path.split('"')[1] in ARM and 'rotation' in fc.data_path]:
            cb.fcurves.remove(fc)
        zerar(); rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; ant = {}
        for f, alvo in REC[nome].items():
            sc.frame_set(f)
            for s in 'LR':
                for b in ORD:
                    n = f'{b}.{s}'; pb = rig.pose.bones[n]; bpy.context.view_layer.update()
                    Mc = pb.matrix; q = (rig.matrix_world.inverted().to_quaternion() @ alvo[n])
                    pb.matrix = Matrix.LocRotScale(Mc.to_translation(), q, Mc.to_scale())
                    if n in ant and pb.rotation_quaternion.dot(ant[n]) < 0: pb.rotation_quaternion = -pb.rotation_quaternion
                    ant[n] = pb.rotation_quaternion.copy(); pb.keyframe_insert('rotation_quaternion', frame=f, group=n)
        rig.animation_data.action = None
def conferir():
    pior, onde = 0.0, None
    for nome in ACOES:
        ac = bpy.data.actions[nome]; zerar(); rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]
        for f, alvo in REC[nome].items():
            sc.frame_set(f)
            for n in ARM:
                d = math.degrees(wq(n).rotation_difference(alvo[n]).angle)
                if d > 180: d = 360 - d
                if d > pior: pior, onde = d, (nome, f, n)
    rig.animation_data.action = None; return round(pior, 2), onde
def alargar_limites():
    """os limites passam a caber o que as animações usam (espelhados: L e R iguais)"""
    usa = {}
    for nome in ACOES:
        ac = bpy.data.actions[nome]; zerar(); rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]
        for f in REC[nome]:
            sc.frame_set(f)
            for s in 'LR':
                for b in ('upper_arm', 'forearm', 'hand'):
                    e = rig.pose.bones[f'{b}.{s}'].rotation_quaternion.to_euler('ZYX')
                    v = (e.x, e.y, e.z) if s == 'L' else (e.x, -e.y, -e.z)
                    lo, hi = usa.get(b, ([9] * 3, [-9] * 3)); usa[b] = ([min(lo[i], v[i]) for i in range(3)], [max(hi[i], v[i]) for i in range(3)])
    rig.animation_data.action = None; mud = {}
    for b, (lo, hi) in usa.items():
        cL = next(c for c in rig.pose.bones[f'{b}.L'].constraints if c.type == 'LIMIT_ROTATION')
        cR = next(c for c in rig.pose.bones[f'{b}.R'].constraints if c.type == 'LIMIT_ROTATION')
        m1 = math.radians(1); ant = [math.degrees(x) for x in (cL.min_x, cL.max_x, cL.min_y, cL.max_y, cL.min_z, cL.max_z)]
        cL.min_x = min(cL.min_x, lo[0] - m1); cL.max_x = max(cL.max_x, hi[0] + m1)
        cL.min_y = min(cL.min_y, lo[1] - m1); cL.max_y = max(cL.max_y, hi[1] + m1)
        cL.min_z = min(cL.min_z, lo[2] - m1); cL.max_z = max(cL.max_z, hi[2] + m1)
        cR.min_x, cR.max_x = cL.min_x, cL.max_x; cR.min_y, cR.max_y = -cL.max_y, -cL.min_y; cR.min_z, cR.max_z = -cL.max_z, -cL.min_z
        dep = [math.degrees(x) for x in (cL.min_x, cL.max_x, cL.min_y, cL.max_y, cL.min_z, cL.max_z)]
        if any(abs(x - y) > 0.01 for x, y in zip(ant, dep)): mud[b] = {'antes': [round(x) for x in ant], 'depois': [round(x) for x in dep]}
    return mud
LIMS = [c for n in ARM for c in rig.pose.bones[n].constraints if c.type == 'LIMIT_ROTATION']
for c in LIMS: c.mute = True          # assa sem limites (um pai travado faria o filho compensar errado)
reassar()
R['limites_alargados'] = alargar_limites()
for c in LIMS: c.mute = False
R['reassar_pior_graus'] = conferir()
R['acoes_reassadas'] = ACOES

# ---------- 3. garantias
rig.animation_data.action = None; zerar(); REST1 = malha()
R['repouso_dif_max_mm'] = round(float(np.abs(REST1 - REST0).max() * 1000), 4)
R['geometria_dif_max'] = float(np.abs(np.array([v.co[:] for v in me.vertices]) - GEO0).max())
PESOS1 = {g.name: [(v.index, gg.weight) for v in me.vertices for gg in v.groups if gg.group == g.index] for g in ob.vertex_groups}
R['pesos_iguais'] = PESOS0 == PESOS1
assert R['geometria_dif_max'] == 0 and R['pesos_iguais'] and R['repouso_dif_max_mm'] < 0.01, R
bpy.ops.wm.save_as_mainfile(filepath=SAIDA, copy=False)
json.dump(R, open(REL, 'w'), indent=1, default=str)
print('E1_OK', json.dumps(R, default=str)[:1500])
