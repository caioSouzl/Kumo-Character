"""Braços, punhos, silhueta e pele de cada pose, com as réguas do agachar (só leitura).
  blender -b <oficial.blend> --python src/comemorar/medir_poses.py -- <pasta com malhas.npz e ossos.json (src/agachar/poses.py)> <saida.json>
  entra: até onde a mão e o braço (a partir de 10 cm do ombro) entram no corpo, em mm (src/agachar/animar/dentro.py). punho_passa: graus além do limite da junta.
  silhueta: parte da mão fora do contorno do resto do corpo, de frente e de três quartos (0 a 1). cotovelo: dobra, em graus. teto: ângulo do braço (ombro ao punho) acima da horizontal.
  estica: arestas acima de 2x o repouso, sem a boca e as pálpebras, que abrem e fecham de propósito."""
import bpy, sys, json, math, numpy as np; from mathutils import Vector, Quaternion; from mathutils.bvhtree import BVHTree
P, OUT = sys.argv[sys.argv.index('--') + 1:]; Z = np.load(f'{P}/malhas.npz'); O = json.load(open(f'{P}/ossos.json')); ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; gn = {g.index: g.name for g in ob.vertex_groups}; PB = rig.pose.bones; RB = rig.data.bones
W = [{gn[g.group]: g.weight for g in v.groups if gn[g.group] in PB and g.weight > 0} for v in me.vertices]; dono = [max(w, key=w.get) if w else '' for w in W]; pf = [p.vertices[:] for p in me.polygons]; MAO = ('hand', 'metacarpo', 'dedo', 'polegar'); BR = MAO + ('forearm', 'upper_arm', 'shoulder'); corpo = [f for f in pf if not any(dono[v].startswith(BR) for v in f)]
sys.path.insert(0, 'src/agachar/animar'); from dentro import aneis, fabrica; AN = aneis(corpo); REP = np.array([v.co[:] for v in me.vertices]); E = np.array([e.vertices[:] for e in me.edges]); L0 = np.linalg.norm(REP[E[:, 0]] - REP[E[:, 1]], axis=1); rosto = np.array([any(n.startswith(('jaw', 'palpebra', 'labio', 'lingua', 'corr_borda')) for n in w) for w in W]); val = (L0 > .005) & ~rosto[E[:, 0]] & ~rosto[E[:, 1]]
VIS = {'frente': (0, -1, 0), 'tresq': (-.62, -.78, .10)}; R = {}
def fora(x, m, d):   # raio na direção de quem olha e na contrária: se não cruza o resto do corpo, aparece no contorno
    d = Vector(d).normalized(); outros = [f for f in pf if not any(v in m for v in f)]; T = BVHTree.FromPolygons([Vector(v) for v in x], outros); return round(sum(T.ray_cast(Vector(x[i]) + d * 5, -d)[0] is None for i in m) / len(m), 2)
for k in Z.files:
    x = Z[k].astype(float); VT = [Vector(v) for v in x]; bv = BVHTree.FromPolygons(VT, corpo); dentro = fabrica(x, corpo, AN); L = np.linalg.norm(x[E[:, 0]] - x[E[:, 1]], axis=1) / np.maximum(L0, 1e-9); r = R[k] = {'arestas_acima_de_2x': int((L[val] > 2).sum()), 'pior': round(float(L[val].max()), 2)}
    for l, n in (('L', 'E'), ('R', 'D')):
        m = {i for i, d in enumerate(dono) if d.startswith(MAO) and d.endswith('.' + l)}; b = [i for i, d in enumerate(dono) if d == f'forearm.{l}' or (d == f'upper_arm.{l}' and (me.vertices[i].co - RB[d].head_local).length > .10)]; en = lambda I: round(max([bv.find_nearest(VT[i])[3] * 1000 for i in I if dentro(VT[i])], default=0), 1)
        c = next(c for c in PB[f'hand.{l}'].constraints if c.type == 'LIMIT_ROTATION'); q = O[k].get('_punho.' + l); e = [math.degrees(v) for v in Quaternion(q).to_euler(PB[f'hand.{l}'].rotation_mode if len(PB[f'hand.{l}'].rotation_mode) == 3 else 'XYZ')] if q else [0, 0, 0]
        r[n] = {'mao_entra_mm': en(m), 'braco_entra_mm': en(b), 'folga_mm': round(min(bv.find_nearest(VT[i])[3] for i in m) * 1000, 1), 'punho': [round(v) for v in e], 'punho_passa': round(max(max(a - math.degrees(getattr(c, 'max_' + t)), math.degrees(getattr(c, 'min_' + t)) - a, 0) for a, t in zip(e, 'xyz')), 1), 'silhueta': {v: fora(x, m, d) for v, d in VIS.items()}, **O[k].get('_braco.' + l, {})}
    print('POSE', k, json.dumps(r, ensure_ascii=False))
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print('MEDIR_POSES_OK', len(R))
