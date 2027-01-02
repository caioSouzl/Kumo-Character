"""Junta as fotos em três folhas com título. python3 src/mao_montagem/folhas.py <pasta das fotos> <pasta de saída>"""
import sys; from PIL import Image, ImageDraw, ImageFont
E, S = sys.argv[1:]; FU = (228, 233, 240); f = lambda t, n='-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{n}.ttf', t)
def foto(n, w, h): i = Image.open(f'{E}/{n}.png').convert('RGBA').resize((w, h), Image.LANCZOS); b = Image.new('RGB', (w, h), FU); b.paste(i, (0, 0), i); return b
def folha(nome, cols, linhas, w, h, corte=0):
    L, T = 190, 46; im = Image.new('RGB', (L + w * len(cols), T + (h - 2 * corte) * len(linhas)), FU); d = ImageDraw.Draw(im)
    for x, c in enumerate(cols): d.text((L + w * x + w / 2, 24), c, (28, 34, 44), f(21), 'mm')
    for y, (t, fs) in enumerate(linhas):
        d.multiline_text((14, T + (h - 2 * corte) * (y + .5)), t, (28, 34, 44), f(18), 'lm', spacing=6)
        for x, n in enumerate(fs): im.paste(foto(n, w, h).crop((0, corte, w, h - corte)), (L + w * x, T + (h - 2 * corte) * y))
    im.save(f'{S}/{nome}', quality=92)
folha('1_maos_abertas.jpg', ['Costas da mão', 'Palma', 'De lado'], [('Esquerda\n(original)', [f'aberta_esquerda_{v}' for v in ('dorso', 'palma', 'lado')]), ('Direita\n(cópia\nespelhada)', [f'aberta_direita_{v}' for v in ('dorso', 'palma', 'lado')])], 480, 480, 70)
folha('2_no_corpo.jpg', ['Frente', 'Três quartos', 'Costas'], [(t, [f'corpo_{b}_{v}' for v in ('frente', 'tresq', 'costas')]) for t, b in (('Hoje', 'hoje'), ('Montagem', 'cinco'))], 504, 648)
folha('3_mao_direita_de_perto.jpg', ['Frente', 'Costas', 'Por fora'], [(t, [f'punho_{b}_{v}' for v in ('frente', 'costas', 'fora')]) for t, b in (('Hoje', 'hoje'), ('Montagem', 'cinco'))], 480, 480)
c = foto('contagem', 1260, 800); im = Image.new('RGB', (1260 + 120, 846 + 20), FU); im.paste(c, (120, 60)); d = ImageDraw.Draw(im)
for x, t in enumerate(('Esquerda original: 5', 'Esquerda de hoje: 5, dois colados', 'Direita de hoje: 4')): d.text((120 + 630 + (x - 1) * 406, 28), t, (28, 34, 44), f(19), 'mm')
for y, t in enumerate(('Palma', 'Costas')): d.text((14, 60 + 210 + y * 386), t, (28, 34, 44), f(18), 'lm')
im.save(f'{S}/4_contagem.jpg', quality=92); print('FOLHAS_OK')
