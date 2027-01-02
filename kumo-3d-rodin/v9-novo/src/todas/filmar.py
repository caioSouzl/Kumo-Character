"""Filma ações do Kumo: corpo inteiro e closes de cada perna e braço (ou da cauda, boca e olhos). Só leitura; não salva .blend.
  xvfb-run -a blender -t 1 -b <arquivo.blend> --python src/todas/filmar.py -- <pasta> <ação,ação,...> [passo entre quadros]
  Grava <pasta>/<ação>/<vista>_NNN.jpg. Esquerda e direita são as do Kumo (a direita dele é −x). A câmera de cada vista fica parada e cabe o movimento inteiro."""
import bpy, sys, os, numpy as np; from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; OUT, LS = A[0], A[1].split(','); PASSO = int(A[2]) if len(A) > 2 else 1; sys.path.insert(0, 'src/agachar/animar'); from luz import fabrica
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; sc = bpy.context.scene; ad = rig.animation_data; jogo = fabrica(ob, rig); LX, LY = 720, 880; MW = np.array(ob.matrix_world)
for t in ad.nla_tracks: t.mute = True
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
gn = {g.index: g.name for g in ob.vertex_groups}; dono = [max(((g.weight, gn[g.group]) for g in v.groups if gn[g.group] in rig.pose.bones), default=(0, ''))[1] for v in ob.data.vertices]
parte = lambda *n: np.array([any(d.startswith(x[:-2]) and d.endswith(x[-2:]) if x[-2:] in ('.L', '.R') else d.startswith(x) for x in n) for d in dono])
perna = lambda s: parte(*[f'{b}{s}' for b in ('thigh', 'shin', 'foot', 'toe', 'joelho')]); braco = lambda s: parte(*[f'{b}{s}' for b in ('upper_arm', 'forearm', 'hand', 'metacarpo', 'dedo', 'polegar')])
tudo = np.ones(len(dono), bool); cauda = parte('tail', 'cauda'); cabeca = parte('head', 'jaw', 'palpebra', 'lingua', 'tongue', 'boca')
V = {'corpo': (tudo, (-.45, -.85, .1), 2.05), 'perna_e': (perna('.L'), (.72, -.69, .08), .75), 'perna_d': (perna('.R'), (-.72, -.69, .08), .75), 'braco_e': (braco('.L'), (.62, -.78, .1), .75), 'braco_d': (braco('.R'), (-.62, -.78, .1), .75),
     'corpo_costas': (tudo, (.75, .62, .15), 2.05), 'cauda': (cauda, (.75, .62, .15), .9), 'cabeca': (cabeca, (-.35, -.93, .03), 1.1)}
NORMAL = ('corpo', 'perna_e', 'perna_d', 'braco_e', 'braco_d'); vistas = lambda a: ('corpo_costas', 'cauda') if a.startswith('Cauda_') else ('corpo', 'cabeca') if a.split('_')[0] in ('Boca', 'Lingua', 'Piscar') else ('corpo',) if a == 'Pose_Apresentacao' else NORMAL
print('PARTES', {k: int(v[0].sum()) for k, v in V.items()}); assert all(v[0].any() for v in V.values())
r = sc.render; r.engine = 'BLENDER_WORKBENCH'; r.resolution_x, r.resolution_y, r.resolution_percentage = LX, LY, 100; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; sh = sc.display.shading; sh.light = 'STUDIO'; sh.studio_light = 'paint.sl'; sh.color_type = 'TEXTURE'; sh.show_specular_highlight = False; sh.show_cavity = False; sh.show_shadows = False; sc.display.render_aa = '8'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = float(os.environ.get('EXPO', .55)); f = 2 ** -sc.view_settings.exposure; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.72 * f, .79 * f, .88 * f)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'
for a in LS:
    ad.action = None
    for b in rig.pose.bones: b.matrix_basis.identity()
    ac = bpy.data.actions[a]; ad.action = ac; ad.action_slot = ac.slots[0]; i, e = map(int, ac.frame_range); Q = range(i, e + 1, PASSO); X = []
    ob.hide_render = False
    for q in Q: sc.frame_set(q); m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); X.append(c.reshape(-1, 3) @ MW[:3, :3].T + MW[:3, 3]); ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    ob.hide_render = True; X = np.array(X); os.makedirs(f'{OUT}/{a}', exist_ok=True); C = {}
    for v in vistas(a):
        masc, d, menor = V[v]; d = Vector(d).normalized(); G = d.to_track_quat('Z', 'Y').to_matrix(); R = np.array(G); P = X[:, masc] @ R; lo, hi = P.min((0, 1)), P.max((0, 1)); meio = (lo + hi) / 2; C[v] = (Vector(R @ meio) + d * 8, G.to_euler(), max(menor, 1.14 * max(hi[1] - lo[1], (hi[0] - lo[0]) * LY / LX)))
    for k, q in enumerate(Q):
        sc.frame_set(q); jogo()
        for v, (lugar, giro, esc) in C.items(): cam.location = lugar; cam.rotation_euler = giro; cam.data.ortho_scale = esc; r.filepath = f'{OUT}/{a}/{v}_{k:03d}.jpg'; bpy.ops.render.render(write_still=True)
    print('FILMOU', a, len(Q), {v: round(c[2], 2) for v, c in C.items()}, flush=True)
