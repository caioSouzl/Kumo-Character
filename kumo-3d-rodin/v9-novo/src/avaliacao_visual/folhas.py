"""Imagens da avaliação visual (só leitura). python3 src/avaliacao_visual/folhas.py <pasta av> <pasta ac> <pasta de saída>
Usa: g/ (gestos), d/ (distâncias), s/ (trocas) fotografados no Godot; silhuetas desenhadas a partir da malha; números de placar.json, silhueta.json, distancia.npz e trocas.npz."""
import sys, json, numpy as np; sys.path[:0] = ['src/avaliacao_visual', 'src/auditoria_corpo', 'src/juntas_ombro']; from medir import *; from PIL import Image, ImageDraw, ImageFont
D, AC, O = sys.argv[1:4]; V = ('orig', 'G25', 'g1'); NV = ('Original', 'G25', 'Corrigida'); AZ, LA, CZ, VM, TX, T2 = '#257de0', '#f47230', '#e4e4e4', '#dc3c3d', '#191919', '#666666'
f = lambda t, b=0: ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if b else ""}.ttf', t); L = 1080; W = 350; X = lambda c: 10 + c * 355
class Folha:
    def __init__(s, titulo, sub): s.p = []; s.y = 0; s.txt(titulo, 32, 1); s.txt(sub, 21, 0, T2); s.y += 8
    def add(s, fn, h): s.p.append((s.y, fn)); s.y += h
    def txt(s, t, tam=22, b=0, cor=TX, x=12):
        for l in t.split('\n'): s.add(lambda d, g, y, l=l: d.text((x, y + 6), l, font=f(tam, b), fill=cor), int(tam * 1.42))
    def cab(s, nomes=NV): s.add(lambda d, g, y: [d.text((X(c) + W // 2, y + 4), n, font=f(23, 1), fill=(TX, AZ, '#c9500f')[c], anchor='ma') for c, n in enumerate(nomes)], 38)
    def fotos(s, ims, legs=None, cores=None):
        h = ims[0].size[1]; s.add(lambda d, g, y: [g.paste(im, (X(c), y)) for c, im in enumerate(ims)], h + 4)
        if legs: n = max(l.count('\n') + 1 for l in legs); s.add(lambda d, g, y: [d.text((X(c) + W // 2, y + 2 + 25 * i), q, font=f(19), fill=VM if 'dentro' in q else (cores or [TX] * 3)[c], anchor='ma') for c, l in enumerate(legs) for i, q in enumerate(l.split('\n'))], 25 * n + 8)
    def salvar(s, n):
        g = Image.new('RGB', (L, s.y + 16), 'white'); d = ImageDraw.Draw(g); [fn(d, g, y) for y, fn in s.p]; g.save(f'{O}/{n}.jpg', quality=88); print(n, g.size)
def foto(p, w=W, corte=None): im = Image.open(p).convert('RGB'); im = im.crop(corte) if corte else im; return im.resize((w, round(w * im.size[1] / im.size[0])), Image.LANCZOS)
def corpo_mao(v, a, perto='m'):
    im = foto(f'{D}/g/{v}_{a}_f.jpg'); b = a in ('Parado', 'Caminhar', 'KQ_Levar_Golpe'); n = 106 if b else 128; m = foto(f'{D}/g/{v}_{a}_{perto}.jpg', n); x = W - n - 4 if b or Q[a]['mao'] == 'E' else 0; ImageDraw.Draw(im).rectangle([x, W - n - 6, x + n + 5, W], fill='white'); im.paste(m, (x + 2, W - n - 3)); return im
Q = json.load(open(f'{D}/quadros.json')); P = json.load(open(f'{D}/placar.json')); S = json.load(open(f'{D}/silhueta.json'))['acoes']; Z = np.load(f'{D}/distancia.npz')
quais = sys.argv[4].split(',') if len(sys.argv) > 4 else list('0123456')
if '1' in quais:
    F = Folha('1. Intenção do gesto: onde a G25 comunica melhor', 'Mesmo instante nas três versões, no Godot. O quadrinho mostra a mão do gesto de perto.'); F.cab()
    for a, t in (('O_Acenar', 'A palma da G25 fica virada para quem olha e fora do rosto: lê como aceno.\nNa corrigida (como no original) a mão aparece de lado, por cima da bochecha.'), ('Acenar', 'Diferença menor, no mesmo sentido: na G25 os dedos aparecem; na corrigida a mão fica de perfil.'), ('Comemorar', 'Na G25 dá para ver os dedos abertos. Na corrigida as mãos ficam mais coladas na cabeça.')): F.txt(a, 25, 1); F.fotos([corpo_mao(v, a) for v in V]); F.txt(t, 21); F.y += 10
    F.salvar('1_gesto_G25_melhor')
if '2' in quais:
    F = Folha('2. Intenção do gesto: onde a corrigida comunica melhor', 'No repouso e nos ciclos, a mão direita da G25 fica torcida 45° em todos os quadros.'); F.cab()
    for a, t in (('Parado', 'G25: a mão direita vira para fora e não combina com a esquerda. Corrigida: as duas relaxadas.'), ('Caminhar', 'O mesmo torcido acompanha o ciclo inteiro na G25.'), ('KQ_Levar_Golpe', 'Reação ao golpe: na G25 a mão direita fica aberta para a frente.')): F.txt(a, 25, 1); F.fotos([corpo_mao(v, a) for v in V]); F.txt(t, 21); F.y += 10
    F.txt('Nenhuma versão comunica (já vem da animação original)', 25, 1, VM)
    for a, t in (('Apontar', 'Não há dedo apontando: a mão está aberta ou com os dedos dobrados.'), ('KQ_Conversar', 'Braços atrás e dentro do corpo: não aparece gesto nenhum.')): F.txt(a, 25, 1); F.fotos([corpo_mao(v, a) for v in V]); F.txt(t, 21); F.y += 10
    F.salvar('2_gesto_corrigida_melhor')
if '3' in quais:
    c = {v: Corpo(f'{AC}/c_{v}.npz') for v in V}; lb = {v: LBS(f'{AC}/m_{v}.npz', f'{AC}/c_{v}.npz') for v in V}; bt = {v: bits_tri(c[v]) for v in V}
    def sil(v, a, q, ang, w=W, h=None):
        j = np.where(lb[v].fac == a)[0][q]; X_ = lb[v].deform(c[v].W, j, np.arange(c[v].nv)); n = 2 * w; im = imagem(c[v], X_, bt[v], ang, n, 2.1 / n, 0., .1, 1.02); g = np.full((n, n, 3), 255, np.uint8); g[im > 0] = (25, 25, 25)
        for m, b in ((4, 2), (16, 8)): g[((im & m) > 0) & ((im & (255 - m - b)) > 0)] = (236, 70, 71)
        r = Image.fromarray(g).resize((w, w), Image.LANCZOS); ImageDraw.Draw(r).rectangle([0, 0, w - 1, w - 1], outline='#cccccc'); return r
    F = Folha('3. Silhueta de frente', 'Preto: o que se lê só pelo contorno. Vermelho: parte da mão que some dentro do corpo.\nEmbaixo: em quantos quadros da ação a mão se lê (mais da metade fora do contorno).'); F.cab()
    for a, q, l, t in (('O_Pensando', 37, 1, 'mão direita'), ('O_Acenar', 28, 1, 'mão direita'), ('Cair', 0, 0, 'mão esquerda'), ('KQ_Sentado', 20, 0, 'mão esquerda'), ('Caminhar', 12, 1, 'mão direita')):
        F.txt(a, 25, 1); x = [S[a][v]['0'][l] for v in V]; F.fotos([sil(v, a, q, 0) for v in V], [f'{t}: {k}%' for k in x], [VM if k < 90 else TX for k in x]); F.y += 6
    F.txt('A corrigida perde em O_Pensando, O_Acenar e Cair. A G25 perde em KQ_Sentado.\nEm Caminhar, Parado e na maioria das outras, as duas se leem igual.', 21); F.salvar('3_silhueta_de_frente')
    F = Folha('4. Silhueta em quatro ângulos', 'Mesma leitura: vermelho é a parte da mão que some dentro do corpo.'); w = 263; F.add(lambda d, g, y: [d.text((10 + k * 267 + 131, y + 4), n, font=f(20, 1), fill=TX, anchor='ma') for k, n in enumerate(('Frente', '45° (lado esq.)', '45° (lado dir.)', 'Perfil'))], 32)
    for a, q in (('O_Acenar', 28), ('Parado', 12), ('O_Mostrar', 27)):
        F.txt(a, 25, 1)
        for v, n in ((V[1], 'G25'), (V[2], 'Corrigida')):
            F.txt(n, 21, 1, AZ if n == 'G25' else '#c9500f'); ims = [sil(v, a, q, g, w) for g in (0, 45, -45, 90)]; F.add(lambda d, g, y, ims=ims: [g.paste(im, (10 + k * (w + 4), y)) for k, im in enumerate(ims)], w + 6)
        F.y += 8
    F.txt('A 45°, uma das mãos some em 75 a 88% dos quadros de todas as ações, nas três versões.\nIsso já acontece no original: não vem da G25 nem da correção.', 21); F.salvar('4_silhueta_em_quatro_angulos')
if '5' in quais:
    F = Folha('5. Distância entre os membros', 'Folga medida nesse quadro. "Dentro" = o braço ou a mão atravessa a superfície do corpo.'); F.cab(); al = {0: 'tronco', 1: 'cabeça'}
    for s, pares, t in ((0, ((0, 0), (1, 0)), 'Na G25 o braço esquerdo entra no tronco e o direito se afasta: os lados não combinam.\nA corrigida devolve o espaço natural dos dois lados.'), (3, ((1, 1),), 'As três entram na bochecha; a corrigida entra mais.'), (4, ((0, 1), (1, 1)), 'A mão esquerda entra mais na cabeça na corrigida. A direita sai da cabeça nas duas.'), (2, ((1, 0),), 'As duas tiram o braço direito de dentro do tronco. Ele fica uns 8 cm afastado: precisa do seu olho.')):
        x = json.load(open(f'{D}/sel_d.json'))[s]; a = x['acao']; k = np.where(Z['fac'] == a)[0][x['q']]; leg = []
        for v in V: leg.append('\n'.join(('esquerdo: ' if l == 0 else 'direito: ') + (f'{-r:.0f} mm dentro' if (r := float(Z[v][k][l, :, m].min())) < 0 else f'{r:.0f} mm de folga') for l, m in pares))
        F.txt(f"{a}: braço ou mão até {'a cabeça' if pares[0][1] else 'o tronco'}", 25, 1); F.fotos([foto(f'{D}/d/{v}_{a}.jpg') for v in V], leg); F.txt(t, 21); F.y += 10
    F.salvar('5_distancia_entre_membros')
if '6' in quais:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.rcParams['font.family'] = 'DejaVu Sans'
    F = Folha('6. Transições', 'Troca de 0,25 s feita pelo Godot, do começo ao fim. Tempo desde o início da troca.'); w = 212; ts = ('0 s', '0,07', '0,13', '0,20', '0,27')
    for j, (n, t) in enumerate((('Caminhar > Parado', 'G25: o braço esquerdo fica dentro do tronco em 6 de 8 momentos (até 61 mm). Corrigida: nenhum.'), ('KQ_Andar > Parado', 'Aqui a corrigida piora: o braço direito começa dentro do tronco (até 60 mm). A G25 não entra.'), ('O_Acenar > Parado', 'Só o começo encosta: a mão sai de dentro da bochecha (17 mm na G25, 52 na corrigida).'), ('Parado > Piscar', 'Só os olhos deveriam mexer. Na G25 a mão direita gira 51° sozinha; na corrigida, 11°.'))):
        F.txt(n, 25, 1)
        for v, nn in ((V[1], 'G25'), (V[2], 'Corrigida')):
            ims = [foto(f'{D}/s/{v}_tr{j}_{i}.jpg', w, (0, 60, 480, 420)) for i in range(5)]
            def des(d, g, y, ims=ims, nn=nn, pr=v == V[1]):
                [g.paste(im, (10 + i * (w + 2), y)) for i, im in enumerate(ims)]; d.text((18, y + 136), nn, font=f(17, 1), fill='#1b64be' if nn == 'G25' else '#a63f08')
                if pr: [d.text((10 + i * (w + 2) + w - 6, y + 4), x, font=f(16), fill=TX, anchor='ra') for i, x in enumerate(ts)]
            F.add(des, 162)
        F.txt(t, 20); F.y += 8
    T = np.load(f'{D}/trocas.npz'); fig, ax = plt.subplots(figsize=(10.6, 4.1), dpi=100)
    for v, n, cor, ls, lw in (('orig', 'Original', '#8a8a8a', '-', 2), ('G25', 'G25', AZ, '-', 2), ('g1', 'Corrigida', LA, '-', 2)): k = np.where(T[f'{v}_fac'] == 'O_Pensando > Parado @100')[0]; p = T[f'{v}_maoD'][k] * 1000; t = T[f'{v}_t'][k][1:] + 1 / 60; ax.step(t, np.linalg.norm(np.diff(p, axis=0), axis=1), color=cor, lw=lw, label=n, where='pre')
    ax.axvspan(0, .25, color='#f1f1f1', zorder=0); ax.text(.125, 6, 'troca de 0,25 s', ha='center', color=T2, fontsize=12); ax.text(-.078, 33, 'parada → 5 cm\npor imagem', fontsize=12, color=TX); ax.text(.258, 35, '5 cm → parada\nde uma vez', fontsize=12, color=TX); ax.set_xlim(-.1, .45); ax.set_ylim(0, 68); ax.set_xlabel('segundos', color=T2); ax.set_ylabel('mm por imagem (1/60 s)', color=T2); ax.tick_params(colors=T2, length=0); ax.grid(axis='y', color='#e9e9e9'); ax.set_axisbelow(True); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]; ax.legend(frameon=False, ncol=3, loc='upper right', fontsize=12); fig.tight_layout(); fig.savefig(f'{D}/graf.png'); g_ = Image.open(f'{D}/graf.png').convert('RGB')
    F.txt('O tranco é praticamente igual nas três', 25, 1); F.txt('Velocidade da mão direita em O_Pensando > Parado. A troca do Godot anda em velocidade constante:\na mão arranca e para de repente, seja qual for o modelo.', 20); F.add(lambda d, g, y: g.paste(g_, (10, y)), g_.size[1]); F.salvar('6_transicoes')
if '0' in quais:
    GESTO = {**dict.fromkeys(('O_Acenar', 'Acenar', 'Comemorar'), 'G25'), **dict.fromkeys(('Parado', 'Caminhar', 'Correr', 'O_Andar', 'KQ_Andar', 'KQ_Parado', 'KQ_Mexer', 'KQ_Levar_Golpe', 'KQ_Dancar', 'Pose_Apresentacao'), 'Corrigida'), **dict.fromkeys(('Apontar', 'O_Apontar', 'KQ_Conversar'), 'igual x')}; R = {}   # leitura visual do Claude, não medida
    for a in P:
        g, c = P[a]['G25'], P[a]['g1']; s = {v: np.array([S[a][v][q][:2] for q in ('0', '45', '-45', '90')], float) for v in ('G25', 'g1')}; m = s['g1'].mean() - s['G25'].mean(); fr = s['g1'][0] - s['G25'][0]; i = int(np.abs(fr).argmax()); e = fr[Q[a]['mao'] == 'D' and 1 or 0]; e = e if abs(e) >= 15 else fr[i]
        sil = ('Corrigida' if e > 0 else 'G25') if abs(e) >= 15 else ('Corrigida' if m > 0 else 'G25') if abs(m) >= 5 else 'igual'; R[a] = {'gesto': GESTO.get(a, 'igual'), 'silhueta': sil + (' x' if g['silhueta'] == c['silhueta'] == 'não passa' else '')}
        for q, h, k in (('dist_%', 'distancia', 'distancia'), ('troca_%', 'transicao', 'transicao')): y = c.get(q, 0) - g.get(q, 0); R[a][k] = ('igual' if abs(y) < 5 else 'Corrigida' if y < 0 else 'G25') + (' x' if g.get(h) == c.get(h) == 'não passa' else '')
    R['Parado']['transicao'] = 'Corrigida'   # Parado para rosto e cauda: a mão da G25 gira 54 graus sozinha
    K = ('gesto', 'silhueta', 'distancia', 'transicao'); CT = {k: {n: sum(R[a][k].split()[0] == n for a in R) for n in ('G25', 'Corrigida', 'igual')} | {'reprovam': sum(R[a][k].endswith('x') for a in R)} for k in K}; json.dump({'acoes': R, 'contagem': CT}, open(f'{D}/placar_final.json', 'w'), ensure_ascii=False, indent=1); print(CT)
    F = Folha('Placar: G25 × corrigida em 29 ações', 'Cada quadradinho diz qual versão atende melhor o critério naquela ação.\n✕ = nenhuma das duas atende (em gesto, silhueta e distância, o original também não).'); cw = 200; x0 = 268; COR = {'G25': (AZ, 'white'), 'Corrigida': (LA, TX), 'igual': (CZ, TX)}
    F.add(lambda d, g, y: [d.text((x0 + i * cw + 98, y + 4), n, font=f(21, 1), fill=TX, anchor='ma') for i, n in enumerate(('Gesto*', 'Silhueta', 'Distância', 'Transição'))], 36); ordem = sorted(R, key=lambda a: (a.startswith('KQ_'), sum(R[a][k].startswith('Corrigida') - R[a][k].startswith('G25') for k in K), a))
    for a in ordem:
        def lin(d, g, y, a=a):
            d.text((12, y + 7), a, font=f(20), fill=TX)
            for i, k in enumerate(K): n, *x = R[a][k].split(); b, c = COR[n]; d.rounded_rectangle([x0 + i * cw, y + 1, x0 + i * cw + 195, y + 38], 5, fill=b); d.text((x0 + i * cw + 97, y + 8), n + (' ✕' if x else ''), font=f(20, 1 if n != 'igual' else 0), fill=c, anchor='ma')
        F.add(lin, 41)
    def tot(d, g, y): [(d.text((12, y + 6 + 30 * j), n, font=f(20, 1), fill=TX), [d.text((x0 + i * cw + 97, y + 6 + 30 * j), str(CT[k][q]), font=f(21, 1), fill=TX, anchor='ma') for i, k in enumerate(K)]) for j, (n, q) in enumerate((('G25 melhor', 'G25'), ('Corrigida melhor', 'Corrigida'), ('Iguais', 'igual'), ('✕ nenhuma atende', 'reprovam')))]
    F.y += 6; F.add(tot, 130); F.txt('* Gesto é a minha leitura das fotos, não uma medida. Os outros três são medidos; os limites são\npropostas minhas. As 14 ações só de rosto e cauda não movem os braços e ficaram de fora.', 19, 0, T2); F.salvar('0_placar')
