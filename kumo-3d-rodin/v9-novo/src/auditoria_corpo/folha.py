from PIL import Image, ImageDraw, ImageFont
f = lambda t: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', t)
def folha(arq, titulo, colunas, linhas, foto, T=300, rodape='', margem=150, corte=None):
    """linhas: [(rótulo)], colunas: [rótulo], foto(l, c) → caminho"""
    g = Image.new('RGB', (margem + len(colunas) * T, 78 + len(linhas) * T + (34 if rodape else 0)), 'white'); d = ImageDraw.Draw(g); d.text((12, 10), titulo, font=f(24), fill='black')
    for i, c in enumerate(colunas): d.text((margem + i * T + T // 2, 52), c, font=f(15), fill='black', anchor='ma')
    for j, l in enumerate(linhas):
        d.multiline_text((margem // 2, 78 + j * T + T // 2), l, font=f(15), fill='black', anchor='mm', align='center')
        for i in range(len(colunas)):
            p = foto(j, i)
            if p: g.paste(Image.open(p).convert('RGB').resize((T, T), Image.LANCZOS), (margem + i * T, 78 + j * T))
    if rodape: d.text((12, 86 + len(linhas) * T), rodape, font=f(15), fill='black')
    g.save(arq, quality=88)
