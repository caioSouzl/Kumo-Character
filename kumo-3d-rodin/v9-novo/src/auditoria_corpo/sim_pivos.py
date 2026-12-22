"""SIMULAÇÃO: a mesma dobra com o pivô no lugar, no meio do caminho e no centro do membro. python3 src/auditoria_corpo/sim_pivos.py <pasta> <saida.json>"""
import sys, json; sys.path.insert(0, 'src/juntas_ombro'); from metodos import *; from lbs import LBS; from volume import Juntas
D, OUT = sys.argv[1:3]; c = Corpo(f'{D}/c_G25.npz'); L = LBS(f'{D}/amp.npz', f'{D}/c_G25.npz'); ang = np.load(f'{D}/amp.npz')['ang']; est = json.load(open(f'{D}/estrutura.json'))['G25']; J = Juntas(c); R = {}
for t, f, j, vol in [(f'{a} .{e}', f'{o}.{l}', f'{q}.{e}', v if v == 'bacia' else f'{v}.{e}') for e, l in (('E', 'L'), ('D', 'R')) for a, o, q, v in (('joelho dobra', 'shin', 'joelho', 'joelho'), ('quadril à frente', 'thigh', 'quadril', 'bacia'), ('tornozelo ponta desce', 'foot', 'tornozelo', 'tornozelo'))]:
    d = np.array(est[j]['pivo_dir']) / 1000; h0 = c.cab[f].copy(); v0 = J.volume(c.co, vol); k = np.where(L.fac == t)[0]; nm = [str(x) for x in L.nomes]; pre = {'shin': ('shin', 'foot'), 'thigh': ('thigh', 'shin', 'foot'), 'foot': ('foot',)}[f[:-2]]; ii = [nm.index(f'{x}.{f[-1]}') for x in pre]
    for fr in (0, .5, 1):
        h = h0 - d * fr; c.cab[f] = h; K = Metodos(c, L); c.cab[f] = h0
        for m in ('lbs', 'meio_corr'):
            o = []
            for i in k:
                M = L.M[i].copy(); r = M[ii[0], :3, :3]; M[ii, :3, 3] = h - r @ h; X = K.deformar(i, m, M); _, g, q = c.medir(X); g[c.pq == 0] = 0; o.append((int(ang[i]), round(J.volume(X, vol) / v0, 2), round(float(g.max()) * 1000)))
            R.setdefault(t, {})[f'pivô {int(fr*100)}% {m}'] = o; pega = [x for x in o if x[0] in (45, 60, 90, 120)]; pri = next((x[0] for x in o if x[2] > 15), None); print(t, f'{int(fr*100)}%', m, '(graus, volume, fundo)', pega, '>15 em', pri)
json.dump(R, open(OUT, 'w'), ensure_ascii=False)
