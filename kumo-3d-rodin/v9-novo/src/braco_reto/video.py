"""Vídeo de hoje ao lado do novo: em cima o Kumo, embaixo o close do braço com faixas. Cada gesto: 2 vezes em velocidade normal e 1 vez 4 vezes mais devagar.
  python3 -I src/braco_reto/video.py <pasta do Kumo: a_<ação>/<vista>_NN.png, b_...> <pasta das faixas: a_<ação>_NN.jpg, b_...> <saida.mp4>"""
import sys, subprocess, glob; from PIL import Image, ImageDraw, ImageFont
P, X, OUT = sys.argv[1:]; A = (('O_Pensando', 'tresqE', 'Pensando, braço esquerdo'), ('O_Apontar', 'tresqE', 'Apontar, braço esquerdo'), ('O_Mostrar', 'frente', 'Mostrar, braço direito'), ('O_Duvida', 'tresqE', 'Dúvida, braço esquerdo')); w, h, c, t = 480, 600, 480, 84; W, H = 2 * w, t + h + c
f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s); F, G = f(26), f(22)
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for a, v, nome in A:
    n = len(glob.glob(f'{P}/a_{a}/{v}_*.png')); assert n == len(glob.glob(f'{P}/b_{a}/{v}_*.png')) and n > 20, a; Q = {}
    for q in range(n):
        for vel in ('normal', '4 vezes mais devagar'):
            S = Image.new('RGB', (W, H), (226, 231, 239)); d = ImageDraw.Draw(S); d.rectangle([w, 0, W, H], fill=(214, 221, 232)); d.text((W / 2, 24), f'{nome} ({vel})', fill=(28, 34, 46), font=G, anchor='mm')
            for k, (l, r) in enumerate((('a', 'Hoje'), ('b', 'Novo'))): d.text((k * w + w / 2, 60), r, fill=(28, 34, 46), font=F, anchor='mm'); m = Image.open(f'{P}/{l}_{a}/{v}_{q:02d}.png').convert('RGBA'); S.paste(m, (k * w, t), m); S.paste(Image.open(f'{X}/{l}_{a}_{q:02d}.jpg').resize((c - 6, c)), (k * w + 3, t + h))
            Q[q, vel] = S.tobytes()
    for q in ([0] * 8 + list(range(n)) + [n - 1] * 12) * 2: ff.stdin.write(Q[q, 'normal'])
    for q in range(n): [ff.stdin.write(Q[q, '4 vezes mais devagar']) for _ in range(4)]
    [ff.stdin.write(Q[n - 1, '4 vezes mais devagar']) for _ in range(16)]
ff.stdin.close(); assert ff.wait() == 0; print('VIDEO_OK')
