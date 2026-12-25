"""Variantes do foco F: menos shoulder.R na base do pescoço, partindo da C_r20 (só pesos; nada no .blend).
python3 src/juntas_ombro/variantes_f.py <conf.npz> <pesos_C_r20.npz> <pesos_e1e6.npz> <pasta_saida>
  Referência: o lado esquerdo. Para cada vértice do lado direito, a média suave (gaussiana de 2,5 cm) do peso de
  shoulder.L em volta da posição espelhada no eixo do corpo (x = −0,07). Não é cópia: só se tira o EXCESSO de shoulder.R
  acima dessa referência, numa fração s, e só na base do pescoço:
    altura   entra de z 1,02 a 1,06 (ou 1,06 a 1,10 nas variantes "alto");
    largura  sai de 17 a 21 cm do eixo do pescoço (o alto do ombro fica como está).
  O peso tirado vai para neck e chest, na proporção que o vértice já tem (sem neck nem chest: chest), ou só para chest
  (variantes com 'c'). head não muda.
  Travados: todo vértice que A, B, C ou D mudaram (C_r20 × e1e6), o lado esquerdo, a cauda e thigh.L."""
import sys, os, json
import numpy as np
from scipy.spatial import cKDTree
cf, wc, we, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
C = np.load(cf); co = C['co']; gn = list(C['gnomes']); W0 = np.load(wc)['W']; We = np.load(we)['W']
g = gn.index; sR, sL, nk, ch, hd = g('shoulder.R'), g('shoulder.L'), g('neck'), g('chest'), g('head')
X0 = -0.07; esq = co[:, 0] > X0
m = co.copy(); m[:, 0] = 2 * X0 - m[:, 0]
t = cKDTree(co[esq]); idx = np.where(esq)[0]
d, k = t.query(m, 16); w = np.exp(-(d / 0.025) ** 2); w[d > 0.06] = 0
REF = np.where(w.sum(1) > 1e-6, (w * W0[idx[k], sL]).sum(1) / np.maximum(w.sum(1), 1e-12), 0.0)
fixo = np.abs(W0 - We).max(1) > 1e-6
cauda = np.array([n.startswith('tail') for n in gn]); fixo |= (W0[:, cauda] > 0).any(1) | (W0[:, g('thigh.L')] > 0)
r = np.linalg.norm(co[:, :2] - [-0.07, -0.02], axis=1)
def ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
VAR = {'F25': (0.25, 1.02, 'nc'), 'F50': (0.5, 1.02, 'nc'), 'F75': (0.75, 1.02, 'nc'), 'F100': (1.0, 1.02, 'nc'),
       'F50_alto': (0.5, 1.06, 'nc'), 'F100_alto': (1.0, 1.06, 'nc'), 'F25c': (0.25, 1.02, 'c'), 'F50c': (0.5, 1.02, 'c'), 'F100c': (1.0, 1.02, 'c')}
info = {'referencia': 'shoulder.L espelhado em x=-0.07, gaussiana 2,5 cm', 'travados': int(fixo.sum()), 'variantes': {}}
for nm, (s, z0, dest) in VAR.items():
    W = W0.copy(); exc = np.maximum(W0[:, sR] - REF, 0)
    f = s * ss(z0, z0 + 0.04, co[:, 2]) * (1 - ss(0.17, 0.21, r)) * (~esq) * (~fixo)
    dl = exc * f; dl[dl < 1e-4] = 0; v = np.where(dl > 0)[0]
    for i in v:
        W[i, sR] -= dl[i]; a, b = W0[i, nk], W0[i, ch]
        if dest == 'c' or a + b < 1e-9: W[i, ch] += dl[i]
        else: W[i, nk] += dl[i] * a / (a + b); W[i, ch] += dl[i] * b / (a + b)
    assert np.allclose(W.sum(1), W0.sum(1), atol=1e-9) and (W >= -1e-12).all()
    assert np.array_equal(W[:, hd], W0[:, hd]) and np.array_equal(W[fixo], W0[fixo]) and np.array_equal(W[esq], W0[esq])
    assert ((W > 1e-4).sum(1)).max() <= max(4, ((W0 > 1e-4).sum(1)).max())
    np.savez_compressed(f'{OUT}/{nm}.npz', W=W, gnomes=np.array(gn))
    info['variantes'][nm] = {'fracao': s, 'destino': 'chest' if dest == 'c' else 'neck e chest', 'z_entrada': [z0, z0 + 0.04], 'vertices_mudados': int(len(v)),
                             'shoulder.R_tirado_max': round(float(dl.max()), 3), 'shoulder.R_tirado_soma': round(float(dl.sum()), 2),
                             'z': [round(float(co[v, 2].min()), 3), round(float(co[v, 2].max()), 3)] if len(v) else None}
    print(nm, info['variantes'][nm])
json.dump(info, open(f'{OUT}/variantes_F_pesos.json', 'w'), indent=1, ensure_ascii=False)
