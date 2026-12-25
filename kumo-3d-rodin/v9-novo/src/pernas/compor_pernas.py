"""Folhas do diagnóstico das pernas (fotos de fotos_pernas.py). python3 src/pernas/compor_pernas.py <pasta_fotos> <pasta_saida>"""
import sys
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1:3]; P = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; f1, f2, f3 = (ImageFont.truetype(P, t) for t in (26, 18, 17)); T = 320


def folha(arq, tit, lin, col, nota):   # lin: (nome, rotulo, vista); col: 'Acao:k'
    g = Image.new('RGB', (150 + len(col) * T, 90 + len(lin) * T + 44), 'white'); d = ImageDraw.Draw(g); d.text((12, 10), tit, font=f1, fill='black')
    for i, c in enumerate(col):
        d.text((150 + i * T + T // 2, 60), 'Repouso' if c == 'repouso' else c.replace(':', ' q'), font=f3, fill='black', anchor='ma')
        for r, (_, k, v) in enumerate(lin): g.paste(Image.open(f"{F}/{k}_{c.replace(':', '_')}_{v}.png").convert('RGB').resize((T, T), Image.LANCZOS), (150 + i * T, 90 + r * T))
    for r, (n, _, _) in enumerate(lin): d.multiline_text((75, 90 + r * T + T // 2), n, font=f2, fill='black', anchor='mm', align='center')
    d.text((12, 98 + len(lin) * T), nota, font=f3, fill='black'); g.save(f'{OUT}/{arq}', quality=88)


SIM = 'Simulação só na memória: nada foi salvo nem alterado.'; MAPA = 'Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%). '
folha('1_joelho_invertido_KQ.jpg', 'Animações KQ: o joelho dobra para trás', [('Hoje\nlado D', 'G25', 'corpoD'), ('Simulação\nlado D', 'teste', 'corpoD'), ('Hoje\nlado E', 'G25', 'corpoE'), ('Simulação\nlado E', 'teste', 'corpoE')],
      ['KQ_No_Ar:24', 'KQ_Sentado:0', 'KQ_Trotar:3', 'KQ_Pousar:4', 'KQ_Sentar:22'], 'Simulação: a mesma ação sem as chaves de coxa e canela. ' + SIM)
folha('2_pe_direito.jpg', 'Pé direito: o peito do pé acompanha a canela e afunda', [('Hoje', 'G25', 'peD'), ('Mapa', 'G25', 'peD_mapa'), ('Simulação\nde peso', 'sim60', 'peD')],
      ['repouso', 'Correr:1', 'O_Correr:1', 'O_Agachar:12', 'Pular:17'], MAPA + SIM)
folha('3_pe_esquerdo.jpg', 'Pé esquerdo: mesmo defeito, mais leve', [('Hoje', 'G25', 'peE'), ('Mapa', 'G25', 'peE_mapa'), ('Simulação\nde peso', 'sim60', 'peE')],
      ['repouso', 'Correr:10', 'O_Correr:9', 'O_Agachar:14', 'Pular:18'], MAPA + SIM)
folha('4_joelhos.jpg', 'Joelhos nas animações com a dobra certa', [('Direito', 'G25', 'joelhoD'), ('Mapa D', 'G25', 'joelhoD_mapa'), ('Esquerdo', 'G25', 'joelhoE'), ('Mapa E', 'G25', 'joelhoE_mapa')],
      ['repouso', 'Correr:2', 'Comemorar:8', 'Pular:8', 'O_Agachar:14'], MAPA)
folha('5_quadril_cauda.jpg', 'Quadril e base da cauda', [('Lado E', 'G25', 'quadrilE_tras'), ('Mapa E', 'G25', 'quadrilE_tras_mapa'), ('Lado D', 'G25', 'quadrilD_tras'), ('Mapa D', 'G25', 'quadrilD_tras_mapa')],
      ['O_Agachar:14', 'KQ_No_Ar:24', 'KQ_Sentado:0', 'KQ_Levantar:7', 'KQ_Trotar:3'], MAPA + 'Nas quatro KQ, o joelho está invertido.')
folha('6_cauda_apos_joelho_KQ.jpg', 'Base da cauda, lado esquerdo: efeito de corrigir o joelho das KQ', [('Hoje', 'G25', 'quadrilE_tras'), ('Mapa\nhoje', 'G25', 'quadrilE_tras_mapa'), ('Simulação', 'teste', 'quadrilE_tras'), ('Mapa\nsimulação', 'teste', 'quadrilE_tras_mapa')],
      ['KQ_No_Ar:24', 'KQ_Trotar:3', 'KQ_Sentado:0', 'KQ_Sentar:22', 'KQ_Levantar:7'], MAPA + SIM)
