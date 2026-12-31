"""Filma a cauda antes e depois, com a mesma câmera (só leitura).
  xvfb-run -a blender -t 1 -b <e1e14.blend> --python src/cauda_salto/filmar.py -- <copia.blend> <pasta> <ação,ação,...>
  Grava <pasta>/<ação>/<antes|depois>_<perto|lado>_NNN.jpg. As ações da cópia entram só na memória."""
import bpy, sys, os, numpy as np; from mathutils import Vector
COP, OUT, LS = sys.argv[sys.argv.index('--') + 1:]; LS = LS.split(','); sys.path.insert(0, 'src/agachar/animar'); from luz import fabrica
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; sc = bpy.context.scene; ad = rig.animation_data; jogo = fabrica(ob, rig); LX, LY = 720, 720; MW = np.array(ob.matrix_world)
for t in ad.nla_tracks: t.mute = True
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
antes = {a: bpy.data.actions[a] for a in LS}
with bpy.data.libraries.load(os.path.abspath(COP)) as (de, para): para.actions = list(LS)
VER = {a: {'antes': antes[a], 'depois': n} for a, n in zip(LS, para.actions)}; assert all(v['antes'] != v['depois'] for v in VER.values())
gn = {g.index: g.name for g in ob.vertex_groups}; cauda = np.array([max(((g.weight, gn[g.group]) for g in v.groups), default=(0, ''))[1].startswith('tail') for v in ob.data.vertices])
r = sc.render; r.engine = 'BLENDER_WORKBENCH'; r.resolution_x, r.resolution_y, r.resolution_percentage = LX, LY, 100; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; sh = sc.display.shading; sh.light = 'STUDIO'; sh.studio_light = 'paint.sl'; sh.color_type = 'TEXTURE'; sh.show_specular_highlight = False; sh.show_cavity = False; sh.show_shadows = False; sc.display.render_aa = '8'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .55; f = 2 ** -.55; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.72 * f, .79 * f, .88 * f)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'
def usar(ac):
    ad.action = None
    for b in rig.pose.bones: b.matrix_basis.identity()
    ad.action = ac; ad.action_slot = ac.slots[0]
for a in LS:
    i, e = map(int, VER[a]['antes'].frame_range); X = []; ob.hide_render = False; os.makedirs(f'{OUT}/{a}', exist_ok=True)
    for v in VER[a].values():
        usar(v)
        for q in range(i, e + 1): sc.frame_set(q); m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); X.append((c.reshape(-1, 3) @ MW[:3, :3].T + MW[:3, 3])[cauda]); ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    ob.hide_render = True; X = np.array(X); C = {}
    for n, d in (('perto', (.75, .62, .15)), ('lado', (1, .02, .06))):
        d = Vector(d).normalized(); G = d.to_track_quat('Z', 'Y').to_matrix(); R = np.array(G); P = X @ R; lo, hi = P.min((0, 1)), P.max((0, 1)); C[n] = (Vector(R @ ((lo + hi) / 2)) + d * 8, G.to_euler(), 1.1 * max(hi[:2] - lo[:2]))
    for n, v in VER[a].items():
        usar(v)
        for k, q in enumerate(range(i, e + 1)):
            sc.frame_set(q); jogo()
            for c, (l, g, s) in C.items(): cam.location = l; cam.rotation_euler = g; cam.data.ortho_scale = s; r.filepath = f'{OUT}/{a}/{n}_{c}_{k:03d}.jpg'; bpy.ops.render.render(write_still=True)
    print('FILMOU', a, e - i + 1, flush=True)
