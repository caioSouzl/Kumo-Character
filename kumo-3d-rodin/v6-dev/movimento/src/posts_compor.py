"""Monta o post animado: fundo desenhado + quadros do Kumo (posts_loop.py) + efeitos 2D por cima.
Os efeitos trocam de desenho em 2s (a cada 2 quadros), como animação desenhada à mão.

  python3 posts_compor.py <pasta dos quadros> <pasta de saída>"""
import sys, os, json, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ENT, SAI = sys.argv[1], sys.argv[2]; os.makedirs(SAI, exist_ok=True)
W, H, N = 1080, 1350, 48
MAO = {int(k): v for k, v in json.load(open(os.path.join(ENT, 'mao.json'))).items()}
MARROM = (92, 58, 40, 255)          # mesmo tom do contorno do Kumo
CREME = (247, 238, 214, 255)
FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def fundo(f):
    """Céu em degradê, sol macio atrás da cabeça e folhas nos cantos (balançam em 2s)."""
    t = 2 * math.pi * (f - f % 2) / N
    img = Image.new('RGBA', (W, H))
    px = img.load()
    topo, base = (255, 222, 180), (178, 228, 205)
    for y in range(H):
        u = y / H; c = tuple(int(topo[i] * (1 - u) + base[i] * u) for i in range(3))
        for x in range(W): px[x, y] = c + (255,)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((230, 120, 950, 840), fill=200); m = m.filter(ImageFilter.GaussianBlur(40))
    sol = Image.new('RGBA', (W, H), (255, 246, 214, 255)); sol.putalpha(m)     # só o alfa é borrado: sem halo escuro
    img.alpha_composite(sol)
    fol = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fol)
    def folha(cx, cy, comp, larg, ang, cor):
        pts = []
        for k in range(21):
            s = k / 20; r = math.sin(math.pi * s) * larg
            pts.append((s * comp, r))
        pts += [(x, -y) for (x, y) in reversed(pts)]
        ca, sa = math.cos(ang), math.sin(ang)
        d.polygon([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], fill=cor, outline=MARROM, width=6)
    escuro, claro = (52, 128, 72, 255), (84, 160, 88, 255)
    for (cx, cy, comp, larg, ang, cor, fase) in [(-40, 1380, 520, 85, -1.05, escuro, 0), (60, 1400, 430, 70, -1.35, claro, 1.3),
                                                 (1120, 1380, 520, 85, -2.1, escuro, 2.1), (1030, 1400, 420, 70, -1.75, claro, 0.7),
                                                 (-30, 300, 330, 60, -0.35, claro, 0.4), (1110, 260, 330, 60, -2.8, escuro, 1.9)]:
        folha(cx, cy, comp, larg, ang + 0.04 * math.sin(t + fase), cor)
    img.alpha_composite(fol)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((300, 1215, 800, 1290), fill=70); m = m.filter(ImageFilter.GaussianBlur(14))
    sombra = Image.new('RGBA', (W, H), (40, 80, 50, 255)); sombra.putalpha(m); img.alpha_composite(sombra)
    return img


def estrela(d, cx, cy, r, cor):
    pts = []
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2; rr = r if k % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=cor, outline=MARROM, width=4)


def efeitos(f):
    """Linhas de aceno perto da mão, estrelinhas e o balão "Oi!"."""
    g = f - f % 2                       # em 2s
    cam = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    mx, my = MAO[g][0] * W, MAO[g][1] * H
    # linhas de aceno: 3 arcos do lado de fora da mão, que mudam de desenho a cada 2 quadros
    jit = random.Random(g // 2)
    for i, r in enumerate((70, 105, 140)):
        a0 = 150 + jit.uniform(-8, 8); a1 = 215 + jit.uniform(-8, 8)
        bb = (mx - r - 20, my - r, mx + r - 20, my + r)
        d.arc(bb, a0, a1, fill=MARROM, width=9 - i * 2)
    # estrelinhas que piscam em sequência
    for k, (ex, ey, fase) in enumerate([(0.13, 0.12, 0), (0.86, 0.18, 12), (0.80, 0.55, 24), (0.18, 0.62, 36)]):
        u = ((g - fase) % N) / N
        if u < 0.3:
            s = math.sin(math.pi * u / 0.3)
            estrela(d, ex * W, ey * H, 10 + 26 * s, (255, 250, 230, 255))
    # balão "Oi!": entra no quadro 4 com um pulinho e fica
    if g >= 4:
        u = min(1.0, (g - 4) / 8); esc = 1 + 0.25 * math.sin(math.pi * u) * (1 - u) if u < 1 else 1 + 0.02 * math.sin(2 * math.pi * g / 24)
        bw, bh = 250 * esc, 150 * esc; bx, by = 0.73 * W, 0.12 * H
        d.rounded_rectangle((bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2), radius=60 * esc, fill=CREME, outline=MARROM, width=8)
        d.polygon([(bx - 40 * esc, by + bh / 2 - 6), (bx - 85 * esc, by + bh / 2 + 55 * esc), (bx + 5 * esc, by + bh / 2 - 6)], fill=CREME, outline=MARROM, width=8)
        d.line([(bx - 37 * esc, by + bh / 2 - 4), (bx + 2 * esc, by + bh / 2 - 4)], fill=CREME, width=10)
        fonte = ImageFont.truetype(FONTE, int(78 * esc))
        d.text((bx, by), 'Oi!', font=fonte, fill=MARROM, anchor='mm')
    return cam


for f in range(N):
    img = fundo(f)
    k = Image.open(os.path.join(ENT, f'q_{f:03d}.png')).convert('RGBA')
    sh = Image.new('RGBA', (W, H), (60, 70, 50, 255)); sh.putalpha(k.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.18)))
    img.alpha_composite(sh.transform((W, H), Image.AFFINE, (1, 0, -16, 0, 1, -18)))
    img.alpha_composite(k)
    img.alpha_composite(efeitos(f))
    img.convert('RGB').save(os.path.join(SAI, f'p_{f:03d}.png'))
print('COMPOR ok', N)
