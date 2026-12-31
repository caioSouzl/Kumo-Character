"""Filma a língua antes e depois, com a mesma câmera (só leitura). Rodar uma vez em cada arquivo.
  xvfb-run -a blender -t 1 -b <arquivo.blend> --python src/lingua/filmar.py -- <pasta> <antes|depois> <ação,ação>
  Grava <pasta>/<ação>_<antes|depois>_<corpo|perto|lado|boca>_NNN.jpg. Direita do Kumo = -x; ele olha para -y."""
import bpy, sys, os; from mathutils import Vector
OUT, ROT, LS = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, 'src/agachar/animar'); from luz import fabrica
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; sc = bpy.context.scene; ad = rig.animation_data; jogo = fabrica(ob, rig); os.makedirs(OUT, exist_ok=True)
for t in ad.nla_tracks: t.mute = True
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
r = sc.render; r.engine = 'BLENDER_WORKBENCH'; r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 720, 100; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; sh = sc.display.shading; sh.light = 'STUDIO'; sh.studio_light = 'paint.sl'; sh.color_type = 'TEXTURE'; sh.show_shadows = False
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .55; f = 2 ** -.55; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.72 * f, .79 * f, .88 * f)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
C = {'corpo': ((-.09, -1.05, 1.0), (-.93, -.36, .12), 4.1), 'lado': ((-.09, -.95, 1.0), (-1, 0, .02), 4.1), 'boca': ((-.09, -.45, 1.3), (-.45, -.88, .12), 1.0), 'perfil': ((-.09, -.5, 1.27), (-1, -.05, .02), .9), 'frente': ((-.09, -.45, 1.35), (0, -1, .05), 1.3)}
for a in LS.split(','):
    ad.action = None
    for b in rig.pose.bones: b.matrix_basis.identity()
    ac = bpy.data.actions[a]; ad.action = ac; ad.action_slot = ac.slots[0]; i, e = map(int, ac.frame_range)
    for k, q in enumerate(range(i, e + 1)):
        sc.frame_set(q); jogo()
        for c, (alvo, d, s) in C.items():
            d = Vector(d).normalized(); cam.location = Vector(alvo) + d * 8; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = s; r.filepath = f'{OUT}/{a}_{ROT}_{c}_{k:03d}.jpg'; bpy.ops.render.render(write_still=True)
    print('FILMOU', a, e - i + 1, flush=True)
