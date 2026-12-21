"""Foco G: variantes de peso só em upper_arm.L, só nos vértices 646, 660, 2589 e 2590 (alto do ombro esquerdo).

    python3 -I src/juntas_ombro/variantes_g.py <conf.npz> <C_r20.npz> <e1e6.npz> <pasta_saida>

Parte da C_r20. Em cada um dos 4 vértices, uma fração s do peso de upper_arm.L passa para:
  G<s>    shoulder.L
  G<s>c   shoulder.L e chest, na proporção em que os dois já estão no vértice (chest só onde já existe)
  Gviz    upper_arm.L passa a ser a média dos vizinhos de aresta (fora os 4), e a diferença vai para shoulder.L
Nenhum outro vértice muda. Conferências: soma de cada vértice igual à da C_r20, nenhum osso novo, os 4 vértices não foram tocados por A a D,
cauda, thigh.L e cabeça iguais, ninguém fora dos 4 muda. Grava <rotulo>.npz (W, gnomes) e variantes_G_pesos.json."""
import sys, json, os, collections
import numpy as np

conf, base, ref, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
C = np.load(conf); gn = [str(g) for g in C['gnomes']]; E = C['edges']
B = np.load(base); W0 = B['W'].astype(np.float64); assert [str(g) for g in B['gnomes']] == gn
W1 = np.load(ref)['W']
G = [646, 660, 2589, 2590]
ua, sh, ch = gn.index('upper_arm.L'), gn.index('shoulder.L'), gn.index('chest')
mexidos_AD = np.abs(W0 - W1).max(1) > 1e-6
assert not mexidos_AD[G].any(), 'um vértice de G foi tocado por A a D'
viz = collections.defaultdict(set)
for a, b in E: viz[int(a)].add(int(b)); viz[int(b)].add(int(a))
protegidos = [i for i, n in enumerate(gn) if n.startswith(('tail', 'cauda', 'thigh.L', 'head', 'neck'))]


def variante(s, modo):
    W = W0.copy()
    for v in G:
        if modo == 'viz':
            alvo = np.mean([W0[u, ua] for u in viz[v] if u not in G]); d = max(W0[v, ua] - alvo, 0.0)
        else:
            d = s * W0[v, ua]
        W[v, ua] -= d
        if modo == 'c' and W0[v, ch] > 0:
            t = W0[v, sh] + W0[v, ch]; W[v, sh] += d * W0[v, sh] / t; W[v, ch] += d * W0[v, ch] / t
        else:
            W[v, sh] += d
    return W


VAR = {f'G{int(s*100)}': (s, '') for s in (0.25, 0.5, 0.75, 1.0)}
VAR.update({f'G{int(s*100)}c': (s, 'c') for s in (0.5, 1.0)})
VAR['Gviz'] = (0, 'viz')
rel = {}
for nome, (s, modo) in VAR.items():
    W = variante(s, modo)
    assert np.allclose(W[G].sum(1), W0[G].sum(1), atol=1e-9) and (W[G] >= -1e-9).all()
    assert ((W[G] > 1e-6).sum(1) <= (W0[G] > 1e-6).sum(1)).all(), 'osso novo em vértice de G'
    fora = np.ones(len(W), bool); fora[G] = False
    assert np.array_equal(W[fora], W0[fora]), 'mudou vértice fora de G'
    assert np.array_equal(W[:, protegidos], W0[:, protegidos])
    np.savez_compressed(f'{out}/{nome}.npz', W=W.astype(np.float32), gnomes=np.array(gn))
    rel[nome] = {str(v): {gn[k]: [round(float(W0[v, k]), 3), round(float(W[v, k]), 3)]
                          for k in np.where((W0[v] > 1e-6) | (W[v] > 1e-6))[0]} for v in G}
json.dump({'vertices': G, 'regra': __doc__.split('\n\n')[1], 'pesos_antes_depois': rel}, open(f'{out}/variantes_G_pesos.json', 'w'),
          indent=1, ensure_ascii=False)
print('VARIANTES_G_OK', list(VAR))
