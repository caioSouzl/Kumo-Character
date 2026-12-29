"""Impressão digital de tudo que já existia no Kumo, e o alcance das formas corretivas nas mãos. Só leitura.
  blender -b <arquivo.blend> --python src/mao_montagem/medir.py -- <saida.json>"""
import bpy, sys, json, hashlib, numpy as np; sys.path.insert(0, 'src/mao_montagem'); from mao5 import Kumo
h = lambda *a: hashlib.md5(repr(a).encode()).hexdigest(); ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; I = {}; W = np.zeros((len(me.vertices), len(ob.vertex_groups)))
def arr(d, a, k): v = np.empty(len(d) * k, np.float32); d.foreach_get(a, v); return v
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
I['malha: posicoes'] = h(arr(me.vertices, 'co', 3).tobytes()); I['malha: faces'] = h([list(p.vertices) for p in me.polygons]); I['malha: normais'] = h(arr(me.corner_normals, 'vector', 3).tobytes()); I['materiais'] = h([m.name for m in me.materials]); I['modificadores'] = h([(m.name, m.type) for m in ob.modifiers])
for u in me.uv_layers: I['uv: ' + u.name] = h(arr(u.data, 'uv', 2).tobytes())
for i, g in enumerate(ob.vertex_groups): I['peso: ' + g.name] = h(W[:, i].tobytes())
K = me.shape_keys.key_blocks
for k in K: I['forma: ' + k.name] = h(arr(k.data, 'co', 3).tobytes(), k.relative_key.name, k.slider_min, k.slider_max, k.mute)
for x, t in ((me.shape_keys, 'formas'), (rig, 'rig')):
    for d in (x.animation_data.drivers if x.animation_data else []): I[f'driver: {t} {d.data_path} {d.array_index}'] = h(d.driver.type, d.driver.expression, [(v.name, v.type, [(q.id.name if q.id else '', q.data_path, q.bone_target, q.transform_type, q.transform_space, q.rotation_mode) for q in v.targets]) for v in d.driver.variables], [list(p.co) for p in d.keyframe_points])
for b in rig.data.bones: I['osso: ' + b.name] = h([list(r) for r in b.matrix_local], b.length, b.parent.name if b.parent else '', b.use_deform, b.inherit_scale)
for b in rig.pose.bones: I['restricoes: ' + b.name] = h([(c.name, c.type, c.influence, c.mute, getattr(c, 'subtarget', '')) for c in b.constraints], b.rotation_mode)
for a in bpy.data.actions:
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for f in cb.fcurves: I[f'acao: {a.name} {f.data_path} {f.array_index}'] = h(arr(f.keyframe_points, 'co', 2).tobytes(), arr(f.keyframe_points, 'handle_left', 2).tobytes(), arr(f.keyframe_points, 'handle_right', 2).tobytes(), [k.interpolation for k in f.keyframe_points])
B = arr(K[0].data, 'co', 3).reshape(-1, 3); k = Kumo(B, [list(p.vertices) for p in me.polygons], W, [g.name for g in ob.vertex_groups], {b.name: np.array(b.matrix_local) for b in rig.data.bones}); R = {l: k.mao(l).R for l in 'LR'}
F = {x.name: {l: round(float(np.linalg.norm(arr(x.data, 'co', 3).reshape(-1, 3)[R[l]] - B[R[l]], axis=1).max() * 1000), 3) for l in 'LR'} for x in K[1:]}
json.dump({'itens': I, 'formas': F, 'acoes': len(bpy.data.actions), 'objetos': sorted(o.name for o in bpy.data.objects)}, open(sys.argv[-1], 'w'), indent=1); print('MEDIR_OK', len(I), len(bpy.data.actions), {n: v for n, v in F.items() if max(v.values()) > 0})
