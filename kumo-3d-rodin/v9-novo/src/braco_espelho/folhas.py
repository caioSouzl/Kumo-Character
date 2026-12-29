"""Folha e vídeo do braço corrigido. python3 src/braco_espelho/folhas.py <quadros com h/ (antes) e n/ (depois), feitos por src/mao_integrada/fotos.py> <pasta de saída>"""
import sys, subprocess; from PIL import Image, ImageDraw, ImageFont
E, S = sys.argv[1:]; FU = (228, 233, 240); PR = (28, 34, 44); f = lambda t: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', t)
def foto(p, a, k): i = Image.open(f'{E}/{p}/{a}-{k}_corpo_frente.png').convert('RGBA'); b = Image.new('RGB', i.size, FU); b.paste(i, (0, 0), i); return b
Q = [('Comemorar', 4), ('Comemorar', 9), ('Comemorar', 12), ('Comemorar', 17), ('Cair', 2), ('Cair', 10)]; w, h = foto('h', *Q[0]).size; L, T = 110, 46; im = Image.new('RGB', (L + w * len(Q), T + 2 * h), FU); d = ImageDraw.Draw(im)
for x, (a, k) in enumerate(Q):
    d.text((L + w * (x + .5), 24), f'{a}, quadro {k}', PR, f(20), 'mm')
    for y, p in enumerate('hn'): im.paste(foto(p, a, k), (L + w * x, T + h * y))
for y, t in enumerate(('Antes', 'Depois')): d.text((12, T + h * (y + .5)), t, PR, f(20), 'lm')
im.save(f'{S}/1_braco.jpg', quality=92)
W, H = 2 * w, h + 60; ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{S}/braco.mp4'], stdin=subprocess.PIPE)
for a, n, vezes in (('Comemorar', 37, (1, 1, 3)), ('Cair', 24, (1, 1, 1, 3))):
    C = []
    for k in range(n):
        im = Image.new('RGB', (W, H), FU); [im.paste(foto(p, a, k), (w * x, 60)) for x, p in enumerate('hn')]; C.append(im)
    for v in vezes:
        for im in C:
            i = im.copy(); d = ImageDraw.Draw(i); [d.text((w * (x + .5), 32), f'{a}: {t}' + (' (lento)' if v > 1 else ''), PR, f(20), 'mm') for x, t in enumerate(('antes', 'depois'))]
            for _ in range(v): ff.stdin.write(i.tobytes())
ff.stdin.close(); assert ff.wait() == 0; print('FOLHAS_OK')
