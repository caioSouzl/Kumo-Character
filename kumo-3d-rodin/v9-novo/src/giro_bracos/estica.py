"""Arestas esticadas (>100%) e esmagadas (<40%) por ação. python3 src/giro_bracos/estica.py <pasta> <saida.json> versao ..."""
import sys, json; sys.path.insert(0, 'src/auditoria_corpo'); sys.path.insert(0, 'src/juntas_ombro'); from corpo import *; from lbs import LBS
D, OUT = sys.argv[1:3]; R = {}
for v in sys.argv[3:]:
    c = Corpo(f'{D}/c_{v}.npz'); L = LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz'); e = c.edges; l0 = np.linalg.norm(c.co[e[:, 0]] - c.co[e[:, 1]], axis=1); pt = c.pv[e[:, 0]]; al = np.arange(c.nv); T = {}; P = np.zeros(len(PARTES), int)
    for j in range(len(L.fac)):
        X = L.deform(c.W, j, al); r = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / l0; t = T.setdefault(str(L.fac[j]), [0, 0, 0.]); m = r > 2; t[0] += int(m.sum()); t[1] += int((r < .4).sum()); t[2] = max(t[2], round(float(r.max() - 1) * 100)); P += np.bincount(pt[m], minlength=len(P))
    R[v] = {'esticadas': sum(t[0] for t in T.values()), 'esmagadas': sum(t[1] for t in T.values()), 'por_acao': T, 'por_parte': {PARTES[i]: int(P[i]) for i in np.argsort(-P) if P[i]}}; print(v, R[v]['esticadas'], R[v]['esmagadas'], R[v]['por_parte'])
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
