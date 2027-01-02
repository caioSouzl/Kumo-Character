"""Grava o braço sem torção à toa em quatro gestos, numa cópia nova do e1e14.
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e14.blend --python src/braco_reto/aplicar.py -- <saida.blend> <medidas.json>
  Só mudam as curvas de giro de upper_arm e forearm, dos dois lados, em O_Apontar, O_Duvida, O_Mostrar e O_Pensando. Recusa saída que já existe."""
import bpy, sys, os, json, hashlib, numpy as np
sys.path.insert(0, 'src/braco_reto'); sys.dont_write_bytecode = True; from reto import reto, giro
SAI, REL = sys.argv[sys.argv.index('--') + 1:]; ACOES = ('O_Apontar', 'O_Duvida', 'O_Mostrar', 'O_Pensando'); VOLTA = ('O_Duvida',)   # termina com o braço de volta ao começo
DESDE = {('O_Apontar', 'L'): 10}   # o braço sobe rente à barriga e só depois gira
BASE = bpy.data.filepath; md5 = lambda: hashlib.md5(open(BASE, 'rb').read()).hexdigest(); assert md5() == '5c1208c54dfe2f7e180f1fe8d1bbd63b', 'a base tem de ser o e1e14'; assert not os.path.exists(SAI) and 'experimental' in SAI
rig = bpy.data.objects['Kumo_Rig']; P = rig.pose.bones; ad = rig.animation_data; sc = bpy.context.scene; TAB, R = {}, {}
for t in ad.nla_tracks: t.mute = True
curvas = lambda a: a.layers[0].strips[0].channelbags[0].fcurves; cam = lambda n: f'pose.bones["{n}"].rotation_quaternion'
for a in ACOES:
    A = bpy.data.actions[a]; ad.action = None
    for b in P: b.matrix_basis.identity(); b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
    ad.action = A; ad.action_slot = A.slots[0]; i, f = map(int, A.frame_range); r3 = lambda n: np.array(P[n].matrix)[:3, :3]; D = {l: [] for l in 'LR'}; q = {n + l: [] for n in ('upper_arm.', 'forearm.') for l in 'LR'}
    for k in range(i, f + 1):
        sc.frame_set(k); c = r3('chest').T
        for l in 'LR': D[l].append(np.r_[c @ r3('upper_arm.' + l)[:, 1], c @ r3('forearm.' + l)[:, 1]])
        for n in q: q[n].append(P[n].rotation_quaternion[:])
    TAB[a] = {}; R[a] = {}
    for l in 'LR':
        rest = np.array((P['upper_arm.' + l].bone.matrix_local.inverted() @ P['forearm.' + l].bone.matrix_local).to_quaternion()); u = lambda v: np.array(v, float) / np.linalg.norm(v, axis=1, keepdims=True); qb, qa = u(q['upper_arm.' + l]), u(q['forearm.' + l]); L = next(c for c in P['forearm.' + l].constraints if c.type == 'LIMIT_ROTATION'); lim = np.degrees([[getattr(L, f'{m}_{e}') for m in ('min', 'max')] for e in 'xyz']); n1, n2, S, k = reto(qb, qa, rest, np.array(D[l]), a in VOLTA, lim, DESDE.get((a, l), 0)); pc = lambda v: round(float(np.degrees(np.abs(np.diff(v)).sum())))
        TAB[a]['upper_arm.' + l], TAB[a]['forearm.' + l] = n1, n2; R[a]['esquerdo' if l == 'L' else 'direito'] = {'poses paradas (quadros)': S, 'quadros em que o giro cedeu por causa do limite do cotovelo [quadro, quanto]': [[int(x), round(float(k[x]), 2)] for x in np.where(k > 0)[0]], 'giro do braço percorrido (graus) [antes, depois]': [pc(giro(qb)), pc(giro(n1))], 'giro do antebraço percorrido (graus) [antes, depois]': [pc(giro(qa)), pc(giro(n2))]}
# para o resto sair igual, a base é aberta de novo e só as curvas são escritas
bpy.ops.wm.open_mainfile(filepath=BASE); n_ = 0
for a, T in TAB.items():
    for n, q in T.items():
        q = q.copy(); F = [curvas(bpy.data.actions[a]).find(cam(n), index=j) for j in range(4)]; q0 = np.array([[k.co[1] for k in f.keyframe_points] for f in F]).T; assert q0.shape == q.shape and all(k.co[0] == F[0].keyframe_points[0].co[0] + i for f in F for i, k in enumerate(f.keyframe_points))
        if q[0] @ q0[0] < 0: q[0] *= -1
        for i in range(1, len(q)):
            if q[i] @ q[i - 1] < 0: q[i] *= -1
        for j, f in enumerate(F):
            for i, k in enumerate(f.keyframe_points): k.co[1] = q[i, j]
            f.update(); n_ += 1
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAI), copy=True, compress=True); assert md5() == '5c1208c54dfe2f7e180f1fe8d1bbd63b'
json.dump({'curvas mudadas': n_, 'ações': R}, open(REL, 'w'), indent=1, ensure_ascii=False); print('APLICAR_OK', n_, json.dumps(R, ensure_ascii=False))
