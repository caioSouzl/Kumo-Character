"""Auditoria de esqueleto, pesos, topologia e deformação do Kumo (só leitura: o .blend nunca é salvo).
blender -b V9-O/kumo_v9_O.blend --python src/auditoria_deformacao.py -- <pasta_saida>
Saída: auditoria.json + imagens (pesos_*.png, teste_*.png)."""
import collections
import bpy, sys, os, json, math, colorsys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index('--') + 1]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
R = {}                                    # relatório

# ---------- estado de repouso (sem ação, sem constraints) — só na memória
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'XYZ' if pb.rotation_mode == 'AXIS_ANGLE' else pb.rotation_mode
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    for c in pb.constraints: c.mute = True
bpy.context.view_layer.update()

def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); eo.to_mesh_clear()
    return co.reshape(-1, 3)
REST = deform()
NV = len(REST)

gn = {g.index: g.name for g in ob.vertex_groups}
DEF = [b.name for b in rig.data.bones if b.use_deform]
W = {n: np.zeros(NV) for n in DEF}
for v in me.vertices:
    for g in v.groups:
        n = gn[g.group]
        if n in W: W[n][v.index] = g.weight
WM = np.stack([W[n] for n in DEF], 1)
DOM = np.array(DEF)[WM.argmax(1)]

def regiao(n):
    for k, g in [('tail', 'cauda'), ('lingua', 'lingua'), ('palpebra', 'palpebra'), ('olho', 'olho'), ('jaw', 'cabeca'), ('labio', 'cabeca'),
                 ('corr_', 'corretivo'), ('dedo', 'mao'), ('polegar', 'mao'), ('metacarpo', 'mao'), ('hand', 'mao'), ('forearm', 'braco'),
                 ('upper_arm', 'braco'), ('shoulder', 'ombro'), ('thigh', 'perna'), ('shin', 'perna'), ('foot', 'pe'), ('head', 'cabeca'),
                 ('neck', 'pescoco'), ('chest', 'tronco'), ('spine', 'tronco'), ('hips', 'quadril')]:
        if k in n: return g + (n[-2:] if n[-2:] in ('.L', '.R') else '')
    return n
REG = np.array([regiao(n) for n in DOM])

def bw(n):   # cabeça/cauda do osso no mundo (repouso)
    b = rig.data.bones[n]; return rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local

# ---------- 1. Esqueleto
bvh = BVHTree.FromPolygons([Vector(c) for c in REST], [p.vertices[:] for p in me.polygons])
def secao(p, eixo):
    """raios perpendiculares ao osso a partir de p: raio médio, deslocamento do centro (fração do raio), dentro?"""
    eixo = eixo.normalized(); a = eixo.orthogonal().normalized(); b = eixo.cross(a)
    hits = []
    for i in range(16):
        t = 2 * math.pi * i / 16; d = a * math.cos(t) + b * math.sin(t)
        h = bvh.ray_cast(p, d, 1.0)
        if h[0] is not None: hits.append(h[0])
    if len(hits) < 12: return None
    c = sum(hits, Vector()) / len(hits); r = sum((h - p).length for h in hits) / len(hits)
    return {'raio_mm': round(r * 1000, 1), 'descentrado': round((c - p).length / r, 2), 'raios_ok': len(hits)}
JUNTAS = {'quadril.L': ('thigh.L', 'h'), 'joelho.L': ('shin.L', 'h'), 'tornozelo.L': ('foot.L', 'h'),
          'quadril.R': ('thigh.R', 'h'), 'joelho.R': ('shin.R', 'h'), 'tornozelo.R': ('foot.R', 'h'),
          'ombro.L': ('upper_arm.L', 'h'), 'cotovelo.L': ('forearm.L', 'h'), 'pulso.L': ('hand.L', 'h'),
          'ombro.R': ('upper_arm.R', 'h'), 'cotovelo.R': ('forearm.R', 'h'), 'pulso.R': ('hand.R', 'h'),
          'cintura': ('spine', 'h'), 'peito': ('chest', 'h'), 'pescoco': ('neck', 'h'), 'base_cabeca': ('head', 'h'),
          'base_cauda': ('tail_01', 'h'), 'cauda_06': ('tail_06', 'h'), 'cauda_13': ('tail_13', 'h'), 'cauda_20': ('tail_20', 'h')}
