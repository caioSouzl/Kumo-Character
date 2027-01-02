"""Monta as folhas do agachar fundo: hoje x simulação. ENTERRADO_SO=<enterrado.so> python3 src/agachar/fundo/folhas.py <c_versao.npz> <fotos do corpo> <fotos das pernas> <fotos dos passos, hoje> <fotos dos passos, simulação> <passos.npz> <caminho.npz> <simulacao.npz> <saida>
  Fotos de poses.py com malha=: h = hoje, n = simulação, 00 a 24 = passo da descida. Corpo em 1140x1020 (escala 2.07, alvo 0.84); pernas em 760x600 (escala 0.98, alvo 0.30); passos em 600x480 (escala 0.82, alvo 0.31). Grava também <saida>/corte.json, com a área vermelha das duas pernas."""
import sys, os, json; sys.path[:0] = ['src/auditoria_corpo', os.path.dirname(os.path.abspath(__file__))]; from corpo import *; from corte import segs, voltas2; from PIL import Image, ImageDraw, ImageFont
CO, C, G, PH, PN, PA, CAM, SIM, OUT = sys.argv[1:10]; c = Corpo(CO); Z, K, S_ = np.load(PA), np.load(CAM), np.load(SIM); F = lambda t, b=True: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", t)
FU, FA, TX, CZ, VD, VM, LI = (226, 231, 239), (218, 224, 234), (28, 34, 46), (96, 106, 124), (22, 122, 66), (196, 44, 44), (150, 158, 172); NO = {'h': 'Hoje', 'n': 'Simulação do joelho novo'}; COR = {'h': TX, 'n': VD}; e = 76


def rotulo(S, x, y, alt, r, cor=TX, t=36): tx = Image.new('RGBA', (alt, e), (0, 0, 0, 0)); ImageDraw.Draw(tx).text((alt / 2, e / 2), r, fill=cor, font=F(t), anchor='mm'); tx = tx.rotate(90, expand=True); S.paste(tx, (x, y), tx)
def cola(S, f, x, y): im = Image.open(f).convert('RGBA'); S.paste(im, (x, y), im); return im.size


def corpo():   # cada coluna fica do tamanho do Kumo, com uma folga
    t, g = 84, 26; V = [('frente', 'Frente'), ('perfil', 'Perfil'), ('tresq', 'Três quartos')]; im = {(k, v): Image.open(f'{C}/{k}24_{v}.png').convert('RGBA') for k in 'hn' for v, _ in V}; cx = {q: i.getchannel('A').point(lambda a: 255 * (a > 8)).getbbox() for q, i in im.items()}
    y0, y1 = min(b[1] for b in cx.values()) - g, max(b[3] for b in cx.values()) + g; h = y1 - y0; X = [(min(cx[k, v][0] for k in 'hn') - g, max(cx[k, v][2] for k in 'hn') + g) for v, _ in V]; L = [e + sum(b - a for a, b in X[:i]) for i in range(4)]; S = Image.new('RGB', (L[3], t + 2 * h + 118), FU); d = ImageDraw.Draw(S)
    for i, ((v, r), (a, b)) in enumerate(zip(V, X)):
        if i % 2: d.rectangle([L[i], 0, L[i + 1], t + 2 * h], fill=FA)
        d.text(((L[i] + L[i + 1]) / 2, t / 2 + 4), r, fill=TX, font=F(40), anchor='mm')
        for j, k in enumerate('hn'): f = im[k, v].crop((a, y0, b, y1)); S.paste(f, (L[i], t + j * h), f)
    d.line([(0, t + h), (S.width, t + h)], fill=LI, width=3); [rotulo(S, 0, t + j * h, h, NO[k], COR[k], 34) for j, k in enumerate('hn')]
    for i, s in enumerate(('A mesma pose nas duas linhas. Só as pernas mudam.', 'Embaixo é uma simulação: o joelho novo ainda não existe no modelo.')): d.text((S.width / 2, S.height - 84 + 44 * i), s, fill=CZ, font=F(29, False), anchor='mm')
    S.save(f'{OUT}/1_hoje_e_simulacao.jpg', quality=91); print(S.size)


def ossos(k, l):   # quadril, joelho (ponta da coxa, começo da canela) e tornozelo nesta pose
    if k == 'h': nm = [str(x) for x in K['nomes']]; f = lambda b, p: K['M'][-1][nm.index(b)][:3, :3] @ p + K['M'][-1][nm.index(b)][:3, 3]; j = f(f'shin.{l}', c.cab[f'shin.{l}']); return f(f'thigh.{l}', c.cab[f'thigh.{l}']), j, j, f(f'foot.{l}', c.cab[f'foot.{l}'])
    on = [str(x) for x in S_['novos']]; J = S_['artic']['LR'.index(l)]; f = lambda b, p: S_['MN'][-1][on.index(f'{b}.{l}')][:3, :3] @ (np.array(p) / 1000) + S_['MN'][-1][on.index(f'{b}.{l}')][:3, 3]; return f('coxa', J[0]), f('coxa', J[1]), f('canela', J[1]), f('canela', J[2])


