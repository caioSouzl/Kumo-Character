"""Matrizes de deformação em poses de cabeça e ombro (só leitura; não salva o .blend).
blender -b <arquivo.blend> --python src/juntas_ombro/matrizes_cabeca.py -- <saida.npz>
  Mesmo formato de matrizes.py (lbs.LBS lê os dois). Rig como está (estabilizador da cabeça, limites e corretivas ligados).
  Poses (pedidas; os limites do rig e o estabilizador reduzem o que chega): giro da cabeça ±60°, inclinação lateral ±35°,
  frente e trás 35° (neck e head, metade cada); shoulder.R 30° (local Z); e shoulder.R com giro e com inclinação.
  Os nomes das poses vão em fac (uma pose por 'animação')."""
import bpy, sys, math
import numpy as np
from mathutils import Quaternion, Vector
OUT = sys.argv[sys.argv.index('--') + 1:][0]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; sc = bpy.context.scene
if rig.animation_data: rig.animation_data.action = None
nomes = [g.name for g in ob.vertex_groups if g.name in rig.pose.bones]
inv = {n: rig.data.bones[n].matrix_local.inverted() for n in nomes}


def zerar():
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)


def rot(osso, eixo, g):   # eixo local do osso: X = frente/trás, Y = giro (ao longo do osso), Z = lado
    pb = rig.pose.bones[osso]; pb.rotation_quaternion = Quaternion(Vector(eixo), math.radians(g)) @ pb.rotation_quaternion


def cabeca(eixo, g): rot('neck', eixo, g / 2); rot('head', eixo, g / 2)


POSES = [('repouso', []), ('giro_E60', [('c', (0, 1, 0), 60)]), ('giro_D60', [('c', (0, 1, 0), -60)]),
         ('lado_E35', [('c', (0, 0, 1), -35)]), ('lado_D35', [('c', (0, 0, 1), 35)]),
         ('frente35', [('c', (1, 0, 0), 35)]), ('tras35', [('c', (1, 0, 0), -35)]),
         ('ombroD_30', [('shoulder.R', (0, 0, 1), -30)]),
         ('ombroD_30_giro_D60', [('shoulder.R', (0, 0, 1), -30), ('c', (0, 1, 0), -60)]),
         ('ombroD_30_lado_D35', [('shoulder.R', (0, 0, 1), -30), ('c', (0, 0, 1), 35)]),
         ('ombroD_30_lado_E35', [('shoulder.R', (0, 0, 1), -30), ('c', (0, 0, 1), -35)])]
MS, FA, SKV, CAB = [], [], [], []
for nome, ops in POSES:
    zerar()
    for o, e, g in ops:
        if o == 'c': cabeca(e, g)
        else: rot(o, e, g)
    bpy.context.view_layer.update(); sc.frame_set(sc.frame_current)
    MS.append(np.array([np.array(rig.pose.bones[n].matrix @ inv[n]) for n in nomes], np.float32)); FA.append(nome)
    SKV.append(np.array([kb.value for kb in me.shape_keys.key_blocks], np.float32))
    h = rig.pose.bones['head']; CAB.append(np.array(h.tail - h.head))
KB = me.shape_keys.key_blocks
np.savez_compressed(OUT, nomes=np.array(nomes), M=np.stack(MS), fac=np.array(FA), skv=np.stack(SKV),
                    sk=np.array([[k.co[:] for k in kb.data] for kb in KB], np.float32), cab=np.stack(CAB),
                    skrel=np.array([kb.relative_key.name for kb in KB]), sknome=np.array([kb.name for kb in KB]))
print('MATRIZES_CABECA_OK', len(MS)); [print(f, np.round(c, 3), np.round(s, 2)) for f, c, s in zip(FA, CAB, SKV)]
