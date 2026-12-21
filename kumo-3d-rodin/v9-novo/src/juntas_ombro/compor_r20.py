"""Folhas da comparação ABCD × C_r20 (fotos de fotos_ombros.py).
python3 src/juntas_ombro/compor_r20.py <pasta_fotos> <pasta_saida>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2, f3 = fonte(26), fonte(20), fonte(18)
NOME = {'e1e6': 'e1e6\n(oficial)', 'ABCD': 'ABCD', 'C_r20': 'C_r20'}
VIS = [('frente', 'frente', ''), ('costas', 'tras', ''), ('axila de lado', 'axila_D', ''),
       ('frente da axila', 'frente_D', ''), ('alto do ombro', 'alto_D', ''), ('alto do ombro\nmapa', 'alto_D', '_mapa')]


def folha(arq, titulo, linhas, colunas, nota, TW=260):
    """colunas: lista de (rótulo, pose, vista, sufixo)"""
    LAB = 150; W = LAB + len(colunas) * TW; H = 110 + len(linhas) * TW + 30 + 24 * (nota.count('\n') + 1)
    g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g); d.multiline_text((12, 10), titulo, font=f1, fill='black')
    for i, (t, *_) in enumerate(colunas): d.multiline_text((LAB + i * TW + TW // 2, 58), t, font=f3, fill='black', anchor='ma', align='center')
    y = 110
    for r in linhas:
        d.multiline_text((LAB // 2, y + TW // 2), NOME.get(r, r), font=f2, fill='black', anchor='mm', align='center')
        for i, (_, p, v, s) in enumerate(colunas):
            g.paste(Image.open(f'{F}/{r}_{p}_{v}{s}.png').convert('RGB').resize((TW, TW), Image.LANCZOS), (LAB + i * TW, y))
        y += TW
    d.multiline_text((12, y + 12), nota, font=f3, fill='black'); g.save(f'{OUT}/{arq}', quality=88); return f'{OUT}/{arq}'


MAPA = 'Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%).'
def pose(arq, titulo, p, vis=VIS, nota=MAPA):
    return folha(arq, titulo, ['ABCD', 'C_r20'], [(t, p, v, s) for t, v, s in vis], nota)


s = [pose('1_repouso.jpg', 'Repouso (Parado q0)', 'Parado_0'),
     pose('2_agachar_q15.jpg', 'O_Agachar q15', 'O_Agachar_15'),
     pose('3_pular_q14.jpg', 'Pular q14', 'Pular_14'),
     pose('4_braco_elevado.jpg', 'Braço elevado (Comemorar q14), de frente e por trás', 'Comemorar_14',
          VIS[:5] + [('axila por trás', 'junta_D', '')]),
     folha('5_boca_da_axila.jpg', 'A boca da axila direita: os quadros em que ela mais aparece',
           ['e1e6', 'ABCD', 'C_r20'],
           [('O_Agachar q15\nfrente da axila', 'O_Agachar_15', 'frente_D', ''), ('O_Agachar q15\naxila de lado', 'O_Agachar_15', 'axila_D', ''),
            ('O_Mostrar q22\nfrente da axila', 'O_Mostrar_22', 'frente_D', ''), ('O_Mostrar q22\naxila de lado', 'O_Mostrar_22', 'axila_D', ''),
            ('O_Duvida q46\nfrente da axila', 'O_Duvida_46', 'frente_D', ''), ('KQ_No_Ar q0\nfrente da axila', 'KQ_No_Ar_0', 'frente_D', '')],
           'O_Mostrar q22, O_Duvida q46 e KQ_No_Ar q0: quadros com faces mais achatadas na boca.\n'
           'O bolso não foi fechado nesta etapa.')]
print('\n'.join(s))
