"""Junta as fotos de filmar.py num vídeo, antes à esquerda e depois à direita.  python3 -I src/cauda_salto/video.py <pasta das fotos> <saida.mp4>"""
import sys, glob, subprocess; from PIL import Image, ImageDraw, ImageFont
P, SAI = sys.argv[1:]; S = 640; H = 64; ft = lambda n, b=0: ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if b else ""}.ttf', n); F1, F2 = ft(24, 1), ft(17)
L = [('Cauda_Contracao', 0, 0), ('Cauda_Extensao', 0, 0), ('Cauda_Curva', 1, 0), ('Cauda_Irritada', 1, 1), ('Cauda_Alegre', 1, 1)]
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{2*S}x{S+H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', SAI], stdin=subprocess.PIPE); T = 0
for a, loop, previa in L:
    n = len(glob.glob(f'{P}/{a}/antes_lado_*.jpg')); print(a, round(T / 24, 1)); im = {}
    Q = list(range(n - 1)) if loop else [0] * 8 + list(range(n)) + [n - 1] * 10
    for v, nome, seq in (('lado', 'de lado, velocidade normal', Q * (2 if n > 40 else 3)), ('lado', 'de lado, 4 vezes mais lento', [q for q in range(n) for _ in range(4 if n < 40 else 3)]), ('perto', 'de trás, velocidade normal', Q * (1 if n > 40 else 2))):
        if n > 40 and 'lento' in nome: nome = 'de lado, 3 vezes mais lento'
        for q in seq:
            if (v, q, nome) not in im:
                I = Image.new('RGB', (2 * S, S + H), (27, 32, 43)); d = ImageDraw.Draw(I)
                for i, k in enumerate(('antes', 'depois')): I.paste(Image.open(f'{P}/{a}/{k}_{v}_{q:03d}.jpg').resize((S - 1, S)), (i * (S + 1), H)); d.text((i * S + 14, 6), ['ANTES', 'DEPOIS'][i], font=F1, fill=[(255, 150, 130), (150, 235, 150)][i])
                d.text((14, 38), a + (' · só uma prévia, não está na cópia' if previa else ''), font=F2, fill=(235, 235, 240)); d.text((S + 14, 38), nome, font=F2, fill=(190, 195, 205)); im[v, q, nome] = I.tobytes()
            ff.stdin.write(im[v, q, nome]); T += 1
ff.stdin.close(); assert ff.wait() == 0; print('VIDEO_OK', round(T / 24, 1), 's')
