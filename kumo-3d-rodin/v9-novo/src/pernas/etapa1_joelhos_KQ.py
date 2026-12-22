"""Etapa 1 das pernas: joelhos das 8 ações KQ. Só troca os VALORES das chaves de coxa e canela, numa cópia nova.
    blender -b <G25.blend> --python src/pernas/etapa1_joelhos_KQ.py -- medir <chaves.npz>
    blender -b <G25.blend> --python src/pernas/etapa1_joelhos_KQ.py -- gravar <chaves.npz> <copia_nova.blend>
  medir:  em cada quadro, resolve a perna com a coxa e a canela partindo do repouso (o joelho dobra para o lado do controle do joelho)
          e guarda a pose encontrada como chave. Nada é salvo.
  gravar: em outro processo, sem tocar a animação, escreve esses valores nas chaves que já existem (mesmos quadros, mesma interpolação).
  Por que gravar a pose em vez de apagar as chaves: assim o osso nunca herda o giro da ação anterior."""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; rig = bpy.data.objects['Kumo_Rig']; sc = bpy.context.scene; P = rig.pose.bones
ACOES = ['KQ_No_Ar', 'KQ_Sentado', 'KQ_Sentar', 'KQ_Levantar', 'KQ_Pousar', 'KQ_Trotar', 'KQ_Andar', 'KQ_Dancar']; OSSOS = [f'{b}.{s}' for s in 'LR' for b in ('thigh', 'shin')]
curvas = lambda ac: [f for l in ac.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]


def alvo(ac): return {(o, f.array_index): f for f in curvas(ac) for o in OSSOS if f.data_path == f'pose.bones["{o}"].rotation_quaternion'}


if a[0] == 'medir':
    out = {}
    for n in ACOES:
        ac = bpy.data.actions[n]; rig.animation_data.action = None
        for p in P: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
        fc = alvo(ac); assert len(fc) == 16, (n, len(fc))
        for f in fc.values(): f.mute = True
        rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; qs = [k.co[0] for k in fc[OSSOS[0], 0].keyframe_points]; V = np.zeros((len(qs), 4, 4))
        for i, q in enumerate(qs):
            sc.frame_set(int(q))
            for j, o in enumerate(OSSOS):
                p = P[o]; L = p.bone.convert_local_to_pose(p.matrix, p.bone.matrix_local, parent_matrix=p.parent.matrix, parent_matrix_local=p.parent.bone.matrix_local, invert=True); r = np.array(L.to_quaternion())
                if i and r @ V[i - 1, j] < 0: r = -r
                V[i, j] = r
        out[n] = V; out[n + '_q'] = np.array(qs)
    np.savez(a[1], **out); print('MEDIR_OK')
else:
    D = np.load(a[1]); assert not os.path.exists(a[2]) and os.path.abspath(a[2]) != bpy.data.filepath
    for n in ACOES:
        fc = alvo(bpy.data.actions[n])
        for (o, i), f in fc.items():
            assert [k.co[0] for k in f.keyframe_points] == list(D[n + '_q'])
            for k, v in zip(f.keyframe_points, D[n][:, OSSOS.index(o), i]):
                d = float(v) - k.co[1]; k.co[1] += d; k.handle_left[1] += d; k.handle_right[1] += d
            f.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[2]), copy=True, compress=bpy.data.use_autopack or open(bpy.data.filepath, 'rb').read(7) != b'BLENDER'); print('GRAVAR_OK')
