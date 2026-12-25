"""Poses do Kumo v9 para o Instagram (retrato 4:5, 1080×1350), a partir de um quadro de cada animação.

  blender -b <arquivo_com_acoes.blend> --python src/poses_instagram.py -- <pasta_saida> [Acao:quadro,...] [amostras]

Luz de três pontos (chave quente, preenchimento frio, recorte por trás), câmera de 50 mm um pouco abaixo dos
olhos (o personagem parece maior) e fundo liso com sombra de contato. Gera também uma versão com fundo
transparente de cada pose (`*_alfa.png`) para compor arte 2D por cima; `poses_fundo.py` (python3 comum, com PIL)
põe o fundo liso da cor da pose (`fundos.json`, gravado aqui).
"""
import bpy, sys, os, math
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; os.makedirs(OUT, exist_ok=True)
POSES = [p.split(':') for p in (A[1] if len(A) > 1 else 'Acenar:19,Comemorar:15,Apontar:22,Cair:10').split(',')]
AMOSTRAS = int(A[2]) if len(A) > 2 else 96
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']
FUNDO = {'Acenar': (0.98, 0.84, 0.55), 'Comemorar': (0.62, 0.86, 0.98), 'Apontar': (0.99, 0.72, 0.66), 'Cair': (0.80, 0.74, 0.98)}

r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = AMOSTRAS; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1350, 100
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'   # cores fiéis à textura

for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA') or o.name.startswith('IG_')]: bpy.data.objects.remove(o)

# chão infinito que só recebe sombra: some no fundo liso, mas segura o Kumo no lugar
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); chao = bpy.context.object; chao.name = 'IG_chao'
chao.is_shadow_catcher = True

def luz(nome, tipo, pos, energia, cor, tam, sombra=True):
    d = bpy.data.lights.new(nome, tipo); d.energy = energia; d.color = cor; d.use_shadow = sombra
    if tipo == 'AREA': d.size = tam
    o = bpy.data.objects.new(nome, d); sc.collection.objects.link(o); o.location = pos
    o.rotation_euler = (Vector((-0.08, 0, 1.0)) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o
luz('IG_chave', 'AREA', (-2.2, -2.6, 3.0), 260, (1.0, 0.94, 0.85), 2.5)
luz('IG_preench', 'AREA', (2.6, -2.2, 1.4), 70, (0.82, 0.9, 1.0), 3.0, sombra=False)   # só a chave faz sombra no chão
luz('IG_recorte', 'AREA', (0.6, 2.8, 2.6), 220, (1.0, 1.0, 1.0), 1.2, sombra=False)

cam = bpy.data.objects.new('IG_cam', bpy.data.cameras.new('IG_cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.location = (-1.0, -3.7, 0.9)
cam.rotation_euler = (Vector((-0.12, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()

mundo = sc.world or bpy.data.worlds.new('IG'); sc.world = mundo; mundo.use_nodes = True
bg = mundo.node_tree.nodes['Background']; bg.inputs['Strength'].default_value = 0.25

rig.animation_data_create()
for nome, q in POSES:
    ac = bpy.data.actions[nome]; rig.animation_data.action = ac
    if ac.slots: rig.animation_data.action_slot = ac.slots[0]
    sc.frame_set(int(q))
    cor = FUNDO.get(nome, (0.9, 0.9, 0.9)); bg.inputs['Color'].default_value = (*cor, 1)
    # transparente: Kumo + sombra de contato sobre alfa, para compor por cima de qualquer fundo
    r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    r.filepath = os.path.join(OUT, f'kumo_{nome.lower()}_alfa.png'); bpy.ops.render.render(write_still=True)
    print('POSE', nome, q)
import json; json.dump({n: FUNDO.get(n, (0.9, 0.9, 0.9)) for n, _ in POSES}, open(os.path.join(OUT, 'fundos.json'), 'w'))
