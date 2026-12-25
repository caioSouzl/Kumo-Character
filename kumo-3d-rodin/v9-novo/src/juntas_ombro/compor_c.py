"""Folhas da investigação do foco C (fotos de fotos_ombros.py).
python3 src/juntas_ombro/compor_c.py <pasta_fotos> <pasta_saida>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2, f3 = fonte(28), fonte(20), fonte(18)
NOME = {'e1e6': 'e1e6\n(oficial)', 'A': 'só A', 'D': 'só D', 'C': 'só C', 'ABCD': 'ABCD\n(candidata)', 'C_volta': 'ABCD com C\ndo e1e6',
        'C_r15': 'ABCD + C\nraio 15 cm', 'C_r20': 'ABCD + C\nraio 20 cm'}


def folha(arq, titulo, linhas, colunas, nota, TW=250):
    """colunas: lista de (rótulo, pose, vista, sufixo)"""
    LAB = 160; W = LAB + len(colunas) * TW; H = 110 + len(linhas) * TW + 30 + 24 * (nota.count('\n') + 1)
    g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g); d.multiline_text((12, 10), titulo, font=f1 if '\n' not in titulo else f2, fill='black')
    for i, (t, *_) in enumerate(colunas): d.multiline_text((LAB + i * TW + TW // 2, 62), t, font=f3, fill='black', anchor='ma', align='center')
    y = 110
    for r in linhas:
        d.multiline_text((LAB // 2, y + TW // 2), NOME.get(r, r), font=f2, fill='black', anchor='mm', align='center')
        for i, (_, p, v, s) in enumerate(colunas):
            g.paste(Image.open(f'{F}/{r}_{p}_{v}{s}.png').convert('RGB').resize((TW, TW), Image.LANCZOS), (LAB + i * TW, y))
        y += TW
    d.multiline_text((12, y + 12), nota, font=f3, fill='black'); g.save(f'{OUT}/{arq}', quality=88); return f'{OUT}/{arq}'


MAPA = 'Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%).'
s = [folha('1_origem_da_boca.jpg', 'O_Agachar q15: origem da "boca"\nna frente da axila direita',
           ['e1e6', 'C', 'A', 'D', 'ABCD'],
           [('alto do ombro', 'O_Agachar_15', 'alto_D', ''), ('frente da axila', 'O_Agachar_15', 'frente_D', ''),
            ('alto do ombro\nmapa', 'O_Agachar_15', 'alto_D', '_mapa')],
           'A abertura aparece com A e com D (frente da axila).\nC sozinha fica igual ao e1e6.\n' + MAPA),
     folha('2_variantes_C.jpg', 'Alto do ombro direito: ABCD e as variantes de C (A, B e D iguais)',
           ['e1e6', 'ABCD', 'C_volta', 'C_r15', 'C_r20'],
           [('Parado', 'Parado_0', 'alto_D', ''), ('Parado\nmapa', 'Parado_0', 'alto_D', '_mapa'),
            ('O_Agachar q15', 'O_Agachar_15', 'alto_D', ''), ('O_Agachar q15\nmapa', 'O_Agachar_15', 'alto_D', '_mapa'),
            ('Pular q14', 'Pular_14', 'alto_D', ''), ('Pular q14\nmapa', 'Pular_14', 'alto_D', '_mapa')], MAPA),
     folha('3_braco_erguido_e_frente.jpg', 'Braço erguido (Comemorar q14) e frente da axila',
           ['e1e6', 'ABCD', 'C_r15', 'C_r20'],
           [('Comemorar q14\nalto', 'Comemorar_14', 'alto_D', ''), ('Comemorar q14\nmapa', 'Comemorar_14', 'alto_D', '_mapa'),
            ('Comemorar q14\nfrente', 'Comemorar_14', 'frente_D', ''), ('Pular q14\nfrente', 'Pular_14', 'frente_D', ''),
            ('Pular q14\nfrente mapa', 'Pular_14', 'frente_D', '_mapa')], MAPA),
     folha('4_vizinhos.jpg', 'Regiões vizinhas: costas e axila direita por trás',
           ['e1e6', 'ABCD', 'C_r15', 'C_r20'],
           [('Parado\ncostas', 'Parado_0', 'tras', ''), ('O_Agachar q15\ncostas', 'O_Agachar_15', 'tras', ''), ('Pular q14\ncostas', 'Pular_14', 'tras', ''),
            ('Parado\naxila D atrás', 'Parado_0', 'junta_D', ''), ('O_Agachar q15\naxila D atrás', 'O_Agachar_15', 'junta_D', ''),
            ('Pular q14\naxila D atrás', 'Pular_14', 'junta_D', '')], 'Mesmos quadros e ângulos.')]
print('\n'.join(s))
