"""Contas da cor da emenda da mão esquerda (não abre nem grava .blend).
  python3 src/cor_emenda/pintura.py <pasta feita por aplicar.py ler> [alcance em mm]
  1. A mão esquerda usava os mesmos pixels da direita. Ela ganha uma cópia deles num lugar livre das três texturas: só anda, sem girar nem mudar de tamanho.
  2. Na emenda com o braço, a cor da cópia vira a do braço; a diferença some aos poucos pela pele (equação de difusão com fuga; `alcance` é a distância em que ela cai a 37%).
  Fora da cópia, nenhum pixel muda."""
import sys, json, io, numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as nd, sparse as sp; from scipy.sparse.linalg import splu; from scipy.signal import fftconvolve
D = sys.argv[1]; ALC = float(sys.argv[2] if len(sys.argv) > 2 else 20) / 1000; FOLGA = 8; z = np.load(D + '/malha.npz', allow_pickle=True); uv, lv, co = z['uv'].astype(float), z['lv'], z['co'].astype(float); F = [list(range(a, a + n)) for a, n in zip(z['ini'], z['tam'])]; idx = set(z['mao'].tolist())
IM = {n: Image.open(f'{D}/{n}.png') for n in ('texture_diffuse', 'texture_metallic-texture_roughness', 'texture_normal')}; N = IM['texture_diffuse'].size[0]; PX = {n: np.array(i) for n, i in IM.items()}; assert all(i.size == (N, N) and i.mode in ('RGB', 'RGBA') for i in IM.values()), [(i.size, i.mode) for i in IM.values()]
P2 = np.stack([uv[:, 0] * N - .5, (1 - uv[:, 1]) * N - .5], 1)                                # lugar do canto, em pixels (linha 0 em cima)
def risca(fs):
    im = Image.new('I', (N, N), 0); d = ImageDraw.Draw(im)
    for n in fs: d.polygon([tuple(P2[l]) for l in F[n]], fill=n + 1, outline=n + 1)
    return np.array(im)
esq = [n for n, f in enumerate(F) if any(lv[l] in idx for l in f)]; se = set(esq); resto = risca([n for n in range(len(F)) if n not in se])
def dona(n): x, y = np.clip(np.round(P2[F[n]].mean(0)).astype(int), 0, N - 1); return resto[y, x] - 1
mao = [n for n in esq if dona(n) >= 0 and co[lv[F[dona(n)][0]]][0] < -.2]; sm = set(mao); braco = [n for n in range(len(F)) if n not in sm]; usado = risca(braco) > 0; minha = risca(mao)
# ------------------------------------------------ 1. lugar livre
grande = lambda m, r: nd.distance_transform_edt(~m) <= r
lab, k = nd.label(grande(minha > 0, 2)); cheio = grande(usado, FOLGA); cheio[:FOLGA] = cheio[-FOLGA:] = True; cheio[:, :FOLGA] = cheio[:, -FOLGA:] = True; anda = {}
for i in sorted(range(1, k + 1), key=lambda i: -(lab == i).sum()):
    m = grande((lab == i) & (minha > 0), FOLGA); y, x = np.where(m); s = m[y.min():y.max() + 1, x.min():x.max() + 1]; c = fftconvolve(cheio.astype(np.float32), s[::-1, ::-1].astype(np.float32), 'valid'); oy, ox = np.where(c < .5); assert len(oy), 'não cabe'
    j = np.argmin(np.hypot(oy - y.min(), ox - x.min())); anda[i] = (int(ox[j] - x.min()), int(oy[j] - y.min())); q = np.zeros_like(cheio); q[oy[j]:oy[j] + s.shape[0], ox[j]:ox[j] + s.shape[1]] = s; cheio |= q
nova = PX['texture_diffuse'].astype(float)[:, :, :3]; velha = nova.copy(); mud = np.zeros((N, N), bool); de = np.zeros((N, N, 2), int); P3 = P2.copy(); ilha = {n: int(lab[tuple(np.clip(np.round(P2[F[n]].mean(0)).astype(int), 0, N - 1)[::-1])]) for n in mao}
for i, (dx, dy) in anda.items():
    m = grande((lab == i) & (minha > 0), FOLGA); y, x = np.where(m); mud[y + dy, x + dx] = True; de[y + dy, x + dx] = np.stack([y, x], 1)
    for n in mao:
        if ilha[n] == i: P3[F[n]] += (dx, dy)
