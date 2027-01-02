"""Monta as folhas do estudo dos pés mais abertos. ENTERRADO_SO=<enterrado.so> python3 src/agachar/folhas_abertura.py <c_versao.npz> <fotos do corpo> <fotos das pernas> <pasta de poses.py, com deforma.json e silhueta.json> <saida> [<pastas de poses.py do tornozelo, uma por pose>]
  Fotos de poses.py: corpo em 560x680 (frente, perfil e tresq na escala 2.3; toposem na escala 1.75); pernas em 560x430 (frente e tresq, escala 0.92, alvo 0.36). Tornozelo: medidas/tornozelo_poses.json, só de frente, em 1240x952, com a mesma escala e o mesmo alvo das pernas."""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial import ConvexHull; from PIL import Image, ImageDraw, ImageFont
CO, C, G, P, OUT = sys.argv[1:6]; L = lambda f: json.load(open(f'{P}/{f}.json')); M, D, SI = L('medidas'), L('deforma'), L('silhueta'); Z = np.load(f'{P}/malhas.npz'); c = Corpo(CO); F = lambda t, b=True: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", t)
FU, FA, TX, CZ, VD, AZ, LI = (226, 231, 239), (218, 224, 234), (28, 34, 46), (96, 106, 124), (22, 122, 66), (24, 92, 170), (150, 158, 172); NO = {'Em_pe': 'Em pé', 'Medio_A': 'Médio A', 'Pes_10': 'Pés +10%', 'Pes_20': 'Pés +20%', 'Pes_30': 'Pés +30%', 'Extra_45': 'Extra: +45%'}; N = list(NO); COR = {n: VD for n in N} | {'Em_pe': TX, 'Medio_A': TX, 'Extra_45': AZ}; cm = lambda x: f'{x / 10:.0f} cm'
SUB = {'Em_pe': ['referência', 'tracejado: altura em pé']} | {n: [f"baixa {cm(M[n]['cabeca_desce_mm'])}", f"tronco inclina {M[n]['tronco_inclina_graus']:.0f}°"] for n in N[1:]}; w, h, e = 560, 680, 70


def tracejada(d, a, b, cor, l=3, p=16):
    n = max(1, int(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 / p)); q = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for i in range(0, n, 2): d.line([q(i / n), q(min(1, (i + 1) / n))], fill=cor, width=l)


def rotulo(S, y, alt, r): tx = Image.new('RGBA', (alt, e), (0, 0, 0, 0)); ImageDraw.Draw(tx).text((alt / 2, e / 2), r, fill=TX, font=F(36), anchor='mm'); tx = tx.rotate(90, expand=True); S.paste(tx, (0, y), tx)
def base(t, altura): S = Image.new('RGB', (e + w * len(N), altura), FU); d = ImageDraw.Draw(S); [d.rectangle([e + i * w, 0, e + i * w + w, altura], fill=FA) for i in range(1, len(N), 2)]; [d.text((e + i * w + w / 2, 42), NO[n], fill=COR[n], font=F(54), anchor='mm') for i, n in enumerate(N)]; return S, d


def sobe(g):
    while g in c.ossos: yield g; g = c.pai[c.ossos.index(g)]


fora = c.W[:, [k for k, g in enumerate(c.gn) if 'chest' in sobe(g)]].sum(1) > .5   # o mesmo corte na cintura da foto
ar = collections.Counter(); [ar.update([tuple(sorted(x)) for x in zip(f, np.roll(f, -1))]) for f in c.F if not fora[f].any()]; viz = collections.defaultdict(list); [(viz[a].append(b), viz[b].append(a)) for (a, b), k in ar.items() if k == 1]; borda = [next(iter(viz))]
while len(borda) < len(viz):
    p = [x for x in viz[borda[-1]] if x not in borda]
    if not p: break
    borda.append(p[0])