esq = {}
for j, (n, _) in JUNTAS.items():
    h, t = bw(n); s = secao(h, t - h); esq[j] = s if s else {'fora_da_malha_ou_borda': True}
R['juntas'] = esq
# eixos e espelhamento L/R
esp = {}
for n in DEF:
    if not n.endswith('.L'): continue
    r = n[:-2] + '.R'
    if r not in rig.data.bones: continue
    mL = (rig.matrix_world @ rig.data.bones[n].matrix_local).to_3x3(); mR = (rig.matrix_world @ rig.data.bones[r].matrix_local).to_3x3()
    M = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))
    xL, yL = mL.col[0], mL.col[1]; xR, yR = M @ mR.col[0], M @ mR.col[1]
    ang = lambda a, b: round(math.degrees(a.angle(b)), 1)
    esp[n[:-2]] = {'dir_osso_graus': ang(yL, yR), 'eixo_dobra_graus': min(ang(xL, xR), ang(xL, -xR)),
                   'comp_L_mm': round(rig.data.bones[n].length * 1000), 'comp_R_mm': round(rig.data.bones[r].length * 1000)}
R['espelho_LR'] = esp
R['hierarquia'] = {b.name: (b.parent.name if b.parent else None) for b in rig.data.bones
                   if b.use_deform and not b.name.startswith(('tail_', 'lingua', 'palpebra', 'dedo', 'polegar'))}
R['hierarquia']['tail_01..26'] = 'cadeia: ' + ' > '.join(b.parent.name for b in rig.data.bones if b.name.startswith('tail_'))[:60] + '…'

# ---------- 2. Pesos
cnt = (WM > 1e-4).sum(1)
R['pesos'] = {'vertices': NV, 'influencias_por_vertice': {int(k): int((cnt == k).sum()) for k in np.unique(cnt)},
              'soma_min': round(float(WM.sum(1).min()), 3), 'soma_max': round(float(WM.sum(1).max()), 3),
              'ossos_deform_sem_vertice': [n for n in DEF if W[n].max() == 0]}
rig1 = {}
for rg in np.unique(REG):
    m = REG == rg; rig1[str(rg)] = {'vertices': int(m.sum()), 'um_osso_so_%': round(float((cnt[m] == 1).mean() * 100))}
R['pesos']['rigidez_por_regiao'] = rig1
# influência longe do osso: peso >0.1 num osso cujo segmento fica a >2,5x da distância do osso mais próximo e >8 cm
segs = {n: bw(n) for n in DEF}
def dist_seg(P, a, b):
    a = np.array(a); b = np.array(b); ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
D = np.stack([dist_seg(REST, *segs[n]) for n in DEF], 1)
Dmin = np.where(WM > 0, D, 9).min(1)
longe = {}
for k, n in enumerate(DEF):
    m = (WM[:, k] > 0.1) & (D[:, k] > np.maximum(2.5 * Dmin, 0.08))
    if m.sum(): longe[n] = {'vertices': int(m.sum()), 'regioes': sorted(set(REG[m].tolist()))[:6], 'dist_max_cm': round(float(D[m, k].max() * 100), 1)}
R['pesos']['influencia_longe'] = longe
# vazamentos entre regiões que não deviam se tocar
def vaz(ossos_pref, regs):
    idx = [k for k, n in enumerate(DEF) if n.startswith(ossos_pref)]
    m = np.isin(REG, regs) & (WM[:, idx].sum(1) > 0.05); return int(m.sum())
R['pesos']['vazamentos'] = {
    'perna_na_cauda': vaz(('thigh', 'shin', 'foot'), ['cauda']), 'cauda_na_perna': vaz(('tail_',), ['perna.L', 'perna.R', 'pe.L', 'pe.R']),
    'braco_na_cabeca': vaz(('upper_arm', 'forearm', 'hand'), ['cabeca']), 'braco_no_tronco': vaz(('upper_arm', 'forearm'), ['tronco', 'quadril']),
    'cabeca_no_tronco': vaz(('head',), ['tronco', 'ombro.L', 'ombro.R']), 'perna_no_tronco': vaz(('thigh',), ['tronco'])}
