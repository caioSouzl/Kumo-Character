"""Investiga os cruzamentos de faces de cada teste: separa contato entre partes do corpo de dobra da pele.
Só leitura: o .blend nunca é salvo.
blender -b <arquivo.blend> --python src/investigar_cruzamentos.py -- <pasta_saida> [fotos]

Para cada par de faces que se cruzam na pose (e não se cruzavam em repouso) mede a distância pela
superfície, em repouso, entre as duas faces:
  dobra_local  < 5 cm   a pele da própria junta dobra sobre si mesma (defeito de deformação)
  dobra_larga  5-15 cm  pele próxima, mas não da mesma dobra (a examinar)
  contato      > 15 cm  duas partes diferentes do corpo se encostam (limite de pose, não de pesos)
Também mede quanto as faces envolvidas esticaram ou encolheram (0 = forma igual ao repouso).
O cotovelo é testado também numa dobra definida no mundo (ponta do antebraço para a frente), igual
para os dois lados e para os dois arquivos, porque a dobra pelo eixo do osso muda quando o osso muda."""
import bpy, sys, os, json, math, heapq, collections
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--') + 1:]; OUT = args[0]; FOTOS = 'fotos' in args; SO = next((a[3:].split(',') for a in args if a.startswith('so=')), None); os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    for c in pb.constraints: c.mute = True
bpy.context.view_layer.update()
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); eo.to_mesh_clear(); return co.reshape(-1, 3)
REST = deform(); NV = len(REST)
fc = [p.vertices[:] for p in me.polygons]; vf = [set(f) for f in fc]
gn = {g.index: g.name for g in ob.vertex_groups}
DEF = [b.name for b in rig.data.bones if b.use_deform]
WM = np.zeros((NV, len(DEF))); di = {n: i for i, n in enumerate(DEF)}
for v in me.vertices:
    for g in v.groups:
        if gn[g.group] in di: WM[v.index, di[gn[g.group]]] = g.weight
DOM = np.array(DEF)[WM.argmax(1)]
def regiao(n):
    for k, g in [('tail', 'cauda'), ('lingua', 'lingua'), ('palpebra', 'palpebra'), ('olho', 'olho'), ('jaw', 'cabeca'), ('labio', 'cabeca'),
                 ('corr_', 'corretivo'), ('dedo', 'mao'), ('polegar', 'mao'), ('metacarpo', 'mao'), ('hand', 'mao'), ('forearm', 'antebraco'),
                 ('upper_arm', 'braco'), ('shoulder', 'ombro'), ('thigh', 'perna'), ('shin', 'perna'), ('foot', 'pe'), ('head', 'cabeca'),
                 ('neck', 'pescoco'), ('chest', 'tronco'), ('spine', 'tronco'), ('hips', 'quadril')]:
        if k in n: return g + (n[-2:] if n[-2:] in ('.L', '.R') else '')
    return n
REG = np.array([regiao(n) for n in DOM])
FREG = [collections.Counter(REG[list(f)]).most_common(1)[0][0] for f in fc]
viz = collections.defaultdict(list)
for e in me.edges:
    a, b = e.vertices; L = float(np.linalg.norm(REST[a] - REST[b])); viz[a].append((b, L)); viz[b].append((a, L))
ARE = np.array([e.vertices[:] for e in me.edges]); L0 = np.linalg.norm(REST[ARE[:, 0]] - REST[ARE[:, 1]], axis=1)
face_ares = collections.defaultdict(list)
for i, p in enumerate(me.polygons):
    for k in p.edge_keys: face_ares[i].append(k)
ek = {tuple(sorted(e.vertices)): i for i, e in enumerate(me.edges)}
def geodesica(fa, fb, lim=0.30):
    alvo = set(fc[fb]); d = {v: 0.0 for v in fc[fa]}; h = [(0.0, v) for v in fc[fa]]
    while h:
        x, v = heapq.heappop(h)
        if v in alvo: return x
        if x > lim: return None
        if x > d.get(v, 9): continue
        for u, L in viz[v]:
            if x + L < d.get(u, 9): d[u] = x + L; heapq.heappush(h, (x + L, u))
    return None
