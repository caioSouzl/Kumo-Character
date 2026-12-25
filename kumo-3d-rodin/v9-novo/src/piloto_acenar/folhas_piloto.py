"""Imagens do piloto de O_Acenar (só leitura). python3 src/piloto_acenar/folhas_piloto.py <pasta pa> <quatro_criterios.json> <pasta de saída>
Fotos: Godot (foto_lista.gd). Silhuetas: desenhadas a partir da malha gravada no Godot. Faixas e números: md_<versao>.npz e quatro_criterios.json."""
import sys, json; sys.path.insert(0, 'src/piloto_acenar'); from modelo import *; from PIL import Image, ImageDraw, ImageFont
D, J, O = sys.argv[1:4]; R = json.load(open(J)); V = ('G25', 'g1', 'p1'); NV = ('G25', 'Corrigida', 'Piloto'); AR = {'G25': 'G25', 'g1': 'corrigida', 'p1': 'piloto'}; COR = ('#257de0', '#c9500f', '#7b3fc4'); TX, T2, VM, AM, CZ, VD = '#191919', '#666666', '#dc3c3d', '#eda100', '#dfe3e8', '#0a7d33'; L = 1080; W = 350; X = lambda c: 10 + c * 355
f = lambda t, b=0: ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if b else ""}.ttf', t); num = lambda x, n=0: f'{x:.{n}f}'.replace('.', ',')
class Folha:
    def __init__(s, titulo, sub): s.p = []; s.y = 0; s.txt(titulo, 32, 1); s.txt(sub, 21, 0, T2); s.y += 8
    def add(s, fn, h): s.p.append((s.y, fn)); s.y += h
    def txt(s, t, tam=22, b=0, cor=TX, x=12):
        for l in t.split('\n'): s.add(lambda d, g, y, l=l: d.text((x, y + 6), l, font=f(tam, b), fill=cor), int(tam * 1.42))
    def cab(s): s.add(lambda d, g, y: [d.text((X(c) + W // 2, y + 4), n, font=f(23, 1), fill=COR[c], anchor='ma') for c, n in enumerate(NV)], 38)
    def fotos(s, ims, legs=None, cores=None):
        s.add(lambda d, g, y: [g.paste(im, (X(c), y)) for c, im in enumerate(ims)], ims[0].size[1] + 4)
        if legs: s.add(lambda d, g, y: [d.text((X(c) + W // 2, y + 2), q, font=f(19), fill=(cores or [TX] * 3)[c], anchor='ma') for c, q in enumerate(legs)], 32)
    def linha(s, n, h): s.txt(n, 19, 0, T2); s.add(lambda d, g, y: [d.text((X(c) + W // 2, y + 4), h(v), font=f(23, 1), fill=TX, anchor='ma') for c, v in enumerate(V)], 42)
    def salvar(s, n): g = Image.new('RGB', (L, s.y + 16), 'white'); d = ImageDraw.Draw(g); [fn(d, g, y) for y, fn in s.p]; g.save(f'{O}/{n}.jpg', quality=88); print(n, g.size)
foto = lambda v, n, w=W: Image.open(f'{D}/g/{AR[v]}_{n}.jpg').convert('RGB').resize((w, w), Image.LANCZOS)
def com_mao(v, q): im = foto(v, f'{q}_0'); n = 138; m = foto(v, f'{q}_m0', n); ImageDraw.Draw(im).rectangle([0, W - n - 4, n + 3, W], fill='white'); im.paste(m, (0, W - n)); return im
A = R['acao']; T = R['trocas']; Z = {v: dict(np.load(f'{D}/md_{v}.npz')) for v in V}; k = Z['p1']['fac'] == ACAO
def palma(v): a, b = sorted(A[v]['palma para quem olha % (estimativa)'].values()); return f'{a:.0f} a {b:.0f}%' if a > 0 else 'de lado'
na_frente = lambda v, a: A[v]['silhueta'][a]['mais da metade da mão na frente da cabeça % do tempo']
# 0 resumo
F = Folha('Piloto de O_Acenar: resumo', 'As três versões, medidas no Godot com a mesma ferramenta.'); F.cab(); F.fotos([com_mao(v, 12) for v in V]); dentro = lambda v: f"{100 * (A[v]['cabeça']['entra >15'] + A[v]['cabeça']['entra 5 a 15']) / A[v]['quadros']:.0f}% do tempo"; tr = list(T)
F.txt('1. Intenção do gesto', 23, 1); F.linha('Palma para quem olha (estimativa; 100% = de frente)', palma); F.linha('Vaivém de lado', lambda v: f"{A[v]['balanço (mm, x e z)'][0] / 10:.0f} cm")
F.txt('2. Silhueta', 23, 1); F.linha('Mão legível de frente', lambda v: f"{A[v]['silhueta']['frente']['quadros com mais da metade fora %']:.0f}% do tempo")
F.txt('3. Distância entre os membros', 23, 1); F.linha('Mão ou antebraço dentro da cabeça', dentro)
F.txt('4. Transições', 23, 1); F.linha('Entra na cabeça durante a troca, no pior caso', lambda v: (lambda x: f'{num(x / 10, 1)} cm' if x > 5 else 'não entra')(max(T[t][v]['mistura']['pior dentro'] for t in tr))); F.linha('Tranco da mão ao trocar', lambda v: f"{num(max(T[t][v]['tranco máx mm'] for t in tr) / 10, 1)} cm")
F.txt('Continua em aberto: o tranco (parecido nas três) e a mão 7 cm mais baixa que na G25.', 21); F.salvar('0_resumo')
# 1 gesto
F = Folha('1. Intenção do gesto', 'O_Acenar no Godot, mesmo instante nas três versões. No quadrinho, a mão de perto.'); F.cab()
for q, t in ((0, 'Começo'), (12, 'Mão para dentro'), (18, 'Mão para fora')): F.txt(f'{t} (quadro {q})', 23, 1); F.fotos([com_mao(v, q) for v in V]); F.y += 4
F.txt('Medido nos 2 segundos da ação', 23, 1)
for n, h in (('Palma virada para quem olha (estimativa por dois métodos; 100% = de frente)', palma), ('Vaivém de lado', lambda v: f"{A[v]['balanço (mm, x e z)'][0] / 10:.0f} cm"), ('Sobe e desce', lambda v: f"{A[v]['balanço (mm, x e z)'][1] / 10:.0f} cm"), ('Altura média da mão', lambda v: f"{A[v]['altura média'] / 10:.0f} cm")): F.linha(n, h)
F.txt('O piloto recupera a palma aberta da G25 e quase o mesmo vaivém.\nO preço: a mão fica 7 cm mais baixa e a palma um pouco menos de frente.', 21); F.salvar('1_gesto')
# 2 silhueta
c = {v: Corpo(f'{D}/gd/c_{v}.npz') for v in V}; lb = {v: LBS(f'{D}/gd/m_{v}.npz', f'{D}/gd/c_{v}.npz') for v in V}; bt = {v: bits_tri(c[v]) for v in V}
def sil(v, q, ang, w=W):
    X_ = lb[v].deform(c[v].W, 2 * q, np.arange(c[v].nv)); n = 2 * w; im = imagem(c[v], X_, bt[v], ang, n, 2.1 / n, 0., .1, 1.02); g = np.full((n, n, 3), 255, np.uint8); g[im > 0] = (25, 25, 25); g[((im & 16) > 0) & ((im & (255 - 16 - 8)) > 0)] = (236, 70, 71); r = Image.fromarray(g).resize((w, w), Image.LANCZOS); ImageDraw.Draw(r).rectangle([0, 0, w - 1, w - 1], outline='#cccccc'); return r
F = Folha('2. Silhueta, nos mesmos ângulos (quadro 12)', 'Vermelho: parte da mão que não se lê pelo contorno, porque está na frente ou atrás do corpo.\nÉ só ocultação visual: não quer dizer que encosta.'); F.cab()
for g, n, a in ((0, 'De frente', 'frente'), (-40, 'Três quartos, lado direito dele', '3/4 dir'), (40, 'Três quartos, lado esquerdo dele', '3/4 esq')):
    F.txt(n, 23, 1); F.fotos([foto(v, f'12_{g}').crop((25, 0, 325, 330)).resize((W, W * 330 // 300)) for v in V] if 0 else [foto(v, f'12_{g}') for v in V]); x = [A[v]['silhueta'][a]['quadros com mais da metade fora %'] for v in V]; F.fotos([sil(v, 12, g) for v in V], [f'mão legível em {i:.0f}% do tempo' for i in x], [VM if i < 90 else VD for i in x]); F.y += 6
F.txt(f"No piloto, a 40° pelo lado direito, mais da metade da mão fica na frente da cabeça\nem {na_frente('p1', '3/4 dir'):.0f}% do tempo (nas outras duas, em {na_frente('G25', '3/4 dir'):.0f}%). Ela não encosta nem cobre o olho.", 21); F.salvar('2_silhueta')
# 3 distância
F = Folha('3. Contato, ocultação e interpenetração', 'Três coisas diferentes, medidas em separado: mão e antebraço direitos contra a cabeça.')
F.txt('Interpenetração, ao longo dos 2 segundos', 25, 1)
for i, v in enumerate(V):
    dd = Z[v]['dentro'][k][:, 1, :, 1].max(1); fo = Z[v]['folga'][k][:, 1, :, 1].min(1); n = len(dd); F.txt(NV[i], 21, 1, COR[i])
    def faixa(d, g, y, dd=dd, fo=fo, n=n):
        for j in range(n): x0 = 12 + 1056 * j / n; d.rectangle([x0, y, x0 + 1056 / n, y + 34], fill=VM if dd[j] > 15 else '#f3a5a5' if dd[j] > 5 else AM if fo[j] < 5 else CZ)
    F.add(faixa, 38); a = A[v]['cabeça']; F.txt(f"dentro da cabeça em {100 * (a['entra >15'] + a['entra 5 a 15']) / n:.0f}% do tempo" + (f", até {a['pior dentro'] / 10:.0f} cm" if a['pior dentro'] > 5 else f"; folga de {num(a['folga'][0] / 10, 1)} a {num(np.max(fo) / 10, 1)} cm"), 20); F.y += 4
def legenda(d, g, y): [(d.rectangle([12 + 262 * i, y + 4, 34 + 262 * i, y + 26], fill=q), d.text((42 + 262 * i, y + 3), t, font=f(18), fill=TX)) for i, (q, t) in enumerate(((CZ, 'livre'), (AM, 'encosta (< 5 mm)'), ('#f3a5a5', 'entra 5 a 15 mm'), (VM, 'entra mais de 15 mm')))]
F.add(legenda, 40); F.cab(); F.txt('De perto, no pior momento das antigas (quadro 28)', 23, 1); F.fotos([foto(v, '28_m0') for v in V]); F.fotos([foto(v, '28_m-40') for v in V])
F.txt('Contato intencional', 25, 1); F.txt('Nenhum. Acenar é um gesto no ar: a mão não precisa tocar em nada.\nEntão, nesta ação, todo toque é defeito.', 21)
F.txt('Ocultação visual (não é defeito por si)', 25, 1); F.txt(f"Lado direito dele: a mão e o braço tapam {num(A['G25']['silhueta']['3/4 dir']['cabeça tapada %'])}% da cabeça na G25, {num(A['g1']['silhueta']['3/4 dir']['cabeça tapada %'])}% na corrigida e {num(A['p1']['silhueta']['3/4 dir']['cabeça tapada %'])}% no piloto.\nDe perfil, nas três: pelo lado direito dele, a mão passa na frente da cabeça na maior\nparte do tempo; pelo esquerdo, fica escondida atrás na maior parte do tempo.", 21); F.salvar('3_contato_ocultacao_interpenetracao')
# 4 transições
F = Folha('4. Entrada e saída no Godot', 'Troca de 0,25 s feita pelo AnimationPlayer. Tempo desde o início da troca.'); w = 212
for a, b in (('Parado', 'O_Acenar'), ('O_Acenar', 'Parado')):
    F.txt(f'{a} → {b}', 25, 1); F.add(lambda d, g, y: [d.text((10 + i * 213 + 106, y + 2), t, font=f(19), fill=T2, anchor='ma') for i, t in enumerate(('0 s', '0,07 s', '0,13 s', '0,20 s', '0,27 s'))], 28)
    for i, v in enumerate(V):
        ims = [foto(v, f'{a}_{b}_{q}', w) for q in (0, 4, 8, 12, 16)]; F.add(lambda d, g, y, ims=ims, i=i: [g.paste(im, (10 + j * 213, y)) for j, im in enumerate(ims)] + [d.rectangle([10, y, 14 + d.textlength(NV[i], font=f(19, 1)) + 8, y + 27], fill='white'), d.text((16, y + 2), NV[i], font=f(19, 1), fill=COR[i])], w + 3)
    F.y += 6
F.txt('As 8 trocas medidas (Parado e O_Andar, entrando e saindo)', 23, 1); F.cab(); tr = list(T)
for n, h in (('Pior entrada na cabeça durante a troca', lambda v: (lambda x: f'{x / 10:.1f} cm'.replace('.', ',') if x > 5 else 'nenhuma')(max(T[t][v]['mistura']['pior dentro'] for t in tr))), ('Maior tranco da mão (mudança de velocidade em 1/60 s)', lambda v: f"{max(T[t][v]['tranco máx mm'] for t in tr) / 10:.1f} cm".replace('.', ',')), ('Maior giro da mão em 1/60 s', lambda v: f"{max(T[t][v]['giro máx por imagem'] for t in tr):.0f}°")): F.linha(n, h)
F.txt('O piloto não atravessa mais a cabeça na troca. O tranco continua nas três: a mistura começa\ne termina de repente. Fica para a investigação separada no Godot.', 21); F.salvar('4_transicoes')
