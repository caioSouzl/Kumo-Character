"""As juntas combinadas: o limite muda quando a junta vizinha também dobra? E até onde cada junta puxa a pele da vizinha? (só leitura; não salva o .blend)
 1) blender -b <arq.blend> --python src/manual_animacao/combinadas.py -- <trabalho>          poses de 5 em 5 graus, sem IK, limites nem estabilizador (como amplitude.py)
 2) python3 src/manual_animacao/combinadas.py medir <c_versao.npz> <trabalho> k/n
 3) python3 src/manual_animacao/combinadas.py resumo <c_versao.npz> <trabalho> <saida.json>"""
import sys, json, math; import numpy as np
if '--' in sys.argv:
    import bpy; from mathutils import Matrix, Vector
    O = sys.argv[-1]; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; PB = rig.pose.bones; B = rig.data.bones; rig.animation_data.action = None; X, Y = Vector((1, 0, 0)), Vector((0, 1, 0)); T = []
    for p in PB:
        p.rotation_mode = 'QUATERNION'
        for k in p.constraints:
            if k.type in ('IK', 'LIMIT_ROTATION') or (k.type == 'COPY_ROTATION' and p.name in ('head', 'foot.L', 'foot.R')): k.mute = True
    for l, s, n in (('L', 1, 'E'), ('R', -1, 'D')):
        lado = lambda g: [(f'shoulder.{l}', -Y * s, .25 * g), (f'upper_arm.{l}', -Y * s, .75 * g)]; fr = lambda g: [(f'shoulder.{l}', -X, .15 * g), (f'upper_arm.{l}', -X, .85 * g)]
        T += [(f'joelho.{n}|coxa à frente {g}', [(f'shin.{l}', X)], [(f'thigh.{l}', -X, g)], 90) for g in (0, 30, 60, 80)] + [(f'coxa à frente.{n}|tronco à frente {g}', [(f'thigh.{l}', -X)], [('spine', X, g / 2), ('chest', X, g / 2)], 110) for g in (0, 15, 30)]
        T += [(f'cotovelo.{n}|{q}', [(f'forearm.{l}', -X)], fx, 105) for q, fx in (('braço caído', []), ('braço 45 para o lado', lado(45)), ('braço 90 para o lado', lado(90)), ('braço 45 à frente', fr(45)), ('braço 90 à frente', fr(90)))]
        T += [(f'puxa {q}.{n}', m, [], 60) for q, m in (('ombro', [(f'upper_arm.{l}', -Y * s)]), ('cotovelo', [(f'forearm.{l}', -X)]), ('quadril', [(f'thigh.{l}', -X)]), ('joelho', [(f'shin.{l}', X)]), ('tornozelo', [(f'foot.{l}', X)]))]
    nomes = [g.name for g in ob.vertex_groups if g.name in PB]; inv = {n: B[n].matrix_local.inverted() for n in nomes}; MS, FA, AN, SK = [], [], [], []; KB = me.shape_keys.key_blocks if me.shape_keys else None
    for nome, mv, fx, mx in T:
        for a in ([60] if nome.startswith('puxa') else range(0, mx + 1, 5)):
            for p in PB: p.matrix_basis = Matrix()
            for o, e, g in [(o, e, a) for o, e in mv] + fx: PB[o].rotation_quaternion = Matrix.Rotation(math.radians(g), 3, B[o].matrix_local.to_3x3().inverted() @ e).to_quaternion()
            bpy.context.view_layer.update(); MS.append(np.array([np.array(PB[n].matrix @ inv[n]) for n in nomes], np.float32)); FA.append(nome); AN.append(a); SK.append([k.value for k in KB] if KB else [1.])
    np.savez_compressed(f'{O}/m_comb.npz', nomes=np.array(nomes), M=np.stack(MS), fac=np.array(FA), ang=np.array(AN), skv=np.array(SK, np.float32), sk=np.array([[k.co[:] for k in kb.data] for kb in KB] if KB else [[v.co[:] for v in me.vertices]], np.float32), skrel=np.array([k.relative_key.name for k in KB] if KB else ['Basis']), sknome=np.array([k.name for k in KB] if KB else ['Basis'])); print('COMB_OK', len(MS)); sys.exit()
sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from volume import Juntas
cf, O = sys.argv[2:4]; c = Corpo(cf); L = LBS(f'{O}/m_comb.npz', cf); fac = L.fac.astype(str); ang = np.load(f'{O}/m_comb.npz')['ang']; todos = np.arange(c.nv); I = PARTES.index
if sys.argv[1] == 'medir':
    k, n = map(int, sys.argv[4].split('/')); J = Juntas(c); R = []
    for j in range(k, len(fac), n):
        X = L.deform(c.W, j, todos); _, f, q = c.medir(X); f[(c.pq == 0) & (c.pf[q] == 0)] = 0; t = fac[j].split('|')[0]; vn = t if t in J.J else None; R.append((j, J.volume(X, vn) / J.volume(c.co, vn) if vn else 1., f.max() * 1000))
    np.save(f'{O}/comb.{k}.npy', np.array(R)); print('OK', len(R)); sys.exit()
import glob; Z = np.concatenate([np.load(f) for f in glob.glob(f'{O}/comb.*.npy')]); Z = Z[Z[:, 0].argsort()]; R = {'sobre': 'livre_abaixo = primeiro teste (5 em 5 graus) com menos de 85% do volume ou mais de 15 mm para dentro; defeito_em = menos de 70% ou mais de 40 mm; null = não aconteceu até o fim do teste', 'limites': {}, 'puxa_a_vizinha_60_graus': {}}
for t in dict.fromkeys(fac):
    k = np.where(fac == t)[0]
    if t.startswith('puxa'):
        nome, l = t[5:].split('.'); s = {'E': 'L', 'D': 'R'}[l]; piv, viz = {'ombro': (f'upper_arm.{s}', 'tronco'), 'cotovelo': (f'forearm.{s}', f'braco.{l}'), 'quadril': (f'thigh.{s}', 'tronco'), 'joelho': (f'shin.{s}', f'coxa.{l}'), 'tornozelo': (f'foot.{s}', f'canela.{l}')}[nome]; X = L.deform(c.W, k[0], todos); d = np.linalg.norm(X - c.co, axis=1) * 1000; m = c.corpo & (c.pv == I(viz)); r = np.linalg.norm(c.co - c.cab[piv], axis=1) * 100; u = m & (d > 5)
        R['puxa_a_vizinha_60_graus'][t[5:]] = {'vizinha': viz, 'area_que_se_move_pct': round(100 * c.av[u].sum() / c.av[m].sum()), 'alcance_cm': round(float(r[u].max())) if u.any() else 0, 'maior_mm': round(float(d[m].max()))}; continue
    a, v, f = ang[k], Z[k, 1], Z[k, 2]; p = lambda q: int(a[q.argmax()]) if q.any() else None; R['limites'][t] = {'livre_abaixo': p((v < .85) | (f > 15)), 'defeito_em': p((v < .70) | (f > 40))}
json.dump(R, open(sys.argv[4], 'w'), ensure_ascii=False, indent=1)
for g in ('limites', 'puxa_a_vizinha_60_graus'): [print(k, x) for k, x in R[g].items()]