y, x = np.where(mud); oy, ox = de[y, x].T
for n in PX: a = PX[n].copy(); a[y, x] = PX[n][oy, ox]; PX[n] = a
nova = PX['texture_diffuse'][:, :, :3].astype(float)
# ------------------------------------------------ 2. diferença de cor na emenda
def cor(T, u): u = np.atleast_2d(u); return np.stack([nd.map_coordinates(T[:, :, c], [u[:, 1], u[:, 0]], order=1, mode='nearest') for c in range(3)], 1)
A = {}
for n, f in enumerate(F):
    for a, b in zip(f, f[1:] + f[:1]): A.setdefault(tuple(sorted((int(lv[a]), int(lv[b])))), []).append((n, a, b))
def beira(T, P, n, a, b, v, t):                                                                  # cor na aresta, 1,5 pixel para dentro da face
    if lv[a] != v: a, b = b, a
    p = P[a] * (1 - t) + P[b] * t; d = P[F[n]].mean(0) - p; return cor(T, p + d / np.linalg.norm(d, axis=1)[:, None] * 1.5)
def saltos(T, P):
    t = np.linspace(.05, .95, 19)[:, None]; R = []
    for (a, b), l in A.items():
        if len(l) == 2 and (l[0][0] in sm) != (l[1][0] in sm): m, o = l if l[0][0] in sm else l[::-1]; d = np.abs(beira(T, P, *m, a, t) - beira(T, P, *o, a, t)).max(1); R.append((np.linalg.norm(co[a] - co[b]) * 1000, d.mean(), d.max()))
    R = np.array(R); return {'arestas': len(R), 'comprimento (mm)': round(R[:, 0].sum()), 'salto médio de cor (0 a 255)': round(np.average(R[:, 1], weights=R[:, 0]), 1), 'salto na pior aresta, média dela': round(R[:, 1].max(), 1), 'mm de emenda com salto acima de 10': round(R[R[:, 1] > 10, 0].sum())}
antes = saltos(velha, P2)
# malha fina da mão: cada triângulo vira G x G; os pontos dos lados têm nome próprio, para vizinhos usarem os mesmos
G_ = 20; nos, X, tri, cel = {}, [], [], []
def nome(v, a, b, c, t):                                                                         # ponto (a, b, c) / G_ do triângulo de cantos v
    q = sorted((int(i), n) for i, n in zip(v, (a, b, c)) if n); return tuple(q) if len(q) < 3 else (t, a, b)
def no(k, p):
    if k not in nos: nos[k] = len(X); X.append(p)
    return nos[k]
g = G_
for n in mao:
    f = F[n]
    for j in range(1, len(f) - 1):
        c = [f[0], f[j], f[j + 1]]; v = lv[c]; Q = co[v]; G = {(a, b): no(nome(v, g - a - b, a, b, (n, j)), Q[0] + (Q[1] - Q[0]) * a / g + (Q[2] - Q[0]) * b / g) for a in range(g + 1) for b in range(g + 1 - a)}; tri += [(G[a, b], G[a + 1, b], G[a, b + 1]) for a in range(g) for b in range(g - a)] + [(G[a + 1, b], G[a + 1, b + 1], G[a, b + 1]) for a in range(g) for b in range(g - a - 1)]; cel.append((P3[c], g, G))
X = np.array(X); T3 = np.array(tri); soma, peso = np.zeros((len(X), 3)), np.zeros(len(X))
for (a, b), l in A.items():
    if len(l) == 2 and (l[0][0] in sm) != (l[1][0] in sm):
        m, o = l if l[0][0] in sm else l[::-1]; k_ = np.arange(g + 1); q = [nos[tuple(sorted((v, int(n)) for v, n in ((a, g - i), (b, i)) if n))] for i in k_]; s = np.clip(k_ / g, .02, .98)[:, None]; dif = beira(velha, P2, *o, a, s) - beira(nova, P3, *m, a, s); np.add.at(soma, q, dif); np.add.at(peso, q, 1)
