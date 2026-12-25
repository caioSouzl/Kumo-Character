"""Figuras do manual (estudos-animacao/MANUAL-KUMO.md). python3 src/manual_animacao/figuras.py <pasta npz> <pasta de trabalho> <pasta das imagens>"""
import sys, json, glob; sys.path[:0] = ['src/auditoria_corpo', 'src/manual_animacao']; from tarefas import *; from folha import f as FO; from fotos_manual import SIL, DOB
from PIL import Image, ImageDraw; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D, W, O = sys.argv[1:4]; TX, T2, GR, EI = '#191919', '#666666', '#e7e7e7', '#c2c2c2'; BOM, AVI, RUIM, AZUL, LAR = '#0aac23', '#fbb315', '#dc3c3d', '#257de0', '#f47230'; IDENT = {'OK': BOM, 'LIMITE': AVI, 'NÃO': RUIM}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12, 'axes.edgecolor': EI, 'text.color': TX, 'axes.labelcolor': T2, 'xtick.color': T2, 'ytick.color': T2, 'axes.spines.top': False, 'axes.spines.right': False, 'svg.fonttype': 'none'})
T = Tarefas(D); PES = {}
for x in glob.glob(f'{W}/peso.json.*'): PES.update(json.load(open(x)))
im = lambda n, t: Image.open(f'{W}/f/{n}.jpg').convert('RGB').resize((t, t), Image.LANCZOS)

# 1. peso
r = PES['repouso']; cm = np.array(r['centro']); t = 700; al, es = np.array((-.07, .1, .98)), 2.15; g = Image.new('RGB', (2 * t, t + 120), 'white'); d = ImageDraw.Draw(g); c = T.versao('g1')[0]; X = c.co; pe = X[np.isin(c.pv, [PARTES.index('pe.E'), PARTES.index('pe.D')]) & (X[:, 2] < .015)]
d.text((16, 14), 'O peso do Kumo está na cabeça', font=FO(30), fill=TX); d.text((16, 58), f'A cabeça é {r["volume_pct"]["cabeca"]:.0f}% do volume. O centro do peso fica a {r["altura_pct"]}% da altura e quase em cima da borda de trás dos pés.', font=FO(19), fill=T2)
for i, (v, ax, s) in enumerate((('frente', 0, 1), ('D', 1, -1))):   # frente olha para +y (x à direita); D olha para +x (−y à direita)
    g.paste(im(f'peso_{v}', t), (i * t, 100)); px = lambda a, z: (i * t + t / 2 + s * (a - al[ax]) / es * t, 100 + t / 2 - (z - al[2]) / es * t); x, y = px(cm[ax], cm[2]); a, b = px(pe[:, ax].min(), 0), px(pe[:, ax].max(), 0); y0 = a[1] + 12
    d.line([(x, y), (x, y0)], fill='white', width=3); d.line([(min(a[0], b[0]), y0), (max(a[0], b[0]), y0)], fill=BOM, width=9); d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=RUIM, outline='white', width=3)
    d.text((i * t + 14, 112), ('De frente', 'De lado')[i], font=FO(20), fill='white')
d.text((14, 146), 'bola = centro do peso', font=FO(17), fill='white'); d.text((14, 170), 'faixa verde = apoio dos pés', font=FO(17), fill='white'); g = g.crop((0, 0, 2 * t, t + 100)); g.save(f'{O}/1_peso.jpg', quality=88)

# 2. zona dos braços
Z = np.concatenate([np.load(x) for x in sorted(glob.glob(f'{W}/zona.*.npy'))]); AZ, EL = sorted(set(Z[:, 1])), sorted(set(Z[:, 2])); fig, ax = plt.subplots(2, 3, figsize=(13, 10.4), sharey=True); NA = ['cruza', 'cruza\npouco', 'frente', '', 'diagonal', '', 'lado', '', 'para\ntrás']
for l in (0, 1):
    for k, q in enumerate((0, 60, 90)):
        A = ax[l, k]; A.set_title(f'Braço {"direito" if l else "esquerdo"}, cotovelo {("reto", "a 60°", "a 90°")[k]}', fontsize=13, color=TX, loc='left')
        for i, a in enumerate(AZ):
            for j, e in enumerate(EL):
                z = Z[(Z[:, 0] == l) & (Z[:, 1] == a) & (Z[:, 2] == e) & (Z[:, 3] == q)][0]; m = max(z[4], z[5]); co = BOM if m <= 5 else AVI if m <= 15 else RUIM
                A.add_patch(plt.Rectangle((i + .04, j + .04), .92, .92, color=co, lw=0, alpha=1 if m > 5 else .85)); A.text(i + .5, j + .5, '' if m <= 5 else ('c' if z[4] >= z[5] else 't'), ha='center', va='center', color='#0b0b0b' if co == AVI else 'white', fontsize=11)
        A.set_xlim(0, len(AZ)); A.set_ylim(0, len(EL)); A.set_xticks(np.arange(len(AZ)) + .5, NA, fontsize=9.5); A.set_yticks(np.arange(len(EL)) + .5, [{0: 'horizontal', -75: 'caído', 75: 'para cima'}.get(int(e), f'{int(e):+d}°') for e in EL]); A.tick_params(length=0); [s.set_visible(False) for s in A.spines.values()]
