"""Desenho da dobra da virilha em corte, antes e depois (só leitura). ENTERRADO_SO=<enterrado.so> python3 src/virilha/corte.py <c_e1e9> <caminho e1e9> <caminho cópia> <saida.png>
  O corte é um plano em pé, no sentido da coxa direita, que passa pelo fundo da dobra (ponto 2219), na pose Agachado."""
import sys; sys.path[:0] = ['src/auditoria_corpo']; from corpo import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C, P1, P2, OUT = sys.argv[1:5]; c = Corpo(C); fig, ax = plt.subplots(1, 2, figsize=(9.2, 4.6), facecolor='#e2e7ef'); z = np.load(P1); nm = [str(x) for x in z['nomes']]; h, t = (z['cab'][-1][nm.index(x + '.R')] for x in ('thigh', 'shin')); n = np.cross(t - h, [0, 0, 1]); n /= np.linalg.norm(n); e = np.cross([0, 0, 1.], n); COR = {'coxa.D': ('#d1495b', 'coxa'), 'tronco': ('#2f6fb0', 'barriga e quadril')}; p = z['V'][-1][2219] + 1e-5 * n
for a, f, titulo in zip(ax, (P1, P2), ('Antes (oficial e1e9)', 'Depois (cópia)')):
    X = np.load(f)['V'][-1].astype(float); s = (X - p) @ n; visto = set()
    for ti, T in enumerate(c.T):
        u = s[T]; parte = PARTES[c.pf[c.dono[ti]]]
        if not u.min() < 0 < u.max() or np.linalg.norm(X[T].mean(0) - p) > .22 or parte not in COR: continue
        q = np.array([X[T[i]] + (X[T[j]] - X[T[i]]) * u[i] / (u[i] - u[j]) for i, j in ((0, 1), (1, 2), (2, 0)) if u[i] * u[j] < 0]); cor, nome = COR[parte]; a.plot((q - p) @ e * 1000, (q[:, 2] - p[2]) * 1000, color=cor, lw=2.6, solid_capstyle='round', label=None if nome in visto else nome); visto.add(nome)
    a.set(xlim=(-40, 130), ylim=(-45, 125), title=titulo, xlabel='mm (frente →)'); a.set_aspect('equal'); a.grid(alpha=.35); a.set_facecolor('#f6f8fb')
ax[0].legend(loc='upper left', fontsize=9); ax[0].set_ylabel('mm'); plt.tight_layout(); plt.savefig(OUT, dpi=130); print('CORTE_OK')