fixo = peso > 0; val = soma / np.maximum(peso, 1)[:, None]; K = sp.lil_matrix((len(X), len(X))); a, b, c = X[T3[:, 0]], X[T3[:, 1]], X[T3[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; I, J, V = [], [], []; M = np.zeros(len(X))
for i, j, k_ in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
    u, w = X[T3[:, i]] - X[T3[:, k_]], X[T3[:, j]] - X[T3[:, k_]]; ct = np.clip((u * w).sum(1) / (2 * ar + 1e-12) / 2, .02, 5); p, q = T3[:, i], T3[:, j]; I += [p, q, p, q]; J += [q, p, p, q]; V += [-ct, -ct, ct, ct]; np.add.at(M, p, ar / 3)
K = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(len(X),) * 2) + sp.diags(M / ALC ** 2); l, f = np.where(~fixo)[0], np.where(fixo)[0]; res = val.copy(); res[l] = splu(K[l][:, l].tocsc()).solve(-(K[l][:, f] @ val[f]))
# da pele para os pixels
soma2, cont = np.zeros((N, N, 3)), np.zeros((N, N))
for U, g, G in cel:
    B = np.stack([U[1] - U[0], U[2] - U[0]], 1); x0, y0 = np.floor(U.min(0)).astype(int); x1, y1 = np.ceil(U.max(0)).astype(int); gy, gx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; w = np.linalg.solve(B, np.stack([gx.ravel(), gy.ravel()], 0) - U[0][:, None]); e = .5 / np.sqrt(abs(np.linalg.det(B)) + 1e-9); q = (w[0] > -e) & (w[1] > -e) & (w.sum(0) < 1 + e)
    if not q.any(): continue
    s = np.clip(w[:, q], 0, 1); s /= np.maximum(s.sum(0), 1); s = s * g; i = np.minimum(np.floor(s + 1e-9).astype(int), g - 1); i[1] = np.minimum(i[1], g - 1 - i[0]).clip(0); r = s - i; Z = []
    for (a, b), (p, t) in zip(i.T, r.T):
        cima = p + t > 1 and a + b + 2 <= g; t3 = [(a + 1, b + 1, p + t - 1), (a + 1, b, 1 - t), (a, b + 1, 1 - p)] if cima else [(a, b, 1 - p - t), (a + 1, b, p), (a, b + 1, t)]; Z.append(sum(res[G[u, v]] * h for u, v, h in t3))
    yy, xx = gy.ravel()[q], gx.ravel()[q]; np.add.at(soma2, (yy, xx), np.array(Z)); np.add.at(cont, (yy, xx), 1)
tem = (cont > 0) & mud; corr = np.zeros((N, N, 3)); corr[tem] = soma2[tem] / cont[tem][:, None]; per = nd.distance_transform_edt(~tem, return_distances=False, return_indices=True); fora = mud & ~tem; corr[fora] = corr[per[0][fora], per[1][fora]]
nova[mud] = np.clip(nova[mud] + corr[mud], 0, 255); PX['texture_diffuse'][:, :, :3][mud] = np.round(nova[mud]).astype(np.uint8); depois = saltos(PX['texture_diffuse'][:, :, :3].astype(float), P3)
# ------------------------------------------------ saída
outros = grande(usado, 4)
for n, i in IM.items(): assert (np.array(i)[~mud] == PX[n][~mud]).all(); Image.fromarray(PX[n], i.mode).save(f'{D}/novo_{n}.png', compress_level=9)
assert not (mud & outros).any(); u2 = np.stack([(P3[:, 0] + .5) / N, 1 - (P3[:, 1] + .5) / N], 1); cantos = np.array(sorted(l for n in mao for l in F[n])); np.savez(D + '/novo_uv.npz', cantos=cantos, uv=u2[cantos].astype(np.float32))
R = {'alcance (mm)': ALC * 1000, 'faces da mão com pintura própria': len(mao), 'pedaços': k, 'andam (pixels) [direita, baixo]': [list(v) for v in anda.values()], 'pixels escritos (cópia e folga)': int(mud.sum()), 'pixels da cópia com mais de 8 de mudança de cor (de 255)': int((np.abs(corr).max(2)[tem] > 8).sum()), 'pixels da cópia': int(tem.sum()), 'emenda antes': antes, 'emenda depois': depois}
json.dump(R, open(D + '/pintura.json', 'w'), indent=1, ensure_ascii=False); print('PINTURA_OK', json.dumps(R, ensure_ascii=False))
