"""Vídeos e folhas do passo 3. python3 src/joelho/montar_passo3.py <fotos do oficial e do passo 1 (r_*/)> <fotos do passo 2 (r_*/)> <fotos do passo 3 (r_*/, de malhas_passo3.py)> <pasta de saida>
  agachar.mp4: oficial e passo 2 na pose ereta de antes, passo 3 na pose nova. pernas.mp4: o mesmo, de perto. animacoes.mp4: Caminhar, Correr e Pular, em metade da velocidade."""
import sys, glob, os, json, subprocess; from PIL import Image, ImageDraw, ImageFont
D1, D2, D3, OUT = sys.argv[1:5]; fo = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n); FUNDO, F2, TX, VD = (226, 231, 239), (218, 224, 234), (28, 34, 46), (22, 122, 66)
le = lambda d, g: {os.path.basename(p)[:-4]: Image.open(p).convert('RGBA') for p in glob.glob(f'{d}/{g}/*.png')}; V1, V2, C2, V3, C3 = le(D1, 'r_*'), le(D2, 'r_[0-9]'), le(D2, 'r_p[125]'), le(D3, 'r_[0-9k]'), le(D3, 'r_p[12]'); COL = [('Oficial', TX), ('Passo 2', TX), ('Passo 3', VD)]
def grade(im, cols, lin, E=150, T=62):
    W, H = im(0, 0).size; S = Image.new('RGB', (E + W * len(cols), T + H * len(lin)), FUNDO); d = ImageDraw.Draw(S)
    for c, (t, cor) in enumerate(cols):
        if c % 2: d.rectangle([E + W * c, 0, E + W * (c + 1) - 1, S.height], fill=F2)
        d.text((E + W * (c + .5), T / 2), t, fill=cor, font=fo(26), anchor='mm')
    for l, t in enumerate(lin): d.text((E / 2, T + H * (l + .5)), t, fill=TX, font=fo(22), anchor='mm', align='center'); [S.paste(im(l, c), (E + W * c, T + H * l), im(l, c)) for c in range(len(cols))]
    return S
def video(qs, saida):
    w, h = qs[0].size; w, h = w // 2 * 2, h // 2 * 2; f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida], stdin=subprocess.PIPE); [f.stdin.write(q.crop((0, 0, w, h)).tobytes()) for q in qs]; f.stdin.close(); print(os.path.basename(saida), f.wait(), round(len(qs) / 24, 1), 's')
suave = lambda x: x * x * (3 - 2 * x); desce = [round(24 * suave(j / 26)) for j in range(27)]; VAI = ([0] * 10 + desce + [24] * 24 + desce[::-1] + [0] * 6) * 2; VI = ('frente', 'perfil', 'tresq')
K = [grade(lambda l, c: (V2[f'hE{i:02d}_{VI[l]}'], V2[f'cE{i:02d}_{VI[l]}'], V3[f'tA{i:02d}_{VI[l]}'])[c], COL, ['Frente', 'Perfil', 'Três\nquartos']) for i in range(25)]; video([K[i] for i in VAI], f'{OUT}/agachar.mp4'); K[24].save(f'{OUT}/1_corpo_inteiro.jpg', quality=88)
K = [grade(lambda l, c: (C2[f'hE{i:02d}_perfilE'], C2[f'cE{i:02d}_perfilE'], C3[f'tA{i:02d}_perfilE'])[c], COL, [''], E=0) for i in range(25)]; video([K[i] for i in VAI], f'{OUT}/pernas.mp4')
CV = ('perfil', 'tresqE', 'perfilE'); grade(lambda l, c: (C2[f'hE24_{CV[c]}'], C2[f'cE24_{CV[c]}'], C3[f'tA24_{CV[c]}'])[l], [('Lado direito', TX), ('Três quartos', TX), ('Lado esquerdo', TX)], [t for t, _ in COL]).save(f'{OUT}/2_pernas_de_perto.jpg', quality=88)
A = [('W', 'Caminhar', 13), ('R', 'Correr', 9), ('P', 'Pular', 19)]; P = {}; fs = []
for t in range(4 * 19 * 3):   # cada foto vale 2 quadros; metade da velocidade = 4 quadros de vídeo
    q = tuple((t // 4) % n for _, _, n in A)
    if q not in P: P[q] = grade(lambda l, c: (V1[f'h{A[l][0]}{q[l]:02d}_perfil'], V2[f'c{A[l][0]}{q[l]:02d}_perfil'], V3[f't{A[l][0]}{q[l]:02d}_perfil'])[c], COL, [a[1] for a in A])
    fs.append(P[q])
video(fs, f'{OUT}/animacoes.mp4'); L6 = (('W', 3), ('W', 9), ('R', 2), ('R', 6), ('P', 4), ('P', 16)); NO = dict((a[0], a[1]) for a in A); grade(lambda l, c: (V1[f'h{L6[c][0]}{L6[c][1]:02d}_perfil'], V2[f'c{L6[c][0]}{L6[c][1]:02d}_perfil'], V3[f't{L6[c][0]}{L6[c][1]:02d}_perfil'])[l], [(NO[a], TX) for a, _ in L6], [t for t, _ in COL]).save(f'{OUT}/3_outras_animacoes.jpg', quality=86)
Q = json.load(open(f'{D3}/quadros.json')); grade(lambda l, c: V3[f'{"hdt"[l]}K{c}_perfil'], [(a, TX) for a, _ in Q], [t for t, _ in COL]).save(f'{OUT}/4_kq_e_o.jpg', quality=84); print('MONTAR_OK')
