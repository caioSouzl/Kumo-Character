"""Monta o vídeo e a folha de quadros. python3 src/agachar/animar/video.py <pasta com frente_00.png, tresq_00.png, perfil_00.png...> <saida.mp4> <folha.jpg> [legendas.json: {"poses": [[quadro, nome]], "folha": [quadros]}]
  Primeiro em velocidade normal (3 vezes, 24 quadros por segundo) e depois 4 vezes mais devagar (1 vez)."""
import sys, json, subprocess, glob; from PIL import Image, ImageDraw, ImageFont
P, OUT, FO = sys.argv[1:4]; VS = [('frente', 'Frente'), ('tresq', 'Três quartos'), ('perfil', 'Perfil')]; N = len(glob.glob(f'{P}/frente_*.png')); G = {v: [Image.open(f'{P}/{v}_{i:02d}.png').convert('RGBA') for i in range(N)] for v, _ in VS}; w, h = G['frente'][0].size; t = 60
f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s); W, H = w * 3, h + t; W += W % 2; H += H % 2; POSES = [(0, 'Em pé'), (6, 'Prepara'), (12, 'Desce'), (18, 'Chega'), (25, 'Fica'), (43, 'Empurra'), (50, 'Sobe'), (57, 'Em pé')]; LG = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}; POSES = LG.get('poses', POSES)


def quadro(i, vel):
    S = Image.new('RGB', (W, H), (226, 231, 239)); d = ImageDraw.Draw(S)
    for k, (v, n) in enumerate(VS):
        if k == 1: d.rectangle([w, 0, 2 * w, H], fill=(218, 224, 234))
        m = G[v][i]; S.paste(m, (k * w, t), m); d.text((k * w + w / 2, t / 2), n, fill=(28, 34, 46), font=f(26), anchor='mm')
    d.text((12, H - 12), vel, fill=(22, 122, 66), font=f(20), anchor='ls'); d.text((W - 12, H - 12), [n for q, n in POSES if q <= i][-1], fill=(90, 98, 112), font=f(20), anchor='rs'); return S.tobytes()


ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for v, vezes, rep in (('Velocidade normal', 3, 1), ('4 vezes mais devagar', 1, 4)):
    B = [quadro(i, v) for i in range(N)]
    for _ in range(vezes): [ff.stdin.write(B[i]) for i in range(N) for _ in range(rep)]; [ff.stdin.write(B[-1]) for _ in range(10)]
ff.stdin.close(); assert ff.wait() == 0
Q = LG.get('folha', [0, 6, 12, 18, 25, 40, 44, 47, 50, 60]); e = .5; a, b = int(w * e), int(h * e); I = Image.new('RGB', (a * len(Q), b * 3 + 34), (226, 231, 239)); d = ImageDraw.Draw(I)
for j, i in enumerate(Q):
    d.text((j * a + a / 2, 17), f'quadro {i}', fill=(28, 34, 46), font=f(16), anchor='mm')
    for k, (v, _) in enumerate(VS): m = G[v][i].resize((a, b), Image.LANCZOS); I.paste(m, (j * a, 34 + k * b), m)
I.save(FO, quality=88); print('VIDEO_OK', N)
