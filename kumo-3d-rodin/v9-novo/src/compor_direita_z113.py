"""Monta as folhas da inclinação para a direita em z 1,13 (direita_z113_fotos.py). python3 src/compor_direita_z113.py <pasta_fotos> <pasta_saida>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2 = fonte(28), fonte(22)
POSES = (('repouso', 'repouso'), ('incl_dir_8', '8°'), ('incl_dir_16', '16°'), ('incl_dir_24', '24°'))
def folha(vis, nome, titulo, cols=POSES, linhas=(('e1e5', 'e1e5'), ('e1e6', 'candidato\n(hc)')), TW=330, TH=346):
    LAB = 150; W = LAB + len(cols) * TW; H = 60 + 44 + len(linhas) * TH + 40
    g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g); d.text((12, 14), titulo, font=f1, fill='black')
    for i, (_, t) in enumerate(cols): d.text((LAB + i * TW + TW // 2, 64), t, font=f2, fill='black', anchor='ma')
    y = 104
    for r, t in linhas:
        d.multiline_text((LAB // 2, y + TH // 2), t, font=f2, fill='black', anchor='mm', align='center')
        for i, (p, _) in enumerate(cols):
            g.paste(Image.open(f'{F}/{r}_{p}_{vis}.png').convert('RGB').resize((TW, TH), Image.LANCZOS), (LAB + i * TW, y))
        y += TH
    d.text((12, y + 8), 'Faixa vermelha: pele com z de repouso 1,125 a 1,135 (acompanha a pele). Cabeça transparente só na foto.', font=fonte(18), fill='black')
    g.save(f'{OUT}/{nome}.jpg', quality=90); return f'{OUT}/{nome}.jpg'
s = [folha('close_dir', '1_close_direito', 'Inclinação para a direita: close do lado direito (lado que fecha)'),
     folha('sc_dir', '2_lado_direito', 'Inclinação para a direita: lado direito'),
     folha('sc_frente', '3_frente_pescoco', 'Inclinação para a direita: frente do pescoço'),
     folha('frente', '4_frente_inteira', 'Inclinação para a direita: frente, com a cabeça'),
]
g = Image.new('RGB', (2 * 460 + 20, 60 + 40 + 482 + 70), 'white'); d = ImageDraw.Draw(g)
d.text((12, 14), 'Esticamento a 24° para a direita', font=f1, fill='black')
for i, (r, t) in enumerate((('e1e5', 'e1e5'), ('e1e6', 'candidato (hc)'))):
    d.text((10 + i * 470 + 230, 64), t, font=f2, fill='black', anchor='ma')
    g.paste(Image.open(f'{F}/{r}_incl_dir_24_close_dir_mapa.png').convert('RGB').resize((460, 482), Image.LANCZOS), (10 + i * 470, 100))
d.text((12, 100 + 482 + 10), 'Vermelho estica, azul encolhe (cor cheia = 60%). Close do lado direito,', font=fonte(18), fill='black')
d.text((12, 100 + 482 + 34), 'cabeça transparente só na foto.', font=fonte(18), fill='black')
g.save(f'{OUT}/5_mapa_24.jpg', quality=90); s.append(f'{OUT}/5_mapa_24.jpg')
print('\n'.join(s))
