"""Quanto o LUGAR do pivô pesa no joelho e no tornozelo: dobra só a junta, em pose de teste, com o pivô atual e com outros (simulação fora do Blender).
    python3 src/pernas/pivos.py <polys.npz> <conf.npz> <pesos.npz> <saida.json>
Mede só as arestas da perna: >30%, >100%, maior esticamento, encolhimento abaixo de -50%, dobras (>60 graus) e volume (malha inteira, em cm3)."""
import sys, json, collections
import numpy as np
a = sys.argv[1:]; Z = np.load(a[0]); C = np.load(a[1]); W = np.load(a[2])['W'].astype(float); gn = list(C['gnomes']); co = C['co'].astype(float); E = C['edges']; z = co[:, 2]
W = W / W.sum(1, keepdims=True); w = lambda *n: W[:, [gn.index(k) for k in n]].sum(1)
st = np.r_[0, np.cumsum(Z['n'])]; F = [Z['flat'][st[i]:st[i + 1]] for i in range(len(Z['n']))]
T, dono, ed = [], [], collections.defaultdict(list)
for q, f in enumerate(F):
    for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); dono.append(q)
    for u, v in zip(f, np.roll(f, -1)): ed[(min(u, v), max(u, v))].append(q)
T = np.array(T); dono = np.array(dono); K = np.array([e for e, q in ed.items() if len(q) == 2]); Q = np.array([q for q in ed.values() if len(q) == 2])


def ang(X):
    n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); N = np.stack([np.bincount(dono, n[:, i], len(F)) for i in range(3)], 1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); return np.degrees(np.arccos(np.clip((N[Q[:, 0]] * N[Q[:, 1]]).sum(1), -1, 1)))


vol = lambda X: 1e6 * abs(np.einsum('ij,ij->i', X[T[:, 0]], np.cross(X[T[:, 1]], X[T[:, 2]])).sum() / 6); A0 = ang(co); V0 = vol(co); C0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1); ok = C0 >= .005


def rot(g):   # em torno do eixo lateral do mundo; + leva para trás o que está abaixo do pivô
    t = np.radians(g); return np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])


out = {}
CASOS = {'joelho D': (('shin.R', 'foot.R'), {'atual': (-.281, -.008, .22), 'meio do caminho': (-.281, .03, .22), 'centro da perna': (-.281, .07, .22)}, (45, 90, 120)),
         'joelho E': (('shin.L', 'foot.L'), {'atual': (.07, -.017, .22), 'meio do caminho': (.058, .004, .22), 'centro da perna': (.045, .025, .22)}, (45, 90, 120)),
         'tornozelo D': (('foot.R',), {'atual': (-.314, -.01, .09), '4 cm mais alto': (-.314, -.01, .13), 'sob a canela': (-.314, .04, .09), 'sob a canela, mais alto': (-.31, .04, .13)}, (-60, -30, 30, 60)),
         'tornozelo E': (('foot.L',), {'atual': (.067, 0, .09), '4 cm mais alto': (.067, 0, .13)}, (-60, -30, 30, 60))}
for nome, (ossos, pv, gr) in CASOS.items():
    m = (w(*[o for o in ('thigh' + ossos[0][-2:], 'shin' + ossos[0][-2:], 'foot' + ossos[0][-2:])]) > .3) & (z < .45); me = m[E].all(1) & ok; mk = m[K].all(1); ww = w(*ossos)[:, None]
    for p, P in pv.items():
        for G in gr:
            X = co + ww * ((co - P) @ rot(G).T + P - co); l = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1)[me] / C0[me] - 1
            out[f'{nome}|{p}|{G}'] = r = {'>30%': int((l > .3).sum()), '>100%': int((l > 1).sum()), 'max_%': round(100 * float(l.max())), 'encolhe<-50%': int((l < -.5).sum()), 'dobras': int((ang(X) - A0 > 60)[mk].sum()), 'volume_cm3': round(vol(X) - V0)}
        print(f'{nome:12s} {p:24s}', ' || '.join(f"{G:4d}°: {r['>30%']:3d}/{r['>100%']:2d}/{r['max_%']:3d}% enc {r['encolhe<-50%']:3d} dob {r['dobras']:3d} vol {r['volume_cm3']:5d}" for G in gr for r in [out[f'{nome}|{p}|{G}']]))
json.dump(out, open(a[3], 'w'), indent=1, ensure_ascii=False)
