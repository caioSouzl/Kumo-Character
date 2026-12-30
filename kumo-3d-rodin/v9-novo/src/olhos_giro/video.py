"""Quadros e montagem do vídeo do olhar.
  python3 src/olhos_giro/video.py lista <parte> <partes>        imprime os quadros dessa parte, para fotos.py
  python3 src/olhos_giro/video.py junta <pasta frente> <pasta lado> <saida.mp4>
  python3 src/olhos_giro/video.py folha <hoje 0> <novo 0> <hoje 55> <novo 55> <saida.jpg>"""
import sys, subprocess, math
K = [(0, 0, 0), (8, 0, 0), (20, 3, 0), (26, 3, 0), (44, -3, 0), (50, -3, 0), (60, 0, 0), (68, 0, 2.2), (72, 0, 2.2), (82, 0, -2), (86, 0, -2), (94, -1.5, .5)]; FIM = 104   # quadro, x, y; pisca do 95 em diante
def pose(f):
    for (a, x, y), (b, u, v) in zip(K, K[1:]):
        if a <= f <= b: t = (f - a) / (b - a); t = t * t * (3 - 2 * t); return x + (u - x) * t, y + (v - y) * t
    return K[-1][1:]
if sys.argv[1] == 'lista':
    i, n = map(int, sys.argv[2:4]); print(*[f'q{f:03d}:{pose(f)[0]:.4f},{pose(f)[1]:.4f},0' + (f',Piscar,{f - 94}' if 95 <= f <= 101 else '') for f in range(FIM) if f % n == i])
else:
    from PIL import Image, ImageDraw, ImageFont
    FU = (228, 233, 240); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    def cola(im, p, x, y): a = Image.open(p).convert('RGBA'); im.paste(a, (x, y), a)
    if sys.argv[1] == 'junta':
        A, B, S = sys.argv[2:]; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1040x440', '-r', '24', '-i', '-', '-vf', 'loop=1:104:0', '-pix_fmt', 'yuv420p', '-crf', '18', S], stdin=subprocess.PIPE)
        for f in range(FIM): im = Image.new('RGB', (1040, 440), FU); cola(im, f'{A}/q{f:03d}.png', 0, 0); cola(im, f'{B}/q{f:03d}.png', 520, 0); p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait()
    else:
        P = [sys.argv[2:4], sys.argv[4:6]]; T = ['Hoje (pintado)', 'Novo, parado', 'Olha para a esquerda dele', 'Olha para a direita dele', 'Para cima', 'Para baixo']; im = Image.new('RGB', (520 * 6, 40 + 880), FU); d = ImageDraw.Draw(im)
        for i, t in enumerate(T):
            d.text((520 * i + 260, 20), t, (28, 34, 44), fo, 'mm')
            for j in (0, 1): cola(im, P[j][0] + '/hoje.png' if i == 0 else P[j][1] + '/' + ('meio', 'esq', 'dir', 'cima', 'baixo')[i - 1] + '.png', 520 * i, 40 + 440 * j)
        im.save(sys.argv[6], quality=92)
