"""Folha antes e depois. python3 src/cor_emenda/folha.py <fotos do e1e12> <fotos da cópia> <saida.jpg>   (fotos feitas por src/mao_integrada/fotos.py)"""
import sys; from PIL import Image, ImageDraw, ImageFont
A, B, S = sys.argv[1:]; FU = (228, 233, 240); PR = (28, 34, 44); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
Q = [('parado_maoL_frente', 'Frente'), ('parado_maoL_fora', 'De fora'), ('parado_maoL_costas', 'De trás'), ('aberta_maoL_frente', 'Mão aberta'), ('Comemorar-12_maoL_frente', 'Comemorar, quadro 12')]; L, T, W = 110, 46, 400; im = Image.new('RGB', (L + W * len(Q), T + 2 * W), FU); d = ImageDraw.Draw(im)
for x, (n, t) in enumerate(Q):
    d.text((L + W * (x + .5), 24), t, PR, f, 'mm')
    for y, p in enumerate((A, B)): i = Image.open(f'{p}/{n}.png').convert('RGBA').crop((40, 0, 440, 400)); im.paste(i, (L + W * x, T + W * y), i)
for y, t in enumerate(('Antes', 'Depois')): d.text((12, T + W * (y + .5)), t, PR, f, 'lm')
im.save(S, quality=93)
