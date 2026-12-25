"""Folhas do fechamento da parte superior (fotos de fotos_ombros.py).
python3 src/juntas_ombro/compor_fechamento.py <pasta_fotos> <pasta_saida>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
P = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f1, f2, f3 = (ImageFont.truetype(P, t) if os.path.exists(P) else ImageFont.load_default() for t in (26, 19, 17))
LIN = [('original', 'V9-O\noriginal'), ('e1e6', 'e1e6\n(oficial)'), ('G25', 'G25\n(candidata)')]; TW = 340


def folha(arq, titulo, vis, nota):
    col = [('Parado', 'Parado_0'), ('O_Acenar q38', 'O_Acenar_38'), ('KQ_No_Ar q10', 'KQ_No_Ar_10'), ('Comemorar q14', 'Comemorar_14'), ('O_Agachar q15', 'O_Agachar_15')]
    g = Image.new('RGB', (150 + len(col) * TW, 90 + 3 * TW + 44), 'white'); d = ImageDraw.Draw(g); d.text((12, 10), titulo, font=f1, fill='black')
    for i, (t, p) in enumerate(col):
        d.text((150 + i * TW + TW // 2, 60), t, font=f3, fill='black', anchor='ma')
        for r, (k, _) in enumerate(LIN): g.paste(Image.open(f'{F}/{k}_{p}_{vis}.png').convert('RGB').resize((TW, TW), Image.LANCZOS), (150 + i * TW, 90 + r * TW))
    for r, (_, n) in enumerate(LIN): d.multiline_text((75, 90 + r * TW + TW // 2), n, font=f2, fill='black', anchor='mm', align='center')
    d.text((12, 100 + 3 * TW), nota, font=f3, fill='black'); g.save(f'{OUT}/{arq}', quality=88)


MAPA = 'Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%). Cabeça transparente só na foto.'
folha('1_frente.jpg', 'Parte superior de frente', 'frente', 'Mesmos quadros e câmera nas três versões.')
folha('2_axila_direita.jpg', 'Ombro e axila direitos', 'axila_D', 'Cabeça transparente só na foto.')
folha('3_axila_direita_mapa.jpg', 'Ombro e axila direitos: mapa de esticamento', 'axila_D_mapa', MAPA)
folha('4_costas.jpg', 'Costas', 'tras', 'Cabeça transparente só na foto.')
