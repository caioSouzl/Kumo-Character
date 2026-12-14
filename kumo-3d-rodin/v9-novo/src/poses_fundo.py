"""Fundo liso da cor de cada pose sob os PNGs transparentes de poses_instagram.py.   python3 src/poses_fundo.py <pasta>"""
import sys, os, json
from PIL import Image
P = sys.argv[1]
for nome, cor in json.load(open(os.path.join(P, 'fundos.json'))).items():
    im = Image.open(os.path.join(P, f'kumo_{nome.lower()}_alfa.png')).convert('RGBA')
    fundo = Image.new('RGBA', im.size, tuple(int(c * 255) for c in cor) + (255,))
    Image.alpha_composite(fundo, im).convert('RGB').save(os.path.join(P, f'kumo_{nome.lower()}.png'))
    print('FUNDO', nome)
