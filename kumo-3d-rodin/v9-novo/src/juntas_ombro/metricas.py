"""Medidas de uma variante de pesos nas 43 animações (fora do Blender, com lbs.LBS).
Arestas do tronco de cima e dos braços (z de repouso 0,80 a 1,20, sem cabeça, pálpebras, mãos e dedos), com 5 mm ou mais.
  crônicas: esticam mais de 100% em mais da metade dos quadros;
  por foco (vértices das sementes de A, B, C e D e um anel em volta) e no resto (para ver se o problema mudou de lugar)."""
import numpy as np
FORA = ('head', 'palpebra', 'jaw', 'lingua', 'hand', 'dedo', 'polegar', 'metacarpo')


def preparar(L, W0, seeds):
    co = L.co; E = L.edges; gn = L.gn
    fora = np.array([any(n.startswith(p) for p in FORA) for n in gn])
    v_ok = (co[:, 2] > 0.80) & (co[:, 2] < 1.20) & ~((W0[:, fora] > 0.05).any(1)) & L.sel
    L0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1)
    em = v_ok[E[:, 0]] & v_ok[E[:, 1]] & (L0 >= 0.005)
    Es = E[em]; L0s = L0[em]
    vs = np.unique(Es); pos = -np.ones(len(co), int); pos[vs] = np.arange(len(vs))
    focos = {}
    for J, sd in seeds.items():
        m = np.zeros(len(co), bool); m[sd] = True
        anel = m.copy(); anel[E[m[E[:, 0]], 1]] = True; anel[E[m[E[:, 1]], 0]] = True
        focos[J] = anel[Es[:, 0]] & anel[Es[:, 1]] | (m[Es[:, 0]] | m[Es[:, 1]])
    lado = np.where(co[Es, 0].mean(1) > -0.07, 'E', 'D')
    return dict(Es=Es, L0=L0s, vs=vs, a=pos[Es[:, 0]], b=pos[Es[:, 1]], focos=focos, lado=lado)


def avaliar(L, W, P, W0=None):
    n = len(L.fac); fr = np.zeros(len(P['Es'])); mx = np.zeros(len(P['Es'])); mn = np.zeros(len(P['Es']))
    f30 = np.zeros(len(P['Es'])); dif = np.zeros(n)
    for j in range(n):
        X = L.deform(W, j, P['vs']); l = np.linalg.norm(X[P['a']] - X[P['b']], axis=1) / P['L0'] - 1
        fr += l > 1; f30 += l > 0.3; mx = np.maximum(mx, l); mn = np.minimum(mn, l)
        if W0 is not None: dif[j] = np.linalg.norm(X - L.deform(W0, j, P['vs']), axis=1).max()
    fr /= n; cron = fr > 0.5
    R = {'cronicas_total': int(cron.sum()), 'quadros_>100%_total': int(round(fr.sum() * n)), 'quadros_>30%_total': int(f30.sum()),
         'max_%': round(float(mx.max()) * 100), 'encolhe_min_%': round(float(mn.min()) * 100), 'focos': {}}
    resto = ~np.any(list(P['focos'].values()), axis=0)
    for J, m in list(P['focos'].items()) + [('resto', resto)]:
        R['focos'][J] = {'cronicas': int(cron[m].sum()), 'quadros_>100%': int(round(fr[m].sum() * n)), 'quadros_>30%': int(f30[m].sum()),
                         'max_%': round(float(mx[m].max()) * 100) if m.any() else 0, 'encolhe_min_%': round(float(mn[m].min()) * 100) if m.any() else 0}
    if W0 is not None:
        R['dif_max_mm_por_animacao'] = {str(a): round(float(dif[L.fac == a].max()) * 1000, 1) for a in sorted(set(L.fac))}
    return R, dict(fr=fr, mx=mx, mn=mn)