def pares(co):
    t = BVHTree.FromPolygons([Vector(c) for c in co], fc)
    return {(a, b) for a, b in t.overlap(t) if a < b and not (vf[a] & vf[b])}
P0 = pares(REST)
def zerar():
    for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
def girar(n, eixo, graus):
    pb = rig.pose.bones[n]; q = Matrix.Rotation(math.radians(graus), 4, eixo).to_quaternion(); pb.rotation_quaternion = pb.rotation_quaternion @ q
def girar_mundo(n, eixo_mundo, graus):
    pb = rig.pose.bones[n]; bpy.context.view_layer.update()
    eixo = (rig.matrix_world.to_3x3().inverted() @ eixo_mundo).normalized(); h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(graus), 4, eixo) @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
def ponta(n): bpy.context.view_layer.update(); return (rig.matrix_world @ rig.pose.bones[n].tail).copy()
def escolher(n, quer, eixos=('X', 'Z')):
    zerar(); p0 = ponta(n); m = None
    for e in eixos:
        for s in (1, -1):
            zerar(); girar(n, e, 30 * s); d = (ponta(n) - p0).normalized().dot(quer)
            if not m or d > m[0]: m = (d, e, s)
    zerar(); return m[1], m[2]
def analisar(co):
    novos = sorted(pares(co) - P0); est = np.abs(np.linalg.norm(co[ARE[:, 0]] - co[ARE[:, 1]], axis=1) / L0 - 1)
    cls = collections.Counter(); reg = collections.defaultdict(collections.Counter); fcls = {}; verts = collections.defaultdict(set)
    for a, b in novos:
        g = geodesica(a, b)
        c = 'contato' if g is None or g > 0.15 else ('dobra_local' if g < 0.05 else 'dobra_larga')
        cls[c] += 1; reg[c]['+'.join(sorted((FREG[a], FREG[b])))] += 1
        for f in (a, b):
            fcls[f] = min(fcls.get(f, c), c, key=['dobra_local', 'dobra_larga', 'contato'].index); verts[c] |= set(fc[f])
    est_f = {c: round(float(np.mean([max(est[ek[k]] for k in face_ares[f]) for f in fcls if fcls[f] == c])), 3) for c in cls}
    return {'total': len(novos), 'por_classe': dict(cls), 'regioes': {c: dict(r.most_common(6)) for c, r in reg.items()},
            'esticamento_medio_das_faces': est_f, 'vertices': {c: sorted(int(v) for v in s) for c, s in verts.items()}}, fcls
# câmera e material das fotos
if FOTOS:
    ca = me.color_attributes.new('crz', 'FLOAT_COLOR', 'CORNER')
    mt = bpy.data.materials.new('crz'); mt.use_nodes = True; nt = mt.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'crz'
    nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs[0]); me.materials.clear(); me.materials.append(mt)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 520
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.world = w
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
COR = {'dobra_local': (0.95, 0.05, 0.05, 1), 'dobra_larga': (1.0, 0.55, 0.0, 1), 'contato': (0.1, 0.35, 1.0, 1)}
VIS = {'frente': Vector((0, -1, 0)), 'tras': Vector((0, 1, 0)), 'lado_R': Vector((-1, 0, 0)), 'lado_L': Vector((1, 0, 0)), 'cima': Vector((0, -0.3, 1))}
def foto(nome, fcls, alvo, vistas, escala):
    cor = np.tile([0.8, 0.8, 0.8, 1.0], (len(me.loops), 1))
    for f, c in fcls.items():
        p = me.polygons[f]; cor[p.loop_start:p.loop_start + p.loop_total] = COR[c]
    ca.data.foreach_set('color', cor.ravel())
    for v in vistas:
        d = VIS[v].normalized(); cam.location = alvo + d * 4; cam.data.ortho_scale = escala
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{OUT}/_{nome}_{v}.png'; bpy.ops.render.render(write_still=True)
R = {}
# volume em volta da junta: soma dos tetraedros (junta, face) das faces até 1,3 raio da junta.
# Uma rotação rígida em volta da junta não muda essa soma, então a razão mede só a deformação da pele.
TRI = [(f[0], f[i], f[i + 1]) for f in fc for i in range(1, len(f) - 1)]
TRI_F = np.array(TRI)
def vol_local(co, J, sel):
    a, b, c = co[TRI_F[sel, 0]] - J, co[TRI_F[sel, 1]] - J, co[TRI_F[sel, 2]] - J
    return float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6)
