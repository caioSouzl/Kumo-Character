"""Junta os quadros de video_pernas.py em vídeos antes | depois e em sequências. python3 src/pernas/montar_video_etapa1.py <quadros> <saida>"""
import sys, glob, subprocess
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
F, O = sys.argv[1:3]; f = lambda t: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', t); T = 480; f1, f2 = f(22), f(17)
nq = lambda a: len(glob.glob(f'{F}/G25_{a}_E_*.jpg')); im = lambda r, a, v, i: Image.open(f'{F}/{r}_{a}_{v}_{i:03d}.jpg')


def quadro(a, i, vel):
    g = Image.new('RGB', (T * 3, T * 2 + 40), 'white'); d = ImageDraw.Draw(g); d.text((10, 8), f'{a}   quadro {i}   {vel}', font=f1, fill='black')
    for r, (k, n) in enumerate((('G25', 'ANTES'), ('e1', 'DEPOIS'))):
        for c, v in enumerate('DET'): g.paste(im(k, a, v, i), (c * T, 40 + r * T))
        d.text((10, 48 + r * T), n, font=f1, fill='white')
        for c, t in enumerate(('lado direito', 'lado esquerdo', 'quadril e cauda')): d.text((c * T + T - 10, 48 + r * T), t, font=f2, fill='white', anchor='ra')
    return g


def video(x):
    nome, plano = x; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '24', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{O}/{nome}.mp4'], stdin=subprocess.PIPE)
    for a, rep, passo in plano:
        for _ in range(rep):
            for i in range(nq(a)):
                g = quadro(a, i, 'velocidade normal' if passo == 1 else 'metade da velocidade')
                for _ in range(passo): g.save(p.stdin, 'JPEG', quality=90)
    p.stdin.close(); assert p.wait() == 0


V = [('video_1_sentar_levantar', [('KQ_Sentar', 1, 1), ('KQ_Sentado', 1, 1), ('KQ_Levantar', 1, 1), ('KQ_Sentar', 1, 2), ('KQ_Levantar', 1, 2)]), ('video_2_ar_e_pouso', [('KQ_No_Ar', 1, 1), ('KQ_Pousar', 1, 1), ('KQ_Pousar', 1, 2)]),
     ('video_3_andar_trotar_dancar', [('KQ_Andar', 3, 1), ('KQ_Andar', 1, 2), ('KQ_Trotar', 3, 1), ('KQ_Trotar', 1, 2), ('KQ_Dancar', 3, 1)])]
with ThreadPoolExecutor(3) as e: list(e.map(video, V))


def seq(nome, tit, lin, v, t=270):
    n = 7; g = Image.new('RGB', (130 + n * t, 50 + len(lin) * (2 * t + 26)), 'white'); d = ImageDraw.Draw(g); d.text((10, 10), tit, font=f1, fill='black')
    for r, a in enumerate(lin):
        y = 50 + r * (2 * t + 26); N = nq(a)
        for c in range(n):
            i = round(c * (N - 1) / (n - 1)); d.text((130 + c * t + t // 2, y + 3), f'{a} q{i}', font=f(14), fill='black', anchor='ma')
            for k, R in enumerate(('G25', 'e1')): g.paste(im(R, a, v, i).resize((t, t), Image.LANCZOS), (130 + c * t, y + 24 + k * t))
        for k, R in enumerate(('Antes', 'Depois')): d.text((65, y + 24 + k * t + t // 2), R, font=f1, fill='black', anchor='mm')
    g.save(f'{O}/{nome}.jpg', quality=86)


seq('1_corpo_sentar_levantar_pousar', 'Corpo inteiro, lado esquerdo', ['KQ_Sentar', 'KQ_Levantar', 'KQ_Pousar'], 'E'); seq('2_corpo_ar_andar_trotar', 'Corpo inteiro, lado esquerdo', ['KQ_No_Ar', 'KQ_Andar', 'KQ_Trotar'], 'E')
seq('3_cauda_e_quadril', 'Base da cauda e quadril esquerdo', ['KQ_Sentar', 'KQ_Levantar', 'KQ_Pousar'], 'T'); print('MONTAR_OK')
