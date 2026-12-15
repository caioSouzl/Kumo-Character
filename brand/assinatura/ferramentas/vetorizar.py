"""Vetoriza os 10 ícones do Kumo a partir da prancha de referência.

Saída:
  icons.json  -> {id: {vb:[w,h], body:d, sil:d, sockets:[d,...]}}  (sockets = olhos, para piscar)
  svg/kumo-icone-NN.svg  -> versão estática (silhueta vazada, cor única)
"""
import json, sys, os
import cv2, numpy as np, potrace

SRC, OUT = sys.argv[1], sys.argv[2]
SCALE, PAD = 4, 10
BOXES = {1:(70,101,421,422),2:(476,104,769,436),3:(847,108,1174,435),
         4:(68,561,421,799),5:(532,565,743,793),6:(896,546,1128,816),
         7:(53,913,291,1151),8:(368,910,600,1157),9:(702,918,882,1143),
         10:(970,926,1193,1146)}
FECHAR = {4}  # ícones cujos olhos encostam no contorno: fecha as frestas antes de achar o interior

g = cv2.imread(SRC, 0)

def f(v): return f"{v:.1f}".rstrip('0').rstrip('.')

def trace(mask):
    bm = potrace.Bitmap(~mask.astype(bool))  # potracer traça os False
    plist = bm.trace(turdsize=8, alphamax=1.0, opticurve=True, opttolerance=0.2)
    out = []
    for c in plist:
        x, y = c.start_point.x, c.start_point.y
        out.append(f"M{f(x)} {f(y)}")
        for s in c.segments:
            ex, ey = s.end_point.x, s.end_point.y
            if s.is_corner:
                cx, cy = s.c.x, s.c.y
                out.append(f"L{f(cx)} {f(cy)}L{f(ex)} {f(ey)}")
            else:
                a, b, c2, d = s.c1.x, s.c1.y, s.c2.x, s.c2.y
                out.append(f"C{f(a)} {f(b)} {f(c2)} {f(d)} {f(ex)} {f(ey)}")
        out.append("Z")
    return "".join(out)

def fill_holes(m):
    h, w = m.shape
    ff = m.copy().astype(np.uint8) * 255
    canvas = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, canvas, (0, 0), 128)
    return (ff != 128)

os.makedirs(os.path.join(OUT, "svg"), exist_ok=True)
data = {}
for k, (x0, y0, x1, y1) in BOXES.items():
    crop = g[y0 - PAD:y1 + PAD, x0 - PAD:x1 + PAD]
    big = cv2.resize(crop, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_CUBIC)
    body = big < 128
    base = body
    if k in FECHAR:
        base = cv2.morphologyEx(body.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)).astype(bool)
    sil = fill_holes(base)
    h, w = body.shape
    item = {"vb": [w, h], "body": trace(body), "sil": trace(sil), "sockets": []}
    # Olhos: regiões claras dentro da silhueta com tamanho de olho (3% a 14% da área),
    # e que têm pupila solta dentro ou o recorte típico da pupila encostada (solidez < 0.65).
    holes = (sil & ~body).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(holes, 8)
    olhos = []
    for i in range(1, n):
        frac = st[i][4] / sil.sum()
        if not 0.03 < frac < 0.14:
            continue
        comp = (lab == i)
        if k in FECHAR:  # separa o olho das frestas finas (dedos) antes do contorno
            comp = cv2.morphologyEx(comp.astype(np.uint8), cv2.MORPH_OPEN, np.ones((25, 25), np.uint8)).astype(bool)
            cs = cv2.connectedComponentsWithStats(comp.astype(np.uint8), 8)
            comp = cs[1] == (1 + int(np.argmax(cs[2][1:, 4])))
        pts = cv2.findNonZero(comp.astype(np.uint8))
        hull = cv2.convexHull(pts)
        solidez = comp.sum() / cv2.contourArea(hull)
        tem_pupila = (fill_holes(comp) & ~comp).sum() > 0
        if solidez > 0.5 and (tem_pupila or solidez < 0.65):
            olhos.append((st[i][0], hull.reshape(-1, 2)))
    for _, hull in sorted(olhos, key=lambda o: o[0]):
        item["sockets"].append("M" + "L".join(f"{f(px)} {f(py)}" for px, py in hull) + "Z")
    data[k] = item
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
           f'<path fill="#000" fill-rule="evenodd" d="{item["body"]}"/></svg>\n')
    open(os.path.join(OUT, "svg", f"kumo-icone-{k:02d}.svg"), "w").write(svg)
    print(k, w, h, len(item["body"]), len(item["sockets"]))

json.dump(data, open(os.path.join(OUT, "icons.json"), "w"))
