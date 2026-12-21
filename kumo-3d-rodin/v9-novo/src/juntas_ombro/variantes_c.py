"""Variantes só do foco C, partindo da candidata ABCD (fora do Blender). A, B e D ficam presos.
python3 src/juntas_ombro/variantes_c.py <mat_e1e6.npz> <conf_e1e6.npz> <focos_cronicos.json> <pasta_variantes_AD> <pasta_saida>
  pasta_variantes_AD: onde variantes.py gravou A.npz, B.npz, C.npz, D.npz e ABCD.npz.
Presos: todo vértice que A, B ou D mudaram (72), além das regras de juntas.py. Mexe só no que é de C.
  C_volta  os 13 vértices só de C voltam ao e1e6;   C_t25/50/75  meio-termo entre e1e6 e ABCD nesses 13;
  C_r05 ... C_r25  passagem refeita com raio de 5 a 25 cm;   C_zalto, C_zlargo, C_r15_zlargo, C_r20_zlargo  outra faixa de altura."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lbs import LBS
from juntas import Malha, sementes, variante
from metricas import preparar, avaliar
me, ce, cr, VA, OUT = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
L = LBS(me, ce); W0 = np.load(ce)['W']; seeds = sementes(json.load(open(cr))); M = Malha(L.co, L.edges, L.gn); P = preparar(L, W0, seeds)
Wc = np.load(f'{VA}/ABCD.npz')['W']
mud = lambda k: np.abs(np.load(f'{VA}/{k}.npz')['W'] - W0).max(1) > 1e-6
fix = mud('A') | mud('B') | mud('D'); so_c = mud('C') & ~fix
V = {}
Wv = Wc.copy(); Wv[so_c] = W0[so_c]; V['C_volta'] = Wv
for t in (0.25, 0.5, 0.75):
    Wv = Wc.copy(); Wv[so_c] = W0[so_c] + t * (Wc[so_c] - W0[so_c]); V[f'C_t{int(t * 100)}'] = Wv
for r in (0.05, 0.11, 0.15, 0.20, 0.25): V[f'C_r{int(round(r * 100)):02d}'] = variante(M, Wc, ['C'], seeds, {'C': r}, fixos=fix)[0]
for nm, r, zr in (('C_zalto', 0.08, (0.97, 1.10)), ('C_zlargo', 0.08, (0.93, 1.12)), ('C_r15_zlargo', 0.15, (0.93, 1.12)), ('C_r20_zlargo', 0.20, (0.93, 1.12))):
    V[nm] = variante(M, Wc, ['C'], seeds, {'C': r}, fixos=fix, z={'C': zr})[0]
out = {'ABCD': avaliar(L, Wc, P)[0]}; pesos = {}
for k, W in V.items():
    d = np.abs(W - Wc).max(1) > 1e-6; assert not (d & fix).any()
    np.savez_compressed(f'{OUT}/{k}.npz', W=W, gnomes=np.array(L.gn))
    r = avaliar(L, W, P, Wc)[0]; r['vertices_mudados_em_relacao_a_ABCD'] = int(d.sum()); out[k] = r
    pesos[k] = {int(v): {L.gn[g]: round(float(W[v, g]), 6) for g in np.where(W[v] > 0)[0]} for v in np.where(d)[0]}
    print(k, 'mudados', int(d.sum()), 'crônicas', r['cronicas_total'], '>100%', r['quadros_>100%_total'], '30-100', r['quadros_>30%_total'], flush=True)
json.dump(out, open(f'{OUT}/metricas_C.json', 'w'), indent=1); json.dump(pesos, open(f'{OUT}/variantes_C_pesos.json', 'w'), indent=1)
