"""Folhas e vídeo da mão integrada. python3 src/mao_integrada/folhas.py <pasta com h/ (hoje) e n/ (cópia), feitas por fotos.py> <pasta de saída> [pasta dos quadros do vídeo]"""
import sys, subprocess; from PIL import Image, ImageDraw, ImageFont
E, S, *V = sys.argv[1:]; FU = (228, 233, 240); PR = (28, 34, 44); f = lambda t: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', t)
def foto(n, caixa=None, E=E):
    i = Image.open(f'{E}/{n}.png').convert('RGBA'); b = Image.new('RGB', i.size, FU); b.paste(i, (0, 0), i); return b.crop(caixa) if caixa else b
def folha(nome, cols, linhas, caixa=None):
    I = [[foto(n, caixa) for n in ns] for _, ns in linhas]; w, h = I[0][0].size; L, T = 130, 46; im = Image.new('RGB', (L + w * len(cols), T + h * len(linhas)), FU); d = ImageDraw.Draw(im)
    for x, c in enumerate(cols): d.text((L + w * (x + .5), 24), c, PR, f(20), 'mm')
    for y, (t, _) in enumerate(linhas):
        d.multiline_text((12, T + h * (y + .5)), t, PR, f(18), 'lm', spacing=6)
        for x, i in enumerate(I[y]): im.paste(i, (L + w * x, T + h * y))
    im.save(f'{S}/{nome}', quality=92)
HN = (('Hoje', 'h'), ('Nova', 'n')); par = lambda ns: [(t, [f'{p}/{n}' for n in ns]) for t, p in HN]
folha('1_corpo.jpg', ['Frente', 'Três quartos', 'Costas'], par([f'parado_corpo_{v}' for v in ('frente', 'tresq', 'costas')]), (20, 40, 540, 720))
folha('2_mao_direita.jpg', ['Frente', 'Costas da mão', 'Palma'], par([f'parado_maoR_{v}' for v in ('frente', 'fora', 'dentro')]), (40, 0, 440, 350))
folha('3_punho_fechado.jpg', ['Direita, palma', 'Direita, costas', 'Esquerda, palma', 'Esquerda, costas'], par(['punho_maoR_dentro', 'punho_maoR_fora', 'punho_maoL_dentro', 'punho_maoL_fora']), (40, 0, 440, 350))
folha('4_animacoes.jpg', ['Acenar', 'Agachar novo', 'Pensando', 'Apontar'], par(['O_Acenar-24_corpo_frente', 'O_Agachar_2-30_corpo_tresq', 'O_Pensando-30_corpo_frente', 'O_Apontar-18_corpo_tresq']))
if V:
    W, H = 840, 600; ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{S}/maos.mp4'], stdin=subprocess.PIPE)
    def quadro(a, b, ta, tb, vezes=1):
        im = Image.new('RGB', (W, H), FU); d = ImageDraw.Draw(im)
        for x, (n, t) in enumerate(((a, ta), (b, tb))): i = foto(n, None, V[0]); im.paste(i, (420 * x + (420 - i.width) // 2, 60 + (540 - i.height) // 2)); d.text((420 * x + 210, 32), t, PR, f(20), 'mm')
        for _ in range(vezes): ff.stdin.write(im.tobytes())
    for _ in range(2):
        for k in range(0, 48, 2): quadro(f'n/dedos-{k}_maoR_dentro', f'n/dedos-{k}_maoL_dentro', 'Mão direita nova', 'Mão esquerda nova', 2)
    for _ in range(3):
        for k in range(0, 49, 2): quadro(f'h/O_Acenar-{k}_corpo_frente', f'n/O_Acenar-{k}_corpo_frente', 'Hoje', 'Mão nova')
    ff.stdin.close(); assert ff.wait() == 0
print('FOLHAS_OK')
