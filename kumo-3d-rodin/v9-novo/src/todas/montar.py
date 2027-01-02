"""Junta as fotos de filmar.py num vídeo só, em velocidade normal (24 quadros por segundo): em cada animação, corpo inteiro, perna esquerda, perna direita, braço esquerdo e braço direito.
  python3 -I src/todas/montar.py <pasta das fotos> <V9-O/animacoes.json> <saida.mp4> [parte/total]   (partes para rodar ao mesmo tempo; junte depois com ffmpeg concat)
  Animação com menos de 42 quadros passa duas vezes em cada vista. Grava também <saida>.json, com a duração de cada animação."""
import sys, os, json, glob, subprocess; from PIL import Image, ImageDraw, ImageFont
P, LJ, OUT = sys.argv[1:4]; k0, k1 = map(int, sys.argv[4].split('/')) if len(sys.argv) > 4 else (0, 1); L = json.load(open(LJ)); W, H, T = 720, 960, 80; RETO = ('O_Apontar', 'O_Duvida', 'O_Mostrar', 'O_Pensando')
NOTA = {'aprovadas': 'aprovada', 'limpas': 'sem defeito conhecido', 'ressalva': 'com ressalva', 'defeito': 'com defeito conhecido', 'refazer': 'antiga, para refazer'}
LISTA = [(a, NOTA[g['id']] + ('; braço novo, em teste' if a in RETO else '')) for g in L['grupos'] for a in g['acoes']]; LISTA.insert([a for a, _ in LISTA].index('Comemorar') + 1, ('Comemorar_2', 'em teste, com a mão antiga'))
LISTA += [(a, 'só cauda' if a[0] == 'C' else 'pose parada' if a[:4] == 'Pose' else 'só rosto') for a in sorted(os.path.basename(x) for x in glob.glob(P + '/*')) if a not in dict(LISTA)]
VISTA = {'corpo': 'Corpo inteiro', 'perna_e': 'Perna esquerda', 'perna_d': 'Perna direita', 'braco_e': 'Braço esquerdo', 'braco_d': 'Braço direito', 'corpo_costas': 'Corpo inteiro, de costas', 'cauda': 'Cauda', 'cabeca': 'Cabeça'}
F = lambda s, b='-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', s); A, B, C = F(28), F(24), F(17, ''); n = len(LISTA); I = range(k0 * n // k1, (k0 + 1) * n // k1); R = []
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for i in I:
    a, nota = LISTA[i]; tot = 0; vs = [v for v in VISTA if glob.glob(f'{P}/{a}/{v}_*.jpg')]; assert vs, a
    for v in vs:
        fs = sorted(glob.glob(f'{P}/{a}/{v}_*.jpg')); q = []
        for f in fs: S = Image.new('RGB', (W, H), (28, 34, 46)); d = ImageDraw.Draw(S); d.text((16, 14), a, fill='white', font=A); d.text((16, 52), nota, fill=(180, 190, 205), font=C); d.text((W - 16, 14), VISTA[v], fill=(255, 214, 90), font=B, anchor='ra'); d.text((W - 16, 52), f'{i + 1} de {n}', fill=(180, 190, 205), font=C, anchor='ra'); S.paste(Image.open(f), (0, T)); q.append(S.tobytes())
        o = [0] * 6 + list(range(len(q))) * (2 if 1 < len(q) < 42 else 1) + [len(q) - 1] * (30 if len(q) == 1 else 8); [ff.stdin.write(q[x]) for x in o]; tot += len(o)
    R.append([i + 1, a, nota, round(tot / 24, 2)])
ff.stdin.close(); assert ff.wait() == 0; json.dump(R, open(OUT + '.json', 'w'), ensure_ascii=False); print('MONTAR_OK', k0, len(R))
