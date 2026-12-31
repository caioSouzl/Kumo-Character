"""Tira a torção à toa do braço sem mudar por onde o cotovelo e o pulso passam (só conta, não grava nada).
  Cada osso do braço tem direção (para onde aponta) e giro em volta dele mesmo. A direção fica igual em todos os quadros.
  O giro passa a ir direto de uma pose parada à outra, no ritmo do próprio braço: começa, corre e para junto com ele.
  Quatérnios em (w, x, y, z), um por linha, como no Blender; o osso aponta para o seu próprio Y."""
import numpy as np
def mul(a, b):
    a, b = np.broadcast_arrays(np.atleast_2d(a), np.atleast_2d(b)); w, x, y, z = a.T; W, X, Y, Z = b.T
    return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], 1)
inv = lambda q: np.atleast_2d(q) * [1, -1, -1, -1]
ry = lambda a: np.stack([np.cos(a / 2), 0 * a, np.sin(a / 2), 0 * a], 1)
giro = lambda q: np.unwrap(2 * np.arctan2(q[:, 2], q[:, 0]), period=2 * np.pi)   # radianos em volta do próprio osso
ang = lambda q: 2 * np.degrees(np.arccos(np.clip(np.abs(q[:, 0]), 0, 1)))
def paradas(b, a, corte=.5, minimo=4):
    """trechos com 4 quadros ou mais em que nem o braço nem o antebraço giram mais de 0,5 grau por quadro; as pontas da ação contam sempre"""
    p = np.maximum(ang(mul(inv(b[:-1]), b[1:])), ang(mul(inv(a[:-1]), a[1:]))) < corte; n = len(p) + 1; S = []; i = 0
    while i < n:
        k = i
        while k < n - 1 and p[k]: k += 1
        if k - i + 1 >= minimo: S.append((i, k))
        i = k + 1
    if not S or S[0][0] > 0: S.insert(0, (0, 0))
    if S[-1][1] < n - 1: S.append((n - 1, n - 1))
    return S
def passa(q, lim):
    """quantos graus cada quadro passa do limite da junta (Limit Rotation, ordem ZYX, espaço local)"""
    w, x, y, z = q.T; m = lambda a: np.degrees(a); e = np.stack([m(np.arctan2(-2 * (y * z - x * w), 1 - 2 * (x * x + y * y))), m(np.arcsin(np.clip(2 * (x * z + y * w), -1, 1))), m(np.arctan2(-2 * (x * y - z * w), 1 - 2 * (y * y + z * z)))], 1)
    return np.maximum(lim[:, 0] - e, e - lim[:, 1]).max(1)
def reto(qb, qa, rest, dirs, volta=False, lim=None, desde=0):
    """qb, qa: giros locais do braço e do antebraço por quadro; rest: repouso do antebraço dentro do braço; dirs: (quadros, 6) direções dos dois ossos no peito
       volta: a ação termina com o braço na posição do começo; o giro também volta ao do começo
       lim: limites do antebraço (3x2, graus); onde o giro novo passaria deles, ele cede em direção ao antigo, só o preciso e aos poucos
       desde: quadro em que o primeiro giro pode começar (o braço passa pela barriga antes de girar)"""
    fb, fa = giro(qb), giro(qa); S = paradas(qb, qa); nb, na = fb.copy(), fa.copy(); anda = np.linalg.norm(np.diff(dirs, axis=0), axis=1)
    if volta:
        for f, x in ((fb, nb), (fa, na)): x[S[-1][0]:] = f[0]
    for (_, p), (f, _) in zip(S, S[1:]):
        i = p
        if p < desde < f - 2: i = desde
        if f - i < 2: continue
        v = np.convolve(np.pad(anda[i:f], 2), np.array([1, 4, 6, 4, 1]) / 16, 'same')[2:-2]; s = np.r_[0, np.cumsum(v)]; u = np.linspace(0, 1, f - i + 1); s = s / s[-1] if s[-1] > .02 else u
        s = .6 * s + .4 * u * u * (3 - 2 * u)
        for x in (nb, na): x[p:i + 1] = x[p]; x[i:f + 1] = x[p] + (x[f] - x[p]) * s
    def monta(k): d = (nb - fb) * (1 - k); h = mul(mul(mul(inv(rest), ry(-d)), rest), qa); return mul(qb, ry(d)), mul(h, ry(na - giro(h)))
    k = np.zeros(len(fb)); sino = np.array([.15, .5, .85, 1, .85, .5, .15])
    if lim is not None:
        for _ in range(60):
            ruim = np.where(passa(monta(k)[1], lim) > -.5)[0]
            if not len(ruim): break
            for r in ruim:
                for o, x in zip(range(-3, 4), sino):
                    if 0 <= r + o < len(k): k[r + o] = max(k[r + o], min(1, (k[r] + .02) * x))
        assert not len(ruim), ('limite', ruim)
    return *monta(k), S, k
