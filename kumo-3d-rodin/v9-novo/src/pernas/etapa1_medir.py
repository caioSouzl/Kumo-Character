"""Mede a etapa 1 nas 43 animações, fora do Blender: joelhos, saltos, transições, virilha, cauda, chão. Só leitura.
    python3 src/pernas/etapa1_medir.py <conf.npz> <polys.npz> <saida.json> <nome>=<mat.npz>[,<pesos.npz>] ...   (o 1º é a referência)"""
import json, multiprocessing as mp
from coxa_cauda import *
a = sys.argv[1:]; C, POL, SAI = a[:3]; VAR = [(x.split('=')[0], x.split('=')[1].split(',')) for x in a[3:]]
PES = next(p[1] for _, p in VAR if len(p) > 1); W0 = np.load(PES)['W'].astype(float)
M = {n: Medidor(LBS(p[0], C), np.load(p[1])['W'].astype(float) if len(p) > 1 else W0, POL) for n, p in VAR}; m0 = M[VAR[0][0]]; nm = [str(x) for x in m0.L.nomes]; fac = np.array([str(f) for f in m0.L.fac])
A8 = ['KQ_No_Ar', 'KQ_Sentado', 'KQ_Sentar', 'KQ_Levantar', 'KQ_Pousar', 'KQ_Trotar', 'KQ_Andar', 'KQ_Dancar']; REF = ['O_Agachar', 'Correr', 'Pular', 'KQ_Parado']
J = {'L': ((.06, .007, .42), (.07, -.0174, .22), (.0671, -.0002, .09)), 'R': ((-.22, .046, .42), (-.2807, -.0077, .2201), (-.3143, -.0095, .09))}
cau = np.where(W0[:, [i for i, n in enumerate(m0.L.gn) if n.startswith('tail')]].sum(1) > .5)[0]; QU = [j for j in range(len(fac)) if fac[j] in A8 + REF]


def um(t):
    n, j = t; m = M[n]; B = m.L.M[j]; H = B[nm.index('hips')]; I = np.linalg.inv(H[:3, :3]); X = m.malha(j); r = m.medir(X, H); p = lambda b, v: B[nm.index(b)][:3, :3] @ np.array(v) + B[nm.index(b)][:3, 3]
    for s in 'LR':
        h, k, f = p('thigh.' + s, J[s][0]), p('shin.' + s, J[s][1]), p('shin.' + s, J[s][2]); e = (f - h) / np.linalg.norm(f - h); o = I @ ((k - h) - ((k - h) @ e) * e); d = I @ (k - h)
        u, v = (k - h) / np.linalg.norm(k - h), (f - k) / np.linalg.norm(f - k); r['joelho_' + s] = (float(o[1] * 1000), float(np.linalg.norm(o) * 1000), float(np.degrees(np.arccos(np.clip(u @ v, -1, 1)))), float(np.degrees(np.arctan2(-d[1], -d[2]))))
    r['cauda_z'] = float(X[cau, 2].min() * 1000); return n, j, r, X.astype(np.float32) if fac[j] in A8 + ['KQ_Parado'] else None


if __name__ == '__main__':
    with mp.get_context('fork').Pool(4) as pool: R = pool.map(um, [(n, j) for n in M for j in QU], chunksize=16)
    D = {(n, j): r for n, j, r, _ in R}; X = {(n, j): x for n, j, _, x in R if x is not None}; out = {}; perna = np.where(W0[:, [i for i, n in enumerate(m0.L.gn) if n.startswith(('thigh', 'shin', 'foot'))]].sum(1) > .3)[0]
    for ac in A8 + REF:
        q = np.where(fac == ac)[0]; out[ac] = {}
        for n in M:
            g = lambda k, i: [D[n, j][k][i] for j in q]; o = {'desl15_max_mm': round(max(D[n, j]['desl'] for j in q)), 'cauda_z_min_mm': round(min(D[n, j]['cauda_z'] for j in q))}
            for s in 'LR':
                atr = [y > 15 for y in g('joelho_' + s, 0)]; o['joelho_atras_' + s] = f'{sum(atr)}/{len(q)}'; o['joelho_max_' + s] = round(max(g('joelho_' + s, 2))); o['coxa_flexao_max_' + s] = round(max(g('joelho_' + s, 3)))
            for k in ('travados', 'cauda', 'virilha E', 'virilha D'): o[k] = {'>30%': sum(g(k, 0)), '>100%': sum(g(k, 1)), 'max%': max(g(k, 2)), 'dobras': sum(g(k, 3)), 'pior_q': int(np.argmax(g(k, 2)))}
            if ac in A8:
                V = np.stack([X[n, j][perna] for j in q]); v = np.linalg.norm(np.diff(V, axis=0), axis=2).max(1) * 1000; ac2 = np.linalg.norm(np.diff(V, n=2, axis=0), axis=2).max(1) * 1000; o['passo_max_mm'] = [round(float(v.max())), int(v.argmax())]; o['tranco_max_mm'] = [round(float(ac2.max())), int(ac2.argmax()) + 1]
            out[ac][n] = o
    ini = lambda ac: np.where(fac == ac)[0][0]; fim = lambda ac: np.where(fac == ac)[0][-1]; TR = [('KQ_Parado', 'KQ_Sentar'), ('KQ_Sentar', 'KQ_Sentado'), ('KQ_Sentado', 'KQ_Sentado'), ('KQ_Sentado', 'KQ_Levantar'), ('KQ_Levantar', 'KQ_Parado'), ('KQ_No_Ar', 'KQ_No_Ar'), ('KQ_No_Ar', 'KQ_Pousar'), ('KQ_Pousar', 'KQ_Parado'), ('KQ_Andar', 'KQ_Andar'), ('KQ_Trotar', 'KQ_Trotar'), ('KQ_Dancar', 'KQ_Dancar'), ('KQ_Parado', 'KQ_Andar'), ('KQ_Andar', 'KQ_Trotar')]
    out['transicoes_mm (fim -> começo, pernas / corpo todo)'] = {f'{x} -> {y}': {n: [round(float(np.linalg.norm(X[n, fim(x)][w] - X[n, ini(y)][w], axis=1).max() * 1000)) for w in (perna, slice(None))] for n in M} for x, y in TR}
    out['maior diferença de osso nas outras 35 ações'] = {n: float(np.abs(M[n].L.M[~np.isin(fac, A8)] - m0.L.M[~np.isin(fac, A8)]).max()) for n in M}; json.dump(out, open(SAI, 'w'), ensure_ascii=False, indent=1)
    for ac in A8 + REF:
        print('\n' + ac)
        for n, o in out[ac].items(): print(f'  {n:5s}', 'atrás', o['joelho_atras_L'], o['joelho_atras_R'], '| joelho', o['joelho_max_L'], o['joelho_max_R'], '| coxa', o['coxa_flexao_max_L'], o['coxa_flexao_max_R'], *(f'| {k} ' + '/'.join(str(o[k][z]) for z in ('>30%', '>100%', 'max%', 'dobras')) for k in ('travados', 'cauda', 'virilha E', 'virilha D')), '| desl', o['desl15_max_mm'], '| z cauda', o['cauda_z_min_mm'], '| passo/tranco', o.get('passo_max_mm'), o.get('tranco_max_mm'))
    for k in list(out)[-2:]: print('\n', k); [print('  ', x, y) for x, y in out[k].items()]
