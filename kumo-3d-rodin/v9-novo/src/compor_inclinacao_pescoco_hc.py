"""Monta as folhas da inspeção da inclinação (inclinacao_pescoco_hc.py). python3 src/compor_inclinacao_pescoco_hc.py <pasta_fotos> <pasta_saida>"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
F, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def fonte(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default()
f1, f2 = fonte(28), fonte(22)
LINHAS = (('e1e5', 'repouso', 'e1e5\nrepouso'), ('hc', 'repouso', 'hc\nrepouso'), ('e1e5', 'incl_esq_24', 'e1e5\ninclinado'), ('hc', 'incl_esq_24', 'hc\ninclinado'))
def folha(cols, nome, titulo, linhas=LINHAS, TW=330, TH=346):
    LAB = 130; W = LAB + len(cols) * TW; H = 60 + 44 + len(linhas) * TH
    g = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(g); d.text((12, 14), titulo, font=f1, fill='black')
    for i, (_, t) in enumerate(cols): d.text((LAB + i * TW + TW // 2, 64), t, font=f2, fill='black', anchor='ma')
    y = 104
    for r, p, t in linhas:
        d.multiline_text((LAB // 2, y + TH // 2), t, font=f2, fill='black', anchor='mm', align='center')
        for i, (v, _) in enumerate(cols):
            g.paste(Image.open(f'{F}/{r}_{p}_{v}.png').convert('RGB').resize((TW, TH), Image.LANCZOS), (LAB + i * TW, y))
        y += TH
    g.save(f'{OUT}/{nome}.jpg', quality=90); return f'{OUT}/{nome}.jpg'
s = [folha((('frente', 'Frente'), ('tras', 'Trás')), '1_frente_tras', 'Inclinação de 24° (cabeça para a esquerda do Kumo)'),
     folha((('lado_dir', 'Lado direito'), ('lado_esq', 'Lado esquerdo')), '2_lados', 'Inclinação de 24°: lados direito e esquerdo'),
     folha((('close_dir', 'Close direito'), ('close_esq', 'Close esquerdo (lado que fecha)')), '3_close_z109', 'Close em z 1,09 (faixa vermelha = corte medido)'),
     folha((('sc_frente', 'Frente'), ('sc_tras', 'Trás')), '4_sem_cabeca_frente_tras', 'Cabeça transparente (só na foto): frente e trás'),
     folha((('sc_dir', 'Lado direito'), ('sc_esq', 'Lado esquerdo (fecha)')), '5_sem_cabeca_lados', 'Cabeça transparente (só na foto): lados'),
     folha((('close_dir_mapa', 'Direito'), ('close_esq_mapa', 'Esquerdo')), '6_close_mapa', 'Esticamento no close (vermelho estica, azul encolhe)',
           linhas=(('e1e5', 'incl_esq_24', 'e1e5'), ('hc', 'incl_esq_24', 'hc')))]
# contornos: cortes horizontais da malha
A = json.load(open(f'{F}/e1e5_inclinacao.json')); B = json.load(open(f'{F}/hc_inclinacao.json'))
Z = ('1.03', '1.06', '1.09', '1.12'); S = 1100; CW = 420
g = Image.new('RGB', (2 * CW, 60 + 2 * (CW + 40) + 90), 'white'); d = ImageDraw.Draw(g)
d.text((12, 14), 'Cortes horizontais do pescoço, vistos de cima (frente para baixo)', font=fonte(22), fill='black')
for k, z in enumerate(Z):
    x0, y0 = (k % 2) * CW, 60 + (k // 2) * (CW + 40)
    d.text((x0 + 10, y0 + 4), f'z {z.replace(".", ",")}', font=f2, fill='black')
    todos = [p for c in (A['contornos']['repouso'][z], A['contornos']['incl_esq_24'][z], B['contornos']['incl_esq_24'][z]) for sg in c for p in sg]
    cx, cy = -0.07, -0.02   # eixo do pescoço
    tr = lambda p: (x0 + CW / 2 + (p[0] - cx) * S, y0 + 30 + CW / 2 - (p[1] - cy) * S * -1 * -1)
    for c, cor, wd in ((A['contornos']['repouso'][z], (150, 150, 150), 2), (A['contornos']['incl_esq_24'][z], (40, 90, 220), 3), (B['contornos']['incl_esq_24'][z], (230, 110, 20), 3)):
        for p, q in c: d.line([tr(p), tr(q)], fill=cor, width=wd)
y = 60 + 2 * (CW + 40)
for i, (t, cor) in enumerate((('repouso', (150, 150, 150)), ('e1e5 inclinado', (40, 90, 220)), ('hc inclinado', (230, 110, 20)))):
    d.line([(20 + i * 270, y + 30), (60 + i * 270, y + 30)], fill=cor, width=5); d.text((68 + i * 270, y + 18), t, font=f2, fill='black')
d.text((20, y + 56), 'Esquerda do Kumo à direita da imagem. Escala: 10 cm = 110 px; centro = eixo do pescoço', font=fonte(18), fill='black')
g.save(f'{OUT}/7_cortes.jpg', quality=92); s.append(f'{OUT}/7_cortes.jpg'); print('\n'.join(s))
