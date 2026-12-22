"""Quadril e base da cauda nas 43 animações: vazamentos de peso, os 15 vértices de thigh.L e a passagem para a cauda (só leitura).
    python3 src/pernas/quadril_cauda.py <mat.npz> <conf.npz> <pesos.npz> <saida.json>"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'juntas_ombro')); from lbs import LBS
a = sys.argv[1:]; L = LBS(a[0], a[1]); W = np.load(a[2])['W'].astype(float); co, gn = L.co, L.gn; g = lambda k: gn.index(k); fac = np.array([str(f) for f in L.fac]); x, y, z = co.T
ct = W[:, [i for i, n in enumerate(gn) if n.startswith('tail')]].sum(1); out = {}; mao = W[:, [i for i, n in enumerate(gn) if n.startswith(('hand', 'dedo', 'polegar', 'metacarpo', 'forearm'))]].sum(1) > .05
legD = (W[:, [g('thigh.R'), g('shin.R'), g('foot.R')]].sum(1) > .25) & (z < .75); legE = (W[:, [g('thigh.L'), g('shin.L'), g('foot.L')]].sum(1) > .25) & (z < .75) & (ct < .05)
TRAVA = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]   # os 15 dominados pela cauda com thigh.L > 0,05 (auditoria_deformacao.py)
V15 = np.where((ct > .05) & (W[:, g('thigh.L')] > .02))[0]; print('vértices com cauda e thigh.L', len(V15), '| travados', len(TRAVA), 'peso', W[TRAVA, g('thigh.L')].round(2))
out['cauda_com_thigh.L'] = {'vertices': V15.tolist(), 'pesos': W[V15, g('thigh.L')].round(3).tolist()}


def sem(osso, m):   # tira um osso dos vértices m e devolve o peso aos outros, só para medir quanto ele move
    V = W.copy(); V[m, g(osso)] = 0; return V


zona = {'spine na perna D': ('spine', legD & (W[:, g('spine')] > .02) & (z < .55)), 'spine na perna E': ('spine', legE & (W[:, g('spine')] > .02) & (z < .55)), 'spine na cauda': ('spine', (ct > .05) & (W[:, g('spine')] > .02)),
        'hips na perna D': ('hips', legD & (W[:, g('hips')] > .02) & (z < .36)), 'hips na perna E': ('hips', legE & (W[:, g('hips')] > .02) & (z < .36)), 'thigh.L na cauda': ('thigh.L', np.isin(np.arange(len(co)), V15)),
        'thigh.R na cauda': ('thigh.R', (ct > .05) & (W[:, g('thigh.R')] > .02))}
for k, (o, m) in zona.items():
    i = np.where(m)[0]
    if not len(i): print(k, 0); out[k] = {'vertices': 0}; continue
    V = sem(o, m); d = np.array([np.linalg.norm(L.deform(W, j, i) - L.deform(V, j, i), axis=1).max() for j in range(len(fac))]) * 1000; an = sorted(((round(float(d[fac == f].max()), 1), f, int(np.argmax(d[fac == f]))) for f in dict.fromkeys(fac)), reverse=True)[:5]
    print(f'{k:20s} {len(i):3d} vértices, peso até {W[i, g(o)].max():.2f}, z {z[i].min():.2f}-{z[i].max():.2f}; efeito máx (mm):', an); out[k] = {'vertices': len(i), 'peso_max': round(float(W[i, g(o)].max()), 3), 'efeito_mm': an}
E = L.edges; C0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1); ok = C0 >= .005; E = E[ok]; C0 = C0[ok]
R = {'base da cauda': (z[E] < .62).all(1) & (ct[E] > .05).any(1) & (y[E] < .36).all(1), 'cauda com thigh.L': np.isin(E, V15).any(1), 'quadril D': (legD & (z >= .32))[E].all(1), 'quadril E': (legE & (z >= .32))[E].all(1),
     'virilha e barriga': (z[E] > .33).all(1) & (z[E] < .62).all(1) & (~legD & ~legE & (ct < .05))[E].any(1) & (~mao)[E].all(1), 'os 15 travados': np.isin(E, TRAVA).any(1)}
S1 = np.zeros((len(fac), len(E)), bool); S3 = np.zeros(len(E)); MX = np.full(len(E), -1.)
for j in range(len(fac)):
    X = L.deform(W, j, np.arange(len(co))); l = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / C0 - 1; S1[j] = l > 1; S3 += l > .3; MX = np.maximum(MX, l)
top = lambda v: ' '.join(f'{gn[k]}:{W[v, k]:.2f}' for k in np.argsort(-W[v])[:4] if W[v, k] > .01)
for k, m in R.items():
    q = S1[:, m].sum(1); an = sorted(((int(q[fac == f].sum()), f, int(np.argmax(q[fac == f]))) for f in dict.fromkeys(fac)), reverse=True)[:6]; c = S1[:, m].sum(0); ii = np.where(m)[0][np.argsort(-c)[:4]]
    out[k + ' (arestas)'] = {'>30%': int(S3[m].sum()), '>100%': int(q.sum()), 'max_%': round(100 * float(MX[m].max())), 'piores': [t for t in an if t[0]]}; print(f"{k:20s} >30% {int(S3[m].sum())} >100% {q.sum()} máx {100 * MX[m].max():.0f}%", [t for t in an if t[0]])
    for e in ii:
        if S1[:, e].sum(): print('      ', E[e], int(S1[:, e].sum()), co[E[e][0]].round(2), top(E[e][0]), '|', top(E[e][1]))
json.dump(out, open(a[3], 'w'), indent=1, ensure_ascii=False)
