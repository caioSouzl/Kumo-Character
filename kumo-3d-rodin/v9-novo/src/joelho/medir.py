"""Oficial x cópia nas 43 animações, todos os quadros (só leitura). ENTERRADO_SO=<enterrado.so> python3 src/joelho/medir.py <c_oficial.npz> <m_oficial.npz> <c_copia.npz> <m_copia.npz> <saida.json> [cada=1] [nucleos=4]
  c_: auditoria_corpo/extrair.py; m_: pernas/matrizes_limpas.py. Partes e juntas vêm sempre dos pesos do oficial, para a régua ser a mesma.
  estica/estica100: arestas da perna mais de 30% / 100% mais longas. esmaga: arestas abaixo de 40% do tamanho. volume: menor da ação, % do repouso. entra: maior profundidade de uma parte da perna em outra, em mm (1 quadro a cada 3)."""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from volume import Juntas; from lbs import LBS; from concurrent.futures import ProcessPoolExecutor
CA, MA, CB, MB, OUT = sys.argv[1:6]; op = dict(x.split('=') for x in sys.argv[6:]); CADA, NP = int(op.get('cada', 1)), int(op.get('nucleos', 4)); c = Corpo(CA); J = Juntas(c); L = [LBS(MA, CA), LBS(MB, CB)]; WS = [np.load(x)['W'] for x in (CA, CB)]; assert (L[0].fac == L[1].fac).all(); QS = np.arange(0, len(L[0].fac), CADA); fac = L[0].fac[QS]; al = np.arange(c.nv); JN = ['joelho.E', 'joelho.D', 'tornozelo.E', 'tornozelo.D', 'bacia', 'cauda base']; V0 = {n: J.volume(c.co, n) for n in JN}
g = {n: i for i, n in enumerate(c.gn)}; w = WS[0] / WS[0].sum(1, keepdims=True); perna = w[:, [g[f'{p}.{l}'] for p in ('thigh', 'shin', 'foot') for l in 'LR']].sum(1) > 1e-6; E = c.edges[perna[c.edges].any(1) & c.corpo[c.edges].all(1)]; l0 = np.linalg.norm(c.co[E[:, 0]] - c.co[E[:, 1]], axis=1); E, l0 = E[l0 > .005], l0[l0 > .005]; mud = np.abs(np.c_[WS[0], np.zeros((c.nv, WS[1].shape[1] - WS[0].shape[1]))] - WS[1]).max(1) > 1e-6; mud |= np.abs(np.stack([d for d, n in zip(L[1].d, np.load(MB)['sknome']) if '_joelho_' in str(n) or '_pe_' in str(n)] or [np.zeros((c.nv, 3))])).max((0, 2)) > 1e-7; PERNA = [PARTES.index(x) for x in PARTES if x.split('.')[0] in ('coxa', 'canela', 'pe')]; inv = np.linalg.inv
R0 = [np.degrees(np.arccos(np.clip((np.trace(inv(L[0].M[:, g_t, :3, :3]) @ L[0].M[:, g_s, :3, :3], axis1=1, axis2=2) - 1) / 2, -1, 1))) for g_t, g_s in ((L[0].nomes.index(f'thigh.{l}'), L[0].nomes.index(f'shin.{l}')) for l in 'LR')]
def um(j):
    X = [l.deform(W, j, al) for l, W in zip(L, WS)]; d = np.linalg.norm(X[0] - X[1], axis=1) * 1000; o = [float(d[mud].max()), float(d[~mud].max())]
    for x in X:
        e = np.linalg.norm(x[E[:, 0]] - x[E[:, 1]], axis=1) / l0 - 1; f = -1.
        if j % (3 * CADA) == 0: _, fu, q = c.medir(x); fu = np.where(c.valido, fu, 0); m = np.isin(c.pq, PERNA) & ((c.pq != c.pf[q])); f = float(fu[m].max() * 1000)
        o += [int((e > .3).sum()), int((e > 1).sum()), int((e < -.6).sum()), f] + [100 * J.volume(x, n) / V0[n] for n in JN]
    return o
if __name__ == '__main__':
    with ProcessPoolExecutor(NP) as ex: T = np.array(list(ex.map(um, QS, chunksize=20)))
    k = 4 + len(JN); R = {}
    def res(m): r = {'quadros': int(m.sum()), 'muda na área nova (mm)': round(T[m, 0].max(), 2), 'muda fora dela (mm)': round(T[m, 1].max(), 4)}; [r.update({n: [f(T[m, 2 + i]), f(T[m, 2 + k + i])]}) for i, (n, f) in enumerate([('estica', lambda x: int(x.sum())), ('estica100', lambda x: int(x.sum())), ('esmaga', lambda x: int(x.sum())), ('entra', lambda x: round(x.max()))] + [(n, lambda x: round(x.min())) for n in JN])]; return r
    for a in dict.fromkeys(fac): R[str(a)] = res(fac == a)
    kq = np.array([str(a).startswith('KQ_') for a in fac]); R['TOTAL sem KQ'], R['TOTAL KQ'] = res(~kq), res(kq); pe = (R0[0][QS] <= 30) & (R0[1][QS] <= 30) & ~kq; R['EM PÉ (joelhos até 30°, sem KQ)'] = res(pe); R['vértices com peso novo'] = int(mud.sum()); json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
    for a, r in R.items():
        if isinstance(r, dict) and r['muda na área nova (mm)'] > .0005: print(f'{a[:32]:32s} muda {r["muda na área nova (mm)"]:5.1f} fora {r["muda fora dela (mm)"]}', ' '.join(f'{n} {r[n][0]}→{r[n][1]}' for n in ('estica', 'estica100', 'esmaga', 'entra', 'joelho.E', 'joelho.D', 'tornozelo.E', 'tornozelo.D')))
    print('MEDIR_OK', len(T))
