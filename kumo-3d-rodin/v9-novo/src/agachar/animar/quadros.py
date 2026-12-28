"""Abre a cópia, toca a ação quadro a quadro, mede e fotografa. Só leitura.
  blender -b <copia.blend> --python src/agachar/animar/quadros.py -- <ação> <pasta> <vistas ou -> <LxA> <amostras> [início:fim:passo] [malha]
  As fotos usam a luz do jogo na pálpebra: o modelo guarda ali a direção da luz já preparada para girar com o osso, e o Blender, sozinho, refaz a conta e cria manchas escuras que não existem no jogo (v9-novo/LEIAME.md, "Pálpebra lisa").
  Grava <pasta>/<vista>_<quadro>.png e, com "malha", <pasta>/malhas.npz (a pele de cada quadro) e <pasta>/ossos.json."""
import bpy, sys, os, json, math, numpy as np; from mathutils import Matrix, Vector
N, P, VS, PX, AM, *R = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(P, exist_ok=True); rig = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; sc = bpy.context.scene; PB = rig.pose.bones; rad = math.radians
for b in PB: b.matrix_basis = Matrix()
a = bpy.data.actions[N]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; i, f = map(int, a.frame_range); p = 1
if R and ':' in R[0]: i, f, p = map(int, R[0].split(':'))
Q = range(i, f + 1, p)
if 'malha' in R:
    V, O = {}, {}
    for q in Q:
        sc.frame_set(q); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); e.to_mesh_clear(); V[f'q{q:02d}'] = c.reshape(-1, 3); O[q] = {b.name: [list(b.head), list(b.tail), list(b.matrix_basis.to_quaternion())] for b in PB}
    np.savez(f'{P}/malhas.npz', **V); json.dump(O, open(f'{P}/ossos.json', 'w'))
me = ob.data; gn = {g.index: g.name for g in ob.vertex_groups}; PES = {v.index: [(gn[g.group], g.weight) for g in v.groups if gn[g.group] in PB and g.weight > 0] for v in me.vertices if any(gn[g.group].startswith('palpebra') for g in v.groups)}; menor = min(PES)
CANTOS = [(l, me.loops[l].vertex_index) for p in me.polygons if min(p.vertices) >= menor and any(v in PES for v in p.vertices) for l in p.loop_indices]; REP = {l: me.corner_normals[l].vector.copy() for l, _ in CANTOS}   # direção da luz guardada, em repouso
for v in {v for _, v in CANTOS} - set(PES): PES[v] = [(gn[g.group], g.weight) for g in me.vertices[v].groups if gn[g.group] in PB and g.weight > 0]
JG = bpy.data.objects.new('_jogo', bpy.data.meshes.new('_vazia'))


def jogo():   # a malha do quadro, com a luz da pálpebra girada pelo osso, como no jogo
    dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg); n = [c.vector.copy() for c in m.corner_normals]; G = {}
    for l, v in CANTOS:
        if v not in G: G[v] = sum(((PB[b].matrix @ PB[b].bone.matrix_local.inverted()).to_3x3() * w for b, w in PES[v]), Matrix.Diagonal((0, 0, 0)))
        n[l] = (G[v] @ REP[l]).normalized()
    m.normals_split_custom_set(n); velha = JG.data; JG.data = m; bpy.data.meshes.remove(velha)


if VS != '-':
    sc.collection.objects.link(JG); JG.matrix_world = ob.matrix_world.copy(); ob.hide_render = True
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = int(AM); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; r.resolution_x, r.resolution_y = map(int, PX.split('x')); r.resolution_percentage = 100; r.use_persistent_data = True; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.80, .85, .92, 1); bg.inputs[1].default_value = 1
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = 2.2; lz = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); lz.data.energy = 2.2; lz.data.angle = rad(25); sc.collection.objects.link(lz)
    VI = {'frente': (0, -1, 0), 'tresq': (-.62, -.78, .10), 'perfil': (-1, 0, 0), 'tresqE': (.62, -.78, .10)}
    for v in VS.split('+'):
        d = Vector(VI[v]).normalized(); g = d.to_track_quat('Z', 'Y').to_matrix(); al = Vector((-.07, .06, 1.03)) + (Vector((0, .12, 0)) if v == 'perfil' else Vector()); cam.location = al + d * 6; cam.rotation_euler = g.to_euler(); lz.rotation_euler = (g @ Matrix.Rotation(rad(-38), 3, 'X') @ Matrix.Rotation(rad(-28), 3, 'Y')).to_euler()
        for q in Q: sc.frame_set(q); jogo(); r.filepath = f'{P}/{v}_{q:02d}.png'; bpy.ops.render.render(write_still=True)
print('QUADROS_OK', len(Q))
