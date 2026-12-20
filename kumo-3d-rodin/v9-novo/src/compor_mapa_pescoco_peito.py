"""Junta os mapas de src/mapa_pescoco_peito.py (pasta img/) numa grade: original, e1e5 e teste hc. python3 src/compor_mapa_pescoco_peito.py"""
from PIL import Image, ImageDraw, ImageFont
import sys
def grade(arqs, linhas, colunas, out, titulo):
    w=h=360; pad=34; lw=150
    im=Image.new('RGB',(lw+w*len(colunas), pad*2+h*len(linhas)),'white'); d=ImageDraw.Draw(im)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17); fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',19)
    except Exception: f=fb=ImageFont.load_default()
    d.text((10,6),titulo,fill='black',font=fb)
    for j,c in enumerate(colunas): d.text((lw+j*w+10,pad+4),c,fill='black',font=f)
    for i,(rot,pref) in enumerate(linhas):
        d.text((8,pad*2+i*h+h//2-10),rot,fill='black',font=fb)
        for j,suf in enumerate(arqs):
            im.paste(Image.open(f'img/{pref}_{suf}.png').convert('RGB'),(lw+j*w,pad*2+i*h))
    im.save(out,quality=88)
L=[('Original','orig_copia'),('e1e5','e1e5_copia'),('Teste hc','hc_1.03_0.20')]
grade(['esticamento_giro_24_tras_D','esticamento_frente_24_lado_D','esticamento_lado_D_24_tras'],L,
      ['Giro 24° (como no trote)','Frente 24°','Inclina p/ direita 24°'],'pescoco_peito_esticamento_24.jpg',
      'Pescoço girando 24°, cabeça estabilizada. Vermelho = estica, azul = encolhe (cor cheia = 60%)')
grade(['movel_movel_tras_D','movel_movel_lado_D','movel_movel_frente'],L,['Trás e direita','Lado direito','Frente'],
      'pescoco_peito_parte_movel.jpg','Parte que gira com o pescoço (neck + head): azul = gira, claro = fica com o peito e os ombros')
