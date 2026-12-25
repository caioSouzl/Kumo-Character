"""Tabela das 43 animações: joelho para trás, maiores giros, arestas >100% por região, pé abaixo do chão e quanto a retirada das chaves
de coxa e canela mudaria cada ação. Fora do Blender, só leitura.
    python3 src/pernas/tabela_animacoes.py <conf.npz> <pesos.npz> <mat_atual.npz> <mat_sem_chaves.npz> <saida.json>"""
import sys, os, json, multiprocessing as mp
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'juntas_ombro')); from lbs import LBS
conf, pes, ma, ms, sai = sys.argv[1:6]; W = np.load(pes)['W'].astype(float); L = LBS(ma, conf); N = LBS(ms, conf); co = L.co; gn = L.gn; z = co[:, 2]; g = gn.index
soma = lambda *p: W[:, [i for i, n in enumerate(gn) if n.startswith(p)]].sum(1)
fora = (soma('tail') > .05) | (soma('hand', 'dedo', 'polegar', 'metacarpo') > .05); E = L.edges; l0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1); E, l0 = E[l0 >= .005], l0[l0 >= .005]
REG = {}
for s, n in (('R', 'D'), ('L', 'E')):
    p = (soma(f'thigh.{s}', f'shin.{s}', f'foot.{s}') > .3) & ~fora & (z < .75)
    REG['pé ' + n], REG['joelho ' + n], REG['quadril ' + n] = p & (z < .16), p & (z >= .14) & (z < .34), p & (z >= .32)
rE = {k: m[E].all(1) for k, m in REG.items()}; perna = np.any(list(REG.values()), axis=0); tr = np.where((z > .8) | (soma('tail') > .5))[0]; sola = {s: np.where((W[:, g('foot.' + s)] > .5) & (z < .06))[0] for s in 'RL'}; todos = np.arange(len(co))
A = np.load(ma, allow_pickle=True); nm = [str(x) for x in A['nomes']]; fac = np.array([str(x) for x in A['fac']]); FIN = {m: np.load(m)['M'] for m in (ma, ms)}


def um(j):
    X, Y = L.deform(W, j, todos), N.deform(W, j, todos); l = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / l0 - 1; d = np.linalg.norm(X - Y, axis=1) * 1000
    return [int((l[m] > 1).sum()) for m in rE.values()] + [X[sola['R'], 2].min() * 1000, X[sola['L'], 2].min() * 1000, d[perna].max(), d[tr].max(), max(d[sola['R']].max(), d[sola['L']].max())]


if __name__ == '__main__':
    with mp.get_context('fork').Pool(4) as p: R = np.array(p.map(um, range(len(fac)), chunksize=40))
    T = {}
    for a in dict.fromkeys(fac):
        r = R[fac == a]; T[a] = {'quadros': len(r), '>100%': {k: [int(r[:, i].sum()), int(r[:, i].argmax())] for i, k in enumerate(rE) if r[:, i].any()},
            'sola_mais_baixa_mm_D_E': r[:, 6:8].min(0).round(1).tolist(), 'sem_chaves_muda_mm': {k: round(float(r[:, i].max()), 2) for k, i in (('pernas', 8), ('tronco e cauda', 9), ('sola', 10))}}
    json.dump(T, open(sai, 'w'), ensure_ascii=False, indent=1)
    for a, v in T.items(): print(a, v['quadros'], {k: x for k, x in v['>100%'].items()}, v['sola_mais_baixa_mm_D_E'], list(v['sem_chaves_muda_mm'].values()))
