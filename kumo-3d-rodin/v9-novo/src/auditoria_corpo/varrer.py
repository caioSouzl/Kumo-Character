"""Mede os 1546 quadros de uma versão. python3 src/auditoria_corpo/varrer.py <matrizes.npz> <conf.npz> <saida.npz> [parte/total] [pesos=<npz>] [metodo=lbs|dq|meio|corr|meio_corr]"""
import sys; sys.path.insert(0, 'src/juntas_ombro'); from metodos import *; from lbs import LBS
o = dict(x.split('=') for x in sys.argv if '=' in x); ar = [x for x in sys.argv[1:] if '=' not in x]; m, cf, out = ar[:3]; a, b = (int(x) for x in (ar[3] if len(ar) > 3 else '0/1').split('/'))
c = Corpo(cf); L = LBS(m, cf)
if 'pesos' in o: q = np.load(o['pesos']); c.W = q['W'].astype(float)[:, [[str(x) for x in q['gnomes']].index(g) for g in c.gn]]
K = Metodos(c, L); J = np.arange(len(L.fac))[a::b]; F = np.zeros((len(J), c.nq), np.float16); Q = np.full((len(J), c.nq), -1, np.int16)
for k, j in enumerate(J): _, f, q = c.medir(K.deformar(j, o.get('metodo', 'lbs'))); F[k] = f * 1000; Q[k] = q
np.savez_compressed(out, J=J, fundo_mm=F, face=Q); print('VARRER_OK', out, len(J))
