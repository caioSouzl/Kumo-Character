"""Monta as folhas de comparação e1e5 × teste hc a partir das fotos de fotos_pescoco_hc.py.
python3 src/compor_fotos_pescoco_hc.py <pasta_fotos> <pasta_saida>"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
M = json.load(open(f'{F}/e1e5_medidas.json'))['poses']
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2 = fonte(30), fonte(24)
TW, TH = 330, 346; LAB = 120; VIS = (('frente', 'Frente'), ('lado', 'Lado'), ('tras', 'Trás'))
ROT = (('e1e5', 'e1e5'), ('hc', 'Teste hc'))
def folha(poses, nome):
    H = sum(52 + 2 * TH for _ in poses) + 46; W = LAB + 3 * TW
    g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g); y = 0
    for i, (_, t) in enumerate(VIS): d.text((LAB + i * TW + TW // 2, 10), t, font=f2, fill='black', anchor='ma')
    y = 46
    for p in poses:
        d.rectangle([0, y, W, y + 50], fill=(235, 235, 235)); d.text((12, y + 10), M[p]['titulo'], font=f1, fill='black'); y += 52
        for r, rt in ROT:
            d.text((LAB // 2, y + TH // 2), rt, font=f2, fill='black', anchor='mm')
            for i, (v, _) in enumerate(VIS):
                g.paste(Image.open(f'{F}/{r}_{p}_{v}.png').convert('RGB').resize((TW, TH), Image.LANCZOS), (LAB + i * TW, y))
            y += TH
    g.save(f'{OUT}/{nome}.jpg', quality=88); return f'{OUT}/{nome}.jpg'
saidas = [folha(['repouso', 'giro16', 'giro24'], '1_repouso_e_giro'),
          folha(['giro24_estab', 'lado24_estab'], '2_cabeca_estabilizada'),
          folha(['trote_a', 'trote_b'], '3_trote'),
          folha(['bracos150', 'aceno'], '4_bracos_levantados')]
# mapas de esticamento: uma linha por pose, e1e5 | hc
mp = [p for p in M if p != 'repouso']; MW, MH = 400, 419
g = Image.new('RGB', (2 * MW, 46 + len(mp) * (44 + MH) + 50), 'white'); d = ImageDraw.Draw(g)
for i, (_, t) in enumerate(ROT): d.text((i * MW + MW // 2, 10), t, font=f2, fill='black', anchor='ma')
y = 46
for p in mp:
    d.rectangle([0, y, 2 * MW, y + 42], fill=(235, 235, 235)); d.text((10, y + 9), M[p]['titulo'], font=fonte(22), fill='black'); y += 44
    for i, (r, _) in enumerate(ROT): g.paste(Image.open(f'{F}/{r}_{p}_mapa.png').convert('RGB').resize((MW, MH), Image.LANCZOS), (i * MW, y))
    y += MH
d.text((10, y + 12), 'Vermelho: estica · Azul: encolhe (até 60%) · vista de trás em 3/4', font=fonte(20), fill='black')
g.save(f'{OUT}/5_mapas_esticamento.jpg', quality=88); saidas.append(f'{OUT}/5_mapas_esticamento.jpg')
print('\n'.join(saidas))
