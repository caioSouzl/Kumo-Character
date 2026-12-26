"""As formas e os pesos novos criam tranco? Maior aceleração de um ponto do joelho e da canela, em mm por quadro², em cada ação (só leitura).
  python3 src/joelho/trancos.py <c_oficial> <m_oficial> <c_copia> <m_copia> <passo1.json> <saida.json>"""
import sys, json, numpy as np; sys.path.insert(0, 'src/juntas_ombro'); from lbs import LBS
A = sys.argv[1:]; ix = np.array(sorted(int(i) for i in json.load(open(A[4]))['pesos'])); X = []
for c, m in ((A[0], A[1]), (A[2], A[3])): L = LBS(m, c); W = np.load(c)['W']; X.append(np.stack([L.deform(W, j, ix) for j in range(len(L.fac))])); fac = L.fac
R = {}
for a in dict.fromkeys(fac):
    i = np.where(fac == a)[0]
    if len(i) > 2: R[str(a)] = [round(float(np.linalg.norm(x[i][2:] - 2 * x[i][1:-1] + x[i][:-2], axis=2).max() * 1000), 1) for x in X]
json.dump(R, open(A[5], 'w'), ensure_ascii=False, indent=1); print({a: v for a, v in R.items() if max(v) > 5}); print('TRANCOS_OK', len(R), 'pioram mais de 10%:', {a: v for a, v in R.items() if v[1] > v[0] * 1.1 + 1})
