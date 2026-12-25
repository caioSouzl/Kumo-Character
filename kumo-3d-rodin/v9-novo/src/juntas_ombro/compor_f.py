"""Folhas da investigação do foco F (fotos de fotos_ombros.py).
python3 src/juntas_ombro/compor_f.py <pasta_fotos> <pasta_saida>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2, f3 = fonte(26), fonte(19), fonte(17)
NOME = {'C_r20': 'C_r20\n(candidata)', 'F25c': 'F25c\n25% ao peito', 'F50c': 'F50c\n50% ao peito',
        'F50': 'F50\n50% ao pescoço\ne peito', 'F100': 'F100\n100% ao pescoço\ne peito'}
LIN = ['C_r20', 'F25c', 'F50c', 'F50', 'F100']


def folha(arq, titulo, colunas, nota, TW=240):
    LAB = 170; W = LAB + len(colunas) * TW; H = 110 + len(LIN) * TW + 30 + 24 * (nota.count('\n') + 1)
    g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g); d.multiline_text((12, 10), titulo, font=f1, fill='black')
    for i, (t, *_) in enumerate(colunas): d.multiline_text((LAB + i * TW + TW // 2, 58), t, font=f3, fill='black', anchor='ma', align='center')
    y = 110
    for r in LIN:
        d.multiline_text((LAB // 2, y + TW // 2), NOME[r], font=f2, fill='black', anchor='mm', align='center')
        for i, (_, p, v, s) in enumerate(colunas):
            g.paste(Image.open(f'{F}/{r}_{p}_{v}{s}.png').convert('RGB').resize((TW, TW), Image.LANCZOS), (LAB + i * TW, y))
        y += TW
    d.multiline_text((12, y + 12), nota, font=f3, fill='black'); g.save(f'{OUT}/{arq}', quality=88); return f'{OUT}/{arq}'


MAPA = 'Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%). Cabeça transparente só na foto.'
def pescoco(arq, titulo, poses):
    col = []
    for rot, p in poses:
        col += [(f'{rot}\npescoço pela frente', p, 'pescoco_D', ''), (f'{rot}\nmapa', p, 'pescoco_D', '_mapa'),
                (f'{rot}\npescoço por trás', p, 'pescoco_D_tras', ''), (f'{rot}\nmapa', p, 'pescoco_D_tras', '_mapa')]
    return folha(arq, titulo, col, MAPA)


s = [pescoco('1_repouso_e_trote_q0.jpg', 'Base do pescoço D: repouso e KQ_Trotar q0 (pico do trote no diagnóstico)',
             [('Repouso', 'Parado_0'), ('KQ_Trotar q0', 'KQ_Trotar_0')]),
     pescoco('2_trote_q7_e_lingua.jpg', 'Maior giro do pescoço: KQ_Trotar q7 e Lingua_Lancar q10',
             [('KQ_Trotar q7', 'KQ_Trotar_7'), ('Lingua_Lancar q10', 'Lingua_Lancar_10')]),
     pescoco('3_ombro_erguido.jpg', 'Maior movimento do ombro D: O_Duvida q13 e KQ_Pousar q11',
             [('O_Duvida q13', 'O_Duvida_13'), ('KQ_Pousar q11', 'KQ_Pousar_11')]),
     folha('4_ombro_e_costas.jpg', 'Vizinhos: alto do ombro D e costas',
           [('KQ_Trotar q0\nalto do ombro', 'KQ_Trotar_0', 'alto_D', ''), ('KQ_Trotar q0\nmapa', 'KQ_Trotar_0', 'alto_D', '_mapa'),
            ('O_Duvida q13\nalto do ombro', 'O_Duvida_13', 'alto_D', ''), ('O_Duvida q13\nmapa', 'O_Duvida_13', 'alto_D', '_mapa'),
            ('KQ_Trotar q7\ncostas', 'KQ_Trotar_7', 'tras', ''), ('O_Duvida q13\ncostas', 'O_Duvida_13', 'tras', '')], MAPA)]
print('\n'.join(s))
