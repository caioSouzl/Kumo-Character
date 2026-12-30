"""Monta o olho que gira, numa cópia nova do e1e13.
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e13.blend --python src/olhos_giro/montar.py -- <pasta de desenrolar.py e pintar.py> <saida.blend>
  Entram dois objetos: Kumo_Iris (íris com pupila, presa aos ossos olho.L/R) e Kumo_Brilho (presa à cabeça). No Kumo só muda a pintura embaixo da íris.
  Os ossos olho.L/R, que não movem nenhum ponto da pele, vão para o centro de cada globo e apontam para a pupila."""
import bpy, sys, os, hashlib, numpy as np
from mathutils import Vector
D, OUT = sys.argv[sys.argv.index('--') + 1:]; assert hashlib.md5(open(bpy.data.filepath, 'rb').read()).hexdigest() == '2576ec09f8ea9a7f8c27df78012a42f7'; assert 'experimental' in OUT and not os.path.exists(OUT)
z = np.load(D + '/pecas.npz'); LIM = float(z['lim']); rig, kumo = bpy.data.objects['Kumo_Rig'], bpy.data.objects['Kumo']; SOBE, SOBE_B = .0013, .0021
assert not any(g.name in ('olho.L', 'olho.R') for g in kumo.vertex_groups)
for n in ('texture_diffuse', 'texture_metallic-texture_roughness', 'texture_normal'): b = open(f'{D}/novo_{n}.png', 'rb').read(); bpy.data.images[n].pack(data=b, data_len=len(b))
for i, v in zip(z['baixa_i'], z['baixa_d']):
    for k in kumo.data.shape_keys.key_blocks: k.data[int(i)].co += Vector(v)
    kumo.data.vertices[int(i)].co += Vector(v)
def material(nome, img=None, mr=None, cor=(1, 1, 1, 1), brilho=0.):
    m = bpy.data.materials.new(nome); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .85; p.inputs['Base Color'].default_value = cor; m.use_backface_culling = True
    if img: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m.node_tree.links.new(t.outputs[0], p.inputs['Base Color'])
    if mr: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = mr; q = m.node_tree.nodes.new('ShaderNodeSeparateColor'); m.node_tree.links.new(t.outputs[0], q.inputs[0]); m.node_tree.links.new(q.outputs[1], p.inputs['Roughness']); m.node_tree.links.new(q.outputs[2], p.inputs['Metallic'])
    if brilho: p.inputs['Emission Color'].default_value = cor; p.inputs['Emission Strength'].default_value = brilho
    return m
def calota(c, R, E, raio, voltas, gomos, lim=None):                                              # pontos em anéis, na esfera de raio R
    P, U, F = [Vector(c + E[0] * R)], [(.5, .5)], []; t = np.arange(gomos) * 2 * np.pi / gomos; r = np.interp(np.degrees(t), np.arange(361), np.append(raio, raio[0]))
    for k in range(1, voltas + 1):
        a = r * k / voltas; d = np.cos(a)[:, None] * E[0] + (np.sin(a) * np.cos(t))[:, None] * E[1] + (np.sin(a) * np.sin(t))[:, None] * E[2]; P += [Vector(c + v * R) for v in d]
        if lim: U += [(.5 + x * np.cos(q) / (2 * lim), .5 + x * np.sin(q) / (2 * lim)) for x, q in zip(a, t)]
        else: U += [(.5, .5)] * gomos
    i = lambda k, j: 1 + (k - 1) * gomos + j % gomos; F += [(0, i(1, j), i(1, j + 1)) for j in range(gomos)] + [(i(k, j), i(k + 1, j), i(k + 1, j + 1), i(k, j + 1)) for k in range(1, voltas) for j in range(gomos)]
    if np.dot(np.cross(P[F[0][1]] - P[0], P[F[0][2]] - P[0]), E[0]) < 0: F = [f[::-1] for f in F]
    return P, U, F
