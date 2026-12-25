"""Compara três sinais de contato, quadro a quadro (só leitura): superfícies que se cruzam, pele enterrada (fundo) e folga entre braço e corpo.
 1) python3 src/manual_animacao/contato.py preparar <pasta npz> <versao> <saida> k/n     posições + fundo por par de partes
 2) blender -b --factory-startup --python src/manual_animacao/contato.py -- <saida> k      triângulos cruzados (BVH, triângulo contra triângulo) + folga
 3) python3 src/manual_animacao/contato.py resumo <saida> <json>"""
import sys, json, os; import numpy as np
if 'bpy' in sys.modules or '--' in sys.argv:
    from mathutils.bvhtree import BVHTree; O, k = sys.argv[sys.argv.index('--') + 1:][:2]; z = np.load(f'{O}/cx_{k}.npz'); T = z['T']; pt = z['pt']; Tl = T.tolist(); nP = int(z['nP']); braco = z['braco']; Y, F = [], []   # braco[l] = partes antebraço e mão de cada lado
    alvo = [[t for t, p in zip(Tl, pt) if p not in b] for b in z['fora']]; pts = [np.unique(T[np.isin(pt, b)]) for b in braco]
    for X in z['X']:
        V = X.tolist(); a = BVHTree.FromPolygons(V, Tl, all_triangles=True); o = np.array(a.overlap(a)).reshape(-1, 2); o = o[o[:, 0] < o[:, 1]] if len(o) else np.zeros((0, 2), int); p = np.sort(pt[o], axis=1); Y.append(np.bincount(p[:, 0] * nP + p[:, 1], minlength=nP * nP).reshape(nP, nP))
        F.append([min(b.find_nearest(V[i])[3] for i in ix) for b, ix in ((BVHTree.FromPolygons(V, t, all_triangles=True), i) for t, i in zip(alvo, pts))])
    np.savez_compressed(f'{O}/cy_{k}.npz', Y=np.array(Y, np.int32), F=np.array(F)); print('CRUZA_OK', len(Y)); sys.exit()
sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS
if sys.argv[1] == 'preparar':
    D, v, O, kn = sys.argv[2:6]; k, n = map(int, kn.split('/')); c = Corpo(f'{D}/c_{v}.npz'); L = LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz'); nP = len(PARTES); js = list(range(k, len(L.fac), n)); I = PARTES.index; XS, G = [], []
    for j in ([-1] if k == 0 else []) + js:
        X = c.co if j < 0 else L.deform(c.W, j, np.arange(c.nv)); _, f, q = c.medir(X); g = np.zeros((nP, nP)); m = (f > 0) & (q >= 0); a, b = c.pq[m], c.pf[q[m]]; np.maximum.at(g, (np.minimum(a, b), np.maximum(a, b)), f[m] * 1000); XS.append(X.astype(np.float32)); G.append(g)
    boca = np.isin(c.T, np.where(c.w0[:c.nv] != 0)[0]).any(1); pt = c.pf[c.dono]; pt = np.where(boca & (pt == 0), nP, pt); nP += 1   # pele que já é interna em repouso (boca) vira parte própria e sai da conta
    np.savez(f'{O}/cx_{k}.npz', X=np.array(XS), T=c.T, pt=pt, nP=nP, G=np.array(G), js=np.array(([-1] if k == 0 else []) + js), fac=L.fac.astype(str), braco=[[I(f'antebraco.{l}'), I(f'mao.{l}')] for l in 'ED'], fora=[[I(f'braco.{l}'), I(f'antebraco.{l}'), I(f'mao.{l}'), nP - 1] for l in 'ED']); print('PREP_OK', len(XS))
