"""Contas da mão de cinco dedos integrada (só numpy; não abre nem grava .blend). Usado por integrar.py.
  Direita: tira a pele abaixo do corte do braço, põe a mão esquerda original espelhada, molda a borda dela na pele que estava ali e fecha o vão com triângulos."""
import sys, numpy as np; sys.path.insert(0, 'src/mao_montagem'); from mao5 import Kumo, alinha
CORTE_BRACO, CORTE_MAO, FIM_MOLDE = .14, .11, .0        # metros acima do pulso: onde o braço termina, onde a mão começa, onde a moldagem some
L_DEDO, NOVO = .075, 'dedo4'                            # dedo4 fica entre dedo2 e dedo3 (os nomes antigos não mudam, para as animações continuarem valendo)
liso = lambda x: (lambda y: y * y * (3 - 2 * y))(np.clip(x, 0, 1))
def borda(F):
    e = {(a, b) for f in F for a, b in zip(f, f[1:] + f[:1])}; o = {a: b for a, b in e if (b, a) not in e}; L = [next(iter(o))]
    while o[L[-1]] != L[0]: L.append(o[L[-1]])
    assert len(L) == len(o), 'a borda tem de ser uma volta só'; return L
def no_triangulo(p, T):
    """Ponto mais perto em cada triângulo (n,3,3) e as coordenadas dele no triângulo."""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; u, v, w = b - a, c - a, p - a; d = lambda x, y: (x * y).sum(1); uu, uv, vv, wu, wv = d(u, u), d(u, v), d(v, v), d(w, u), d(w, v); D = uu * vv - uv * uv + 1e-18; s, t = (vv * wu - uv * wv) / D, (uu * wv - uv * wu) / D; B = np.stack([1 - s - t, s, t], 1); livre = B.copy(); fora = (B < 0).any(1)
    for i, j in ((0, 1), (1, 2), (2, 0)):
        e = T[:, j] - T[:, i]; r = np.clip(d(p - T[:, i], e) / (d(e, e) + 1e-18), 0, 1); C = np.zeros_like(B); C[np.arange(len(T)), i] = 1 - r; C[np.arange(len(T)), j] = r
        q = np.linalg.norm((C[:, :, None] * T).sum(1) - p, axis=1); at = np.linalg.norm((B[:, :, None] * T).sum(1) - p, axis=1); m = fora & ((B < 0).any(1) | (q < at)); B[m] = C[m]
    return np.linalg.norm((B[:, :, None] * T).sum(1) - p, axis=1), B, livre
class Pele:
    """A pele antiga do braço direito: acha o ponto mais perto e lê dela posição, pesos e lugar na textura."""
    def __init__(s, co, F, idF, W, uvc, ilha):
        T = [(f[0], f[i], f[i + 1], n, 0, i, i + 1) for n in idF for f in [F[n]] for i in range(1, len(f) - 1)]; s.T = np.array([t[:3] for t in T]); s.f = np.array([t[3] for t in T]); s.X = co[s.T]; s.W = W[s.T]; s.U = np.array([[uvc[t[3]][k] for k in t[4:]] for t in T]); s.i = np.array([ilha[t[3]] for t in T])
    def perto(s, p):
        d, B, _ = no_triangulo(p, s.X); k = d.argmin(); return (B[k][:, None] * s.X[k]).sum(0), (B[k][:, None] * s.W[k]).sum(0), s.i[k]
    def uv(s, P):
        """Lugar na textura dos cantos P de uma face, todos na mesma ilha: a que fica mais perto do canto pior. Devolve também essa distância."""
        R = [no_triangulo(p, s.X)[:2] for p in P]; best = min(set(s.i.tolist()), key=lambda i: max(np.where(s.i == i, d, 9).min() for d, _ in R)); K = [np.where(s.i == best, d, 9).argmin() for d, _ in R]; return [(B[k][:, None] * s.U[k]).sum(0) for k, (_, B) in zip(K, R)], max(d[k] for k, (d, _) in zip(K, R))