# transição nas juntas: largura da faixa onde os dois ossos têm 10–90%
PARES = {'joelho.L': ('thigh.L', 'shin.L'), 'joelho.R': ('thigh.R', 'shin.R'), 'tornozelo.L': ('shin.L', 'foot.L'), 'tornozelo.R': ('shin.R', 'foot.R'),
         'quadril.L': ('hips', 'thigh.L'), 'quadril.R': ('hips', 'thigh.R'), 'cotovelo.L': ('upper_arm.L', 'forearm.L'), 'cotovelo.R': ('upper_arm.R', 'forearm.R'),
         'pulso.L': ('forearm.L', 'hand.L'), 'pulso.R': ('forearm.R', 'hand.R'), 'ombro.L': ('shoulder.L', 'upper_arm.L'), 'ombro.R': ('shoulder.R', 'upper_arm.R'),
         'cintura': ('spine', 'chest'), 'pescoco': ('neck', 'head'), 'peito_pescoco': ('chest', 'neck'), 'base_cauda': ('hips', 'tail_01')}
tr = {}
for j, (a, b) in PARES.items():
    ha, ta = bw(a); hb, tb = bw(b); J = np.array(hb); ax = np.array((tb - hb).normalized())
    sa = W[a] / np.maximum(W[a] + W[b], 1e-9); m = (W[a] + W[b]) > 0.5
    proj = (REST - J) @ ax
    faixa = m & (sa > 0.1) & (sa < 0.9)
    larg = float(np.percentile(proj[faixa], 95) - np.percentile(proj[faixa], 5)) if faixa.sum() > 5 else 0.0
    rr = esq.get(j, {}).get('raio_mm') if j in esq else None
    tr[j] = {'faixa_mm': round(larg * 1000, 1), 'vertices_na_faixa': int(faixa.sum()), 'raio_mm': rr,
             'faixa_sobre_raio': round(larg * 1000 / rr, 2) if rr else None,
             'centro_da_faixa_mm': round(float(np.median(proj[faixa])) * 1000, 1) if faixa.sum() > 5 else None}
R['pesos']['transicao_juntas'] = tr
# cauda: índice médio ponderado ao longo do comprimento (deve crescer sem voltar)
tidx = [k for k, n in enumerate(DEF) if n.startswith('tail_')]; tnum = np.array([int(DEF[k][5:]) for k in tidx])
tw = WM[:, tidx]; tm = tw.sum(1) > 0.5
idx_med = (tw[tm] * tnum).sum(1) / tw[tm].sum(1)
salto = (tw[tm] > 0.05)
spread = np.array([tnum[r].max() - tnum[r].min() if r.any() else 0 for r in salto])
R['pesos']['cauda'] = {'vertices': int(tm.sum()), 'um_osso_so_%': round(float(((tw[tm] > 1e-4).sum(1) == 1).mean() * 100)),
                       'ossos_por_vertice_max': int(spread.max() + 1), 'vertices_com_ossos_distantes(>2)': int((spread > 2).sum()),
                       'vertices_por_osso': {f'tail_{i:02d}': int((np.round(idx_med) == i).sum()) for i in range(1, 27)}}

# ---------- 3. Topologia
fl = np.array([len(p.vertices) for p in me.polygons])
el = np.array([(Vector(REST[e.vertices[0]]) - Vector(REST[e.vertices[1]])).length for e in me.edges])
topo = {'faces': int(len(fl)), 'triangulos': int((fl == 3).sum()), 'quads': int((fl == 4).sum()), 'aresta_media_mm': round(float(el.mean() * 1000), 1)}
an = {}
for j, (n, _) in JUNTAS.items():
    if j.startswith(('cauda', 'base_cabeca')): continue
    h, t = bw(n); ax = np.array((t - h).normalized()); r = (esq[j].get('raio_mm') or 60) / 1000
    proj = (REST - np.array(h)) @ ax; radial = np.linalg.norm((REST - np.array(h)) - proj[:, None] * ax, axis=1)
    m = (np.abs(proj) < r) & (radial < 1.6 * r)
    ps = np.sort(proj[m]); aneis = int((np.diff(ps) > 0.004).sum() + 1) if len(ps) else 0
    an[j] = {'vertices_na_junta': int(m.sum()), 'vertices_por_cm': round(m.sum() / (2 * r * 100), 1), 'cortes_ao_longo(aprox)': aneis}
