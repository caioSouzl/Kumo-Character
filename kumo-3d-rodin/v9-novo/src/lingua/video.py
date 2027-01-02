"""Vídeo antes e depois da língua, com as fotos de filmar.py: velocidade normal (2 vezes) e depois bem devagar.  python3 src/lingua/video.py <pasta das fotos> <saida.mp4>"""
import sys, os, subprocess, tempfile; from PIL import Image, ImageDraw, ImageFont
F, S = sys.argv[1:]; T = tempfile.mkdtemp(); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26); n = 0
def quadro(a, k, cs, txt):
    global n; im = Image.new('RGB', (1280, 1040), 'white'); d = ImageDraw.Draw(im); d.text((20, 12), txt, fill='#222', font=f)
    for i, (r, t) in enumerate((('antes', 'ANTES (oficial de hoje)'), ('depois', 'DEPOIS (cópia)'))):
        d.text((20 + 640 * i, 48), t, fill='#a33' if i == 0 else '#273', font=f)
        for j, c in enumerate(cs): im.paste(Image.open(f'{F}/{a}_{r}_{c}_{k:03d}.jpg').resize((636, 477)), (2 + 640 * i, 84 + 479 * j))
    im.save(f'{T}/{n:04d}.jpg', quality=93); n += 1
L = 'Lingua_Lancar'
for cs in (('lado', 'boca'), ('corpo', 'frente')):
    for _ in range(2):
        for k in range(28): quadro(L, k, cs, 'Lançar a língua: velocidade normal')
        for _ in range(8): quadro(L, 27, cs, 'Lançar a língua: velocidade normal')
    for k in range(28):
        for _ in range(5): quadro(L, k, cs, 'Lançar a língua: 5 vezes mais devagar')
for k in range(26):
    for _ in range(3): quadro('Boca_Abrir', k, ('boca', 'frente'), 'Abrir a boca: 3 vezes mais devagar')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', f'{T}/%04d.jpg', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', S], check=True); print('VIDEO', n, os.path.getsize(S))
