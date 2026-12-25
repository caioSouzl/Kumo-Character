"""Volume das juntas, quadro a quadro (1 = repouso). python3 src/auditoria_corpo/volume.py <mat.npz> <conf.npz> <saida.npz> [metodo]
  Cada junta é um pedaço de tubo da pele em volta do pivô, cortado de través no repouso e fechado com tampas. 'bacia' = quadril com o alto das coxas
  e da cauda; 'peito e ombros' = tronco alto com o alto dos braços. Volume com sinal: pele virada do avesso desconta."""
import sys; sys.path.insert(0, 'src/juntas_ombro'); from corpo import *


class Juntas:
    def __init__(s, c):
        s.c = c; s.J = {}; ct = np.stack([np.bincount(c.fi, c.co[c.fl, i], c.nF) for i in range(3)], 1) / c.fn[:, None]; z = ct[:, 2]; p = lambda *n: np.isin(c.pf, [PARTES.index(x) for x in n])
        ax = lambda o: (ct - c.cab[o]) @ ((c.pon[o] - c.cab[o]) / np.linalg.norm(c.pon[o] - c.cab[o])); cp = lambda o: np.linalg.norm(c.pon[o] - c.cab[o]); R = {}
        for b, l in (('L', 'E'), ('R', 'D')):
            q = lambda a, pa, f, pb, ga, gb: (p(f'{pa}.{l}') & (ax(f'{a}.{b}') > cp(f'{a}.{b}') - ga)) | (p(f'{pb}.{l}') & (ax(f'{f}.{b}') < gb))
            R[f'cotovelo.{l}'] = q('upper_arm', 'braco', 'forearm', 'antebraco', .07, .07); R[f'punho.{l}'] = q('forearm', 'antebraco', 'hand', 'mao', .06, .03); R[f'joelho.{l}'] = q('thigh', 'coxa', 'shin', 'canela', .07, .07); R[f'tornozelo.{l}'] = q('shin', 'canela', 'foot', 'pe', .05, .10)
        R['bacia'] = (p('tronco') & (z < .60)) | (p('coxa.E') & (ax('thigh.L') < .10)) | (p('coxa.D') & (ax('thigh.R') < .10)) | (p('cauda') & (ax('tail_01') < .10) & (ct[:, 1] < .35))
        R['peito e ombros'] = (p('tronco') & (z > .82)) | (p('braco.E') & (ax('upper_arm.L') < .10)) | (p('braco.D') & (ax('upper_arm.R') < .10)); R['cintura'] = p('tronco') & (z > .55) & (z < .82); R['pescoço'] = p('pescoco')
        R['cauda base'] = p('cauda') & (ax('tail_01') < .16) & (ct[:, 1] < .36)
        for n, m in R.items():
            T = c.T[m[c.dono]]; ar = set(); [ar.update([(f[i], f[(i + 1) % 3])]) for f in T.tolist() for i in range(3)]; b = [(u, v) for (u, v) in ar if (v, u) not in ar]; pai = {}
            def f_(x):
                pai.setdefault(x, x)
                while pai[x] != x: x = pai[x]
                return x
            for u, v in b: pai[f_(u)] = f_(v)
            g = collections.defaultdict(list); [g[f_(u)].append((v, u)) for u, v in b]; s.J[n] = (T, [np.array(x) for x in g.values()], m)

    def volume(s, X, n):
        T, an, _ = s.J[n]; Y = X - X[T].mean((0, 1)); v = np.einsum('ij,ij->', Y[T[:, 0]], np.cross(Y[T[:, 1]], Y[T[:, 2]])) / 6
        for a in an: v += (np.cross(Y[a[:, 0]], Y[a[:, 1]]).sum(0) @ Y[a[:, 0]].mean(0)) / 6
        return v


if __name__ == '__main__':
    from lbs import LBS; from metodos import Metodos
    m, cf, out = sys.argv[1:4]; me = sys.argv[4] if len(sys.argv) > 4 else 'lbs'; c = Corpo(cf); L = LBS(m, cf); K = Metodos(c, L); cr = Corpo(cf.replace(cf.split('c_')[-1], 'G25.npz')); j = Juntas(cr); N = list(j.J); V0 = np.array([j.volume(c.co, n) for n in N]); V = np.zeros((len(L.fac), len(N)))
    for k in range(len(L.fac)): X = K.deformar(k, me); V[k] = [j.volume(X, n) for n in N]
    np.savez_compressed(out, juntas=np.array(N), V=V / V0, V0=V0); print('VOLUME_OK', {n: (round(v * 1e6), len(j.J[n][1])) for n, v in zip(N, V0)})
