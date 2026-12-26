"""Virilha: oficial e1e9 x cópia (só leitura). ENTERRADO_SO=<enterrado.so> python3 src/virilha/medir.py <c_e1e9> <m_e1e9> <caminho e1e9> <c_copia> <m_copia> <caminho cópia> <saida.json>
  animacoes: diferença entre os dois em todos os pontos e todos os quadros das 43. descida: do Parado até a pose Agachado, passo a passo, com a régua do manual."""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from volume import Juntas
C1, M1, P1, C2, M2, P2, OUT = sys.argv[1:8]; c = Corpo(C1); J = Juntas(c); al = np.arange(c.nv); L = [LBS(M1, C1), LBS(M2, C2)]; W = [np.load(x)['W'] for x in (C1, C2)]; assert (L[0].fac == L[1].fac).all(); nm = [str(x) for x in np.load(M2)['sknome']]; i = nm.index('Corr_virilha.R')
dif = max(float(np.abs(L[0].deform(W[0], j, al) - L[1].deform(W[1], j, al)).max()) for j in range(len(L[0].fac))) * 1000; R = {'animacoes': {'ações': len(set(L[0].fac.tolist())), 'quadros': len(L[0].fac), 'maior diferença (mm)': round(dif, 5), 'maior valor da forma nova': float(np.abs(L[1].skv[:, i]).max())}}
REP = c.pontos(c.co); lado = (REP[:, 0] < -.17) & (REP[:, 1] < .04) & (REP[:, 2] > .30) & (REP[:, 2] < .58); cd, tr = PARTES.index('coxa.D'), PARTES.index('tronco'); E = c.edges; l0 = np.linalg.norm(c.co[E[:, 0]] - c.co[E[:, 1]], axis=1); perto = (np.linalg.norm(c.co[E].mean(1) - c.co[2219], axis=1) < .2) & (l0 > .005); V0 = J.volume(c.co, 'bacia'); V = [np.load(x)['V'].astype(float) for x in (P1, P2)]; R['descida'] = []
for k in range(len(V[0])):
    o = {'passo': k, 'muda (mm)': round(float(np.linalg.norm(V[0][k] - V[1][k], axis=1).max()) * 1000, 1)}
    for n, X in zip(('e1e9', 'cópia'), (V[0][k], V[1][k])):
        _, f, q = c.medir(X); f = np.where(c.valido, f, 0); a, b = c.pq, c.pf[q]; m = ((a == cd) & (b == tr)) | ((a == tr) & (b == cd)); g = lado & np.isin(a, (cd, tr)) & np.isin(b, (cd, tr)); e = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / l0
        o[n] = {'coxa D x tronco (mm)': round(f[m].max(initial=0) * 1000), 'dobra da frente (mm)': round(f[g].max(initial=0) * 1000), 'área que entra (cm2)': round(float(c.aq[g & (f > .003)].sum() * 1e4)), 'esmagadas': int((e[perto] < .4).sum()), 'esticadas 2x': int((e[perto] > 2).sum()), 'volume da bacia (%)': round(100 * J.volume(X, 'bacia') / V0, 1)}
    R['descida'].append(o)
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(R['animacoes']); [print(o['passo'], o['muda (mm)'], list(o['e1e9'].values()), list(o['cópia'].values())) for o in R['descida'][16:]]; print('MEDIR_OK')
