"""Folhas de comparação das junções A, B, C e D (fotos de fotos_ombros.py).
python3 src/juntas_ombro/compor_juntas.py <pasta_fotos> <pasta_saida>
Cada folha: linhas original, e1e6, variante só daquela junção e combinação ABCD; colunas Parado, O_Agachar q15 e Pular q14,
cada uma com a foto e o mapa de esticamento, no mesmo quadro e ângulo."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2, f3 = fonte(28), fonte(20), fonte(18)
POSES = (('Parado_0', 'Parado'), ('O_Agachar_15', 'O_Agachar q15'), ('Pular_14', 'Pular q14'))
JUN = {'A': ('junta_D', 'A: axila direita por trás'), 'B': ('junta_E', 'B: axila esquerda pela frente'),
       'C': ('alto_D', 'C: alto do ombro direito'), 'D': ('frente_D', 'D: frente da axila direita')}
def folha(J, TW=250):
    vis, titulo = JUN[J]
    LIN = (('orig', 'V9-O\noriginal'), ('e1e6', 'e1e6\n(oficial)'), (J, f'variante\n{J}'), ('ABCD', 'combinação\nABCD'))
    LAB = 150; W = LAB + 2 * len(POSES) * TW + 20 * (len(POSES) - 1); H = 120 + len(LIN) * TW + 50
    g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g); d.text((12, 14), titulo, font=f1, fill='black')
    for i, (_, t) in enumerate(POSES):
        x = LAB + i * (2 * TW + 20); d.text((x + TW, 60), t, font=f2, fill='black', anchor='ma')
        d.text((x + TW // 2, 90), 'foto', font=f3, fill='gray', anchor='ma'); d.text((x + TW + TW // 2, 90), 'mapa', font=f3, fill='gray', anchor='ma')
    y = 120
    for r, t in LIN:
        d.multiline_text((LAB // 2, y + TW // 2), t, font=f2, fill='black', anchor='mm', align='center')
        for i, (p, _) in enumerate(POSES):
            x = LAB + i * (2 * TW + 20)
            for k, s in enumerate(('', '_mapa')):
                g.paste(Image.open(f'{F}/{r}_{p}_{vis}{s}.png').convert('RGB').resize((TW, TW), Image.LANCZOS), (x + k * TW, y))
        y += TW
    d.text((12, y + 12), 'Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%). Cabeça transparente só na foto.', font=f3, fill='black')
    n = f'{OUT}/{ "ABCD".index(J) + 1}_juncao_{J}.jpg'; g.save(n, quality=88); return n
print('\n'.join(folha(J) for J in 'ABCD'))
