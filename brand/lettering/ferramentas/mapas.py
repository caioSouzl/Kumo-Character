"""Gera os mapas que a cena 3D usa para pintar as letras.

cor-letras.png  cor de baixa frequência de cada letra, tirada da referência
                (sem os brilhos especulares, sem enfeites, sem o espiral do "o").
sdf-letras.png  distância assinada à borda, em px da referência:
                R = K e m, G = u e o, B = área creme do u.
                valor = (d + 32) / 128, ou seja -32 a +96 px.

Os dois saem em meia resolução (a cor é suave e a distância interpola bem).

Uso: python3 -I mapas.py <referencia.png> <letras.json> <pasta-saida>
"""
import sys, json, re
import cv2, numpy as np

REF, JS, OUT = sys.argv[1:4]
im = cv2.imread(REF)
H, W = im.shape[:2]
data = json.load(open(JS))
S = 2  # máscaras em 2x para a distância sair precisa


def parse(d):
    toks = re.findall(r'[MLCZ]|-?\d*\.?\d+', d)
    subs, cur, pos, cmd, i = [], None, (0.0, 0.0), None, 0
    while i < len(toks):
        t = toks[i]
        if t in 'MLCZ':
            cmd = t
            i += 1
            if t == 'Z':
                if cur:
                    subs.append(cur)
                cur = None
            continue
        if cmd == 'M':
            pos = (float(toks[i]), float(toks[i + 1]))
            i += 2
            cur, cmd = [pos], 'L'
        elif cmd == 'L':
            pos = (float(toks[i]), float(toks[i + 1]))
            i += 2
            cur.append(pos)
        elif cmd == 'C':
            x1, y1, x2, y2, x, y = map(float, toks[i:i + 6])
            i += 6
            x0, y0 = pos
            for k in range(1, 17):
                u = k / 16
                v = 1 - u
                cur.append((v ** 3 * x0 + 3 * v * v * u * x1 + 3 * v * u * u * x2 + u ** 3 * x,
                            v ** 3 * y0 + 3 * v * v * u * y1 + 3 * v * u * u * y2 + u ** 3 * y))
            pos = (x, y)
    if cur:
        subs.append(cur)
    return subs


def raster(d, sc=S):
    m = np.zeros((H * sc, W * sc), np.uint8)
    for sp in parse(d):
        tmp = np.zeros_like(m)
        pts = np.round(np.array(sp) * sc * 16).astype(np.int32)
        cv2.fillPoly(tmp, [pts], 1, cv2.LINE_8, 4)
        m ^= tmp
    return m


def signed(m):
    """distância assinada em px da referência (positiva dentro)."""
    din = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    dout = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    return (din - dout) / S


L = data['letras']
masks = {k: raster(v['path']) for k, v in L.items()}
inlay = raster(L['u']['inlay'])
sd = {k: signed(m) for k, m in masks.items()}
sd_inlay = signed(inlay)
ov = (masks['K'] & masks['u']).sum() / S / S, (masks['u'] & masks['m']).sum() / S / S
print('sobreposição K∩u, u∩m (px²):', ov)


def half(a):
    return cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA)


def enc(d):
    return np.clip((d + 32) / 128 * 255 + 0.5, 0, 255).astype(np.uint8)


R = np.maximum(sd['K'], sd['m'])
G = np.maximum(sd['u'], sd['o'])
B = sd_inlay
sdf = np.dstack([enc(half(B)), enc(half(G)), enc(half(R))])  # cv2 grava BGR
cv2.imwrite(f'{OUT}/sdf-letras.png', sdf, [cv2.IMWRITE_PNG_COMPRESSION, 9])

# ---------- cor de baixa frequência ----------
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
Hc, Sc, Vc = [hsv[..., i].astype(np.float32) for i in range(3)]
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)


def near(cx, cy, r):
    return (xs - cx) ** 2 + (ys - cy) ** 2 <= r * r


def seg_band(p, q, w):
    """faixa em volta do segmento p-q (para tirar a folha que cobre o m)."""
    px, py = p
    qx, qy = q
    dx, dy = qx - px, qy - py
    t = np.clip(((xs - px) * dx + (ys - py) * dy) / (dx * dx + dy * dy), 0, 1)
    return (xs - px - t * dx) ** 2 + (ys - py - t * dy) ** 2 <= w * w


verde = (Hc >= 30) & (Hc <= 95) & (Sc > 85) & (Vc < 250)  # sem o creme nem a transição cáqui
excl = (seg_band((1416, 520), (1336, 412), 46) | near(825, 572, 34) |
        seg_band((1398, 500), (1470, 545), 26))


def down(m):
    return cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)


img = im[..., ::-1].astype(np.float32) / 255.0  # RGB sRGB
campos = {}
for k in 'Kumo':
    dentro = down(sd[k] > 12) > 0.5  # longe da borda (a borda escura vem do shader)
    if k == 'u':
        dentro &= down(sd_inlay < -6) > 0.5  # só a parte verde do u
    valid = (dentro & verde & ~excl).astype(np.float32)
    acc = np.zeros((H, W, 3), np.float32)
    wsum = np.zeros((H, W), np.float32)
    for sig, wgt in [(16, 1.0), (60, 0.02)]:
        a = cv2.GaussianBlur(img * valid[..., None], (0, 0), sig)
        b = cv2.GaussianBlur(valid, (0, 0), sig)
        acc += a * wgt
        wsum += b * wgt
    campos[k] = acc / np.maximum(wsum, 1e-6)[..., None]
    print(k, 'pixels válidos', int(valid.sum()))

# cada pixel pega a cor da letra mais "dentro" (maior distância assinada)
stack = np.stack([cv2.resize(sd[k], (W, H), interpolation=cv2.INTER_AREA) for k in 'Kumo'])
lab = np.argmax(stack, axis=0)
cor = np.zeros((H, W, 3), np.float32)
for i, k in enumerate('Kumo'):
    cor[lab == i] = campos[k][lab == i]
cor8 = np.clip(half(cor) * 255 + 0.5, 0, 255).astype(np.uint8)
cv2.imwrite(f'{OUT}/cor-letras.png', cor8[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 9])

# prova: cor dentro das letras sobre fundo creme
uni = np.zeros((H, W), np.float32)
for k in 'Kumo':
    uni = np.maximum(uni, np.clip(cv2.resize(sd[k], (W, H)) + 0.5, 0, 1))
prova = img * (1 - uni[..., None]) + cor * uni[..., None]
cv2.imwrite(f'{OUT}/mapas-prova.png', np.clip(prova[..., ::-1] * 255, 0, 255).astype(np.uint8))
print('ok', cor8.shape, sdf.shape)
