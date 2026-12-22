"""Original | G25 | corrigida, de frente e do lado direito. python3 src/giro_bracos/montar_videos.py <quadros> <saida>"""
import sys, glob, subprocess
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
F, O = sys.argv[1:3]; f = lambda t: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', t); T = 400; f1, f2 = f(20), f(17); VE = (('orig', 'Original'), ('G25', 'G25 (giro extra)'), ('nova', 'Corrigida')); nq = lambda a: len(glob.glob(f'{F}/G25_{a}_F_*.jpg'))
def quadro(a, i, pos):
    g = Image.new('RGB', (T * 3, T * 2 + 40), 'white'); d = ImageDraw.Draw(g); d.text((10, 8), f'{a}   quadro {i}', font=f1, fill='black')
    for c, (r, n) in enumerate(VE):
        for l, v in enumerate('FD'): g.paste(Image.open(f'{F}/{r}_{a}_{v}_{i:03d}.jpg'), (c * T, 40 + l * T))
        d.text((c * T + 10, 48), n, font=f1, fill='white')
    return g
def video(x):
    nome, plano = x; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '24', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{O}/{nome}.mp4'], stdin=subprocess.PIPE)
    for a in plano:
        n = nq(a); L = [quadro(a, i, 0) for i in range(n)] if n < 40 else None
        for _ in range(3 if n <= 26 and n > 1 else 24 if n == 1 else 1):
            for i in range(n): (L[i] if L else quadro(a, i, 0)).save(p.stdin, 'JPEG', quality=90)
    p.stdin.close(); assert p.wait() == 0
V = [('video_1_repouso_andar_correr', 'Parado KQ_Parado Caminhar O_Andar Correr O_Correr Pular Pose_Apresentacao'), ('video_2_gestos', 'Acenar O_Acenar Apontar O_Apontar O_Mostrar O_Duvida O_Pensando Comemorar Cair O_Agachar'), ('video_3_acoes_KQ', 'KQ_Andar KQ_Trotar KQ_Dancar KQ_Conversar KQ_Mexer KQ_Levar_Golpe KQ_Sentar KQ_Sentado KQ_Levantar KQ_No_Ar KQ_Pousar')]
assert len({a for _, l in V for a in l.split()}) == 29
with ThreadPoolExecutor(3) as e: list(e.map(video, [(n, l.split()) for n, l in V]))
print('VIDEOS_OK')