def vistas():
    V = [('frente', 'Frente'), ('perfil', 'Perfil'), ('tresq', 'Três quartos')]; t = 176; S, d = base(t, t + h * 4 + 96); k = h / 2.3
    for i, n in enumerate(N): [d.text((e + i * w + w / 2, 96 + 42 * j), s, fill=CZ if i == 0 else COR[n], font=F(34, False), anchor='mm') for j, s in enumerate(SUB[n])]
    for j, (v, r) in enumerate(V):
        y0 = t + j * h; ch = y0 + h / 2 + 1.02 * k; al = y0 + h / 2 - (M['Em_pe']['topo_mm'] / 1000 - 1.02) * k; d.line([(e, ch), (S.width, ch)], fill=LI, width=3); tracejada(d, (e, al), (S.width, al), LI)
        for i, n in enumerate(N): im = Image.open(f'{C}/{n}_{v}.png').convert('RGBA'); S.paste(im, (e + i * w, y0), im)
        rotulo(S, y0, h, r)
    y0 = t + 3 * h; k = h / 1.75
    for i, n in enumerate(N):
        x0 = e + i * w; q = lambda p: (x0 + w / 2 + (p[0] + .08) * k, y0 + h / 2 - (p[1] - .22) * k); im = Image.open(f'{C}/{n}_toposem.png').convert('RGBA'); S.paste(im, (x0, y0), im); X = Z[n]; d.polygon([q(X[a]) for a in borda], fill=(238, 226, 176), outline=(150, 140, 100))
        ca = X[(c.pv == 0) & c.corpo][:, :2]; H = ca[ConvexHull(ca).vertices]; [tracejada(d, q(H[a]), q(H[(a + 1) % len(H)]), CZ, 3, 9) for a in range(len(H))]
        ap = [q((a / 1000, b / 1000)) for a, b in M[n]['apoio_contorno_mm']]; d.line(ap + ap[:1], fill=AZ, width=6, joint='curve'); a, b = q(np.array(M[n]['centro_do_peso'][:2]) / 1000); d.ellipse([a - 13, b - 13, a + 13, b + 13], fill=(196, 44, 44), outline='white', width=3); d.text((x0 + w / 2, y0 + h - 14), f"peso {min(M[n]['peso_folga_mm'].values()) / 10:.1f} cm dentro".replace('.', ','), fill=TX, font=F(33), anchor='mm')
    rotulo(S, y0, h, 'De cima'); d.text((S.width / 2, S.height - 42), 'De cima, cortado na cintura, com a frente dele para baixo. Azul: área dos pés. Bola: centro do peso. Tracejado: contorno da cabeça.', fill=CZ, font=F(34, False), anchor='mm'); S.save(f'{OUT}/1_quatro_vistas.jpg', quality=90); print(S.size)


def pernas():
    a, b, f = h, 430, 70; t = 90; S, d = base(t, t + a + 80 + (b + 14) * 2 + f + 130); fim = S.height - 200; k = a / 2.3; ch = t + a / 2 + 1.02 * k
    for i, n in enumerate(N):
        x0 = e + i * w; im = Image.open(f'{C}/{n}_frente.png').convert('RGBA'); S.paste(Image.new('RGB', im.size, (34, 40, 52)), (x0, t), im.getchannel('A')); pe = Z[n][np.isin(c.pv, [PARTES.index('pe.E'), PARTES.index('pe.D')]) & c.corpo][:, 0]; xa, xb = (x0 + w / 2 + (p + .07) * k for p in (pe.min(), pe.max())); y = ch + 20; d.line([(xa, y), (xb, y)], fill=COR[n], width=6); [d.line([(x, y - 12), (x, y + 12)], fill=COR[n], width=6) for x in (xa, xb)]; d.text((x0 + w / 2, y + 42), f"pés: {cm(SI[n]['base_mm'])}", fill=COR[n], font=F(36), anchor='mm')
        for j, v in enumerate(('frente', 'tresq')): im = Image.open(f'{G}/{n}_{v}.png').convert('RGBA'); S.paste(im, (x0, t + a + 80 + j * (b + 14)), im)
        q = [int(D[n]['volume_pct'][f'joelho.{l}']) for l in 'ED']; pe = max([v['mm'] for k2, v in D[n]['entra'].items() if 'mao' not in k2], default=0); em = n == 'Em_pe'
        for j, s in enumerate(('joelho esq. / dir.', 'pele que entra') if em else (f'{q[0]}% / {q[1]}%', f'{pe} mm')): d.text((x0 + w / 2, fim + 10 + 58 * j), s, fill=CZ if em else COR[n], font=F(36 if em else 42), anchor='mm')
    d.text((S.width / 2, S.height - 46), 'Joelho: volume que sobra (corte: 70%). Pele que entra: a dobra mais funda (corte: 40 mm). A sola fica no chão em todas.', fill=CZ, font=F(34, False), anchor='mm'); rotulo(S, t, a, 'Silhueta de frente'); rotulo(S, t + a + 80, b, 'Pernas, frente'); rotulo(S, t + a + 94 + b, b, 'Pernas, ¾'); S.save(f'{OUT}/2_silhueta_e_pernas.jpg', quality=90); print(S.size)



def tornozelo(P):   # de onde vem o corte de 30 graus: o pé direito de perto, com a canela cada vez mais deitada
    R = []
    for p in P:
        for n, m in json.load(open(f'{p}/medidas.json')).items(): R.append((m['pernas']['D']['canela_para_o_lado'], Image.open(f'{p}/{n}_frente.png').convert('RGBA').crop((0, 380, 520, 880))))
    R.sort(key=lambda r: r[0]); S = Image.new('RGB', (560 * len(R), 700), FU); d = ImageDraw.Draw(S)
    for i, (g, im) in enumerate(R):
        if i % 2: d.rectangle([560 * i, 0, 560 * i + 560, 700], fill=FA)
        S.paste(im, (560 * i + 20, 110), im); d.text((560 * i + 280, 60), f'{g:.0f}°', fill=VD if g <= 30 else (196, 44, 44), font=F(54), anchor='mm')
    d.text((S.width / 2, 654), 'Pé direito dele, de frente. O número é quanto a canela deita para o lado. Verde: dentro do corte de 30°.', fill=CZ, font=F(34, False), anchor='mm'); S.save(f'{OUT}/3_tornozelo.jpg', quality=90); print(S.size)


vistas(); pernas()
if sys.argv[6:]: tornozelo(sys.argv[6:])
