"""Folhas da investigação do foco G (fotos de fotos_ombros.py).
python3 src/juntas_ombro/compor_g.py <pasta_fotos> <pasta_saida>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2, f3 = fonte(26), fonte(19), fonte(17)
NOME = {'C_r20': 'C_r20\n(candidata)', 'G25': 'G25\n25% de\nupper_arm.L\nao ombro', 'G50': 'G50\n50% de\nupper_arm.L\nao ombro'}
LIN = ['C_r20', 'G25', 'G50']


def folha(arq, titulo, colunas, nota, TW=240, LIN=LIN):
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
def alto(arq, titulo, poses):
    col = []
    for rot, p in poses:
        col += [(f'{rot}\nalto do ombro E', p, 'alto_E', ''), (f'{rot}\nmapa', p, 'alto_E', '_mapa'),
                (f'{rot}\npescoço E', p, 'pescoco_E', ''), (f'{rot}\nmapa', p, 'pescoco_E', '_mapa')]
    return folha(arq, titulo, col, MAPA)


s = [alto('1_repouso_e_duvida.jpg', 'Alto do ombro E: repouso e O_Duvida q9 (pico de esticamento nos 4 vértices)',
          [('Repouso', 'repouso'), ('O_Duvida q9', 'O_Duvida_9')]),
     alto('2_mostrar_e_pousar.jpg', 'Braço E em movimento: O_Mostrar q12 e KQ_Pousar q10',
          [('O_Mostrar q12', 'O_Mostrar_12'), ('KQ_Pousar q10', 'KQ_Pousar_10')]),
     folha('3_braco_erguido.jpg', 'Braço E erguido: Comemorar q15 e O_Acenar q38',
           [('Comemorar q15\nalto do ombro E', 'Comemorar_15', 'alto_E', ''), ('Comemorar q15\nmapa', 'Comemorar_15', 'alto_E', '_mapa'),
            ('Comemorar q15\naxila E', 'Comemorar_15', 'axila_E', ''),
            ('O_Acenar q38\natrás do ombro E', 'O_Acenar_38', 'costas_E', ''), ('O_Acenar q38\nmapa', 'O_Acenar_38', 'costas_E', '_mapa')],
           MAPA, 340, ['C_r20', 'G25']),
     folha('4_onde_a_G25_dobra_mais.jpg', 'Quadros em que a G25 dobra mais que a C_r20, e KQ_No_Ar, em que dobra menos',
           [('KQ_Pousar q13\natrás do ombro E', 'KQ_Pousar_13', 'costas_E', ''), ('KQ_Mexer q28\natrás do ombro E', 'KQ_Mexer_28', 'costas_E', ''),
            ('KQ_Mexer q17\natrás do ombro E', 'KQ_Mexer_17', 'costas_E', ''), ('O_Agachar q15\nalto do ombro E', 'O_Agachar_15', 'alto_E', ''),
            ('KQ_No_Ar q10\natrás (melhora)', 'KQ_No_Ar_10', 'costas_E', '')], 'As dobras a mais ficam dentro do vinco que a axila já tem.', 340, ['C_r20', 'G25'])]
print('\n'.join(s))