topo['juntas'] = an
R['topologia'] = topo

# ---------- 4. Testes de deformação
# Cycles (o Workbench precisa de GPU/EGL, que não há no servidor)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.55; sc.world = w
sol = bpy.data.objects.new('sol_aud', bpy.data.lights.new('sol_aud', 'SUN')); sol.data.energy = 3.2; sc.collection.objects.link(sol)
sol.rotation_euler = (math.radians(40), math.radians(-25), math.radians(-30))
def mat_pele():
    m = bpy.data.materials.new('aud_pele'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (0.45, 0.66, 0.38, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.7; return m
def mat_peso():
    m = bpy.data.materials.new('aud_peso'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'aud_peso'; e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(a.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs[0]); return m
ORIG_MATS = [m for m in me.materials]
def usar(m):
    me.materials.clear(); me.materials.append(m)
usar(mat_pele())
sc.render.resolution_x = 420; sc.render.resolution_y = 420
cam = bpy.data.objects.new('cam_aud', bpy.data.cameras.new('cam_aud')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
VIS = {'frente': Vector((0, -1, 0)), 'lado': Vector((-1, 0, 0)), 'tras': Vector((0, 1, 0)), 'cima': Vector((0, 0, 1)), 'diag': Vector((-0.7, -0.7, 0.2))}
def foto(caminho, alvo, vista, escala):
    d = VIS[vista].normalized(); cam.location = alvo + d * 4; cam.data.ortho_scale = escala
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler() if vista != 'cima' else (0, 0, 0)
    sc.render.filepath = caminho; bpy.ops.render.render(write_still=True)

def zerar():
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
def girar(n, eixo, graus):
    pb = rig.pose.bones[n]; q = Matrix.Rotation(math.radians(graus), 4, eixo).to_quaternion()
    if pb.rotation_mode == 'QUATERNION': pb.rotation_quaternion = pb.rotation_quaternion @ q
    else: pb.rotation_euler = (pb.rotation_euler.to_quaternion() @ q).to_euler(pb.rotation_mode)
def ponta(n):
    bpy.context.view_layer.update(); return (rig.matrix_world @ rig.pose.bones[n].tail).copy()
def escolher(n, quer, eixos=('X', 'Z'), mede=None):
    """eixo e sinal em que a ponta (de mede, ou do próprio osso) vai mais na direção quer"""
    mede = mede or n; zerar(); p0 = ponta(mede); melhor = None
    for e in eixos:
        for s in (1, -1):
            zerar(); girar(n, e, 30 * s); d = (ponta(mede) - p0).normalized().dot(quer)
            if not melhor or d > melhor[0]: melhor = (d, e, s)
    zerar(); return melhor[1], melhor[2]

fc = [p.vertices[:] for p in me.polygons]
vf = [set(p) for p in fc]
def cruzamentos(co):
    t = BVHTree.FromPolygons([Vector(c) for c in co], fc); par = t.overlap(t)
    return sum(1 for a, b in par if a < b and not (vf[a] & vf[b]))
CRZ0 = cruzamentos(REST)
FREG = [collections.Counter(REG[list(f)]).most_common(1)[0][0] for f in fc]
def cruz_regioes(co):
    t = BVHTree.FromPolygons([Vector(c) for c in co], fc)
    return collections.Counter('+'.join(sorted((str(FREG[a]), str(FREG[b])))) for a, b in t.overlap(t) if a < b and not (vf[a] & vf[b]))
CRZ0R = cruz_regioes(REST)

def descendentes(n):
    b = rig.data.bones[n]; return {n} | {c.name for c in b.children_recursive}
def medir(nome, ossos, junta, esperado):
    co = deform(); dsp = np.linalg.norm(co - REST, axis=1)
    J = np.array(bw(junta)[0]); r = (esq.get(nome.split('_')[0], {}) or {}).get('raio_mm') or 70
    r = r / 1000; perto = np.linalg.norm(REST - J, axis=1) < 1.3 * r
    pb = rig.pose.bones[junta]; Jd = np.array(rig.matrix_world @ pb.head)
    razao = np.linalg.norm(co[perto] - Jd, axis=1) / np.maximum(np.linalg.norm(REST[perto] - J, axis=1), 1e-6)
    mov = dsp > 0.002
    fora = {}
    for rg in np.unique(REG[mov]):
        if not any(rg.startswith(e) for e in esperado):
            mm = mov & (REG == rg); fora[str(rg)] = {'vertices': int(mm.sum()), 'mov_max_mm': round(float(dsp[mm].max() * 1000), 1)}
    cr = cruz_regioes(co); crn = {k: v - CRZ0R.get(k, 0) for k, v in cr.items() if v - CRZ0R.get(k, 0)}
    return {'cruzamentos_novos': cruzamentos(co) - CRZ0, 'cruzamentos_por_regiao': dict(sorted(crn.items(), key=lambda x: -x[1])), 'encolhe_junta_p5': round(float(np.percentile(razao, 5)), 2) if perto.any() else None,
            'encolhe_junta_min': round(float(razao.min()), 2) if perto.any() else None, 'mexeu_fora_do_esperado': fora}

T = {}
def teste(nome, poses, alvo_osso, vistas, escala, esperado, junta):
    """poses: lista de (osso, eixo, sinal, fração do ângulo); ângulos 0/45/90/120"""
    res = {}
    for ang in (0, 45, 90, 120):
        zerar()
        for (n, e, s, f) in poses: girar(n, e, s * ang * f)
        bpy.context.view_layer.update()
        if ang: res[ang] = medir(nome, [p[0] for p in poses], junta, esperado)
        alvo = (rig.matrix_world @ rig.pose.bones[alvo_osso].head) if ang == 0 else alvo_fix
        if ang == 0: alvo_fix = alvo.copy()
        for v in vistas: foto(f'{OUT}/_t_{nome}_{v}_{ang}.png', alvo_fix, v, escala)
    T[nome] = res; zerar()

Y, Z, X = Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))
for L in ('L', 'R'):
    sx = 1 if L == 'L' else -1
    e, s = escolher(f'shin.{L}', Y, ('X',)); teste(f'joelho.{L}', [(f'shin.{L}', e, s, 1)], f'shin.{L}', ('lado',), 0.8, [f'perna.{L}', f'pe.{L}'], f'shin.{L}')
    e, s = escolher(f'thigh.{L}', -Y, ('X',)); teste(f'quadril.{L}', [(f'thigh.{L}', e, s, 1)], f'thigh.{L}', ('lado', 'frente'), 1.0, [f'perna.{L}', f'pe.{L}'], f'thigh.{L}')
    e, s = escolher(f'forearm.{L}', -Y, ('X', 'Z')); teste(f'cotovelo.{L}', [(f'forearm.{L}', e, s, 1)], f'forearm.{L}', ('lado', 'frente'), 0.7, [f'braco.{L}', f'mao.{L}'], f'forearm.{L}')
    e, s = escolher(f'upper_arm.{L}', (X * sx + Z).normalized(), ('X', 'Z')); teste(f'ombro.{L}', [(f'upper_arm.{L}', e, s, 1)], f'upper_arm.{L}', ('frente', 'tras'), 0.9, [f'braco.{L}', f'mao.{L}', f'ombro.{L}'], f'upper_arm.{L}')
# agachamento: as duas coxas sobem, as canelas dobram (fração: coxa 0.75, canela 1.0 do ângulo)
ag = []
for L in ('L', 'R'):
    e, s = escolher(f'thigh.{L}', -Y, ('X',)); ag.append((f'thigh.{L}', e, s, 0.75))
    e, s = escolher(f'shin.{L}', Y, ('X',)); ag.append((f'shin.{L}', e, s, 1.0))
teste('agachar', ag, 'hips', ('lado', 'frente'), 1.4, ['perna', 'pe', 'quadril'], 'thigh.L')
# tronco: torção (Y) dividida entre spine e chest; inclinação para a frente
teste('tronco_torcao', [('spine', 'Y', 1, 0.4), ('chest', 'Y', 1, 0.6)], 'spine', ('frente', 'cima'), 1.6, ['tronco', 'ombro', 'braco', 'mao', 'pescoco', 'cabeca', 'olho', 'palpebra', 'lingua'], 'chest')
e, s = escolher('spine', -Y, ('X',), mede='chest'); teste('tronco_frente', [('spine', e, s, 0.5), ('chest', e, s, 0.5)], 'spine', ('lado',), 1.6, ['tronco', 'ombro', 'braco', 'mao', 'pescoco', 'cabeca', 'olho', 'palpebra', 'lingua'], 'chest')
e, s = escolher('neck', -Y, ('X',), mede='head'); teste('pescoco', [('neck', e, s, 0.35)], 'neck', ('lado', 'tras'), 1.2, ['pescoco', 'cabeca', 'olho', 'palpebra', 'lingua'], 'neck')
# cauda: curvatura progressiva (cada osso gira ângulo/26 * 2 em X; aos 120 = 240° no total)
cauda = [(f'tail_{i:02d}', 'X', 1, 2 / 26) for i in range(1, 27)]
teste('cauda', cauda, 'tail_01', ('lado', 'tras'), 1.4, ['cauda'], 'tail_01')
R['testes'] = T
R['testes_nota'] = ('encolhe_junta = distância deformada / distância em repouso dos vértices perto da junta; '
                    '<0.6 = a malha afunda na junta. cruzamentos_novos = pares de faces que passam a se atravessar. '
                    'mexeu_fora_do_esperado = regiões que se moveram >2 mm sem pertencerem ao membro testado.')

# ---------- pesos: Weight Paint convencional (azul 0 → vermelho 1) por osso
ca = me.color_attributes.new('aud_peso', 'FLOAT_COLOR', 'POINT'); usar(mat_peso())
def cmap(x):
    x = float(np.clip(x, 0, 1)); h = (1 - x) * 0.6666; return colorsys.hsv_to_rgb(h, 1, 1)
def pintar(vals):
    cols = np.array([(*cmap(v), 1) for v in vals]).ravel(); ca.data.foreach_set('color', cols)
zerar()
for n, alvo, esc, vistas in [('thigh.L', 'thigh.L', 0.9, ('frente', 'tras')), ('shin.L', 'shin.L', 0.7, ('frente', 'lado')),
                             ('foot.L', 'foot.L', 0.6, ('frente', 'lado')), ('hips', 'hips', 1.2, ('frente', 'tras')),
                             ('upper_arm.L', 'upper_arm.L', 0.8, ('frente', 'tras')), ('forearm.L', 'forearm.L', 0.7, ('frente', 'lado')),
                             ('shoulder.L', 'shoulder.L', 0.9, ('frente', 'tras')), ('chest', 'chest', 1.3, ('frente', 'tras')),
                             ('spine', 'spine', 1.3, ('frente', 'tras')), ('neck', 'neck', 1.2, ('frente', 'lado')),
                             ('head', 'neck', 2.0, ('frente', 'lado')), ('tail_01', 'tail_01', 0.8, ('tras', 'lado'))]:
    pintar(W[n]); h = bw(alvo)[0]
    for v in vistas: foto(f'{OUT}/_p_{n}_{v}.png', h, v, esc)
# cauda: matiz pelo índice médio do osso (degradê contínuo = transição boa; faixas = degraus)
idx_all = (WM[:, tidx] * tnum).sum(1) / np.maximum(WM[:, tidx].sum(1), 1e-9)
cols = []
for k in range(NV):
    if WM[k, tidx].sum() > 0.5: cols.append((*colorsys.hsv_to_rgb((idx_all[k] - 1) / 26 * 0.83, 0.9, 1), 1))
    else: cols.append((0.85, 0.85, 0.85, 1))
ca.data.foreach_set('color', np.array(cols).ravel())
h = bw('tail_06')[0]
for v in ('lado', 'tras', 'cima'): foto(f'{OUT}/_p_cauda_indice_{v}.png', h, v, 1.2)
me.color_attributes.remove(ca)

json.dump(R, open(f'{OUT}/auditoria.json', 'w'), indent=1, ensure_ascii=False)
print('AUDITORIA_OK', OUT)
