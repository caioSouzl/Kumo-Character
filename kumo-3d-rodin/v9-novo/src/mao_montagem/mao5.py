"""Contas da montagem da mão de cinco dedos (só numpy, não abre nem grava .blend). Usado por montar.py, medir.py e fotos.py.
  Mão = pele ligada ao punho, até ACIMA metros antebraço acima. Dedos contados pelas pontas: pontos mais longe do punho, andando pela pele."""
import numpy as np, heapq
ACIMA = .10; SUF = ('hand', 'dedo', 'polegar', 'metacarpo', 'forearm')
class Kumo:
    def __init__(s, co, faces, W, gn, ossos):
        s.co, s.F, s.W, s.gn, s.B = co, faces, W, list(gn), ossos; s.viz = [set() for _ in co]
        for f in faces:
            for a, b in zip(f, list(f[1:]) + [f[0]]): s.viz[a].add(b); s.viz[b].add(a)
    def cab(s, n): return s.B[n][:3, 3]
    def eixo(s, n): return s.B[n][:3, 1]
    def geo(s, src, R):
        d = {i: 0. for i in src}; q = [(0., i) for i in src]
        while q:
            x, i = heapq.heappop(q)
            if x > d[i]: continue
            for j in s.viz[i]:
                if j in R:
                    y = x + float(np.linalg.norm(s.co[i] - s.co[j]))
                    if y < d.get(j, 9): d[j] = y; heapq.heappush(q, (y, j))
        return d
    def mao(s, l, acima=ACIMA):
        G = [i for i, g in enumerate(s.gn) if g.endswith('.' + l) and g.startswith(SUF)]; w = s.W[:, G].sum(1); h = s.cab('hand.' + l); t = (s.co - h) @ s.eixo('forearm.' + l)
        ok = set(np.where((w > .5) & (t > -acima))[0].tolist()); sd = min(ok, key=lambda i: np.linalg.norm(s.co[i] - h)); R = {sd}; st = [sd]
        while st:
            for y in s.viz[st.pop()]:
                if y in ok and y not in R: R.add(y); st.append(y)
        return Mao(s, l, sorted(R), t)
