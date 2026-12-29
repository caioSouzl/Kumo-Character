"""Confere que só as mãos mudaram. Só leitura.
  blender -b <e1e11.blend> --python src/mao_integrada/conferir.py -- <copia.blend> <medidas/integrar.json> <saida.json>"""
import bpy, sys, json, hashlib, numpy as np
C, IJ, OUT = sys.argv[sys.argv.index('--') + 1:]; h = lambda *a: hashlib.md5(repr(a).encode()).hexdigest(); I = json.load(open(IJ)); MD = set(I.get('indices da mao direita') or I['indices da mao trocada']); ME = set(I.get('indices da esquerda que mudaram', [])); BA = set(I['borda do braco']); mao = MD | ME; dedo = lambda n: n.startswith(('dedo', 'polegar'))
def le():
    ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; K = me.shape_keys.key_blocks; R = {}; arr = lambda d, a, k: (lambda v: (d.foreach_get(a, v), v.reshape(-1, k))[1])(np.empty(len(d) * k, np.float32)); uv = arr(me.uv_layers[0].data, 'uv', 2); gn = [g.name for g in ob.vertex_groups]; cn = arr(me.corner_normals, 'vector', 3); N = 5394
    co = {k.name: arr(k.data, 'co', 3) for k in K}; NR = {}
    for i in range(N):
        if i not in mao: R[f'ponto {i}'] = h([co[k][i].tobytes() for k in co], me.vertices[i].co[:]); R[f'pesos {i}'] = h(sorted((gn[g.group], g.weight) for g in me.vertices[i].groups if g.weight > 0))
        for a in ('orig', 'id_v9', 'cauda', 'sv'):
            if i not in MD: R[f'atributo {a} {i}'] = me.attributes[a].data[i].value
    for p in me.polygons:
        if not any(v in MD for v in p.vertices) and not all(v in BA for v in p.vertices): R[f'face {sorted(p.vertices)}'] = h(list(p.vertices), [uv[l].tobytes() for l in p.loop_indices], p.material_index, p.use_smooth)
        for l in p.loop_indices:
            v = me.loops[l].vertex_index
            if v not in mao: NR.setdefault(v, []).append(cn[l])
    for k in K: R[f'forma {k.name}'] = (k.relative_key.name, k.slider_min, k.slider_max, k.mute, round(k.value, 6))
    for x, t in ((me.shape_keys, 'formas'), (rig, 'rig')):
        for d in (x.animation_data.drivers if x.animation_data else []): R[f'driver {t} {d.data_path} {d.array_index}'] = h(d.driver.type, d.driver.expression, [(v.name, v.type, [(q.id.name if q.id else '', q.data_path, q.bone_target, q.transform_type, q.transform_space, q.rotation_mode) for q in v.targets]) for v in d.driver.variables], [list(p.co) for p in d.keyframe_points])
    pr = lambda c: [(p.identifier, str(getattr(c, p.identifier)) if p.type != 'POINTER' else getattr(getattr(c, p.identifier), 'name', '')) for p in c.bl_rna.properties if p.identifier not in ('is_valid', 'error_location', 'error_rotation')]
    for b in rig.data.bones: R[f'osso {b.name}'] = h([list(r) for r in b.matrix_local], b.length, b.parent.name if b.parent else '', b.use_deform, b.inherit_scale, b.use_connect if not dedo(b.name) else 0)
    for b in rig.pose.bones: R[f'restricoes {b.name}'] = h([pr(c) for c in b.constraints], b.rotation_mode)
    for a in bpy.data.actions:
        R[f'acao {a.name}'] = h(tuple(a.frame_range), a.use_cyclic)
        for l in a.layers:
            for s in l.strips:
                for cb in s.channelbags:
                    for f in cb.fcurves: R[f'curva {a.name} {f.data_path} {f.array_index}'] = h(*[arr(f.keyframe_points, x, 2).tobytes() for x in ('co', 'handle_left', 'handle_right')], [k.interpolation for k in f.keyframe_points], f.extrapolation)
    for i in bpy.data.images:
        if i.packed_file: R[f'imagem {i.name}'] = hashlib.md5(i.packed_file.data).hexdigest()
    for m in me.materials: R[f'material {m.name}'] = h([(n.name, n.type, [str(getattr(x, 'default_value', '')) if not hasattr(getattr(x, 'default_value', 0), '__len__') or isinstance(x.default_value, str) else list(x.default_value) for x in n.inputs]) for n in m.node_tree.nodes], [(l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name) for l in m.node_tree.links])
    return R, {v: np.mean(n, 0) for v, n in NR.items()}, max(len([g for g in v.groups if g.weight > 0]) for v in me.vertices), {l: sorted(b.name for b in rig.data.bones if dedo(b.name) and b.name.endswith(l)) for l in 'LR'}
a, na, xa, _ = le(); bpy.ops.wm.open_mainfile(filepath=C); b, nb, xb, dd = le()
mud = sorted(k for k in a if k in b and a[k] != b[k]); sumiu = sorted(k for k in a if k not in b); novos = sorted(k for k in b if k not in a); d = {v: float(np.degrees(np.arccos(np.clip(na[v] @ nb[v] / np.linalg.norm(na[v]) / np.linalg.norm(nb[v]), -1, 1)))) for v in na}
tipo = lambda L: {t: sum(k.split()[0] == t for k in L) for t in sorted({k.split()[0] for k in L})}
R = {'itens comparados': len(a), 'por tipo': tipo(a), 'mudaram': mud, 'sumiram': sumiu, 'novos (por tipo)': tipo(novos), 'novos que nao sao do dedo4': [k for k in novos if 'dedo4' not in k], 'normais fora das maos: pontos com mais de 0,1 grau': sorted(v for v in d if d[v] > .1), 'mais ossos por ponto [antes, depois]': [xa, xb], 'ossos dos dedos': dd}
json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False); print('CONFERIR_OK', {k: (v if len(str(v)) < 700 else str(v)[:700]) for k, v in R.items()})
