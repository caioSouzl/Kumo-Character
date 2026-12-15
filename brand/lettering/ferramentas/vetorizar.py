"""Reconstrói o lettering KUMO em vetor a partir da referência aprovada.

K: contorno traçado da referência (máscara verde, recorte por polígono, potrace).
u, m, o: geometria medida na referência (traço monolinear arredondado), rasterizada
em 4x e traçada com potrace para sair com curvas limpas. A ponta direita do "u"
segue a curva assimétrica da referência (não é um semicírculo).
O "o" vira um anel limpo, sem o espiral (pedido do Caio).

Uso: python3 -I vetorizar.py <referencia.png> <saida.json>
"""
import sys, json, math
import cv2, numpy as np, potrace

REF, OUT = sys.argv[1], sys.argv[2]
SC = 4  # resolução do traçado
im = cv2.imread(REF)
Hh, Ww = im.shape[:2]
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
Hc, Sc = hsv[..., 0].astype(int), hsv[..., 1].astype(int)
green = ((Hc >= 22) & (Hc <= 95) & (Sc > 70)).astype(np.uint8)

def f(v): return f"{v:.1f}".rstrip('0').rstrip('.')

def trace(mask, alphamax=1.0):
    bm = potrace.Bitmap(~mask.astype(bool))  # potracer traça os False
    plist = bm.trace(turdsize=200, alphamax=alphamax, opticurve=True, opttolerance=0.3)
    out = []
    for c in plist:
        out.append(f"M{f(c.start_point.x/SC)} {f(c.start_point.y/SC)}")
        for s in c.segments:
            ex, ey = s.end_point.x/SC, s.end_point.y/SC
            if s.is_corner:
                out.append(f"L{f(s.c.x/SC)} {f(s.c.y/SC)}L{f(ex)} {f(ey)}")
            else:
                out.append(f"C{f(s.c1.x/SC)} {f(s.c1.y/SC)} {f(s.c2.x/SC)} {f(s.c2.y/SC)} {f(ex)} {f(ey)}")
        out.append("Z")
    return "".join(out)

