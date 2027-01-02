"""Vídeo do Comemorar de hoje ao lado do novo, cada um em velocidade normal, de frente e de três quartos.
  python3 -I src/comemorar/comparar_video.py <pasta hoje> <pasta novo> <saida.mp4>   (pastas com frente_00.png, tresq_00.png...)"""
import sys, subprocess, glob; from PIL import Image, ImageDraw, ImageFont
A, B, OUT = sys.argv[1:]; VS = ('frente', 'tresq'); im = {(p, v): [Image.open(f'{p}/{v}_{i:02d}.png').convert('RGBA') for i in range(len(glob.glob(f'{p}/{v}_*.png')))] for p in (A, B) for v in VS}; w, h = im[A, 'frente'][0].size; t = 56; W, H = w * 4, h + t; H += H % 2; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26); n = len(im[B, 'frente']) + 12
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for q in list(range(n)) * 3:
    S = Image.new('RGB', (W, H), (226, 231, 239)); d = ImageDraw.Draw(S); d.rectangle([2 * w, 0, W, H], fill=(218, 224, 234))
    for k, (p, nome) in enumerate(((A, 'Hoje'), (B, 'Novo'))):
        d.text((k * 2 * w + w, t / 2), nome, fill=(28, 34, 46), font=F, anchor='mm')
        for j, v in enumerate(VS): m = im[p, v][min(q, len(im[p, v]) - 1)]; S.paste(m, ((2 * k + j) * w, t), m)
    ff.stdin.write(S.tobytes())
ff.stdin.close(); assert ff.wait() == 0; print('COMPARAR_OK')
