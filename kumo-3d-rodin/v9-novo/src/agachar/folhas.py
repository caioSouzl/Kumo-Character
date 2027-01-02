"""Monta as duas folhas do estudo do agachar. python3 src/agachar/folhas.py <fotos do corpo> <fotos das pernas> <medidas.json> <deforma.json> <saida>
  Fotos de poses.py: corpo em 560x680, escala 2.3, alvo 1.02; pernas em 560x430, escala 0.74, alvo 0.31. A linha tracejada é o centro da cabeça e a altura dele em pé."""
import sys, json; from PIL import Image, ImageDraw, ImageFont
C, G, ME, DE, OUT = sys.argv[1:6]; M = json.load(open(ME)); D = json.load(open(DE)); F = lambda t, b=True: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", t)
FU, TX, CZ, VM, VD, LJ = (226, 231, 239), (28, 34, 46), (96, 106, 124), (196, 44, 44), (22, 122, 66), (196, 104, 8); cm = lambda x: f'{abs(x) / 10:.0f} cm'; NO = {'Em_pe': 'Em pé', 'Hoje': 'Hoje', 'Leve': 'Leve', 'Medio_A': 'Médio A', 'Medio_B': 'Médio B', 'Profundo': 'Profundo'}; COR = {'Em_pe': TX, 'Hoje': VM, 'Leve': VD, 'Medio_A': VD, 'Medio_B': LJ, 'Profundo': LJ}
m = lambda n, k: M[n][k]; jo = lambda n, l: D[n]['volume_pct'][f'joelho.{l}']; SUB = {'Em_pe': ['referência', 'bola: meio da cabeça', 'tracejado: posição em pé'], **{n: [f"baixa {cm(m(n, 'cabeca_desce_mm'))}", t, u] for n, t, u in (('Hoje', f"cabeça {cm(m('Hoje', 'cabeca_avanca_mm'))} à frente", ''), ('Leve', 'joelhos à frente', 'cabe no corpo de hoje'), ('Medio_A', 'quadril para trás', 'cabe no corpo de hoje'), ('Medio_B', 'joelhos à frente', 'só com a perna corrigida'), ('Profundo', 'joelhos à frente', 'só com a perna corrigida'))}}


def tracejada(d, a, b, cor, l=4, p=16):
    n = max(1, int(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 / p)); q = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for i in range(0, n, 2): d.line([q(i / n), q((i + 1) / n)], fill=cor, width=l)


def corpo():
    N, V = list(NO), [('perfil', 'Perfil'), ('frente', 'Frente'), ('tresq', 'Três quartos')]; im = {(n, v): Image.open(f'{C}/{n}_{v}.png').convert('RGBA') for n in N for v, _ in V}; w, h = im[N[0], 'perfil'].size; e = 70; t = 214; S = Image.new('RGB', (e + w * len(N), t + h * len(V)), FU); d = ImageDraw.Draw(S); k = h / 2.3; c0 = m('Em_pe', 'cabeca_centro_mm')
    for i, n in enumerate(N):
        x = e + i * w
        if i % 2: d.rectangle([x, 0, x + w, S.height], fill=(218, 224, 234))
        d.text((x + w / 2, 42), NO[n], fill=COR[n], font=F(56), anchor='mm'); [d.text((x + w / 2, 98 + 40 * j), s, fill=COR[n] if n != 'Em_pe' else CZ, font=F(34, False), anchor='mm') for j, s in enumerate(SUB[n])]
    for j, (v, r) in enumerate(V):
        y0 = t + j * h; ch = y0 + h / 2 + 1.02 * k; al = y0 + h / 2 - (m('Em_pe', 'topo_mm') / 1000 - 1.02) * k; d.line([(e, ch), (S.width, ch)], fill=(150, 158, 172), width=3)
        if v != 'tresq': tracejada(d, (e, al), (S.width, al), (150, 158, 172), 3)
        for i, n in enumerate(N):
            x = e + i * w; cx = x + w / 2 - (c0[1] / 1000 - .06) * k
            if v == 'perfil': tracejada(d, (cx, al), (cx, ch), (150, 158, 172), 3)
            S.paste(im[n, v], (x, y0), im[n, v])
            if v == 'perfil' and n != 'Em_pe':   # centro da cabeça: de pé (linha) até a pose (bola)
                q = m(n, 'cabeca_centro_mm'); X, Y = x + w / 2 - (q[1] / 1000 - .06) * k, y0 + h / 2 - (q[2] / 1000 - 1.02) * k; c = COR[n]
                if abs(X - cx) > 14: d.line([(cx, Y), (X, Y)], fill=c, width=7)
                d.ellipse([X - 11, Y - 11, X + 11, Y + 11], fill=c, outline='white', width=3)
        tx = Image.new('RGBA', (h, e), (0, 0, 0, 0)); ImageDraw.Draw(tx).text((h / 2, e / 2), r, fill=TX, font=F(38), anchor='mm'); tx = tx.rotate(90, expand=True); S.paste(tx, (0, y0), tx)
    S.save(f'{OUT}/1_tres_vistas.jpg', quality=90); print(S.size)


def pernas():
    N, V = ['Hoje', 'Leve', 'Medio_A', 'Medio_B', 'Profundo'], [('perfil', 'Perna direita', 'D'), ('perfilE', 'Perna esquerda', 'E')]; im = {(n, v): Image.open(f'{G}/{n}_{v}.png').convert('RGBA') for n in N for v, _, _ in V}; w, h = im[N[0], 'perfil'].size; t, f, e = 150, 74, 70; S = Image.new('RGB', (e + w * len(N), t + (h + f) * 2), FU); d = ImageDraw.Draw(S)
    for i, n in enumerate(N):
        x = e + i * w
        if i % 2: d.rectangle([x, 0, x + w, S.height], fill=(218, 224, 234))
        d.text((x + w / 2, 40), NO[n], fill=COR[n], font=F(54), anchor='mm')
        for j, (v, r, l) in enumerate(V):
            y = t + j * (h + f); S.paste(im[n, v], (x, y), im[n, v]); q = jo(n, l); d.text((x + w / 2, y + h + f / 2), f'joelho: {int(q)}%', fill=VD if q >= 70 else VM, font=F(40), anchor='mm')
    d.text((S.width / 2, 104), 'Quanto sobra do volume do joelho. Abaixo de 70% já é defeito.', fill=CZ, font=F(36, False), anchor='mm')
    for j, (v, r, l) in enumerate(V): tx = Image.new('RGBA', (h + f, e), (0, 0, 0, 0)); ImageDraw.Draw(tx).text(((h + f) / 2, e / 2), r, fill=TX, font=F(36), anchor='mm'); tx = tx.rotate(90, expand=True); S.paste(tx, (0, t + j * (h + f)), tx)
    S.save(f'{OUT}/2_pernas.jpg', quality=90); print(S.size)


corpo(); pernas()
