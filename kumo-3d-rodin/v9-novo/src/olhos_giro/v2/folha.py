"""Folha: 1ª coluna hoje, depois parado, quatro lados e quatro diagonais. python3 folha.py <saida.jpg> <largura> <linha: título|pasta de hoje|pasta nova> ..."""
import sys; from PIL import Image, ImageDraw, ImageFont
W = int(sys.argv[2]); H = W * 440 // 520; N = ['Hoje', 'Parado', 'Direita dele', 'Esquerda dele', 'Cima', 'Baixo', 'Direita e cima', 'Esquerda e cima', 'Direita e baixo', 'Esquerda e baixo']; L = [a.split('|') for a in sys.argv[3:]]; im = Image.new('RGB', (W * 5, sum(2 * H + 100 for _ in L)), (228, 233, 240)); d = ImageDraw.Draw(im); f = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n); y = 0
for t, h, n in L:
    d.text((14, y + 20), t, (20, 26, 36), f(24), 'lm'); y += 40
    for i, q in enumerate(N):
        x, yy = W * (i % 5), y + (H + 30) * (i // 5); d.text((x + W // 2, yy + 15), q, (28, 34, 44), f(17), 'mm'); a = Image.open(f'{h}/hoje.png' if i == 0 else f'{n}/p{i:02d}.png').convert('RGBA').resize((W, H), 3); im.paste(a, (x, yy + 30), a)
    y += 2 * (H + 30)
im.save(sys.argv[1], quality=92)
