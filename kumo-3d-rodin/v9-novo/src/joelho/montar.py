"""Vídeos e folhas do passo 1. python3 src/joelho/montar.py <pasta com r_*/ e p_*/ (fotos de agachar/poses.py)> <pasta de saida>
  agachar.mp4: oficial, cópia e cópia com o tronco ereto, de frente, perfil e três quartos. animacoes.mp4: Caminhar, Correr e Pular, oficial e cópia, em metade da velocidade."""
import sys, glob, os, subprocess; from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; F = {os.path.basename(p)[:-4]: p for p in glob.glob(f'{D}/r_*/*.png')}; fo = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n); FUNDO, TX, VD = (226, 231, 239), (28, 34, 46), (22, 122, 66); cache = {}
def im(n): cache.setdefault(n, Image.open(F[n]).convert('RGBA')); return cache[n]
W, H = im('hF00_perfil').size; T = 62; E = 150
def grade(cel, cols, lin):   # cel(l, c) -> nome da foto
    S = Image.new('RGB', (E + W * len(cols), T + H * len(lin)), FUNDO); d = ImageDraw.Draw(S)
    for c, (t, cor) in enumerate(cols): d.rectangle([E + W * c, 0, E + W * (c + 1), S.height], fill=FUNDO if c % 2 == 0 else (218, 224, 234)); d.text((E + W * (c + .5), T / 2), t, fill=cor, font=fo(24), anchor='mm')
    for l, t in enumerate(lin): d.text((E / 2, T + H * (l + .5)), t, fill=TX, font=fo(22), anchor='mm', align='center'); [S.paste(im(cel(l, c)), (E + W * c, T + H * l), im(cel(l, c))) for c in range(len(cols))]
    return S
def video(qs, saida):
    w, h = qs[0].size; w, h = w // 2 * 2, h // 2 * 2; f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida], stdin=subprocess.PIPE); [f.stdin.write(q.crop((0, 0, w, h)).tobytes()) for q in qs]; f.stdin.close(); print(os.path.basename(saida), f.wait(), round(len(qs) / 24, 1), 's')
VI, C3 = ('frente', 'perfil', 'tresq'), [('Oficial de hoje', TX), ('Cópia: joelho novo', VD), ('Cópia: tronco ereto', VD)]; K = [grade(lambda l, c: f"{('hF', 'cF', 'cE')[c]}{i:02d}_{VI[l]}", C3, ['Frente', 'Perfil', 'Três\nquartos']) for i in range(25)]
suave = lambda x: x * x * (3 - 2 * x); desce = [round(24 * suave(j / 26)) for j in range(27)]; video([K[i] for i in ([0] * 10 + desce + [24] * 24 + desce[::-1] + [0] * 6) * 2], f'{OUT}/agachar.mp4'); K[24].save(f'{OUT}/1_corpo_inteiro.jpg', quality=88)
A = [('W', 'Caminhar', 12), ('R', 'Correr', 8), ('P', 'Pular', 19)]; C2 = [('Oficial de hoje', TX), ('Cópia: joelho novo', VD)]; P = {}
q = lambda t: tuple((t // 4) % n for _, _, n in A)   # cada foto vale 2 quadros; metade da velocidade = 4 quadros de vídeo
fs = [P.setdefault(q(t), None) or P.__setitem__(q(t), grade(lambda l, c: f"{'hc'[c]}{A[l][0]}{q(t)[l]:02d}_perfil", C2, [a[1] for a in A])) or P[q(t)] for t in range(4 * 19 * 3)]; video(fs, f'{OUT}/animacoes.mp4')
S = Image.new('RGB', (620 * 3, 2 * 460 + 2 * 54), FUNDO); d = ImageDraw.Draw(S)
for j, (k, t, cor) in enumerate((('hF24', 'Oficial de hoje', TX), ('cF24', 'Cópia: joelho novo', VD))):
    d.text((20, j * 514 + 27), t, fill=cor, font=fo(28), anchor='lm')
    for i, v in enumerate(('perfil', 'tresqE', 'perfilE')): a = Image.open(f'{D}/p_{k}/{k}_{v}.png').convert('RGBA'); S.paste(a, (620 * i, j * 514 + 54), a)
S.save(f'{OUT}/2_pernas_de_perto.jpg', quality=88)
S = Image.new('RGB', (W * 6, 2 * H + T), FUNDO); d = ImageDraw.Draw(S)
for i, (a, n) in enumerate((('W', 3), ('W', 9), ('R', 2), ('R', 6), ('P', 4), ('P', 12))):
    for j, k in enumerate('hc'): x = im(f'{k}{a}{n:02d}_perfil'); S.paste(x, (W * i, T + H * j), x)
    d.text((W * (i + .5), T / 2), {'W': 'Caminhar', 'R': 'Correr', 'P': 'Pular'}[a], fill=TX, font=fo(24), anchor='mm')
d.text((14, T + 16), 'Oficial', fill=TX, font=fo(24)); d.text((14, T + H + 16), 'Cópia', fill=VD, font=fo(24)); S.save(f'{OUT}/3_outras_animacoes.jpg', quality=86); print('MONTAR_OK')
