"""Gráfico da auditoria. python3 src/auditoria_corpo/graficos.py <pasta> <saida.png>"""
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D, OUT = sys.argv[1:3]; plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': '#191919', 'axes.labelcolor': '#666666', 'xtick.color': '#666666', 'ytick.color': '#666666'})
P = json.load(open(f'{D}/pivos.json')); A = json.load(open(f'{D}/amp.json'))['pedido']; r = lambda v: np.load(f'{D}/r_{v}.npz')
G = [str(g) for g in r('G25')['grupos']]; k = [i for i, g in enumerate(G) if g not in ('dedos', 'cabeça e boca')]
fig = plt.figure(figsize=(12, 9.4), facecolor='white'); gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.05], hspace=.5, wspace=.12, left=.27, right=.97, top=.9, bottom=.13)
ax = fig.add_subplot(gs[0, :]); V = [('V9-O original', 'orig'), ('e1e6 (oficial)', 'e1e6'), ('C_r20', 'Cr20'), ('G25 (candidata)', 'G25'), ('Simulação: giro dos braços desfeito', 'conv'), ('+ joelhos e braços abertos', 'D'), ('+ nova arquitetura', 'Z')]
y = np.arange(len(V))[::-1]; n = [100 * (r(v)['F'][:, k].max(1) <= 15).mean() for _, v in V]; ax.barh(y, n, height=.55, color='#257de0')
for a, b in zip(y, n): ax.text(b + 1, a, f'{b:.0f}%', va='center')
ax.set_yticks(y, [x for x, _ in V]); ax.tick_params(axis='y', labelcolor='#191919', length=0); ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100], ['0', '25', '50', '75', '100%']); ax.set_title('Quadros sem nenhuma parte do corpo mais de 15 mm dentro de outra (1546 quadros)', loc='left', fontsize=13)
S = [('Hoje', 'pivô 0% lbs', '#257de0'), ('Pivô recuado', 'pivô 50% lbs', '#f47230'), ('Pivô recuado + osso auxiliar + corretiva', 'pivô 50% meio_corr', '#00b894')]; e0 = None
for i, (t, f, j) in enumerate((('Joelho esquerdo', 'joelho dobra .E', 'joelho.E'), ('Joelho direito', 'joelho dobra .D', 'joelho.D'), ('Tornozelo direito, ponta desce', 'tornozelo ponta desce .D', 'tornozelo.D'))):
    e = fig.add_subplot(gs[1, i], sharey=e0); e0 = e0 or e
    for n_, c, cor in S: o = np.array(P[f][c], float); o = o[np.argsort(o[:, 0])]; e.plot(o[:, 0], o[:, 1] * 100, color=cor, lw=2, label=n_)
    e.axhline(70, color='#666666', lw=1); p = A[j]['e1']['p95']; e.axvline(p, color='#666666', lw=1, ls=(0, (3, 3))); e.text(p - 1.5 if i == 2 else p + 2, 104, f'uso: até {p}°', fontsize=10, color='#666666', ha='right' if i == 2 else 'left'); e.set_title(t, loc='left', fontsize=12); e.set_ylim(0, 112); e.set_xlabel('graus de dobra'); e.set_yticks([0, 35, 70, 100], ['0', '35', '70', '100%'])
    if i: e.tick_params(axis='y', labelleft=False, length=0)
    else: e.set_ylabel('volume que sobra na junta')
for a in fig.axes: [a.spines[s].set_visible(False) for s in ('top', 'right', 'left')]; a.spines['bottom'].set_color('#cccccc'); a.set_axisbelow(True); a.grid(axis='x' if a is ax else 'y', color='#efefef')
h, l = e0.get_legend_handles_labels(); fig.legend(h, l, loc='lower left', bbox_to_anchor=(.26, .015), ncol=3, frameon=False, fontsize=10.5)
fig.suptitle('O que cada causa pesa, e até onde as juntas aguentam', x=.02, ha='left', fontsize=16); fig.text(.02, .37, 'Dobra de uma junta só.\n\nLinha cheia: 70%,\nabaixo disso a junta\nmurcha à vista.\n\nTracejada: ângulo que\n95% dos quadros não\npassam, em qualquer\ndireção (joelhos já\ncorrigidos).', fontsize=10.5, color='#666666', va='center'); fig.savefig(OUT, dpi=150)
