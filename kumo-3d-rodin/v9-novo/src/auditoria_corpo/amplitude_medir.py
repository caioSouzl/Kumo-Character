"""Mede a prova de amplitude com cada forma de deformar. python3 src/auditoria_corpo/amplitude_medir.py <amp.npz> <conf.npz> <saida.npz> metodo"""
import sys; sys.path.insert(0, 'src/juntas_ombro'); from metodos import *; from lbs import LBS; from volume import Juntas
a, cf, out, m = sys.argv[1:5]; c = Corpo(cf); L = LBS(a, cf); K = Metodos(c, L); J = Juntas(c); N = list(J.J); V0 = np.array([J.volume(c.co, n) for n in N]); e = c.edges[c.corpo[c.edges[:, 0]]]; l0 = np.linalg.norm(c.co[e[:, 0]] - c.co[e[:, 1]], axis=1); k = l0 > .005; e, l0 = e[k], l0[k]
n = len(L.fac); F = np.zeros((n, c.nq), np.float16); Q = np.zeros((n, c.nq), np.int16); V = np.zeros((n, len(N))); E = np.zeros((n, 3))
for j in range(n):
    X = K.deformar(j, m); _, f, q = c.medir(X); F[j] = f * 1000; Q[j] = q; V[j] = [J.volume(X, x) for x in N]; r = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / l0; E[j] = ((r > 2).sum(), r.max(), (r < .4).sum())
np.savez_compressed(out, F=F, Q=Q, V=V / V0, juntas=np.array(N), E=E, fac=L.fac, ang=np.load(a)['ang']); print('AMP_OK', m, n)
