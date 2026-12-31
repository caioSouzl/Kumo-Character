"""Onde a torção acontece: corta cada braço e o tronco em fatias, do repouso, e mede o giro de uma fatia para a outra e quanto a seção encolhe (só leitura).
  python3 src/rigidez/fatias.py <m.npz> <c.npz> <saida.json>
  Braço: 0 = ombro, 1 = cotovelo, 2 = punho. Num braço com osso o giro se espalha pelo antebraço e o ombro não estrangula. Tronco: altura no repouso, em metros.
  participação: quanto a bacia e o peito andam e giram em cada ação, e em que quadro cada parte começa a se mexer."""
import sys, json; sys.dont_write_bytecode = True; sys.path[:0] = ['src/juntas_ombro', 'src/rigidez']; A = sys.argv[1:]; import numpy as np; from lbs import LBS
M, CO, OUT = A; L = LBS(M, CO); C = np.load(CO); co = C['co'].astype(float); W = C['W']; g = [str(x) for x in C['gnomes']]; fac = L.fac.astype(str); al = np.arange(len(co)); W = W / np.maximum(W.sum(1, keepdims=True), 1e-12); os_ = [str(x) for x in C['ossos']]; cab = dict(zip(os_, C['cab'])); pon = dict(zip(os_, C['pon'])); w = lambda *n: W[:, [g.index(x) for x in n if x in g]].sum(1); no = [str(x) for x in L.nomes]
def encaixe(a, b): a, b = a - a.mean(0), b - b.mean(0); U, _, V = np.linalg.svd(a.T @ b); return V.T @ np.diag([1, 1, np.sign(np.linalg.det(V.T @ U.T))]) @ U.T
def torce(R, e): q = np.array([1 + np.trace(R), R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); q /= np.linalg.norm(q); a = np.degrees(2 * np.arctan2(q[1:] @ e, q[0])); return (a + 180) % 360 - 180
un = lambda v: v / np.linalg.norm(v); area = lambda P: np.sqrt(max(np.linalg.det(np.cov((P - P.mean(0)) @ np.linalg.svd(P - P.mean(0), full_matrices=False)[2][:2].T, rowvar=False)), 0))
F = {}
for l, n in (('L', 'esquerdo'), ('R', 'direito')):
    a, b, c = cab['upper_arm.' + l], cab['forearm.' + l], cab['hand.' + l]; m = w(*[f'{x}.{l}' for x in ('shoulder', 'upper_arm', 'forearm', 'hand')]) > .5; u, v = b - a, c - b; tu = (co - a) @ u / (u @ u); tv = (co - b) @ v / (v @ v); t = np.where(tu < 1, tu, 1 + np.clip(tv, 0, 9)); perto = np.where(tu < 1, np.linalg.norm(co - a - np.outer(tu, u), axis=1), np.linalg.norm(co - b - np.outer(tv, v), axis=1)) < .13
    cortes = [-.15, .15, .4, .65, .9, 1.15, 1.4, 1.65, 1.9]; F['braço ' + n] = [(round((x + y) / 2, 2), np.where(m & perto & (t >= x) & (t < y))[0], un(u if (x + y) / 2 < 1 else v)) for x, y in zip(cortes, cortes[1:])]
tr = w('hips', 'spine', 'chest', 'corr_lombar', 'shoulder.L', 'shoulder.R') > .75; z = co[:, 2]; ct = np.arange(.42, 1.03, .1); F['tronco'] = [(round(x + .05, 2), np.where(tr & (z >= x) & (z < x + .1))[0], np.array([0, 0, 1.])) for x in ct[:-1]]
print({k: [len(i) for _, i, _ in v] for k, v in F.items()}); FORA = ('Cauda_', 'Boca_', 'Lingua_', 'Piscar', 'Pose_'); R = {'pontos por fatia': {k: [[p, len(i)] for p, i, _ in v] for k, v in F.items()}, 'acoes': {}}
CB = {b: np.r_[cab[b], 1] for b in ('hips', 'chest', 'head', 'hand.L', 'hand.R')}
for a in dict.fromkeys(fac):
    if a.startswith(FORA): continue
    J = np.where(fac == a)[0]; T = {k: [] for k in F}; S = {k: [] for k in F}
    for j in J:
        X = L.deform(W, j, al)
        for k, v in F.items(): Rr = [encaixe(co[i], X[i]) for _, i, _ in v]; T[k].append([torce(p.T @ q, (e1 + e2) / np.linalg.norm(e1 + e2)) for p, q, (_, _, e1), (_, _, e2) in zip(Rr, Rr[1:], v, v[1:])]); S[k].append([area(X[i]) / area(co[i]) for _, i, _ in v])
    r = {}
    for k, v in F.items(): t = np.array(T[k]); s = np.array(S[k]); q = np.abs(t).max(0); r[k] = {'maior giro entre fatias vizinhas (graus)': {f'{x[0]}→{y[0]}': round(float(b), 1) for x, y, b in zip(v, v[1:], q)}, 'menor seção (1 = repouso)': {str(x[0]): round(float(b), 2) for x, b in zip(v, s.min(0))}, 'giro total percorrido (graus)': round(float(np.abs(np.diff(t.sum(1))).sum()))}
    P = {b: np.array([(L.M[j, no.index(b)] @ h)[:3] for j in J]) for b, h in CB.items()}; anda = {b: round(1000 * float(np.linalg.norm(p - p[0], axis=1).max())) for b, p in P.items()}; r['anda no máximo (mm)'] = anda
    r['começa a se mexer no quadro'] = {b: (int(np.argmax(np.linalg.norm(p - p[0], axis=1) > .1 * anda[b] / 1000)) if anda[b] > 5 else None) for b, p in P.items()}; R['acoes'][a] = r
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