class Mao:
    def __init__(m, k, l, R, t):
        m.k, m.l, m.R, m.t = k, l, R, t[R]; S = set(R); m.dw = k.geo([i for i in R if t[i] < 0], S)
        def an(i, n):
            A = {i}; B = {i}
            for _ in range(n): B = {y for x in B for y in k.viz[x] if y in S} - A; A |= B
            return A
        P = [i for i in S if m.dw[i] > .03 and all(m.dw[j] <= m.dw[i] for j in an(i, 3))]; pol = max(P, key=lambda i: k.co[i][2]); D = [i for i in P if i != pol]
        eixo = max(((k.co[a] - k.co[b], np.linalg.norm(k.co[a] - k.co[b])) for a in D for b in D), key=lambda x: x[1])[0]; ini = min(D, key=lambda i: np.linalg.norm(k.co[i] - k.co[pol])); s = 1 if (np.mean(k.co[D], 0) - k.co[ini]) @ eixo > 0 else -1
        m.pontas = [pol] + sorted(D, key=lambda i: s * (k.co[i] @ eixo)); pos = {r: i for i, r in enumerate(R)}; m.pos = pos
        G = [k.geo([p], S) for p in m.pontas]; m.D = np.array([[g.get(i, 9) for g in G] for i in R]); m.dono = m.D.argmin(1)
        m.F = [[pos[i] for i in f] for f in k.F if all(i in pos for i in f)]; m.idF = [n for n, f in enumerate(k.F) if all(i in pos for i in f)]
        w = k.cab('hand.' + l); c = k.co[m.pontas[1:]]; a = c.mean(0) - w; a /= np.linalg.norm(a); y = c[-1] - c[0]; y -= a * (y @ a); y /= np.linalg.norm(y); m.o, m.M = w, np.array([y, -a, np.cross(y, -a)])
        m.X = (k.co[R] - w) @ m.M.T
        if m.X[m.pos[pol], 2] < 0: m.M = m.M * np.array([[1], [1], [-1]]); m.X = m.X * [1, 1, -1]   # z do quadro = lado da palma (o do polegar)
    def abre(m, fica=.15, leque=7., polegar=35.):
        """Desdobra a mão inteira ao longo da linha do meio (sem amassar), abre um pouco os dedos em leque e afasta o polegar."""
        X = m.X.copy(); ld = m.D[:, 1:].min(1); dw = np.array([m.dw[r] for r in m.R]); tau = dw / (dw + ld); fixo = (m.t < 0) | ((m.dono == 0) & (m.D[:, 0] < .09)); mex = ~fixo
        e = np.linspace(0, 1, 9); C = [np.zeros(2)] + [X[mex & (tau >= a) & (tau <= b + 1e-9)][:, 1:].mean(0) for a, b in zip(e[:-1], e[1:])]; C = np.array(C); C[0] = X[np.abs(m.t) < .02][:, 1:].mean(0)
        C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; U = np.linspace(0, s[-1], 60); c = np.stack([np.interp(U, s, C[:, j]) for j in (0, 1)], 1); T = np.gradient(c, axis=0); f = np.unwrap(np.arctan2(T[:, 1], T[:, 0])); f = np.convolve(np.pad(f, 6, 'edge'), np.ones(13) / 13, 'valid'); a = m.M @ m.k.eixo('forearm.' + m.l); fa = np.arctan2(a[2], a[1]); fa += 2 * np.pi * np.round((f[0] - fa) / (2 * np.pi)); r = np.clip(U / U[-1] / .3, 0, 1); r = r * r * (3 - 2 * r); f2 = f * (1 - r) + r * (fa + (f - f[0]) * fica)
        d = U[1]; n = c[0] + np.r_[[[0, 0]], np.cumsum(np.stack([np.cos(f2), np.sin(f2)], 1)[:-1] * d, 0)]; Y = X.copy()
        for i in np.where(mex)[0]:
            q = X[i, 1:]; j = int(np.argmin(np.linalg.norm(c - q, axis=1) + .05 * np.abs(U / U[-1] - tau[i]))); g = f2[j] - f[j]; r = np.array([[np.cos(g), -np.sin(g)], [np.sin(g), np.cos(g)]]); Y[i, 1:] = n[j] + r @ (q - c[j])
        K = m.D.shape[1] - 1; w = np.exp(-(m.D[:, 1:] - ld[:, None]) / .008); w /= w.sum(1, keepdims=True); sm = np.clip((tau - .35) / .4, 0, 1); sm = sm * sm * (3 - 2 * sm); Z = Y.copy()
        for k in range(K):
            b = Y[mex & (m.dono == k + 1) & (tau > .4) & (tau < .6)]; b = b.mean(0) if len(b) else Y[mex].mean(0); g = np.radians(leque * (k - (K - 1) / 2)); r = np.array([[np.cos(g), -np.sin(g)], [np.sin(g), np.cos(g)]]); V = Y.copy(); V[:, :2] = b[:2] + (Y[:, :2] - b[:2]) @ r.T; Z += (V - Y) * (w[:, k] * sm * mex)[:, None]
        p = (m.dono == 0); g = np.radians(polegar); wp = np.clip((.09 - m.D[:, 0]) / .05, 0, 1) * p; wp = wp * wp * (3 - 2 * wp); b = X[p & (m.D[:, 0] > .07) & (m.D[:, 0] < .10)].mean(0)
        for i in np.where(wp > 0)[0]: h = -g * wp[i]; q = Z[i] - b; Z[i, 0] = b[0] + q[0] * np.cos(h) - q[1] * np.sin(h); Z[i, 1] = b[1] + q[0] * np.sin(h) + q[1] * np.cos(h)
        return Z
def alinha(e, d):
    """Espelha a mão e e a encaixa no pulso da mão d com giro e deslocamento, sem mudar o tamanho. Devolve (matriz 3x3, vetor) para x -> A x + b."""
    S = np.diag([-1., 1, 1])
    def marcas(m):
        c = m.k.co[m.R]; an = [c[(np.abs(m.t + h) < .02)].mean(0) for h in (0, .03, .06)]; return np.array(an + [c[m.pos[m.pontas[j]]] for j in (0, 1, -1)])
    P, Q = marcas(e) @ S, marcas(d); w = np.array([3, 3, 3, 1, 1, 1.]); w /= w.sum(); p, q = w @ P, w @ Q; U, _, Vt = np.linalg.svd(((P - p) * w[:, None]).T @ (Q - q)); R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    b = Q[0] - R @ P[0]; return R @ S, b, np.linalg.norm(P @ R.T + b - Q, axis=1) * 1000
