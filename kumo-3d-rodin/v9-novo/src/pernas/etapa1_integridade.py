"""Resumo completo de um .blend (só leitura), para comparar a cópia da etapa 1 com a G25.
    blender -b <arquivo.blend> --python src/pernas/etapa1_integridade.py -- <resumo.json>
    python3 src/pernas/etapa1_integridade.py <G25.json> <copia.json> <saida.json>"""
import sys, json, hashlib
A8 = ['KQ_No_Ar', 'KQ_Sentado', 'KQ_Sentar', 'KQ_Levantar', 'KQ_Pousar', 'KQ_Trotar', 'KQ_Andar', 'KQ_Dancar']; T15 = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]
h = lambda x: hashlib.sha256(repr(x).encode()).hexdigest()[:16]
if '--' in sys.argv:
    import bpy
    def props(o):
        r = []
        for p in o.bl_rna.properties:
            if p.type in ('BOOLEAN', 'INT', 'FLOAT', 'ENUM', 'STRING') and p.identifier not in ('is_valid', 'error_location', 'error_rotation', 'execution_time', 'persistent_uid'):
                v = getattr(o, p.identifier); r.append((p.identifier, tuple(v) if getattr(p, 'is_array', False) and hasattr(v, '__len__') and p.type != 'STRING' else str(v)))
        return r
    def vs(i): v = getattr(i, 'default_value', ''); return str(tuple(v)) if hasattr(v, '__len__') and not isinstance(v, str) else str(v)
    R = {}
    for me in bpy.data.meshes:
        R['malha ' + me.name] = h([tuple(v.co) for v in me.vertices] + [tuple(p.vertices) for p in me.polygons] + [p.material_index for p in me.polygons] + [p.use_smooth for p in me.polygons]); R['uv ' + me.name] = h([[tuple(d.uv) for d in u.data] for u in me.uv_layers])
        if me.shape_keys: R['shape keys ' + me.name] = h([(k.name, k.value, k.slider_min, k.slider_max, k.vertex_group, k.relative_key.name, [tuple(p.co) for p in k.data]) for k in me.shape_keys.key_blocks]); R['drivers ' + me.name] = h([(d.data_path, d.array_index, d.driver.type, d.driver.expression, [(v.name, v.type, [props(t) for t in v.targets]) for v in d.driver.variables], [tuple(k.co) for k in d.keyframe_points]) for d in (me.shape_keys.animation_data.drivers if me.shape_keys.animation_data else [])])
    for o in bpy.data.objects:
        R['objeto ' + o.name] = h([props(o), [tuple(r) for r in o.matrix_world], [(m.name, props(m)) for m in o.modifiers]])
        if o.type == 'MESH': R['pesos ' + o.name] = h([[(o.vertex_groups[g.group].name, g.weight) for g in v.groups] for v in o.data.vertices])
    K = bpy.data.objects['Kumo']; R['pesos dos 15 travados'] = h([sorted((K.vertex_groups[g.group].name, g.weight) for g in K.data.vertices[i].groups) for i in T15])
    for a in bpy.data.armatures: R['ossos ' + a.name] = h([(b.name, b.parent.name if b.parent else '', [tuple(r) for r in b.matrix_local], tuple(b.head_local), tuple(b.tail_local), props(b)) for b in a.bones])
    rig = bpy.data.objects['Kumo_Rig']; R['restrições'] = h([(p.name, p.rotation_mode, [(c.name, props(c)) for c in p.constraints], tuple(p.lock_location), tuple(p.lock_rotation)) for p in rig.pose.bones]); R['pose salva'] = h([(p.name, tuple(p.rotation_quaternion), tuple(p.location), tuple(p.scale)) for p in rig.pose.bones])
    ad = rig.animation_data; R['ação ativa'] = str((ad.action.name if ad and ad.action else None, [(t.name, len(t.strips)) for t in ad.nla_tracks] if ad else [])); R['cena'] = h([(s.name, s.frame_current, s.frame_start, s.frame_end, s.render.fps) for s in bpy.data.scenes])
    for m in bpy.data.materials: R['material ' + m.name] = h([props(m), [(n.name, props(n), [vs(i) for i in n.inputs]) for n in m.node_tree.nodes] if m.node_tree else []])
    for i in bpy.data.images: R['imagem ' + i.name] = h([tuple(i.size), i.filepath, hashlib.sha256(i.packed_file.data).hexdigest() if i.packed_file else ''])
    for a in bpy.data.actions:
        for f in [f for l in a.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]:
            R[f'curva {a.name}|{f.data_path}|{f.array_index}'] = h([f.extrapolation, f.mute, [(tuple(k.co), tuple(k.handle_left), tuple(k.handle_right), k.interpolation, k.handle_left_type, k.handle_right_type) for k in f.keyframe_points]])
            R[f'tempos {a.name}|{f.data_path}|{f.array_index}'] = h([(k.co[0], k.interpolation) for k in f.keyframe_points])
        R[f'ação {a.name}'] = h([tuple(a.frame_range), a.use_cyclic, a.use_fake_user, [s.identifier for s in a.slots], [(m.name, m.frame) for m in a.pose_markers]])
    json.dump(R, open(sys.argv[-1], 'w'), ensure_ascii=False); print('INTEGRIDADE_OK', len(R))
else:
    a, b = (json.load(open(x)) for x in sys.argv[1:3]); d = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
    ok = lambda k: k.startswith('curva ') and k.split('|')[0][6:] in A8 and any(f'"{o}.{s}"].rotation_quaternion' in k for o in ('thigh', 'shin') for s in 'LR'); fora = sorted(k for k in d if not ok(k))
    r = {'itens comparados': len(a), 'curvas alteradas': len(d) - len(fora), 'ações alteradas': sorted({k.split('|')[0][6:] for k in d if ok(k)}), 'ossos alterados': sorted({k.split('"')[1] for k in d if ok(k)}), 'diferenças fora do autorizado': fora}
    json.dump(r, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print(json.dumps(r, ensure_ascii=False, indent=1))