def fecha(A, B, co):
    """Triângulos entre duas voltas de pontos (as duas no mesmo sentido em volta do braço). Menor soma de arestas."""
    n, m = len(A), len(B); a, best = co[A], None; b0 = co[B]
    for s in range(m):
        b = np.roll(b0, -s, 0); D = np.linalg.norm(a[np.r_[0:n, 0]][:, None] - b[np.r_[0:m, 0]][None], axis=2); C = np.full((n + 1, m + 1), 9e9); C[0, 0] = D[0, 0]; V = np.zeros((n + 1, m + 1), int)
        for i in range(n + 1):
            for j in range(m + 1):
                if i and C[i - 1, j] + D[i, j] < C[i, j]: C[i, j] = C[i - 1, j] + D[i, j]; V[i, j] = 1
                if j and C[i, j - 1] + D[i, j] < C[i, j]: C[i, j] = C[i, j - 1] + D[i, j]; V[i, j] = 2
        if best is None or C[n, m] < best[0]: best = (C[n, m], s, V)
    _, s, V = best; B = B[s:] + B[:s]; i, j, T = n, m, []
    while i or j:
        if V[i, j] == 1: T.append((A[i - 1], A[i % n], B[j % m])); i -= 1
        else: T.append((A[i % n], B[j % m], B[j - 1])); j -= 1
    return T
def ossos_do_dedo(m, j):
    """Mesma conta de src/esqueleto_v9o.py: reta que passa pelo meio do dedo j; devolve base, meio e ponta."""
    c = m.k.co[m.R]; P = [c[q].mean(0) for b in np.arange(.01, L_DEDO + .001, .005) for q in [(m.dono == j) & (np.abs(m.D[:, j] - b) < .006)] if q.sum() >= 3]; P = np.array(P); o = P.mean(0); u = np.linalg.svd(P - o)[2][0]; t = m.k.co[m.pontas[j]]; u = u if u @ (t - o) > 0 else -u; base = o + u * ((P - o) @ u).min(); ponta = o + u * ((t - o) @ u - .008); return base, (base + ponta) / 2, ponta
def pesos_do_dedo(m, W, gn, js):
    """Refaz só os dedos do meio (js = {dedo: nome}): cada ponto deles segue o próprio dedo, com a passagem para a mão de sempre."""
    W = W.copy(); g = {n: i for i, n in enumerate(gn)}; dedos = [g[f'{n}_{s}.{m.l}'] for n in ('dedo1', 'dedo2', 'dedo3', NOVO) for s in (1, 2)]
    for r, own, D in zip(m.R, m.dono, m.D):
        if own not in js or D[own] > .11: continue
        d = D[own]; soma = W[r, dedos].sum() + W[r, g['hand.' + m.l]]; f1 = float(liso((L_DEDO + .012 - d) / .03)); f2 = float(liso((L_DEDO * .5 + .01 - d) / .02)); W[r, dedos] = 0; W[r, g['hand.' + m.l]] = soma * (1 - f1); W[r, g[f'{js[own]}_1.{m.l}']] = soma * f1 * (1 - f2); W[r, g[f'{js[own]}_2.{m.l}']] = soma * f1 * f2
    return W
def quatro(w):
    i = np.argsort(-w); w = w.copy(); w[i[4:]] = 0; w[w < .004] = 0; return w / w.sum()
def raio(o, d, X):
    """Onde o raio que sai de o na direção d cruza a pele X (n,3,3); o cruzamento mais longe até 14 cm."""
    a, u, v = X[:, 0], X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; p = np.cross(d, v); det = (u * p).sum(1); det = np.where(np.abs(det) < 1e-14, 1e-14, det); s = o - a; b = (s * p).sum(1) / det; q = np.cross(s, u); c = (q @ d) / det; t = (v * q).sum(1) / det; ok = (b >= -1e-6) & (c >= -1e-6) & (b + c <= 1 + 1e-6) & (t > .005) & (t < .14); return o + d * t[ok].max() if ok.any() else None
def espalha(viz, fixo, val):
    """Leva o deslocamento dos pontos fixos aos outros do jeito mais liso (menor curvatura)."""
    n = len(viz); L = np.zeros((n, n))
    for i, z in enumerate(viz): L[i, i] = 1; L[i, z] = -1 / len(z)
    M = L.T @ L; f = np.where(fixo)[0]; l = np.where(~fixo)[0]; out = val.copy(); out[l] = np.linalg.solve(M[np.ix_(l, l)], -M[np.ix_(l, f)] @ val[f]); return out
