"""Shape key corretiva da cabeça, passo 3 (Blender): numa CÓPIA do e1e4b, cria Basis + 6 shape keys
(Corr_cabeca_<direção>) com a correção do passo 2 vezes INTENSIDADE, cada uma ligada por driver à rotação do osso
head em relação ao pescoço (swing/twist em Y, LOCAL_SPACE: no Blender 5.2 é o que lê a rotação já com o estabilizador; TRANSFORM_SPACE lê 0): 0 parado, sobe linear até 1 a 40°
(limite 1,25). Pesos, geometria, UVs e materiais não mudam. Com MUDA=1 as shape keys ficam desligadas.
blender -b <e1e4b.blend> --python src/corretiva_aplicar.py -- <D.npz> <dump.npz> <INTENSIDADE> <MUDA 0|1> <saida.blend>"""
import bpy, sys, math, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; D = np.load(a[0]); DU = np.load(a[1]); S = float(a[2]); MUDA = a[3] == '1'; OUT = a[4]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices)
assert me.shape_keys is None
REST = np.empty(NV * 3); me.vertices.foreach_get('co', REST); REST = REST.reshape(-1, 3)
assert np.abs(REST - DU['rest']).max() == 0
sx, sy, sz = DU['sinais']; G = float(DU['G'])
DIRS = {'frente': ('ROT_X', sx), 'tras': ('ROT_X', -sx), 'lado_E': ('ROT_Z', sz), 'lado_D': ('ROT_Z', -sz),
        'giro_E': ('ROT_Y', sy), 'giro_D': ('ROT_Y', -sy)}
ob.shape_key_add(name='Basis')
for nome, (canal, s) in DIRS.items():
    k = ob.shape_key_add(name='Corr_cabeca_' + nome, from_mix=False); k.slider_max = 1.25
    k.data.foreach_set('co', (REST + S * D['D_' + nome]).ravel()); k.mute = MUDA
    fc = k.driver_add('value'); dr = fc.driver; dr.type = 'SCRIPTED'
    v = dr.variables.new(); v.name = 'a'; v.type = 'TRANSFORMS'; t = v.targets[0]
    t.id = rig; t.bone_target = 'head'; t.transform_type = canal; t.rotation_mode = 'SWING_TWIST_Y'; t.transform_space = 'LOCAL_SPACE'
    dr.expression = f'clamp({int(s)} * a / {math.radians(G):.6f}, 0, 1.25)'
    for m in fc.modifiers: fc.modifiers.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('CORR_OK', S, 'muda' if MUDA else 'ativa')
