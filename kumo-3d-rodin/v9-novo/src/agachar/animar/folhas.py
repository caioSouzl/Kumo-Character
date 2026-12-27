"""Folhas das poses principais. python3 src/agachar/animar/folhas.py <pasta das fotos (uma por pose)> <pasta antes/agora das mãos> <pasta de saída>"""
import sys, json; from PIL import Image, ImageDraw, ImageFont
F, M, O = sys.argv[1:]; ft = lambda t, b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), t); BG, TX = (225, 230, 238), (28, 36, 52)
P = [('Em_pe', '1. Em pé', 'como no Parado'), ('Prepara', '2. Prepara', 'olha para baixo,\njoelhos soltam'), ('Desce', '3. Desce', 'quadril vai para trás,\nmãos buscam os joelhos'), ('Chega', '4. Chega', 'ponto mais baixo,\na cabeça sente o peso'), ('Fica', '5. Fica', 'mãos apoiadas,\nolhar para a frente'), ('Empurra', '6. Empurra', 'cabeça sobe primeiro,\nmãos começam a soltar'), ('Sobe', '7. Sobe', 'braços se soltam,\nvolta para a pose 1')]
def abre(n, w, corte): m = Image.open(n).crop(corte); return m.resize((w, round(m.height * w / m.width)), Image.LANCZOS)
c = (20, 40, 480, 690); w = 330; h = round(w * 650 / 460); I = Image.new('RGB', (w * 7 + 40, h * 3 + 150), BG); d = ImageDraw.Draw(I)
for a, (k, t, s) in enumerate(P):
    d.text((20 + a * w + w // 2, 12), t, font=ft(27), fill=TX, anchor='ma'); d.multiline_text((20 + a * w + w // 2, 52), s, font=ft(19, False), fill=TX, anchor='ma', align='center')
    for b, v in enumerate(('frente', 'tresq', 'perfil')): m = abre(f'{F}/{k}/{k}_{v}.png', w, c); I.paste(m, (20 + a * w, 115 + b * h), m)
I.save(O + '/1_poses.jpg', quality=90)
I = Image.new('RGB', (560 * 3, 2 * 575), BG); d = ImageDraw.Draw(I)
for a, (k, t) in enumerate((('Antes', 'Antes: só as pontas dos dedos tocavam'), ('Agora', 'Agora: dedos apoiados, pés sem sair do lugar'))):
    d.text((20, a * 575 + 12), t, font=ft(28), fill=TX)
    for b, v in enumerate(('frente', 'tresq', 'tresqE')): m = Image.open(f'{M}/{k}/{k}_{v}.png'); I.paste(m, (b * 560, a * 575 + 52), m)
I.save(O + '/2_maos.jpg', quality=90)