def objeto(nome, partes, mats):
    V, U, F, M, G = [], [], [], [], {}
    for (P, u, f), grupo, mi in partes: o = len(V); V += P; U += u; F += [tuple(x + o for x in q) for q in f]; M += [mi] * len(f); G.setdefault(grupo, []).extend(range(o, len(V)))
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(F)); l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', U[x.vertex_index]) for i, x in enumerate(me.loops)]; me.update(); ob = bpy.data.objects.new(nome, me); kumo.users_collection[0].objects.link(ob)
    for g, ix in G.items(): ob.vertex_groups.new(name=g).add(ix, 1, 'REPLACE')
    ob.parent = rig; ob.matrix_parent_inverse = rig.matrix_world.inverted(); m = ob.modifiers.new('Armature', 'ARMATURE'); m.object = rig; ob.visible_shadow = False; return ob
im = {}
for sd in ('L', 'R', 'mr_L', 'mr_R'): i = bpy.data.images.load(f'{D}/iris_{sd}.png'); i.name = 'iris_' + sd; i.pack(); im[sd] = i
for s in 'LR': im['mr_' + s].colorspace_settings.name = 'Non-Color'
assert np.allclose(np.array(kumo.matrix_world), np.eye(4), atol=1e-6) and np.allclose(np.array(rig.matrix_world), np.eye(4), atol=1e-6)
objeto('Kumo_Iris', [(calota(z[s + '_c'], float(z[s + '_R']) + SOBE, z[s + '_I'], z[s + '_ri'], 10, 64, LIM), 'olho.' + s, k) for k, s in enumerate('LR')], [material('iris_' + s, im[s], im['mr_' + s]) for s in 'LR'])
objeto('Kumo_Brilho', [(calota(z[s + '_c'], float(z[s + '_R']) + SOBE_B, z[s + '_BE'], z[s + '_rb'], 2, 16), 'brilho.' + s, 0) for s in 'LR'], [material('brilho_olho', cor=(.93, .92, .86, 1), brilho=.35)])
# ossos: só os que não movem pele
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for s in 'LR':
    c, I = Vector(z[s + '_c']), Vector(z[s + '_I'][0]); o = eb['olho.' + s]; al = eb['MCH_alvo_olho.' + s]; L = o.length; o.head = c; o.tail = c + I * L; o.align_roll(Vector((0, 0, 1))); d = 1.35; la = al.length; al.head = c + I * d; al.tail = al.head + I * la; al.align_roll(Vector((0, 0, 1)))
    n = eb.new('brilho.' + s); n.head = c; n.tail = c + Vector(z[s + '_BE'][0]) * L; n.align_roll(Vector((0, 0, 1))); n.parent = eb['head']; n.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
for s in 'LR':                                                                                     # controle_olhar: 1 continua valendo 11 graus, mas agora vai até 5
    k = next(c for c in rig.pose.bones['MCH_alvo_olho.' + s].constraints if c.type == 'TRANSFORM'); t = float(np.tan(np.radians(11)) * 1.35)
    for a in 'xy': setattr(k, f'from_min_{a}', -5); setattr(k, f'from_max_{a}', 5)
    k.to_min_x, k.to_max_x = -5 * t, 5 * t; k.to_min_z, k.to_max_z = -5 * t, 5 * t; k.to_min_y = k.to_max_y = 0
    c = rig.pose.bones['brilho.' + s].constraints.new('COPY_ROTATION'); c.target = rig; c.subtarget = 'olho.' + s; c.owner_space = c.target_space = 'LOCAL'; c.influence = 0; c.name = 'segue o olho'
bpy.context.view_layer.update()
for s in 'LR':
    p = rig.pose.bones['olho.' + s]; q = p.matrix @ p.bone.matrix_local.inverted(); print('REPOUSO', s, round(float(np.degrees(q.to_quaternion().angle)), 4), 'graus')
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True); print('MONTAR_OK')
