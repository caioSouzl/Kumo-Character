"""Integridade de uma cópia experimental contra o e1e5 (só leitura).
Passo 1, em cada arquivo:  blender -b <arquivo.blend> --python src/integridade_exp_pescoco.py -- dump <saida.npz>
Passo 2, fora do Blender:  python3 src/integridade_exp_pescoco.py comparar <e1e5.npz> <copia.npz> <saida.json>
Compara malha (vértices, arestas, faces), UVs, materiais, modificadores, shape keys (coordenadas, valores, limites,
drivers), esqueleto (ossos, pais, rolagem, constraints), ações (todas as chaves) e pesos grupo a grupo, com a cauda
e os 15 vértices de thigh.L fora da região do quadril à parte."""
import sys, json, hashlib
import numpy as np


def val(v):
    if hasattr(v, 'name') and hasattr(v, 'bl_rna'): return 'ID:' + v.name
    try: return [round(float(t), 7) for t in v]
    except Exception: return round(v, 7) if isinstance(v, float) else str(v)


def h(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()[:16]


if len(sys.argv) > 1 and sys.argv[1] == 'comparar':
    A, B = dict(np.load(sys.argv[2], allow_pickle=True)), dict(np.load(sys.argv[3], allow_pickle=True))
    R = {}
    for k in ('co', 'edges', 'faces', 'uv', 'sk'):
        R[k + '_igual'] = bool(np.array_equal(A[k], B[k]))
    for k in ('materiais', 'modificadores', 'sk_meta', 'drivers', 'ossos', 'constraints', 'acoes'):
        R[k + '_igual'] = str(A[k]) == str(B[k])
    nomes = list(A['gnomes']); assert nomes == list(B['gnomes'])
    dW = np.abs(A['W'] - B['W'])
    mud = [n for i, n in enumerate(nomes) if dW[:, i].max() > 0]
    R['grupos_mudados'] = {n: {'vertices': int((dW[:, nomes.index(n)] > 0).sum()),
                               'maior_diferenca': round(float(dW[:, nomes.index(n)].max()), 3)} for n in mud}
    vm = np.where(dW.max(1) > 0)[0]
    R['vertices_mudados'] = int(len(vm))
    co = A['co']
    R['vertices_mudados_z'] = [round(float(co[vm, 2].min()), 3), round(float(co[vm, 2].max()), 3)]
    gi = {n: i for i, n in enumerate(nomes)}
    R['cauda_igual'] = all(dW[:, i].max() == 0 for n, i in gi.items() if n.startswith('tail_'))
    th = A['W'][:, gi['thigh.L']] > 0
    R['thigh.L'] = {'vertices': int(th.sum()), 'iguais': bool(dW[th].max() == 0)}
    for n in ('head', 'shoulder.L', 'shoulder.R', 'upper_arm.L', 'upper_arm.R'):
        R[n + '_igual'] = bool(dW[:, gi[n]].max() == 0)
    R['max_ossos_por_vertice'] = {'e1e5': int((A['W'] > 0).sum(1).max()), 'copia': int((B['W'] > 0).sum(1).max()),
                                 'copia_peso_acima_1e-4': int((B['W'] > 1e-4).sum(1).max())}
    s = B['W'].sum(1); R['soma_pesos'] = [round(float(s.min()), 4), round(float(s.max()), 4)]
    R['tudo_igual_fora_pesos_chest_neck'] = all(v for k, v in R.items() if k.endswith('_igual')) and set(mud) <= {'chest', 'neck'}
    json.dump(R, open(sys.argv[4], 'w'), indent=1, ensure_ascii=False); print(json.dumps(R, ensure_ascii=False, indent=1))
    sys.exit()

import bpy
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[1]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices)
co = np.empty(NV * 3); me.vertices.foreach_get('co', co)
ed = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', ed)
lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv)
ls = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_start', ls)
uv = []
for l in me.uv_layers:
    u = np.empty(len(me.loops) * 2); l.data.foreach_get('uv', u); uv.append(u)
sk, skm, drv = [], [], []
if me.shape_keys:
    for kb in me.shape_keys.key_blocks:
        c = np.empty(NV * 3); kb.data.foreach_get('co', c); sk.append(c)
        skm.append([kb.name, kb.value, kb.slider_min, kb.slider_max, kb.vertex_group, kb.relative_key.name, kb.mute, kb.interpolation])
    if me.shape_keys.animation_data:
        for d in me.shape_keys.animation_data.drivers:
            drv.append([d.data_path, d.driver.expression, d.driver.type,
                        [[v.name, v.type, [[t.id.name if t.id else None, t.bone_target, t.transform_type, t.transform_space, t.data_path] for t in v.targets]] for v in d.driver.variables],
                        [list(p.co) for p in d.keyframe_points], [m.type for m in d.modifiers]])
ossos = [[b.name, b.parent.name if b.parent else None, list(b.head_local), list(b.tail_local), [list(r) for r in b.matrix_local],
          b.use_deform, b.use_connect, b.inherit_scale] for b in rig.data.bones]
cons = []
for pb in rig.pose.bones:
    for c in pb.constraints:
        props = {p.identifier: val(getattr(c, p.identifier)) for p in c.bl_rna.properties if not p.is_readonly and p.identifier not in ('name',)}
        cons.append([pb.name, c.name, c.type, h(props)])
    cons.append([pb.name, pb.rotation_mode, list(pb.lock_rotation)])
acoes = []
for ac in bpy.data.actions:
    ks = []
    for lay in getattr(ac, 'layers', []):
        for st in lay.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    k = np.empty(len(fc.keyframe_points) * 2); fc.keyframe_points.foreach_get('co', k)
                    ks.append([fc.data_path, fc.array_index, h(k.round(7).tolist()), [kp.interpolation for kp in fc.keyframe_points][:1]])
    acoes.append([ac.name, h(sorted(ks))])
mods = [[m.name, m.type, h({p.identifier: val(getattr(m, p.identifier)) for p in m.bl_rna.properties if not p.is_readonly})] for m in ob.modifiers]
mats = [[m.name if m else None, h([[n.bl_idname, n.name] for n in m.node_tree.nodes]) if m and m.node_tree else None] for m in me.materials]
gnomes = [g.name for g in ob.vertex_groups]; W = np.zeros((NV, len(gnomes)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
np.savez_compressed(OUT, co=co.reshape(-1, 3), edges=ed.reshape(-1, 2), faces=np.concatenate([lv, ls]), uv=np.array(uv), sk=np.array(sk),
                    materiais=np.array(json.dumps(mats)), modificadores=np.array(json.dumps(mods)), sk_meta=np.array(json.dumps(skm)),
                    drivers=np.array(json.dumps(drv, default=str)), ossos=np.array(json.dumps(ossos)), constraints=np.array(json.dumps(cons, default=str)),
                    acoes=np.array(json.dumps(acoes)), gnomes=np.array(gnomes), W=W)
print('DUMP_OK', NV, len(sk), len(drv), len(acoes))
