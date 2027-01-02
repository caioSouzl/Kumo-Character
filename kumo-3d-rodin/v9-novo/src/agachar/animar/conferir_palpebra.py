"""Cor e luz da pálpebra: compara arquivos (só leitura).
  blender -b --python src/agachar/animar/conferir_palpebra.py -- <saida.json> <arquivo.blend ou .glb> ...
  cor: a tinta da textura em cada canto da pálpebra, em 0 a 255. luz: ângulo entre a face fechada e a direção da luz guardada, girada pelo osso como no jogo (acima de 90 a face fica preta)."""
import bpy, sys, json, math, numpy as np; from mathutils import Matrix, Vector
OUT, *AR = sys.argv[sys.argv.index('--') + 1:]; R = {}
for f in AR:
    if f.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=f)
    else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24; bpy.ops.import_scene.gltf(filepath=f)
    sc = bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == 'MESH' and any(g.name.startswith('palpebra') for g in x.vertex_groups)); rig = o.find_armature() or o.parent; me = o.data; gn = {g.index: g.name for g in o.vertex_groups}; PB = rig.pose.bones
    S = {v.index for v in me.vertices if any(gn[g.group].startswith('palpebra') and g.weight > .3 for g in v.groups)}; F = [p for p in me.polygons if all(v in S for v in p.vertices)]; img = next(n.image for n in me.materials[F[0].material_index].node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for x in n.outputs for l in x.links)); W, H = img.size; px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
    uv = me.uv_layers.active.data; cor = np.array([px[int(uv[l].uv.y % 1 * H) % H, int(uv[l].uv.x % 1 * W) % W, :3] for p in F for l in p.loop_indices]) * 255; claro = cor[cor.sum(1) > 150]
    REP = {l: me.corner_normals[l].vector.copy() for p in F for l in p.loop_indices}; a = next((x for x in bpy.data.actions if x.name.split('_Kumo_Rig')[0] == 'Piscar'), None); rig.animation_data_create(); [t.__setattr__('mute', True) for t in rig.animation_data.nla_tracks]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]
    fecha = []
    for q in range(int(a.frame_range[0]), int(a.frame_range[1]) + 1):
        sc.frame_set(q); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); an = []
        for p in F:
            c = m.polygons[p.index]
            for l in p.loop_indices:
                v = me.vertices[me.loops[l].vertex_index]; G = sum(((PB[gn[g.group]].matrix @ PB[gn[g.group]].bone.matrix_local.inverted()).to_3x3() * g.weight for g in v.groups if gn[g.group] in PB), Matrix.Diagonal((0, 0, 0))); an.append((c.area, math.degrees(c.normal.angle(G @ REP[l], 0))))
        fecha.append((sum(x[0] for x in an), q, [x[1] for x in an])); e.to_mesh_clear()
    _, q, an = max(fecha); R[f.split('/')[-1]] = r = {'faces': len(F), 'verde médio': claro.mean(0).round(1).tolist(), 'variação do verde': claro.std(0).round(1).tolist(), 'cantos pretos (o traço)': int(len(cor) - len(claro)), 'quadro mais fechado': q, 'luz x face, graus [mediana, maior]': [round(float(np.median(an)), 1), round(max(an), 1)], 'cantos acima de 90': sum(x > 90 for x in an)}; print('PALPEBRA', f.split('/')[-1], r)
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print('PALPEBRA_OK', len(R))
