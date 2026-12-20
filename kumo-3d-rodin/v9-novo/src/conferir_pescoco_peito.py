"""Conferência de uma variante da passagem pescoço → peito contra o e1e5 (só leitura).
Passo 1, em cada arquivo:  blender -b <arquivo.blend> --python src/conferir_pescoco_peito.py -- poses <saida.npz>
  grava: malha, UVs, shape keys e pesos; o tronco de cima (z > 0,80) deformado em
  - braços e ombros: braço erguido de lado 90° e 150°, braço à frente 90°, ombro para cima 15°, peito para a frente
    20° e girando 20° (constraints desligadas, como a auditoria);
  - todas as animações, quadro a quadro, com o rig como está (estabilizador, drivers e corretivas ligados).
Passo 2, fora do Blender:  python3 src/conferir_pescoco_peito.py comparar <e1e5.npz> <variante.npz> <saida.json>
  integridade (malha, UVs, shape keys, cauda, head, frente), diferença por pose e por animação (mm) e arestas
  esticadas > 30% no pescoço e nos ombros."""
import sys, json
import numpy as np
if sys.argv[1] == 'comparar' if len(sys.argv) > 1 else False:
    A, B = dict(np.load(sys.argv[2])), dict(np.load(sys.argv[3])); R = {}   # carrega uma vez (npz comprimido)
    R['malha_igual'] = bool(np.array_equal(A['co'], B['co']) and np.array_equal(A['faces'], B['faces']))
    R['uv_igual'] = bool(np.array_equal(A['uv'], B['uv'])); R['shape_keys_iguais'] = bool(np.array_equal(A['sk'], B['sk']))
    nomes = list(A['gnomes']); assert nomes == list(B['gnomes'])
    dW = np.abs(A['W'] - B['W']); mud = [n for i, n in enumerate(nomes) if dW[:, i].max() > 1e-6]
    R['grupos_mudados'] = {n: {'vertices': int((dW[:, nomes.index(n)] > 1e-4).sum()), 'max': round(float(dW[:, nomes.index(n)].max()), 3)} for n in mud}
    R['cauda_igual'] = not any(n.startswith('tail_') for n in mud); R['head_igual'] = 'head' not in mud
    R['max_ossos'] = int(((B['W'] > 1e-4).sum(1)).max()); R['soma'] = [round(float(B['W'].sum(1).min()), 4), round(float(B['W'].sum(1).max()), 4)]
    E = A['edges']; co = A['co']; sel = A['sel']; L0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1)
    z = co[:, 2]; c = np.array([-0.07, -0.02]); r = np.linalg.norm(co[:, :2] - c, axis=1)
    regs = {'pescoco_e_base': (z > 0.97) & (z < 1.16) & (r < 0.22), 'ombros': (z > 0.88) & (r >= 0.12) & (r < 0.40) & (z < 1.12)}
    pos_sel = {i: k for k, i in enumerate(np.where(sel)[0])}
    def esticadas(P):
        full = co.copy(); full[sel] = P; L = np.linalg.norm(full[E[:, 0]] - full[E[:, 1]], axis=1) / L0 - 1
        return {k: int((L[m[E[:, 0]] & m[E[:, 1]] & sel[E[:, 0]] & sel[E[:, 1]]] > 0.3).sum()) for k, m in regs.items()}
    R['poses'] = {}
    for i, n in enumerate(A['pnomes']):
        R['poses'][str(n)] = {'dif_max_mm': round(float(np.linalg.norm(A['pp'][i] - B['pp'][i], axis=1).max() * 1000), 2),
                              'esticadas_>30%_e1e5': esticadas(A['pp'][i]), 'esticadas_>30%_variante': esticadas(B['pp'][i])}
    R['animacoes'] = {}; fa = A['fac']
    for an in sorted(set(fa)):
        idx = np.where(fa == an)[0]
        d = max(float(np.linalg.norm(A["fp"][j] - B["fp"][j], axis=1).max()) for j in idx)
        ea = [esticadas(A["fp"][j]) for j in idx]; eb = [esticadas(B["fp"][j]) for j in idx]
        R['animacoes'][str(an)] = {'quadros': len(idx), 'dif_max_mm': round(d * 1000, 2),
                                   'pior_quadro_esticadas_e1e5': {k: max(e[k] for e in ea) for k in regs},
                                   'pior_quadro_esticadas_variante': {k: max(e[k] for e in eb) for k in regs},
                                   'soma_quadros_e1e5': {k: sum(e[k] for e in ea) for k in regs},
                                   'soma_quadros_variante': {k: sum(e[k] for e in eb) for k in regs}}
    json.dump(R, open(sys.argv[4], 'w'), indent=1); print('COMP_OK'); sys.exit()

import bpy, math
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[1]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices); sc = bpy.context.scene
co = np.array([v.co[:] for v in me.vertices]); sel = co[:, 2] > 0.80
gn = sorted(g.name for g in ob.vertex_groups); gi = {g.index: g.name for g in ob.vertex_groups}
W = np.zeros((NV, len(gn)))
for v in me.vertices:
    for g in v.groups: W[v.index, gn.index(gi[g.group])] = g.weight
uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv)
sk = np.array([[k.co[:] for k in kb.data] for kb in me.shape_keys.key_blocks]) if me.shape_keys else np.zeros(1)
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)[sel]
act0 = rig.animation_data.action if rig.animation_data else None
# poses de braço e ombro, constraints desligadas
if rig.animation_data: rig.animation_data.action = None
mutes = {(pb.name, c.name): c.mute for pb in rig.pose.bones for c in pb.constraints}
for pb in rig.pose.bones:
    for c in pb.constraints: c.mute = True
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
def girar_mundo(n, ex, g):
    pb = rig.pose.bones[n]; bpy.context.view_layer.update(); h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, Vector(ex)) @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
P = {}
for lado, s in (('L', 1), ('R', -1)):
    for nome, osso, ex, g in (('braco_lado_90', 'upper_arm', (0, 1, 0), 90), ('braco_lado_150', 'upper_arm', (0, 1, 0), 150),
                              ('braco_frente_90', 'upper_arm', (1, 0, 0), 90), ('ombro_cima_15', 'shoulder', (0, 1, 0), 15)):
        zerar(); gg = -s * g if ex == (0, 1, 0) else g
        girar_mundo(f'{osso}.{lado}', ex, gg); P[f'{nome}_{lado}'] = deform()
zerar(); girar_mundo('chest', (1, 0, 0), 20); P['peito_frente_20'] = deform()
zerar(); girar_mundo('chest', (0, 0, 1), 20); P['peito_giro_20'] = deform()
zerar()
for pb in rig.pose.bones:
    for c in pb.constraints: c.mute = mutes[(pb.name, c.name)]
# animações, rig como está
FP, FA = [], []
for act in bpy.data.actions:
    if not rig.animation_data: break
    rig.animation_data.action = act
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    f0, f1 = (int(x) for x in act.frame_range)
    for f in range(f0, f1 + 1):
        sc.frame_set(f); FP.append(deform().astype(np.float32)); FA.append(act.name)
if rig.animation_data: rig.animation_data.action = act0
np.savez_compressed(OUT, co=co, faces=np.array([i for p in me.polygons for i in p.vertices]), uv=uv, sk=sk, W=W, gnomes=np.array(gn),
                    edges=np.array([e.vertices[:] for e in me.edges]), sel=sel, pnomes=np.array(list(P)), pp=np.stack(list(P.values())),
                    fp=np.stack(FP) if FP else np.zeros(1), fac=np.array(FA))
print('POSES_OK', len(FP))