def junta_info(osso, raio=0.075):
    J0 = np.array(rig.matrix_world @ rig.data.bones[osso].head_local)
    cen = (REST[TRI_F[:, 0]] + REST[TRI_F[:, 1]] + REST[TRI_F[:, 2]]) / 3
    sel = np.linalg.norm(cen - J0, axis=1) < 1.3 * raio; perto = np.linalg.norm(REST - J0, axis=1) < 1.3 * raio
    return osso, J0, sel, perto, vol_local(REST, J0, sel)
def medir_junta(co, info):
    osso, J0, sel, perto, V0 = info
    J = np.array(rig.matrix_world @ rig.pose.bones[osso].head)
    razao = np.linalg.norm(co[perto] - J, axis=1) / np.maximum(np.linalg.norm(REST[perto] - J0, axis=1), 1e-6)
    return {'volume_local': round(vol_local(co, J, sel) / V0, 3), 'encolhe_p5': round(float(np.percentile(razao, 5)), 3), 'encolhe_min': round(float(razao.min()), 3)}
def teste(nome, pose, alvo_osso, vistas, escala, junta=None):
    if SO and not any(nome.startswith(x) for x in SO): return
    zerar(); alvo = rig.matrix_world @ rig.pose.bones[alvo_osso].head; R[nome] = {}
    info = junta_info(junta) if junta else None
    for ang in (45, 90, 120):
        zerar(); pose(ang); bpy.context.view_layer.update(); co = deform(); r, fcls = analisar(co)
        if info: r['junta'] = medir_junta(co, info)
        R[nome][ang] = r
        if FOTOS and ang in (90, 120): foto(f'{nome}_{ang}', fcls, alvo, vistas, escala)
    zerar()
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
for L in ('L', 'R'):
    sx = 1 if L == 'L' else -1; fa = f'forearm.{L}'
    zerar(); h, t = rig.matrix_world @ rig.pose.bones[fa].head, rig.matrix_world @ rig.pose.bones[fa].tail
    d = (t - h).normalized(); f = (-Y - d * d.dot(-Y)).normalized(); k = d.cross(f).normalized()
    teste(f'cotovelo_mundo.{L}', lambda a, fa=fa, k=k: girar_mundo(fa, k, a), fa, ('frente', f'lado_{L}'), 0.7, fa)
    e, s = escolher(fa, -Y, ('X', 'Z'))
    zerar(); p0 = ponta(fa); girar(fa, e, 60 * s); dirx = (ponta(fa) - p0).normalized()
    R[f'cotovelo_eixo_do_osso.{L}_direcao_da_ponta'] = [round(x, 2) for x in dirx]
    teste(f'cotovelo_eixo_do_osso.{L}', lambda a, fa=fa, e=e, s=s: girar(fa, e, s * a), fa, ('frente', f'lado_{L}'), 0.7, fa)
    e, s = escolher(f'upper_arm.{L}', (X * sx + Z).normalized())
    teste(f'ombro.{L}', lambda a, n=f'upper_arm.{L}', e=e, s=s: girar(n, e, s * a), f'upper_arm.{L}', ('frente', 'tras'), 0.9)