def suavizar(m, sigma=6.0, canto=35.0, zonas=()):
    """Alisa o contorno de uma máscara (grade 4x) ao longo do comprimento.

    Tira as ondulações que o traçado da imagem deixa (brilhos e circuitos da
    referência mexem no limiar do verde) sem arredondar os cantos: perto de um
    canto (ângulo > `canto` graus) o alisamento diminui até quase zero.
    `sigma` em pixels da referência. `zonas`: caixas (x0, y0, x1, y1, sigma) da
    referência onde o alisamento é maior (dobras que o recorte deixou).
    """
    s0 = sigma * SC
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = np.zeros(m.shape, np.uint8)
    for c in cs:
        p = c[:, 0, :].astype(np.float64)
        if len(p) < 64:
            continue
        pf = np.r_[p, p[:1]]
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pf, axis=0).T))]
        N = int(d[-1])
        t = np.arange(N, dtype=np.float64)
        q = np.c_[np.interp(t, d, pf[:, 0]), np.interp(t, d, pf[:, 1])]
        w = int(5 * SC)
        a, b = q - np.roll(q, w, 0), np.roll(q, -w, 0) - q
        cosang = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-9)
        eh_canto = np.degrees(np.arccos(np.clip(cosang, -1, 1))) > canto
        # distância (em passos ao longo da curva) até o canto mais próximo
        dist = np.full(N, 1e9)
        if eh_canto.any():
            for sentido in (1, -1):
                ultimo = -1e9
                ordem = range(2 * N) if sentido == 1 else range(2 * N - 1, -1, -1)
                for k in ordem:
                    i = k % N
                    if eh_canto[i]:
                        ultimo = k
                    dist[i] = min(dist[i], abs(k - ultimo))
        sig = s0 * np.clip(dist / (2.5 * s0), 0.06, 1.0)
        for (zx0, zy0, zx1, zy1, zs) in zonas:
            dentro = ((q[:, 0] >= zx0 * SC) & (q[:, 0] <= zx1 * SC) & (q[:, 1] >= zy0 * SC) & (q[:, 1] <= zy1 * SC)).astype(float)
            k = np.exp(-0.5 * (np.arange(-int(3 * zs * SC), int(3 * zs * SC) + 1) / (zs * SC)) ** 2)
            dentro = np.convolve(np.r_[dentro[-len(k):], dentro, dentro[:len(k)]], k / k.max(), 'same')[len(k):-len(k)]
            sig = np.maximum(sig, zs * SC * np.clip(dentro, 0, 1))
        R = int(3 * sig.max())
        off = np.arange(-R, R + 1)
        res = np.empty_like(q)
        for i in range(N):
            wg = np.exp(-0.5 * (off / max(sig[i], 0.5)) ** 2)
            j = (i + off) % N
            res[i] = (q[j] * wg[:, None]).sum(0) / wg.sum()
        cv2.fillPoly(out, [np.round(res * 16).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
    return out.astype(bool)

def abrir(m, r):
    """Abertura morfológica com disco de raio r (grade 4x): pontas convexas ficam com raio >= r."""
    din = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    er = (din > r).astype(np.uint8)
    return cv2.distanceTransform(1 - er, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) <= r

def fill_holes(m):
    ff = (m > 0).astype(np.uint8) * 255
    canvas = np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8)
    cv2.floodFill(ff, canvas, (0, 0), 128)
    return (ff != 128).astype(np.uint8)

def largest(m):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    if n <= 1: return m
    return (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)

# grade em coordenadas da referência (amostrada em 4x)
ys, xs = np.mgrid[0:Hh * SC, 0:Ww * SC].astype(np.float32)
X, Y = (xs + 0.5) / SC, (ys + 0.5) / SC

def disk(cx, cy, r): return (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
def ell(cx, cy, rx, ry): return ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1
def rect(x0, y0, x1, y1): return (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
def round_rect(x0, y0, x1, y1, r):
    m = rect(x0 + r, y0, x1 - r, y1) | rect(x0, y0 + r, x1, y1 - r)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        m |= disk(cx, cy, r)
    return m

# ---------- K: traçado da referência ----------
K_POLY = np.array([(266, 60), (830, 60), (830, 150), (690, 226), (688, 440), (760, 505),
                   (820, 532), (880, 540), (940, 545), (940, 575), (870, 605), (830, 625),
                   (640, 625), (597, 598), (585, 556), (557, 528), (545, 518), (470, 541),
                   (282, 541), (266, 515)], np.int32)
K_POLY[9:12] = [(940, 575), (880, 582), (850, 596)]
K_POLY = np.insert(K_POLY, 12, (815, 618), axis=0)
poly = np.zeros_like(green); cv2.fillPoly(poly, [K_POLY], 1)
k = green & poly
k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
k = fill_holes(k)
k = cv2.morphologyEx(k, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
k = largest(k)
kb = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 2.0)
# a borda de baixo da perna, onde a vinha encostava, ganha alisamento maior
K_cheio = suavizar(cv2.resize(kb, (Ww * SC, Hh * SC), interpolation=cv2.INTER_CUBIC) > 0.5,
                   zonas=[(505, 470, 650, 600, 14.0)])
# pontas do braço e da perna com raio mínimo de 12 px: o bisel do 3D recua 11 px
# para dentro, e uma ponta mais fina que isso cruza a si mesma e quebra a triangulação
K_cheio = abrir(K_cheio, 12 * SC)
K_arm_leg = K_cheio & (X >= 405)
# haste do K: geometria medida (borda esquerda reta, canto superior esquerdo largo)
KS = dict(x0=270, x1=416, y0=106, y1=539, ctl=(377, 213, 107), rtr=12, rbr=12, rbl=16)
# a borda direita da haste segue a da máscara acima do braço e abaixo da perna (sem degrau na junção)
_col = K_cheio[:, int(430 * SC)]
_vao = np.where(~_col[int(230 * SC):int(480 * SC)])[0] + int(230 * SC)
if len(_vao):
    _bordas = [np.where(K_cheio[r, int(300 * SC):int(440 * SC)])[0].max() + int(300 * SC) for r in _vao[::SC]]
    KS['x1'] = int(round((np.median(_bordas) + 0.5) / SC))
def k_stem():
    x0, x1, y0, y1 = KS['x0'], KS['x1'], KS['y0'], KS['y1']
    m = rect(x0, y0, x1, y1)
    cx, cy, r = KS['ctl']
    m &= ~((X < cx) & (Y < cy) & ~disk(cx, cy, r))
    for (cx, cy, r, sx, sy) in [(x1 - KS['rtr'], y0 + KS['rtr'], KS['rtr'], 1, -1),
                                (x1 - KS['rbr'], y1 - KS['rbr'], KS['rbr'], 1, 1),
                                (x0 + KS['rbl'], y1 - KS['rbl'], KS['rbl'], -1, 1)]:
        m &= ~(((X - cx) * sx > 0) & ((Y - cy) * sy > 0) & ~disk(cx, cy, r))
    return m
K = k_stem() | K_arm_leg

# ---------- u ----------
def bez(p0, p1, p2, p3, n=160):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def poligono(pts):
    m = np.zeros(X.shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(pts) * SC * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
    return m.astype(bool)

def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

# hastes de 118 px. A esquerda termina num semicírculo. A direita termina na ponta
# da referência, que não é simétrica: sobe devagar pela esquerda, fica reta no topo
# e desce num canto justo à direita (raio mínimo 19 px, acima do recuo do bisel).
# A tigela é meia elipse; do lado direito ela é um pouco mais cheia (expoente 2,12).
U = dict(xl=693, xr=1038, sw=118, top=228, cy=368.5, bot=526, n_dir=2.12)
# ponta direita: duas Béziers medidas no contorno da referência (erro médio 0,4 px)
U_PONTA = dict(yA=294.9, a=34.7, b=44.2, xT=1004.2, yT=226.9, c=26.1, d=21.2, yB=258.1)
uL0, uL1 = U['xl'], U['xl'] + U['sw']
uR0, uR1 = U['xr'] - U['sw'], U['xr']
ucx, ucy = (U['xl'] + U['xr']) / 2, U['cy']
ur_in = (uR0 - uL1) / 2
u_rx, u_ry = (U['xr'] - U['xl']) / 2, U['bot'] - ucy
P_ = U_PONTA
ponta = np.r_[bez((uR0, P_['yA']), (uR0, P_['yA'] - P_['a']), (P_['xT'] - P_['b'], P_['yT']), (P_['xT'], P_['yT'])),
              bez((P_['xT'], P_['yT']), (P_['xT'] + P_['c'], P_['yT']), (uR1, P_['yB'] - P_['d']), (uR1, P_['yB']))[1:]]
haste_dir = poligono(np.r_[[[uR0, ucy + 1]], ponta, [[uR1, ucy + 1]]])
haste_esq = rect(uL0, U['top'] + U['sw'] / 2, uL1, ucy + 1) | disk((uL0 + uL1) / 2, U['top'] + U['sw'] / 2, U['sw'] / 2)
n_exp = np.where(X >= ucx, U['n_dir'], 2.0).astype(np.float32)
tigela = (((np.abs(X - ucx) / u_rx) ** n_exp + (np.abs(Y - ucy) / u_ry) ** n_exp) <= 1) & (Y >= ucy) & ~disk(ucx, ucy, ur_in)
del n_exp
Umask = haste_esq | haste_dir | tigela

# creme: a face clara da haste direita e do fundo da tigela.
# Por dentro segue o filete do circuito, cujo raio em volta do centro da tigela foi
# medido ângulo a ângulo (0° = direita, 90° = baixo); na haste ele é a reta x = 937,5,
# e na ponta a faixa verde da parede sobe em curva até o topo.
# Por fora fica 4,5 px dentro do contorno (8 px no fundo da tigela).
# Embaixo à esquerda não há corte: a cena funde a cor do creme no verde até 162°.
U_CREME = dict(ang=[0, 15, 30, 45, 60, 75, 90, 105, 120, 130, 140, 150, 160, 170],
               r=[72, 73.5, 77, 81, 85.5, 91, 96.5, 103, 110, 115.5, 121.5, 127, 128.5, 129],
               x_haste=937.5, parede=dict(y0=298.0, p=29.9, q=28.1, xe=991.5, ye=230.2), fim=165)
UC = U_CREME
ang_u = np.degrees(np.arctan2(Y - ucy, X - ucx))
din_u = cv2.distanceTransform(Umask.astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE) / SC
recuo = np.where(Y < ucy, 4.5, 4.5 + 3.5 * suave(20, 90, ang_u))
pw = UC['parede']
parede = poligono(np.r_[[[UC['x_haste'], ucy + 1]],
                        bez((UC['x_haste'], pw['y0']), (UC['x_haste'], pw['y0'] - pw['p']), (pw['xe'] - pw['q'], pw['ye']), (pw['xe'], pw['ye'])),
                        [[pw['xe'], 200], [1100, 200], [1100, ucy + 1]]])
na_tigela = (np.hypot(X - ucx, Y - ucy) >= np.interp(ang_u, UC['ang'], UC['r'])) & (ang_u <= UC['fim'])
Ucream = Umask & (din_u >= recuo) & np.where(Y < ucy, parede, na_tigela)
del ang_u, din_u, recuo, parede, na_tigela

# ---------- m ----------
st = [(1033, 1127), (1217, 1312), (1405, 1507)]
mtop, mbot, rb = 218, 524, 26
R1, R2 = (st[1][1] - st[0][0]) / 2, (st[2][1] - st[1][0]) / 2
c1, c2 = (st[0][0] + st[1][1]) / 2, (st[1][0] + st[2][1]) / 2
r1, r2 = (st[1][0] - st[0][1]) / 2, (st[2][0] - st[1][1]) / 2
i1, i2 = (st[0][1] + st[1][0]) / 2, (st[1][1] + st[2][0]) / 2
cy1, cy2 = mtop + R1, mtop + R2
Mmask = np.zeros_like(X, bool)
for (a, b), cy in zip(st, [cy1, max(cy1, cy2) - 0, cy2]):
    Mmask |= round_rect(a, cy - 40, b, mbot, rb) & (Y >= cy - 40)
Mmask |= (disk(c1, cy1, R1) & ~disk(i1, cy1, r1) & (Y <= cy1))
Mmask |= (disk(c2, cy2, R2) & ~disk(i2, cy2, r2) & (Y <= cy2))
# limpa as contraformas (o retângulo das hastes não pode invadir)
Mmask &= ~(disk(i1, cy1, r1) | rect(st[0][1], cy1, st[1][0], mbot + 1))
Mmask &= ~(disk(i2, cy2, r2) | rect(st[1][1], cy2, st[2][0], mbot + 1))

# ---------- o (anel limpo, sem espiral) ----------
O = dict(cx=1710, cy=375.5, rx=192, ry=159.5, side=98, tb=90)
Omask = ell(O['cx'], O['cy'], O['rx'], O['ry']) & ~ell(O['cx'], O['cy'], O['rx'] - O['side'], O['ry'] - O['tb'])

letters = {
    "K": {"path": trace(K), "cor": "verde"},
    "u": {"path": trace(Umask), "cor": "verde", "inlay": trace(Ucream)},
    "m": {"path": trace(Mmask), "cor": "verde"},
    "o": {"path": trace(Omask), "cor": "verde"},
}
geo = {"K": KS, "U": dict(U, ponta=U_PONTA, creme=U_CREME), "m": {"stems": st, "top": mtop, "bot": mbot, "arcos": [[c1, cy1, R1, i1, r1], [c2, cy2, R2, i2, r2]]}, "O": O}
json.dump({"ref": [Ww, Hh], "letras": letters, "geo": geo}, open(OUT, "w"), indent=1)

# prova visual: contornos sobre a referência
proof = im.copy()
for nome, m in [("K", K), ("u", Umask), ("uc", Ucream), ("m", Mmask), ("o", Omask)]:
    small = cv2.resize(m.astype(np.uint8) * 255, (Ww, Hh), interpolation=cv2.INTER_AREA)
    cnts, _ = cv2.findContours((small > 127).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(proof, cnts, -1, (255, 0, 255) if nome != "uc" else (0, 140, 255), 2)
cv2.imwrite(OUT.replace('.json', '-prova.png'), proof)
print("ok", {k: len(v["path"]) for k, v in letters.items()})
