"""Compara os dois olhares gravados por testar_cabeca.py.
  blender -b <cópia> --python src/olhar_vivo/video_cabeca.py -- fotos <pasta> <parte> <partes> [vista]
  python3 src/olhar_vivo/video_cabeca.py junta <pasta> <saida.mp4>"""
import sys, os, json, math
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
if A[0] == 'junta':
    import subprocess
    from PIL import Image, ImageDraw, ImageFont
    S, OUT = A[1], A[2]; E = json.load(open(S + '/quadros.json')); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24); BG = (228, 233, 240)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1040x500', '-r', '24', '-i', '-', '-vf', f'loop=1:{len(E[0])}:0', '-pix_fmt', 'yuv420p', '-crf', '20', OUT], stdin=subprocess.PIPE)
    C = {n: Image.open(f'{S}/{n}.png').convert('RGBA') for n in set(E[0] + E[1])}
    for f in range(len(E[0])):
        im = Image.new('RGB', (1040, 500), BG); d = ImageDraw.Draw(im)
        for j, t in enumerate(('Só os olhos', 'Olhos e cabeça')): im.paste(C[E[j][f]], (520 * j, 40), C[E[j][f]]); d.text((260 + 520 * j, 22), t, (20, 26, 36), fo, 'mm')
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print('VIDEO', len(C), 'imagens', len(E[0]), 'quadros')
else:
    import bpy
    from mathutils import Vector
    S, parte, partes = A[1], int(A[2]), int(A[3]); VI = float(A[4]) if len(A) > 4 else 0.0; r = bpy.data.objects['Kumo_Rig']; s = bpy.context.scene; estavel = r['cabeca_estavel']
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
    s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = False; s.cycles.max_bounces = 2; s.view_settings.view_transform = 'Standard'; s.render.resolution_x = 520; s.render.resolution_y = 460; s.render.film_transparent = True; s.render.use_persistent_data = True
    w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    L = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); L.data.energy = 1.6; L.data.angle = .3; L.rotation_euler = (math.radians(50), 0, math.radians(25)); s.collection.objects.link(L)
    cd = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cd); s.collection.objects.link(c); s.camera = c; cd.type = 'ORTHO'; cd.ortho_scale = 1.45; a = math.radians(VI); d = Vector((math.sin(a), -math.cos(a), .04)).normalized(); c.location = Vector((0, -.1, 1.36)) + d * 4; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sys.path.insert(0, 'src/agachar/animar'); sys.dont_write_bytecode = True; from luz import fabrica; jogo = fabrica(bpy.data.objects['Kumo'], r)
    def zera():
        r.animation_data.action = None; r['cabeca_estavel'] = estavel
        for b in r.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
    P, E, nomes = [], [], {}
    for nome in ('Olhar_so_olhos', 'Olhar_com_cabeca'):
        act = bpy.data.actions[nome]; linha = []
        for f in range(int(act.frame_range[0]), int(act.frame_range[1]) + 1):
            zera(); r.animation_data.action = act; r.animation_data.action_slot = act.slots[0]; s.frame_set(f)
            M = {b.name: b.matrix_basis.copy() for b in r.pose.bones}; e = round(r['cabeca_estavel'], 3)
            chave = (e,) + tuple(round(v, 4) for n in sorted(M) if n.startswith(('neck', 'head', 'controle_', 'palpebra')) for row in M[n] for v in row)
            if chave not in nomes: nomes[chave] = f'e{len(nomes):03d}'; P.append((nomes[chave], M, e))
            linha.append(nomes[chave])
        E.append(linha)
    if parte == 0: json.dump(E, open(S + '/quadros.json', 'w'))
    for n, M, e in P[parte::partes]:
        zera(); r['cabeca_estavel'] = e
        for k, m in M.items(): r.pose.bones[k].matrix_basis = m
        r.update_tag(); bpy.context.view_layer.update(); jogo(); s.render.filepath = f'{S}/{n}.png'; bpy.ops.render.render(write_still=True)
    print('FOTOS_OK', len(P[parte::partes]), 'de', len(P))
