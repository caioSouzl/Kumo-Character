"""Folhas do diagnóstico dos ombros (fotos_ombros.py e marcar_ombros.py).
python3 src/compor_diag_ombros.py <pasta_fotos> <pasta_marcas> <pasta_saida>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, M, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2, f3 = fonte(28), fonte(21), fonte(18)
POSES = (('Parado_0', 'Parado'), ('O_Agachar_15', 'O_Agachar q15'), ('Pular_14', 'Pular q14'), ('Comemorar_14', 'Comemorar q14'),
         ('KQ_Trotar_0', 'KQ_Trotar q0'), ('KQ_Pousar_9', 'KQ_Pousar q9'))
LIN = (('orig', '', 'V9-O\noriginal'), ('e1e6', '', 'e1e6'), ('orig', '_mapa', 'original\nmapa'), ('e1e6', '_mapa', 'e1e6\nmapa'))
def folha(vis, nome, titulo, TW=290):
    LAB = 140; W = LAB + len(POSES) * TW; H = 104 + len(LIN) * TW + 40
    g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g); d.text((12, 14), titulo, font=f1, fill='black')
    for i, (_, t) in enumerate(POSES): d.text((LAB + i * TW + TW // 2, 66), t, font=f2, fill='black', anchor='ma')
    y = 104
    for r, s, t in LIN:
        d.multiline_text((LAB // 2, y + TW // 2), t, font=f2, fill='black', anchor='mm', align='center')
        for i, (p, _) in enumerate(POSES):
            g.paste(Image.open(f'{F}/{r}_{p}_{vis}{s}.png').convert('RGB').resize((TW, TW), Image.LANCZOS), (LAB + i * TW, y))
        y += TW
    d.text((12, y + 8), 'Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%). Cabeça transparente só na foto.', font=f3, fill='black')
    g.save(f'{OUT}/{nome}.jpg', quality=88); return f'{OUT}/{nome}.jpg'
s = [folha('junta_D', '2_axila_D_atras', 'Axila direita, por trás: onde o braço se une ao corpo (foco A)'),
     folha('junta_E', '3_axila_E_frente', 'Axila esquerda, pela frente (foco B)'),
     folha('tras', '4_costas', 'Costas e ombros')]
g = Image.new('RGB', (1040 + 20, 1040 + 260), 'white'); d = ImageDraw.Draw(g)
d.text((12, 14), 'Focos no repouso do e1e6 (cabeça transparente só na foto)', font=f1, fill='black')
for i, (v, t) in enumerate((('frente', 'Frente'), ('tras', 'Trás'), ('axila_D_tras', 'Axila D por trás'), ('axila_E_frente', 'Axila E pela frente'))):
    x, y = 10 + (i % 2) * 520, 60 + (i // 2) * 540
    d.text((x + 6, y), t, font=f2, fill='black'); g.paste(Image.open(f'{M}/focos_{v}.png').convert('RGB'), (x, y + 26))
LEG = (((0.85, 0.1, 0.05), 'A axila D atrás (crônico)'), ((0.1, 0.3, 0.9), 'B axila E frente (crônico)'), ((0.95, 0.55, 0.05), 'C alto do ombro D (crônico)'),
       ((0.6, 0.1, 0.7), 'D frente da axila D (crônico)'), ((0.1, 0.65, 0.2), 'E costas da axila E (ocasional)'),
       ((0.95, 0.85, 0.1), 'F shoulder.R no pescoço'), ((0.05, 0.8, 0.8), 'G upper_arm.L no alto do ombro E'))
for i, (c, t) in enumerate(LEG):
    x, y = 20 + (i % 2) * 520, 60 + 2 * 540 + 10 + (i // 2) * 34
    d.rectangle([x, y + 4, x + 22, y + 26], fill=tuple(int(255 * v) for v in c)); d.text((x + 32, y + 4), t, font=f2, fill='black')
g.save(f'{OUT}/1_focos.jpg', quality=90); s.insert(0, f'{OUT}/1_focos.jpg')
print('\n'.join(s))
