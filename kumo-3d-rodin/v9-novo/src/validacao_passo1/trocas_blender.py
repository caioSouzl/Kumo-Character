"""As mesmas trocas de ação do teste no Godot, feitas no Blender com duas faixas da NLA (a segunda entra em N segundos). Só leitura: nada é salvo.
blender -b <copia.blend> --python src/validacao_passo1/trocas_blender.py -- <pares.json> <segundos> <saida.npz>"""
import bpy, sys, json, numpy as np
PA, SEG, OUT = sys.argv[sys.argv.index('--') + 1:]; SEG = float(SEG); ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; sc = bpy.context.scene; nomes = [g.name for g in ob.vertex_groups if g.name in rig.pose.bones]; inv = {n: rig.data.bones[n].matrix_local.inverted() for n in nomes}
ad = rig.animation_data; MS, FA, SKV = [], [], []; n = int(round(SEG * 60)); ad.use_nla = True
for a, b, t in json.load(open(PA)):
    ad.action = None
    for tr in list(ad.nla_tracks): ad.nla_tracks.remove(tr)
    for p in rig.pose.bones: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
    A, B = bpy.data.actions[a], bpy.data.actions[b]; X = ad.nla_tracks.new().strips.new('a', 0, A); fim = A.frame_range[1] - A.frame_range[0]; X.action_slot = A.slots[0]; X.extrapolation = 'HOLD'; F = 1000; X.frame_start, X.frame_end = F - fim if fim > 0 else F - 1, F
    Y = ad.nla_tracks.new().strips.new('b', F, B); Y.action_slot = B.slots[0]; Y.extrapolation = 'HOLD_FORWARD'; Y.blend_type = 'REPLACE'; dur = max(B.frame_range[1] - B.frame_range[0], 1.); passo = 24 / 60; rep = int(SEG * 24 / dur) + 1; Y.blend_in = min(SEG * 24, dur); curta = dur < SEG * 24
    for k in range(n + 1):
        f = F + k * passo; sc.frame_set(int(f), subframe=f - int(f)); MS.append(np.array([np.array(rig.pose.bones[q].matrix @ inv[q]) for q in nomes], np.float32)); FA.append(f'{a} > {b}'); SKV.append([kb.value for kb in me.shape_keys.key_blocks])
KB = me.shape_keys.key_blocks
np.savez_compressed(OUT, nomes=np.array(nomes), M=np.stack(MS), fac=np.array(FA), skv=np.array(SKV, np.float32), sk=np.array([[k.co[:] for k in kb.data] for kb in KB], np.float32), skrel=np.array([kb.relative_key.name for kb in KB]), sknome=np.array([kb.name for kb in KB])); print('TROCAS_OK', len(MS))
