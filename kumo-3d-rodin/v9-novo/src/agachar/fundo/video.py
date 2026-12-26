"""Vídeo curto da descida e da subida: hoje de um lado, joelho novo do outro. python3 src/agachar/fundo/video.py <perfil hoje> <perfil novo> <tres quartos hoje> <tres quartos novo> <saida.mp4>   (pastas de fotos de poses.py, h00 a h24 e n00 a n24)"""
import sys, subprocess; from PIL import Image, ImageDraw, ImageFont
A = sys.argv[1:5]; OUT = sys.argv[5]; q = [('h', 'perfil'), ('n', 'perfil'), ('h', 'tresq'), ('n', 'tresq')]; G = [[Image.open(f'{p}/{k}{i:02d}_{v}.png').convert('RGBA') for i in range(25)] for p, (k, v) in zip(A, q)]; w, h = G[0][0].size; t = 64; T = (w * 2, h * 2 + t); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 32)
def quadro(i):
    S = Image.new('RGB', T, (226, 231, 239)); d = ImageDraw.Draw(S); d.rectangle([w, 0, 2 * w, T[1]], fill=(218, 224, 234)); [d.text((x, t / 2), s, fill=c, font=fo, anchor='mm') for x, s, c in ((w / 2, 'Hoje', (28, 34, 46)), (w * 1.5, 'Joelho novo (simulação)', (22, 122, 66)))]
    for j, g in enumerate(G): S.paste(g[i], (w * (j % 2), t + h * (j // 2)), g[i])
    return S.tobytes()
K = [quadro(i) for i in range(25)]; suave = lambda x: x * x * (3 - 2 * x); desce = [round(24 * suave(j / 26)) for j in range(27)]; ordem = ([0] * 10 + desce + [24] * 18 + desce[::-1] + [0] * 6) * 2
f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{T[0]}x{T[1]}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE); [f.stdin.write(K[i]) for i in ordem]; f.stdin.close(); print('VIDEO', f.wait(), len(ordem) / 24, 's')
