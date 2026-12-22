"""Prova de amplitude: dobra UMA junta de cada vez, de 5 em 5 graus, a partir do repouso (só leitura; IK, limites e estabilizador desligados na memória).
blender -b <arq.blend> --python src/auditoria_corpo/amplitude.py -- <saida m.npz>   (mesmo formato de matrizes_limpas; fac = nome do teste, ang = graus)"""
import bpy, sys, math
import numpy as np
from mathutils import Matrix, Vector
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; PB = rig.pose.bones; B = rig.data.bones; rig.animation_data.action = None
for p in PB:
    p.rotation_mode = 'QUATERNION'
    for k in p.constraints:
        if k.type in ('IK', 'LIMIT_ROTATION') or (k.type == 'COPY_ROTATION' and p.name in ('head', 'foot.L', 'foot.R')): k.mute = True
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); T = []
for l, s in (('L', 1), ('R', -1)):
    n = {'L': 'E', 'R': 'D'}[l]
    T += [(f'joelho dobra .{n}', [(f'shin.{l}', X, 1)], 150), (f'quadril à frente .{n}', [(f'thigh.{l}', -X, 1)], 120), (f'quadril à frente, joelho junto .{n}', [(f'thigh.{l}', -X, 1), (f'shin.{l}', X, 1)], 120), (f'quadril atrás .{n}', [(f'thigh.{l}', X, 1)], 60), (f'quadril abre .{n}', [(f'thigh.{l}', -Y * s, 1)], 70),
          (f'tornozelo ponta sobe .{n}', [(f'foot.{l}', -X, 1)], 60), (f'tornozelo ponta desce .{n}', [(f'foot.{l}', X, 1)], 60), (f'braço para o lado .{n}', [(f'shoulder.{l}', -Y * s, .25), (f'upper_arm.{l}', -Y * s, .75)], 150), (f'braço à frente .{n}', [(f'shoulder.{l}', -X, .15), (f'upper_arm.{l}', -X, .85)], 150),
          (f'braço atrás .{n}', [(f'upper_arm.{l}', X, 1)], 70), (f'braço contra o corpo .{n}', [(f'upper_arm.{l}', Y * s, 1)], 40), (f'cotovelo dobra .{n}', [(f'forearm.{l}', -X, 1)], 140), (f'antebraço torce .{n}', [(f'forearm.{l}', 'eixo', 1)], 90)]
T += [('tronco à frente', [('spine', X, .5), ('chest', X, .5)], 70), ('tronco atrás', [('spine', -X, .5), ('chest', -X, .5)], 45), ('tronco para o lado', [('spine', Y, .5), ('chest', Y, .5)], 50), ('tronco gira', [('spine', Z, .5), ('chest', Z, .5)], 70),
      ('cabeça à frente', [('neck', X, .5), ('head', X, .5)], 60), ('cabeça atrás', [('neck', -X, .5), ('head', -X, .5)], 60), ('cabeça para o lado', [('neck', Y, .5), ('head', Y, .5)], 50), ('cabeça gira', [('neck', Z, .4), ('head', Z, .6)], 80),
      ('cauda sobe', [(f'tail_0{i}', X, 1 / 3) for i in (1, 2, 3)], 90), ('cauda desce', [(f'tail_0{i}', -X, 1 / 3) for i in (1, 2, 3)], 60), ('cauda para o lado', [(f'tail_0{i}', Z, 1 / 3) for i in (1, 2, 3)], 90)]
nomes = [g.name for g in ob.vertex_groups if g.name in PB]; inv = {n: B[n].matrix_local.inverted() for n in nomes}; MS, FA, AN, SK = [], [], [], []
for nome, juntas, mx in T:
    for a in range(0, mx + 1, 5):
        for p in PB: p.matrix_basis = Matrix()
        for o, e, f in juntas:
            R = B[o].matrix_local.to_3x3(); ei = Vector((0, 1, 0)) if e == 'eixo' else R.inverted() @ e; PB[o].rotation_quaternion = Matrix.Rotation(math.radians(a * f), 3, ei).to_quaternion()
        bpy.context.view_layer.update(); MS.append(np.array([np.array(PB[n].matrix @ inv[n]) for n in nomes], np.float32)); FA.append(nome); AN.append(a); SK.append([kb.value for kb in me.shape_keys.key_blocks] if me.shape_keys else [1.])
KB = me.shape_keys.key_blocks if me.shape_keys else None
np.savez_compressed(sys.argv[-1], nomes=np.array(nomes), M=np.stack(MS), fac=np.array(FA), ang=np.array(AN), skv=np.array(SK, np.float32), sk=np.array([[k.co[:] for k in kb.data] for kb in KB] if KB else [[v.co[:] for v in me.vertices]], np.float32), skrel=np.array([kb.relative_key.name for kb in KB] if KB else ['Basis']), sknome=np.array([kb.name for kb in KB] if KB else ['Basis']))
print('AMPLITUDE_OK', len(MS))
