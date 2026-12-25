"""Gera e mede as variantes das junções A, B, C e D (fora do Blender).
python3 src/juntas_ombro/variantes.py <mat_e1e6.npz> <conf_e1e6.npz> <mat_orig.npz> <conf_orig.npz> <focos_cronicos.json> <pasta_saida>
  mat_*: matrizes.py; conf_*: conferir_pescoco_peito.py poses; focos_cronicos.json: diagnóstico da etapa 7.
Grava <pasta>/<variante>.npz (W e gnomes, para aplicar_pesos.py), metricas.json, por_animacao.json e variantes_pesos.json.
Regra escolhida (todas com raio de 8 cm pela malha a partir dos vértices da costura):
  A  axila D atrás: também o alto da peça do braço abaixo do fundo da axila, até 6 cm, sem o braço cair abaixo de 0,92;
  B  axila E frente;  C  alto do ombro D;  D  frente da axila D.
Testadas e deixadas de lado: A1 (sem a peça do braço: sobram 3 crônicas) e A2 (piso 0,85: a torção do tronco piora)."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lbs import LBS
from juntas import Malha, sementes, variante
from metricas import preparar, avaliar
me, ce, mo, co_, cr, OUT = sys.argv[1:7]; os.makedirs(OUT, exist_ok=True)
L = LBS(me, ce); Lo = LBS(mo, co_)
W0 = np.load(ce)['W']; Wo = np.load(co_)['W']
seeds = sementes(json.load(open(cr))); M = Malha(L.co, L.edges, L.gn); P = preparar(L, W0, seeds)
r = 0.08; bx = {'A': 0.06}
V = {'A1': (['A'], {}, 0.85), 'A2': (['A'], bx, 0.85), 'A': (['A'], bx, 0.92), 'B': (['B'], {}, 0.92), 'C': (['C'], {}, 0.92),
     'D': (['D'], {}, 0.92), 'ABC': (['A', 'B', 'C'], bx, 0.92), 'ABCD': (['A', 'B', 'C', 'D'], bx, 0.92)}
out = {}; out['original'], _ = avaliar(Lo, Wo, P); out['e1e6'], _ = avaliar(L, W0, P); Ws = {'original': (Lo, Wo), 'e1e6': (L, W0)}; pesos = {}
for k, (js, b, pi) in V.items():
    W, rel = variante(M, W0, js, seeds, {j: r for j in js}, baixo=b, piso=pi)
    np.savez_compressed(f'{OUT}/{k}.npz', W=W, gnomes=np.array(L.gn))
    res, _ = avaliar(L, W, P, W0); res['regra'] = dict(juncoes=js, raio_m=r, peca_do_braco_m=b.get('A') if 'A' in js else None, piso=pi, por_juncao=rel)
    out[k] = res; Ws[k] = (L, W)
    mud = np.where(np.abs(W - W0).max(1) > 1e-6)[0]
    pesos[k] = {int(v): {L.gn[g]: round(float(W[v, g]), 6) for g in np.where(W[v] > 0)[0]} for v in mud}
    print(k, 'crônicas', res['cronicas_total'], 'quadros>100%', res['quadros_>100%_total'], 'max', res['max_%'], flush=True)
json.dump(out, open(f'{OUT}/metricas.json', 'w'), indent=1)
json.dump(pesos, open(f'{OUT}/variantes_pesos.json', 'w'), indent=1)
foco = np.any(list(P['focos'].values()), axis=0); PA = {}
for nome in ('original', 'e1e6', 'A', 'B', 'C', 'D', 'ABCD'):
    LL, W = Ws[nome]; PA[nome] = {}
    for an in sorted(set(LL.fac)):
        f100 = f100f = f30 = 0; mx = 0
        for j in np.where(LL.fac == an)[0]:
            X = LL.deform(W, j, P['vs']); l = np.linalg.norm(X[P['a']] - X[P['b']], axis=1) / P['L0'] - 1
            f100 += int((l > 1).sum()); f100f += int((l[foco] > 1).sum()); f30 += int((l > 0.3).sum()); mx = max(mx, float(l.max()))
        PA[nome][str(an)] = dict(quadros=int((LL.fac == an).sum()), arestas_x_quadros_acima_100=f100, nos_focos_acima_100=f100f,
                                arestas_x_quadros_acima_30=f30, max_pct=round(mx * 100))
json.dump(PA, open(f'{OUT}/por_animacao.json', 'w'), indent=1); print('VARIANTES_OK')