def corte(k, l, w, h, esc=.62, q=2):   # a perna cortada ao meio, vista de lado; vermelho = um pedaço do corpo dentro de outro
    H1, K1, _, _ = ossos('n', l); u = (K1 - H1) * [1, 1, 0]; u /= np.linalg.norm(u); n = np.cross(u, [0, 0, 1]); W, A = w * q, h * q; m = esc / W; x0 = H1 @ u - .185; xs, ys = x0 + (np.arange(W) + .5) * m, .47 - (np.arange(A) + .5) * m
    V = np.abs(voltas2(segs(Z[f'{k}24'].astype(float), c.T, H1, n), u, xs, ys[::-1]))[::-1]; I = np.zeros((A, W, 4), np.uint8); I[V >= 1] = (150, 205, 130, 255); bo = np.zeros_like(V, bool); X = V >= 1; bo[1:-1, 1:-1] = X[1:-1, 1:-1] & ~(X[:-2, 1:-1] & X[2:, 1:-1] & X[1:-1, :-2] & X[1:-1, 2:]); I[V >= 2] = (214, 56, 48, 255); I[bo] = (70, 120, 60, 255); im = Image.fromarray(I); d = ImageDraw.Draw(im); p = lambda P: (((P @ u) - x0) / m, (.47 - P[2]) / m); a, b, b2, f = ossos(k, l)
    for r, s in ((a, b), (b2, f)): d.line([p(r), p(s)], fill=(40, 48, 62, 255), width=9 * q); [d.ellipse([p(z)[0] - 11 * q, p(z)[1] - 11 * q, p(z)[0] + 11 * q, p(z)[1] + 11 * q], fill=(245, 247, 250, 255), outline=(40, 48, 62, 255), width=4 * q) for z in (r, s)]
    return im.resize((w, h), Image.LANCZOS), round(float((V >= 2).sum()) * m * m * 1e4)


def pernas():
    w, h, t = 760, 600, 76; areas = {}; S = Image.new('RGB', (e + 3 * w, t + 2 * h + 120), FU); d = ImageDraw.Draw(S)
    for i, r in enumerate(('Perfil', 'Três quartos', 'Perna esquerda cortada ao meio')):
        if i % 2: d.rectangle([e + i * w, 0, e + i * w + w, t + 2 * h], fill=FA)
        d.text((e + i * w + w / 2, t / 2 + 4), r, fill=TX, font=F(42 if i < 2 else 36), anchor='mm')
    for j, k in enumerate('hn'):
        for i, v in enumerate(('perfil', 'tresq')): cola(S, f'{G}/{k}24_{v}.png', e + i * w, t + j * h)
        im, a = corte(k, 'L', w, h); S.paste(im, (e + 2 * w, t + j * h), im); areas[k] = {'E': a, 'D': corte(k, 'R', w, h)[1]}; print('corte', k, areas[k], 'cm2')
    d.line([(0, t + h), (S.width, t + h)], fill=LI, width=3); [rotulo(S, 0, t + j * h, h, NO[k], COR[k], 36 if k == 'h' else 34) for j, k in enumerate('hn')]
    for i, s in enumerate(('Vermelho: uma parte dentro da outra. Traços escuros: os ossos. Hoje eles se encontram num ponto só.', 'Na simulação, a ponta da coxa se separa da canela, como no vídeo, e a carne amassa em vez de atravessar.')): d.text((S.width / 2, S.height - 88 + 48 * i), s, fill=CZ, font=F(32, False), anchor='mm')
    S.save(f'{OUT}/2_pernas_por_dentro.jpg', quality=90); print(S.size); json.dump({{'h': 'hoje', 'n': 'novo'}[k]: v for k, v in areas.items()}, open(f'{OUT}/corte.json', 'w'), indent=1)   # cm² de corpo dentro de corpo, na perna cortada ao meio


def passos():
    w, h, t = 600, 480, 76; N = {'06': 'Começo', '12': 'Meio', '18': 'Quase lá', '24': 'No fundo'}; S = Image.new('RGB', (e + 4 * w, t + 2 * h + 74), FU); d = ImageDraw.Draw(S)
    for i, n in enumerate(N):
        if i % 2: d.rectangle([e + i * w, 0, e + i * w + w, t + 2 * h], fill=FA)
        d.text((e + i * w + w / 2, t / 2 + 4), N[n], fill=TX, font=F(38), anchor='mm'); [cola(S, f'{p}/{k}{n}_perfil.png', e + i * w, t + j * h) for j, (k, p) in enumerate((('h', PH), ('n', PN)))]
    d.line([(0, t + h), (S.width, t + h)], fill=LI, width=3); [rotulo(S, 0, t + j * h, h, NO[k] if k == 'h' else 'Joelho novo', COR[k], 34) for j, k in enumerate('hn')]
    d.text((S.width / 2, S.height - 36), 'A descida em quatro momentos. Embaixo, a simulação já refeita só com o que o jogo aceita: ossos e formas corretivas.', fill=CZ, font=F(30, False), anchor='mm'); S.save(f'{OUT}/3_dobra_em_passos.jpg', quality=90); print(S.size)


os.makedirs(OUT, exist_ok=True); corpo(); pernas(); passos()
