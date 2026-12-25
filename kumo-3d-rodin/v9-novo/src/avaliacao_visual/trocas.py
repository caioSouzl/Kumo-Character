"""Entrada e saída das ações no Godot: tranco, mudança brusca e postura, versão contra versão. python3 src/avaliacao_visual/trocas.py <pasta av> <pasta ac> <saida.json>
giro    maior giro da mão entre duas imagens (1/60 s) durante a mistura, em graus      vel   maior avanço da mão (mm por imagem)
tranco  maior mudança de velocidade da mão de uma imagem para a outra (mm)             referência = o mesmo máximo dentro das duas ações, fora da mistura"""
import sys, json; sys.path[:0] = ['src/avaliacao_visual', 'src/auditoria_corpo', 'src/juntas_ombro']; from medir import *; from scipy.spatial.transform import Rotation as Ro
D, AC, out = sys.argv[1:4]; V = ('orig', 'G25', 'g1'); g25 = Corpo(f'{AC}/c_G25.npz'); C = conjuntos(g25); QT = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); R = {}; H = {}
for v in V:
    c = np.load(f'{AC}/c_{v}.npz'); J = json.load(open(f'{D}/tr_{v}.json')); n = len(J['amostras']); X = np.fromfile(f'{D}/tr_{v}.f32', '<f4').reshape(n, len(J['ossos']), 3, 4).astype(float); Y = np.zeros(X.shape[:2] + (4, 4)); Y[..., :3, :] = X; Y[..., 3, 3] = 1; Y = np.linalg.inv(QT) @ Y @ QT; gn = [str(x) for x in c['gnomes']]; W0 = np.zeros((len(c['co']), len(J['ossos']))); com = [i for i, o in enumerate(J['ossos']) if o in gn]; W0[:, com] = c['W'][:, [gn.index(J['ossos'][i]) for i in com]]; fa = np.array([a[0] for a in J['amostras']]); t = np.array([a[1] for a in J['amostras']]); H[v] = {'fac': fa, 't': t}
    for nome, vs in (('maoE', C['E']['mao']), ('maoD', C['D']['mao']), ('cab', C['cab'][::8]), ('tro', np.where(g25.pv == I('tronco'))[0][::8])):
        w = W0[vs]; w = w / w.sum(1, keepdims=True); b = np.c_[c['co'][vs], np.ones(len(vs))]; P = np.einsum('vb,qbij,vj->qvi', w, Y, b, optimize=True)[..., :3]; H[v][nome] = P.mean(1); A0 = c['co'][vs] - c['co'][vs].mean(0); M = np.einsum('vi,qvj->qij', A0, P - P.mean(1, keepdims=True)); U, _, Vt = np.linalg.svd(M); d = np.sign(np.linalg.det(Vt.transpose(0, 2, 1) @ U.transpose(0, 2, 1))); K = np.zeros((n, 3, 3)); K[:, 0, 0] = K[:, 1, 1] = 1; K[:, 2, 2] = d; H[v][nome + 'R'] = Vt.transpose(0, 2, 1) @ K @ U.transpose(0, 2, 1)
np.savez_compressed(f'{D}/trocas.npz', **{f'{v}_{k}': x for v in V for k, x in H[v].items()})
ang = lambda R_: np.degrees((Ro.from_matrix(R_[1:]) * Ro.from_matrix(R_[:-1]).inv()).magnitude())
for tr in dict.fromkeys(H['G25']['fac'].tolist()):
    r = {}
    for v in V:
        k = np.where(H[v]['fac'] == tr)[0]; t = H[v]['t'][k]; mi = (t[1:] > 1e-6) & (t[1:] <= .2501); x = {}
        for l in 'ED':
            p = H[v]['mao' + l][k] * 1000; g = ang(H[v][f'mao{l}R'][k]); ve = np.linalg.norm(np.diff(p, axis=0), axis=1); ac = np.linalg.norm(np.diff(p, 2, axis=0), axis=1); ma = (t[1:-1] > -1e-6) & (t[1:-1] <= .2501); i, f = np.argmin(np.abs(t)), np.argmin(np.abs(t - .25)); se = p[i:f + 1]; reta = np.linalg.norm(se[-1] - se[0]); u = (se[-1] - se[0]) / max(reta, 1e-9); des = np.linalg.norm((se - se[0]) - np.outer((se - se[0]) @ u, u), axis=1).max() if reta > 20 else np.linalg.norm(se - se[0], axis=1).max()
            x[l] = {'giro': round(float(g[mi].max()), 1), 'giro_fora': round(float(g[~mi].max()), 1), 'giro_total': round(float(np.degrees((Ro.from_matrix(H[v][f'mao{l}R'][k[f]]) * Ro.from_matrix(H[v][f'mao{l}R'][k[i]]).inv()).magnitude())), 1), 'vel': round(float(ve[mi].max()), 1), 'vel_fora': round(float(ve[~mi].max()), 1), 'tranco': round(float(ac[ma].max()), 1), 'tranco_fora': round(float(ac[~ma].max()), 1), 'anda': round(float(reta)), 'desvio': round(float(des))}
        z = H[v]['cab'][k, 2] * 1000; x['cabeca'] = {'desce_mm': round(float(min(z[i], z[f]) - z[i:f + 1].min())), 'giro': round(float(ang(H[v]['cabR'][k])[mi].max()), 1)}; x['tronco'] = {'giro': round(float(ang(H[v]['troR'][k])[mi].max()), 1), 'anda_vel': round(float(np.linalg.norm(np.diff(H[v]['tro'][k] * 1000, axis=0), axis=1)[mi].max()), 1)}; r[v] = x
    R[tr] = r
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); semb = lambda n: n.startswith('Cauda_') or n in ('Boca_Abrir', 'Lingua_Lancar', 'Piscar')
for nome, f in (('corpo inteiro', lambda t: not any(semb(x) for x in t.split(' @')[0].split(' > '))), ('uma só mexe rosto/cauda', lambda t: any(semb(x) for x in t.split(' @')[0].split(' > ')))):
    T = [t for t in R if f(t)]; print('##', nome, len(T))
    for l in 'ED':
        for m in ('giro', 'giro_total', 'vel', 'tranco', 'desvio'): print('  ', l, m, {v: (round(float(np.median([R[t][v][l][m] for t in T])), 1), round(float(np.percentile([R[t][v][l][m] for t in T], 90)), 1), max(R[t][v][l][m] for t in T)) for v in V})
    print('   cabeça/tronco', {v: (np.median([R[t][v]['cabeca']['giro'] for t in T]), max(R[t][v]['cabeca']['giro'] for t in T), max(R[t][v]['cabeca']['desce_mm'] for t in T), max(R[t][v]['tronco']['giro'] for t in T)) for v in V})
    for m, lim in (('giro', 2.), ('tranco', 4.)):
        d = sorted(((round(R[t]['g1'][l][m] - R[t]['G25'][l][m], 1), t, l, R[t]['orig'][l][m], R[t]['G25'][l][m], R[t]['g1'][l][m]) for t in T for l in 'ED')); print('  ', m, 'corrigida melhor', [x for x in d if x[0] < -lim][:6], len([x for x in d if x[0] < -lim])); print('  ', m, 'corrigida pior', [x for x in d[::-1] if x[0] > lim][:6], len([x for x in d if x[0] > lim]))
