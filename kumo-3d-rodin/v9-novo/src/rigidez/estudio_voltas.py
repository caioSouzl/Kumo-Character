"""Compara os ossos do estúdio com os do Blender.   python3 src/rigidez/estudio_voltas.py <saida de estudio_voltas.js> <m.npz> <c.npz> <resumo.json>"""
import sys, json, numpy as np
J = json.load(open(sys.argv[1])); z = np.load(sys.argv[2]); C = np.load(sys.argv[3]); nb = [str(x) for x in z['nomes']]; fac = z['fac'].astype(str); M = z['M'].astype(float); cab = dict(zip([str(x) for x in C['ossos']], C['cab']))
Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); Qi = np.linalg.inv(Q); no = [x.replace('.', '') for x in nb]; par = [(i, no.index(o.replace('.', ''))) for i, o in enumerate(J['ossos']) if o.replace('.', '') in no]; assert len(par) == len(nb); R = {}
LOOP = ('Caminhar', 'Correr', 'Andar', 'Trotar', 'Parado', 'Conversar', 'Mexer', 'Sentado', 'No_Ar')
for a, d in J['clipes'].items():
    j0 = np.where(fac == a)[0]; p = 0.
    for k, v in enumerate(d['v']):
        if k * 4 >= len(j0) - 1: continue
        for i, b in par:
            A = Qi @ np.array(v[i]).reshape(4, 4).T @ Q; B = M[j0[k * 4], b]; h = np.r_[cab[nb[b]], 1]; p = max(p, 1000 * np.linalg.norm((A @ h - B @ h)[:3]), 100 * np.linalg.norm(A[:3, :3] - B[:3, :3]))
    R[a] = {'estúdio contra Blender, pior osso (mm)': round(p, 2), 'mudança depois de 20 voltas': round(d['volta'], 5) if any(x in a for x in LOOP) else 'não repete'}
json.dump(R, open(sys.argv[4], 'w'), ensure_ascii=False, indent=1); print('pior mm', max(x['estúdio contra Blender, pior osso (mm)'] for x in R.values()), 'pior volta', max(v for x in R.values() if not isinstance(v := x['mudança depois de 20 voltas'], str)), len(R))
