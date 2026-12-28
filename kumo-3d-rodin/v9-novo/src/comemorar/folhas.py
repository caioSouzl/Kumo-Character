"""Folhas das poses do Comemorar. python3 src/comemorar/folhas.py <pasta com as fotos (src/agachar/poses.py)> <pasta de saída>"""
import sys, glob; from PIL import Image, ImageDraw, ImageFont
F, O = sys.argv[1:]; ft = lambda t, b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), t); BG, TX = (225, 230, 238), (28, 36, 52); a = lambda n, v: Image.open(glob.glob(f'{F}/*/{n}_{v}.png')[0]).convert('RGBA')
P = [('Em_pe', '1. Em pé', 'como no Parado'), ('Encolhe', '2. Encolhe', 'junta força,\npunhos fechados'), ('Pula', '3. Pula', '“Consegui!”\num punho no alto'), ('Cai', '4. Cai', 'joelhos amortecem,\nbraços abrem'), ('Vibra', '5. Vibra', 'olhos fechados,\npunho para cima'), ('Assenta', '6. Assenta', 'relaxa e volta\npara a pose 1')]
c = (40, 0, 520, 700); w = 340; h = round(w * 700 / 480); I = Image.new('RGB', (w * 6 + 40, h * 3 + 140), BG); d = ImageDraw.Draw(I)
for i, (k, t, s) in enumerate(P):
    d.text((20 + i * w + w // 2, 12), t, font=ft(28), fill=TX, anchor='ma'); d.multiline_text((20 + i * w + w // 2, 54), s, font=ft(20, False), fill=TX, anchor='ma', align='center')
    for j, v in enumerate(('frente', 'tresq', 'perfil')): m = a(k, v).crop(c).resize((w, h), Image.LANCZOS); I.paste(m, (20 + i * w, 115 + j * h), m)
I.save(O + '/1_poses.jpg', quality=90)
I = Image.new('RGB', (4 * 480, 760), BG); d = ImageDraw.Draw(I)
for i, (k, t) in enumerate((('Hoje_16', 'Hoje: braços iguais, colados no rosto'), ('Pula', 'Proposta: um punho no alto, corpo inclinado'))):
    d.text((960 * i + 480, 14), t, font=ft(30), fill=TX, anchor='ma')
    for j, v in enumerate(('frente', 'tresqE')): m = a(k, v).crop(c); I.paste(m, (960 * i + 480 * j, 60), m)
I.save(O + '/2_hoje_e_proposta.jpg', quality=90)
