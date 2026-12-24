"""Peso e equilíbrio do Kumo (só leitura): centro de massa pelo volume da malha, por quadro, contra a área dos pés no chão.
python3 src/manual_animacao/peso.py <pasta npz> <versao> <saida.json> k/n   (npz de src/auditoria_corpo/extrair.py)
  volume = tetraedros da malha fechada (densidade igual no corpo todo: é o peso VISUAL). Apoio = casco convexo dos pontos do pé até 15 mm do chão.
  margem > 0: o centro cai dentro do apoio (mm até a borda); < 0: fora."""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from scipy.spatial import ConvexHull
D, v, out, kn = sys.argv[1:5]; k0, kn = map(int, kn.split('/')); c = Corpo(f'{D}/c_{v}.npz'); L = LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz'); T = c.T
def cm(X):
    a, b, d = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]; w = np.einsum('ij,ij->i', a, np.cross(b, d)) / 6; return (a + b + d) / 4, w
def margem(p, P):
    if len(P) < 3: return None
    try: h = ConvexHull(P)
    except Exception: return None
    return float(-(h.equations[:, :2] @ p + h.equations[:, 2]).max())
PE = np.isin(c.pv, [PARTES.index('pe.E'), PARTES.index('pe.D')]) & c.corpo; fac = L.fac.astype(str); R = {}
def medir(X):
    g, w = cm(X); m = (g * w[:, None]).sum(0) / w.sum(); P = X[PE]; P = P[P[:, 2] < .015][:, :2]; return m, margem(m[:2], P), len(P)
if k0 == 0:
    g, w = cm(c.co); m, mg, _ = medir(c.co); pt = c.pf[c.dono]; ref = m   # volume por parte com vértice de referência local: aproxima cortes abertos
    vol = {}
    for i, p in enumerate(PARTES):
        t = pt == i; X = c.co - c.co[np.unique(T[t])].mean(0); vol[p] = float((np.einsum('ij,ij->i', X[T[t][:, 0]], np.cross(X[T[t][:, 1]], X[T[t][:, 2]])) / 6).sum())
    R['repouso'] = {'centro': m.round(3).tolist(), 'altura_pct': round(100 * m[2] / c.co[c.corpo][:, 2].max()), 'margem_mm': round(mg * 1000), 'volume_pct': {p: round(100 * x / sum(vol.values()), 1) for p, x in vol.items()}}
for j in range(k0, len(fac), kn):
    X = L.deform(c.W, j, np.arange(c.nv)); m, mg, n = medir(X); R[str(j)] = [fac[j], *m.round(4).tolist(), None if mg is None else round(mg * 1000, 1)]
json.dump(R, open(f'{out}.{k0}', 'w'), ensure_ascii=False)