# ombro com o ombro automático do projeto (como nas animações: o ombro leva parte do giro acima de 30°)
import importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'v6-dev', 'ombros', 'ferramentas', 'ombro_automatico.py')
_s = importlib.util.spec_from_file_location('ombro_automatico', _p); OA = importlib.util.module_from_spec(_s); _s.loader.exec_module(OA)
for L in ('L', 'R'):
    sx = 1 if L == 'L' else -1; e, s = escolher(f'upper_arm.{L}', (X * sx + Z).normalized())
    teste(f'ombro_automatico.{L}', lambda a, n=f'upper_arm.{L}', e=e, s=s, L=L: (girar(n, e, s * a), bpy.context.view_layer.update(), OA.aplicar_quadro(rig, L)),
          f'upper_arm.{L}', ('frente', 'tras'), 0.9)
# cotovelo com o braço erguido 90° (com o ombro automático): dobra pelo eixo do osso
for L in ('L', 'R'):
    sx = 1 if L == 'L' else -1; fa = f'forearm.{L}'; ea, sa = escolher(f'upper_arm.{L}', (X * sx + Z).normalized()); ec, scv = escolher(fa, -Y, ('X', 'Z'))
    def pose_ergue(a, L=L, ea=ea, sa=sa, ec=ec, scv=scv, fa=fa):
        girar(f'upper_arm.{L}', ea, sa * 90); bpy.context.view_layer.update(); OA.aplicar_quadro(rig, L); girar(fa, ec, scv * a)
    teste(f'cotovelo_braco_erguido.{L}', pose_ergue, fa, ('frente', 'tras'), 0.9, fa)
# antebraço girando no próprio eixo (virar a palma), a partir do cotovelo
for L in ('L', 'R'):
    teste(f'antebraco_torcao.{L}', lambda a, L=L: girar(f'forearm.{L}', 'Y', a * 0.75), f'forearm.{L}', ('frente', f'lado_{L}'), 0.7, f'forearm.{L}')
# pescoço (o mesmo teste da auditoria)
e, s_ = escolher('neck', -Y, ('X',))
teste('pescoco', lambda a, e=e, s_=s_: girar('neck', e, s_ * a * 0.35), 'neck', ('lado_R', 'tras'), 1.2)
# pescoço para trás e cabeça sozinha (o pescoço parado): separa o que segue o pescoço do que segue a cabeça
teste('pescoco_tras', lambda a, e=e, s_=s_: girar('neck', e, -s_ * a * 0.35), 'neck', ('lado_R', 'frente'), 1.2)
eh, sh = escolher('head', -Y, ('X',))
teste('cabeca_frente', lambda a, eh=eh, sh=sh: girar('head', eh, sh * a * 0.35), 'neck', ('lado_R', 'frente'), 1.2)
teste('cabeca_tras', lambda a, eh=eh, sh=sh: girar('head', eh, -sh * a * 0.35), 'neck', ('lado_R', 'frente'), 1.2)
teste('cabeca_giro', lambda a: girar('head', 'Y', a * 0.5), 'neck', ('frente', 'lado_R'), 1.2)
ec_, sc_ = escolher('chest', -Y, ('X',))
teste('tronco_frente', lambda a, ec_=ec_, sc_=sc_: (girar('spine', ec_, sc_ * a * 0.2), girar('chest', ec_, sc_ * a * 0.2)), 'chest', ('lado_R', 'frente'), 1.4)
teste('tronco_torcao', lambda a: (girar('spine', 'Y', 0.4 * a), girar('chest', 'Y', 0.6 * a)), 'chest', ('frente', 'cima'), 1.2)
json.dump(R, open(f'{OUT}/investigacao.json', 'w'), indent=1); print('INV_OK')
