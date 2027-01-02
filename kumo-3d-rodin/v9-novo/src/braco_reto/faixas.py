"""Prepara os closes do braço com faixas coloridas (faixa reta = sem torção; em espiral = torcido), antes e depois.
  ENTERRADO_SO=<enterrado.so> python3 src/braco_reto/faixas.py <m antes.npz> <m depois.npz> <c.npz> <tarefas.npz>; depois src/auditoria_corpo/fotos.py desenha."""
import sys; sys.dont_write_bytecode = True; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS
MA, MB, CO, OUT = sys.argv[1:5]; c = Corpo(CO); LS = (('a', LBS(MA, CO)), ('b', LBS(MB, CO))); al = np.arange(c.nv); C = np.load(CO); os_ = [str(x) for x in C['ossos']]; cab = C['cab']
VER = {'O_Apontar': ('E', 25), 'O_Duvida': ('E', 49), 'O_Mostrar': ('D', 27), 'O_Pensando': ('E', 25)}; parte = lambda l: np.isin(c.pv, [i for i, q in enumerate(PARTES) if 'brac' in q and q.endswith(l)])
def faixas(l):
    i0, i1, i2 = [cab[os_.index(f'{b}.{dict(E="L", D="R")[l]}')] for b in ('upper_arm', 'forearm', 'hand')]; u = (i2 - i0) / np.linalg.norm(i2 - i0); e1 = np.cross(u, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); t = (c.co - i0) @ u; m = (i1 - i0) @ u
    eixo = np.where((t < m)[:, None], i0 + np.clip(t / m, 0, 1)[:, None] * (i1 - i0), i1 + np.clip((t - m) / ((i2 - i1) @ u), 0, 1)[:, None] * (i2 - i1)); p = c.co - eixo; s = np.floor((np.arctan2(p @ e2, p @ e1) + np.pi) / (np.pi / 2)).astype(int) % 4
    cor = np.full((c.nv, 3), .72); v = parte(l); cor[v] = np.array([(.9, .2, .15), (.95, .85, .3), (.2, .45, .85), (.3, .75, .4)])[s[v]]; return cor
X, CR, A, D, N = [], [], [], [], []
for a, (l, n) in VER.items():
    J = np.where(LS[0][1].fac.astype(str) == a)[0][:n]; cor = faixas(l); v = parte(l); alvo = np.mean([LS[0][1].deform(c.W, j, al)[v].mean(0) for j in J], 0)
    for k, j in enumerate(J):
        for lado, L in LS: X.append(L.deform(c.W, j, al).astype(np.float32)); CR.append(cor.astype(np.float32)); A.append(alvo); D.append((.8 if l == 'E' else -.8, -1, .1)); N.append(f'{lado}_{a}_{k:02d}')
n = len(N); np.savez(OUT, X=np.array(X), cor=np.array(CR), alvo=np.array(A, float), dir=np.array(D, float), escala=np.full(n, .95), nome=np.array(N), raio=np.zeros(n), flat=np.concatenate(c.F), nf=np.array([len(f) for f in c.F])); print('FAIXAS_OK', n)
