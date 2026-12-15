"""Junta os quadros da folha.py numa imagem por ação: linhas: 3/4 pela frente, frente reta, lado.  python3 montar.py <pasta> <acao,...>"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
P, AC = sys.argv[1], sys.argv[2].split(',')
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22); g = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
for nome in AC:
    linhas = [sorted(glob.glob(f'{P}/{nome}_{v}_*.png')) for v in os.environ.get('FOLHA_VISTAS', 'frente,reto,lado').split(',')]
    n = len(linhas[0]); W = Image.new('RGB', (360 * n, 40 + 480 * len(linhas)), 'white'); d = ImageDraw.Draw(W); d.text((10, 8), nome, fill='black', font=f)
    for r, fs in enumerate(linhas):
        for c, fp in enumerate(fs):
            W.paste(Image.open(fp).convert('RGB'), (360 * c, 40 + 480 * r)); d.text((360 * c + 8, 44 + 480 * r), 'q' + fp[-7:-4].lstrip('0') if not fp.endswith('000.png') else 'q0', fill='black', font=g)
    W.save(f'{P}/folha_{nome}.png')