else:
    O, out = sys.argv[2:4]; A = [np.load(f'{O}/cx_{k}.npz') for k in range(len([f for f in os.listdir(O) if f.startswith('cx_')]))]; B = [np.load(f'{O}/cy_{k}.npz') for k in range(len(A))]; js = np.concatenate([a['js'] for a in A]); o = js.argsort(); fac = A[0]['fac']; nP = len(PARTES); Y = np.concatenate([b['Y'] for b in B])[o][:, :nP, :nP]; G = np.concatenate([a['G'] for a in A])[o]; F = np.concatenate([b['F'] for b in B])[o] * 1000; Y0, G0 = Y[0], G[0]; Y, G, F = Y[1:], G[1:], F[1:]; I = PARTES.index
    viz = {tuple(sorted((I(a), I(b)))) for a, b in [('cabeca', 'pescoco'), ('pescoco', 'tronco'), ('tronco', 'cauda')] + [(f'{a}.{l}', b if b == 'tronco' else f'{b}.{l}') for l in 'ED' for a, b in (('braco', 'tronco'), ('antebraco', 'braco'), ('mao', 'antebraco'), ('coxa', 'tronco'), ('canela', 'coxa'), ('pe', 'canela'))]}
    R = {'repouso_cruzando': {f'{PARTES[a]}-{PARTES[b]}': int(Y0[a, b]) for a, b in zip(*np.where(Y0 > 0))}, 'pares': {}}; cl = np.zeros((3, 3), int)
    tipo = lambda a, b: 'mesma parte' if a == b else 'vizinhas (dobra)' if (a, b) in viz else 'partes distantes'
    for t in ('partes distantes', 'vizinhas (dobra)', 'mesma parte'):
        M = np.array([[a <= b and tipo(a, b) == t for b in range(nP)] for a in range(nP)]); y = np.where(M, np.maximum(Y - Y0, 0), 0).max((1, 2)) > 0; g = np.where(M, G, 0).max((1, 2)); R[t] = {'quadros': len(Y), 'cruzam': int(y.sum()), 'fundo_5': int((g > 5).sum()), 'fundo_15': int((g > 15).sum()), 'cruzam_sem_fundo_5': int((y & (g <= 5)).sum()), 'fundo_5_sem_cruzar': int((~y & (g > 5)).sum()), 'fundo_15_sem_cruzar': int((~y & (g > 15)).sum())}
        for a, b in zip(*np.where(M)):
            u = Y[:, a, b] > Y0[a, b]
            if u.sum() > 20 or (G[:, a, b] > 15).sum() > 20: R['pares'][f'{PARTES[a]}-{PARTES[b]}'] = {'tipo': t, 'cruzam': int(u.sum()), 'fundo_15': int((G[:, a, b] > 15).sum()), 'fundo_max': round(float(G[:, a, b].max()))}
    al = [[tuple(sorted((I(m), I(x)))) for m in (f'mao.{l}', f'antebraco.{l}') for x in ('tronco', 'cabeca', 'pescoco', 'coxa.E', 'coxa.D', 'cauda')] for l in 'ED']; E = []
    for l in (0, 1):
        g = np.max([G[:, a, b] for a, b in al[l]], 0); y = np.any([Y[:, a, b] > Y0[a, b] for a, b in al[l]], 0); f = F[:, l]; E.append(np.select([g > 40, g > 15, (g > 5) | y, f <= 5, f <= 20], [5, 4, 3, 2, 1], 0))
    E = np.max(E, 0); N = ['livre (mais de 20 mm)', 'perto (5 a 20 mm)', 'encosta (até 5 mm, sem cruzar)', 'cruza de leve (até 15 mm)', 'entra (15 a 40 mm)', 'entra muito (mais de 40 mm)']; R['braco_corpo_quadros'] = {n: int((E == i).sum()) for i, n in enumerate(N)}; R['por_acao'] = {a: [int((E[fac == a] == i).sum()) for i in range(6)] for a in dict.fromkeys(fac.tolist())}
    al_ = {'tronco': ('tronco',), 'cabeça': ('cabeca', 'pescoco'), 'perna': ('coxa.E', 'coxa.D'), 'outro braço': None}; R['entra'] = {}   # antebraço ou mão: conta se cruza o alvo e a pele fica mais de 15 mm para dentro
    for a in dict.fromkeys(fac.tolist()):
        k = fac == a; r = {}
        for n, alvo in al_.items():
            q = np.zeros(k.sum(), bool); mx = 0
            for l, u in (('E', 'D'), ('D', 'E')):
                ps = [tuple(sorted((I(f'{m}.{l}'), I(x)))) for m in ('mao', 'antebraco') for x in (alvo or (f'mao.{u}', f'antebraco.{u}'))]; g = np.max([G[k][:, i, j] for i, j in ps], 0); y = np.any([Y[k][:, i, j] + (Y[k][:, j, i] if i != j else 0) > 0 for i, j in ps], 0); w = y & (g > 15); q |= w; mx = max(mx, float(g[w].max()) if w.any() else 0)
            if q.any(): r[n] = [int(q.sum()), round(mx)]
        R['entra'][a] = r
    json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); [print(k, json.dumps(R[k], ensure_ascii=False)) for k in R if k not in ('por_acao', 'pares')]