def corte_minimo(n, ar, ca, cb):
    """Divide n faces em duas texturas (True = a do braço). ar = {(i, j): custo da emenda}; ca/cb = custo de cada face numa e noutra."""
    S, T = n, n + 1; G = [{} for _ in range(n + 2)]
    def liga(a, b, c, d): G[a][b] = G[a].get(b, 0) + c; G[b][a] = G[b].get(a, 0) + d
    for (i, j), c in ar.items(): liga(i, j, c, c)
    for i in range(n): liga(S, i, cb[i], 0); liga(i, T, ca[i], 0)
    while True:
        pai = {S: S}; f = [S]
        for x in f:
            if x == T: break
            for y, c in G[x].items():
                if c > 1e-9 and y not in pai: pai[y] = x; f.append(y)
        if T not in pai: return [i in pai for i in range(n)]
        c, y = 9e9, T
        while y != S: c = min(c, G[pai[y]][y]); y = pai[y]
        y = T
        while y != S: G[pai[y]][y] -= c; G[y][pai[y]] += c; y = pai[y]
def direita(k5, k3, W5, uvc, ilha, cor, de='L', para='R'):
    """Devolve a pele nova do lado `para` (o direito, se nada for dito), feita com a mão do lado `de`. k5 = Kumo com a mão esquerda original, k3 = Kumo de hoje, W5 = pesos com a mão esquerda já refeita, cor(uv) = cor da textura."""
    gn = k5.gn; A, b, _ = alinha(k5.mao(de), k3.mao(para)); e, d = k5.mao(de, CORTE_MAO), k3.mao(para, CORTE_BRACO); largo = k3.mao(para, .2); pele = Pele(k3.co, k3.F, largo.idF, W5, uvc, ilha)
    sai = set(d.idF); dentro = set(d.R); fs = [f for n, f in enumerate(k3.F) if n in sai]; bA = borda(fs); solta = sorted(dentro - set(bA))      # a borda fica: é do braço
    X = k5.co[e.R] @ A.T + b; h, ax = k3.cab('hand.' + para), k3.eixo('forearm.' + para); t = (X - h) @ ax; bB = borda(e.F); n = len(X)
    # moldagem: a borda da mão vai para a pele antiga do braço, na mesma direção em volta do osso; o resto acompanha liso até o pulso
    cb = k3.co[largo.R]; tb = (cb - h) @ ax; braco = largo.D[:, 0] > .09; meio = lambda P, T, q, x: P[q & (np.abs(T - x) < .025)].mean(0); val = np.zeros((n, 3)); fixo = (t > FIM_MOLDE) | ((e.dono == 0) & (e.D[:, 0] < .10)); w = 1 - liso((t + .10) / (.10 + FIM_MOLDE)); w[fixo] = 0
    for i in bB:
        c0, c1 = meio(X, t, e.D[:, 0] > .09, max(t[i], -.09)), meio(cb, tb, braco, t[i]); r = X[i] - c0; r -= ax * (r @ ax); c1 = c1 + ax * (t[i] - (c1 - h) @ ax); q = raio(c1, r / np.linalg.norm(r), pele.X); assert q is not None; val[i] = q - X[i]; fixo[i] = True; w[i] = 1
    viz = [set() for _ in range(n)]
    for f in e.F:
        for x, y in zip(f, f[1:] + f[:1]): viz[x].add(y); viz[y].add(x)
    val = espalha([list(z) for z in viz], fixo, val); Y = X + val; anda = np.linalg.norm(val, axis=1)
    par = lambda n: n[:-1] + {'L': 'R', 'R': 'L'}[n[-1]] if n[-2:] in ('.L', '.R') else n; troca = [gn.index(par(n)) if par(n) in gn else i for i, n in enumerate(gn)]; WN = np.zeros((n, len(gn))); WN[:, troca] = W5[e.R]
    for i in np.where(w > 0)[0]: WN[i] = (1 - w[i]) * WN[i] + w[i] * pele.perto(Y[i])[1]
    WN = np.array([quatro(x) for x in WN]); ini = len(k3.co); idx = solta[:n] + list(range(ini, ini + max(0, n - len(solta)))); resto = solta[n:]
    co = np.vstack([k3.co, np.zeros((max(0, n - len(solta)), 3))]); co[idx] = Y; T = fecha(bA, [idx[i] for i in bB[::-1]], co)
    # textura: perto do braço a pele nova usa a pintura que já estava ali; a troca para a pintura da mão passa por onde as cores mais combinam
    faces = [f[::-1] for f in e.F]; UM = [[uvc[m][k] for k in range(len(f))][::-1] for f, m in zip(e.F, e.idF)]; UB, longe = zip(*[pele.uv(Y[f]) for f in faces])
    lados = {}
    for m, f in enumerate(faces):
        for k in range(len(f)): lados.setdefault(tuple(sorted((f[k], f[(k + 1) % len(f)]))), []).append((m, k))
    ar = {}
    for (x, y), l in lados.items():
        if len(l) != 2: continue
        (i, ki), (j, kj) = l; dif = 0
        for z in (0, .25, .5, .75, 1):
            pt = lambda U, m, k: cor(U[m][k] * (1 - z) + U[m][(k + 1) % len(U[m])] * z) if faces[m][k] == x else cor(U[m][k] * z + U[m][(k + 1) % len(U[m])] * (1 - z)); dif += (np.linalg.norm(pt(UB, i, ki) - pt(UM, j, kj)) + np.linalg.norm(pt(UM, i, ki) - pt(UB, j, kj))) / 10
        ar[i, j] = float(np.linalg.norm(Y[x] - Y[y]) * (dif + .02) * 1000)
    INF = 1e6; tf = np.array([t[f].mean() for f in faces]); bs = set(bB); ca = [INF if tf[m] > .05 or longe[m] > .03 or longe[m] > .02 or (e.dono[f] == 0).all() and e.D[f, 0].mean() < .08 else 100 * max(0, longe[m] - .008) for m, f in enumerate(faces)]; cbb = [INF if any(v in bs for v in f) and ca[m] < INF else 0 for m, f in enumerate(faces)]
    usa = corte_minimo(len(faces), ar, ca, cbb); emenda = [c for (i, j), c in ar.items() if usa[i] != usa[j]]
    UV = [UB[m] if usa[m] else UM[m] for m in range(len(faces))]; UT = [pele.uv(co[list(tr)])[0] for tr in T]
    # se a mão nova tem menos pontos que a antiga, os que sobram dividem ao meio as arestas mais compridas: a forma não muda e nenhum índice do resto do corpo anda
    meios = []; P = [p for p in Y]
    for g in resto:
        lado = {}
        for m, f in enumerate(faces):
            for x, y in zip(f, f[1:] + f[:1]): lado.setdefault((min(x, y), max(x, y)), []).append(m)
        x, y = max((l for l, m in lado.items() if len(m) == 2), key=lambda l: np.linalg.norm(P[l[0]] - P[l[1]])); z = len(P); P.append((P[x] + P[y]) / 2); meios.append((x, y)); idx.append(g); co[g] = P[z]; WN = np.vstack([WN, quatro(WN[x] + WN[y])])
        for m in sorted(lado[x, y], reverse=True):
            f, u = faces[m], UV[m]; k = next(k for k in range(len(f)) if {f[k], f[(k + 1) % len(f)]} == {x, y}); k2 = (k + 1) % len(f); q = [z] + [f[(k2 + j) % len(f)] for j in range(len(f))]; v = [(u[k] + u[k2]) / 2] + [u[(k2 + j) % len(f)] for j in range(len(f))]; del faces[m], UV[m]
            for j in range(1, len(q) - 1): faces.append([z, q[j], q[j + 1]]); UV.append([v[0], v[j], v[j + 1]])
    return dict(meios=meios, co=co, idx=idx, W=WN, tira=sai, faces=[[idx[i] for i in f] for f in faces] + [list(x) for x in T], uv=UV + UT, vao=len(T), solta=len(solta), A=A, b=b, anda=anda, origem=e.R, bordaA=bA, bordaB=[idx[i] for i in bB], pintura=[int(sum(usa)), len(usa)])