fig.suptitle('Onde o braço cabe sem entrar no corpo', x=.02, ha='left', fontsize=20); fig.text(.02, .948, va='top', s= 'Verde = livre. Amarelo = encosta. Vermelho = mão ou antebraço entra no corpo. Letra: c = cabeça, t = tronco ou coxa.\nMedido com o corpo em repouso e o ombro levando 25% do giro.', color=T2, fontsize=12.5); fig.tight_layout(rect=(0, 0, 1, .925)); fig.savefig(f'{O}/2_zona_dos_bracos.png', dpi=110); plt.close(fig)

# 3. silhueta
t = 330; RO = ['Acenar', 'O_Apontar', 'O_Mostrar', 'O_Duvida', 'O_Pensando', 'KQ_Mexer', 'KQ_Levantar', 'KQ_Conversar']; g = Image.new('RGB', (4 * t, 4 * t + 190), 'white'); d = ImageDraw.Draw(g); d.text((14, 12), 'Teste da silhueta: dá para ler o gesto só pela sombra?', font=FO(27), fill=TX)
for i, (a, q) in enumerate(SIL):
    x, y = i % 4 * t, 60 + (i // 4) * (2 * t + 65); c, X = T.malha('g1', a, q); al = np.array((-.07, 0, .95)); S = Image.new('L', (t * 3, t * 3), 255); e = ImageDraw.Draw(S); u = np.array([0, -.06, .998]); P = np.c_[t * 1.5 + (X[:, 0] - al[0]) / 2.05 * t * 3, t * 1.5 - (X[:, 2] - al[2]) / 2.05 * t * 3]
    for tr in c.T: e.polygon([tuple(p) for p in P[tr]], fill=0, outline=0)
    ok = i < 4; d.rounded_rectangle([x + 4, y + 2, x + t - 4, y + 38], 8, fill=BOM if ok else RUIM); d.text((x + t / 2, y + 20), f'{"LÊ" if ok else "NÃO LÊ"}: {a}', font=FO(18), fill='white', anchor='mm'); g.paste(im(f'sil_{i}_c', t), (x, y + 42)); g.paste(S.resize((t, t), Image.LANCZOS).convert('RGB'), (x, y + 42 + t))
g.save(f'{O}/3_silhueta.jpg', quality=88)

# 4. ritmo do pulo
k = sorted(int(x) for x in PES if x != 'repouso'); z = np.array([PES[str(j)][3] for j in k if PES[str(j)][0] == 'Pular']) * 100; z -= z[0]; n = np.arange(len(z)); i0, i1 = 10, 27; q = np.arange(i0, i1 + 1); h = z[10:28].max() - z[10]; tt = (q - i0) / (26.85 - i0); par = z[10] + 4 * h * tt * (1 - tt)
fig, (A, B) = plt.subplots(2, 1, figsize=(11, 9), sharex=True, height_ratios=(1.55, 1)); A.axhline(0, color=EI, lw=1); A.plot(q, par, color=LAR, lw=2, marker='o', ms=6, mec='white', mew=1); A.plot(n, z, color=AZUL, lw=2, marker='o', ms=7, mec='white', mew=1)
A.annotate('Pular hoje', (19.4, z[19]), (21.6, 43.5), color=TX, fontsize=13); A.annotate('como cairia um corpo solto', (12.7, 26.6), (.6, 33.5), color=TX, fontsize=13, arrowprops=dict(arrowstyle='-', color=LAR, lw=1.5)); A.set_ylabel('altura do peso (cm)')
for a, b, s in ((0, 8.5, 'prepara'), (8.5, 10, ''), (10, 27, 'no ar'), (27, 36, 'pousa e assenta')): A.axvspan(a, b, color='#efefef' if s in ('prepara', 'pousa e assenta') else 'white', zorder=0); A.text((a + b) / 2, -16.5, s, ha='center', color=T2)
A.set_ylim(-19, 50); p = np.diff(z); B.bar(n[1:], p, width=.72, color=[RUIM if 13 <= i <= 15 else AZUL for i in n[1:]]); B.axhline(0, color=EI, lw=1); B.set_ylabel('quanto andou no quadro (cm)'); B.set_xlabel('quadro (24 por segundo)')
B.annotate('acelera de novo no ar,\nsem nada empurrando', (14.6, 6.9), (17.6, 5.6), color=TX, fontsize=12.5, arrowprops=dict(arrowstyle='-', color=RUIM, lw=1.5)); [x.set_axisbelow(True) or x.grid(axis='y', color=GR, lw=.8) for x in (A, B)]
fig.suptitle('Espaçamento: o pulo perde o peso no meio da subida', x=.02, ha='left', fontsize=18); fig.tight_layout(rect=(0, 0, 1, .97)); fig.savefig(f'{O}/4_ritmo_do_pulo.png', dpi=110); plt.close(fig)

# 5. cabeça
M = json.load(open(f'{O}/medidas/movimento.json')); AC = ['Parado', 'Acenar', 'Apontar', 'Caminhar', 'Correr', 'Pular', 'Comemorar', 'Cair', 'O_Acenar', 'O_Apontar', 'O_Mostrar', 'O_Duvida', 'O_Pensando', 'O_Andar', 'O_Correr', 'O_Agachar']; fig, A = plt.subplots(figsize=(10, 7.6)); y = np.arange(len(AC))[::-1]; pt = np.array([M[a]['peito_graus'] for a in AC]); cb = np.array([M[a]['cabeca_graus'] for a in AC])
A.hlines(y, np.minimum(pt, cb), np.maximum(pt, cb), color=EI, lw=2); A.scatter(pt, y, s=80, color=AZUL, ec='white', lw=1.5, zorder=3, label='tronco'); A.scatter(cb, y, s=80, color=LAR, ec='white', lw=1.5, zorder=3, label='cabeça'); A.set_yticks(y, AC); A.set_xlabel('maior inclinação ou giro durante a ação (graus)'); A.grid(axis='x', color=GR, lw=.8); A.set_axisbelow(True); A.tick_params(axis='y', length=0); A.legend(frameon=False, loc='upper right', fontsize=12); A.set_xlim(-.6, 22.5)
fig.suptitle('Nas ações de corpo, a cabeça quase não acompanha o tronco', x=.02, ha='left', fontsize=16); fig.tight_layout(rect=(0, 0, 1, .97)); fig.savefig(f'{O}/5_cabeca_e_tronco.png', dpi=110); plt.close(fig)

# 6. dobras
AM = json.load(open(f'{D}/amp.json'))['amplitude']; inf = lambda q: 999 if q is None else q   # OK = volume >= 85% e nada além de 15 mm; NÃO = volume < 70% ou mais de 40 mm
rot = lambda t, q: (lambda x: 'NÃO' if q >= min(inf(x['vol_70']), inf(x['dentro_40'])) else 'LIMITE' if q >= min(inf(x['vol_85']), inf(x['dentro_15'])) else 'OK')(AM[t]['lbs'])
SEL = {i: ' '.join(rot(a, q) for q in G) for i, (a, v, G, al, e) in enumerate(DOB)}; NO = ['Joelho\nesquerdo', 'Joelho\ndireito', 'Cotovelo', 'Tornozelo\n(ponta desce)', 'Coxa à frente\ncom joelho', 'Cabeça\npara trás', 'Cabeça\npara a frente']; t = 300; m = 150
json.dump({t: {k: r['lbs'][k] for k in ('vol_85', 'vol_70', 'dentro_15', 'dentro_40')} for t, r in AM.items()}, open(f'{O}/medidas/dobras.json', 'w'), ensure_ascii=False, indent=1) or print({NO[i].replace('\n', ' '): dict(zip(map(str, DOB[i][2]), s.split())) for i, s in SEL.items()})
g = Image.new('RGB', (m + 4 * t, 60 + 7 * t + 70), 'white'); d = ImageDraw.Draw(g); d.text((14, 12), 'Até onde cada junta dobra bem hoje', font=FO(27), fill=TX)
for i, (a, v, G, al, e) in enumerate(DOB):
    d.multiline_text((m / 2, 60 + i * t + t / 2), NO[i], font=FO(17), fill=TX, anchor='mm', align='center')
    for k, (q, s) in enumerate(zip(G, SEL[i].split())): x, y = m + k * t, 60 + i * t; g.paste(im(f'dob_{i}_{q}', t), (x, y)); d.rounded_rectangle([x + 8, y + 8, x + 136, y + 38], 7, fill=IDENT[s]); d.text((x + 72, y + 23), f'{q}° {s}', font=FO(17), fill='#0b0b0b' if s == 'LIMITE' else 'white', anchor='mm')
d.multiline_text((14, 60 + 7 * t + 12), 'OK: guarda 85% do volume ou mais e nada entra mais de 15 mm.  NÃO: perde 30% do volume ou entra mais de 40 mm.\nLIMITE: entre os dois. Graus contados a partir da pose de repouso.', font=FO(17), fill=T2, spacing=8); g.save(f'{O}/6_dobras.jpg', quality=86); print('FIGURAS_OK')
