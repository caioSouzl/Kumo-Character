"""Auditoria da shape key corretiva da cabeça. Roda igual no e1e4b e na cópia candidata, para comparar.
Grava em <saida.npz> e <saida.json>:
  integridade  hash de posições, faces, UVs, materiais, pesos (todos os grupos, inclusive cauda e thigh.L) e rig
  repouso      pele deformada na pose de repouso, com todas as constraints como no arquivo
  chaves       nome, driver, faixa e tamanho de cada shape key
  varreduras   cabeça girando de -60 a 60° em X, Y e Z (livre e com estabilizador) e pescoço de -45 a 45° com
               estabilizador, de 1 em 1°: valor das 6 shape keys e posição da pele do pescoço a cada passo
  animacoes    todas as ações do arquivo, quadro a quadro, com todas as constraints: valores e pele do pescoço
  formula      rotação de head em relação a neck (quaternion) a cada passo, para conferir a fórmula do Godot
blender -b <arquivo.blend> --python src/auditar_corretiva.py -- <saida.npz> <saida.json> <regiao.json>"""
import bpy, sys, json, math, hashlib, numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; NPZ, JS, REG = a
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
G = np.array(sorted(json.load(open(REG))['indices']))
NOMES = ['frente', 'tras', 'lado_E', 'lado_D', 'giro_E', 'giro_D']
R = {}; A = {}
def md5(x): return hashlib.md5(x).hexdigest()
c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c)
f = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', f)
R['integridade'] = {'posicoes': md5(c.tobytes()), 'faces': md5(f.tobytes()),
    'uvs': {uv.name: md5(np.array([d.uv[:] for d in uv.data]).tobytes()) for uv in me.uv_layers},
    'materiais': [m.name for m in me.materials],
    'pesos': md5(str([(v.index, g.group, round(g.weight, 7)) for v in me.vertices for g in v.groups]).encode()),
    'grupos': [g.name for g in ob.vertex_groups],
    'rig': md5(str([(b.name, tuple(b.head_local), tuple(b.tail_local), tuple(map(tuple, b.matrix_local))) for b in rig.data.bones]
                   + [(p.name, [(c.type, c.name, round(c.influence, 4), c.mute) for c in p.constraints]) for p in rig.pose.bones]).encode())}
gi = {g.name: g.index for g in ob.vertex_groups}
cauda = sorted(n for n in gi if n.startswith(('cauda', 'tail')))
R['integridade']['pesos_cauda'] = md5(str([(v.index, ob.vertex_groups[g.group].name, round(g.weight, 7)) for v in me.vertices for g in v.groups if ob.vertex_groups[g.group].name in cauda]).encode())
R['integridade']['grupos_cauda'] = cauda
acao0 = rig.animation_data.action if rig.animation_data else None
if rig.animation_data: rig.animation_data.action = None
KB = me.shape_keys.key_blocks if me.shape_keys else None
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)
def valores():
    if not KB: return np.zeros(6)
    dg = bpy.context.evaluated_depsgraph_get(); k = me.shape_keys.evaluated_get(dg).key_blocks
    return np.array([k['Corr_cabeca_' + n].value for n in NOMES])
def rel():
    dg = bpy.context.evaluated_depsgraph_get(); re = rig.evaluated_get(dg); hb = re.pose.bones['head']; nb = re.pose.bones['neck']
    q = ((hb.bone.matrix_local.inverted() @ nb.bone.matrix_local) @ nb.matrix.inverted() @ hb.matrix).to_quaternion()
    return [q.w, q.x, q.y, q.z]
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
CONS = {(pb.name, c.name): c.mute for pb in rig.pose.bones for c in pb.constraints}
def modo(m):
    for pb in rig.pose.bones:
        for c in pb.constraints:
            c.mute = True if m == 'livre' else (not (pb.name == 'head' and c.type == 'COPY_ROTATION')) if m == 'estab' else CONS[(pb.name, c.name)]
modo('arquivo'); zerar(); A['repouso'] = deform(); R['repouso_valores'] = valores().tolist()
if KB:
    d = me.shape_keys.animation_data.drivers
    R['chaves'] = {}
    for n in NOMES:
        k = KB['Corr_cabeca_' + n]; fc = d.find(f'key_blocks["{k.name}"].value'); t = fc.driver.variables[0].targets[0]
        co = np.empty(len(me.vertices) * 3); k.data.foreach_get('co', co); dl = np.linalg.norm(co.reshape(-1, 3) - c.reshape(-1, 3), axis=1)
        R['chaves'][n] = {'expressao': fc.driver.expression, 'canal': t.transform_type, 'modo': t.rotation_mode, 'espaco': t.transform_space,
                          'osso': t.bone_target, 'mudo': k.mute, 'faixa': [k.slider_min, k.slider_max], 'driver_valido': fc.driver.is_valid,
                          'vertices': int((dl > 1e-7).sum()), 'desloc_max_mm': round(float(dl.max() * 1000), 2)}
def girar_mundo(n, eixo, g):
    pb = rig.pose.bones[n]; bpy.context.view_layer.update(); h = pb.head.copy()
    e = (rig.matrix_world.to_3x3().inverted() @ Vector(eixo)).normalized()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, e) @ Matrix.Translation(-h) @ pb.matrix; bpy.context.view_layer.update()
def girar_local(n, eixo, g):
    from mathutils import Quaternion
    rig.pose.bones[n].rotation_quaternion = Quaternion(Vector(eixo), math.radians(g)); bpy.context.view_layer.update()
VAR = [('cabeca_livre', 'livre', 'head', girar_local, 60), ('cabeca_estab', 'estab', 'MCH_cabeca_mundo', girar_mundo, 60),
       ('pescoco_estab', 'estab', 'neck', girar_mundo, 45), ('pescoco_tudo', 'arquivo', 'neck', girar_mundo, 45)]
for nome, m, osso, fn, lim in VAR:
    modo(m)
    for ei, eixo in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        ang = np.arange(-lim, lim + 1); V = []; P = []; Q = []
        for g in ang:
            zerar(); fn(osso, eixo, float(g)); V.append(valores()); P.append(deform()[G]); Q.append(rel())
        k = f'var_{nome}_{"XYZ"[ei]}'; A[k + '_val'] = np.array(V); A[k + '_pele'] = np.array(P, np.float32); A[k + '_q'] = np.array(Q); A[k + '_ang'] = ang
modo('arquivo'); zerar()
R['animacoes'] = []
for ac in bpy.data.actions:
    if not any(fc.data_path.startswith('pose.bones') for fc in getattr(ac, 'fcurves', [])) and not ac.layers: continue
    zerar(); rig.animation_data_create(); rig.animation_data.action = ac   # zera antes: ossos sem chave não herdam a ação anterior
    if hasattr(rig.animation_data, 'action_slot') and ac.slots: rig.animation_data.action_slot = ac.slots[0]
    f0, f1 = (int(x) for x in ac.frame_range); V = []; P = []; Q = []
    for fr in range(f0, f1 + 1):
        bpy.context.scene.frame_set(fr); V.append(valores()); P.append(deform()[G]); Q.append(rel())
    A[f'anim_{ac.name}_val'] = np.array(V); A[f'anim_{ac.name}_pele'] = np.array(P, np.float32); A[f'anim_{ac.name}_q'] = np.array(Q)
    R['animacoes'].append(ac.name)
rig.animation_data.action = acao0
np.savez_compressed(NPZ, **A); json.dump(R, open(JS, 'w'), indent=1); print('AUD_OK', len(R['animacoes']), 'animações')
