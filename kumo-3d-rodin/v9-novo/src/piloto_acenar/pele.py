"""Deformação da pele do braço direito em cada proposta, comparada com a G25 e a corrigida. python3 src/piloto_acenar/pele.py <pasta pa> <A,B,...>
Aresta esticada: comprimento em relação ao repouso. Só arestas com algum vértice influenciado pelo braço direito e com mais de 2 mm."""
import sys, json; sys.path.insert(0, 'src/piloto_acenar'); from modelo import *
b = Braco(); c = b.c; f = [g for g in range(len(c.gn)) if g < len(c.gn) and (c.gn[g] in CAD + ('shoulder.R',) or c.gn[g].startswith(('dedo', 'polegar', 'meta')) and c.gn[g].endswith('.R'))]; S_ = c.W[:, f].sum(1) > .02; e = c.edges[S_[c.edges].any(1) & c.corpo[c.edges].all(1)]; r = np.linalg.norm(c.co[e[:, 0]] - c.co[e[:, 1]], axis=1); e, r = e[r > .002], r[r > .002]
reg = np.array(['mao' if p == I('mao.D') else 'antebraco' if p == I('antebraco.D') else 'braco' if p == I('braco.D') else 'ombro/tronco' for p in c.pv[e[:, 0]]])
def mede(n, L, M, js):
    q = []
    for i, j in enumerate(js):
        L.M[j] = M[i]; X = L.deform(c.W, j, np.arange(c.nv)); q.append(np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / r)
    q = np.array(q); print(f'{n:7s} max {q.max():.2f}  >1.5: {(q > 1.5).sum(1).mean():6.1f}  >2: {(q > 2).sum(1).mean():5.1f}  <0.5: {(q < .5).sum(1).mean():5.1f} |', {k: (round(float(q[:, reg == k].max()), 2), round(float((q[:, reg == k] > 1.5).sum(1).mean()), 1)) for k in dict.fromkeys(reg)})
for v in ('G25', 'g1'):
    L = LBS(f'{AC}/m_{v}.npz', f'{AC}/c_g1.npz'); js = np.where(L.fac == ACAO)[0][::4]; mede(v, L, L.M[js].copy(), js)
for n in sys.argv[2].split(','): x = json.load(open(f'{sys.argv[1]}/x_{n}.json')); M, _ = b.matrizes(x['antes'], x.get('depois', {})); mede(n, LBS(f'{AC}/m_g1.npz', f'{AC}/c_g1.npz'), M[::4], b.js[::4])
