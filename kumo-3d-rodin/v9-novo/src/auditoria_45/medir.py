"""Auditoria das animações de corpo, quadro a quadro (só leitura; pedido da análise do vídeo, 31/12).
  ENTERRADO_SO=<enterrado.so> python3 src/auditoria_45/medir.py <m.npz de matrizes_limpas.py> <c.npz de extrair.py> <saida.json>
  Área: pele de uma parte que entra mais de 5 mm em outra, em cm² (100 cm² é onde aparece na foto). Juntas: giro do osso contra o pai, em graus.
  Esticada: aresta que cresce mais de 25 mm. Seção: grossura no meio da junta contra o corpo em repouso."""
import sys, json; sys.dont_write_bytecode = True; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from concurrent.futures import ProcessPoolExecutor
MA, CO, OUT = sys.argv[1:4]; c = Corpo(CO); L = LBS(MA, CO); fac = L.fac.astype(str); al = np.arange(c.nv); no = [str(x) for x in L.nomes]; C = np.load(CO); os_ = [str(x) for x in C['ossos']]; cab = {o: C['cab'][i] for i, o in enumerate(os_)}; pon = {o: C['pon'][i] for i, o in enumerate(os_)}; ID = PARTES.index
Ed = np.array(sorted({(min(a, b), max(a, b)) for f in c.F for a, b in zip(f, np.roll(f, -1))})); l0 = np.linalg.norm(c.co[Ed[:, 0]] - c.co[Ed[:, 1]], axis=1); REG = {'tornozelo e pé': ('pe', 'canela'), 'perna': ('coxa',), 'braço e mão': ('braco', 'antebraco', 'mao'), 'cabeça e pescoço': ('cabeca', 'pescoco'), 'tronco': ('tronco',), 'cauda': ('cauda',)}
R3 = lambda j, o: L.M[j, no.index(o)][:3, :3]; ang = lambda A, B: float(np.degrees(np.arccos(np.clip((np.trace(A.T @ B) - 1) / 2, -1, 1)))); PAR = {'punho': ('forearm', 'hand'), 'tornozelo': ('shin', 'foot'), 'joelho': ('thigh', 'shin'), 'cotovelo': ('upper_arm', 'forearm')}
mm = {l: {'mão no tronco': ([f'mao.{l}', f'antebraco.{l}'], ['tronco']), 'mão na perna': ([f'mao.{l}', f'antebraco.{l}'], ['coxa.E', 'coxa.D', 'canela.E', 'canela.D']), 'mão na cabeça': ([f'mao.{l}', f'antebraco.{l}'], ['cabeca'])} for l in 'ED'}
def quadro(j):
    x = L.deform(c.W, j, al); _, f, q = c.medir(x); o = np.where(q >= 0, c.pf[q], -1); r = {}
    par = lambda A, B: float(c.aq[((np.isin(c.pq, [ID(p) for p in A]) & np.isin(o, [ID(p) for p in B])) | (np.isin(c.pq, [ID(p) for p in B]) & np.isin(o, [ID(p) for p in A]))) & (f > .005)].sum() * 1e4)
    for l in 'ED':
        for k, (A, B) in mm[l].items(): r[f'{k} {l}'] = par(A, B)
    r['perna na perna'] = par(['coxa.E', 'canela.E', 'pe.E'], ['coxa.D', 'canela.D', 'pe.D']); g = np.linalg.norm(x[Ed[:, 0]] - x[Ed[:, 1]], axis=1) - l0; p = c.pv[Ed]
    for k, v in REG.items(): m = np.isin(p, [i for i, n in enumerate(PARTES) if n.split('.')[0] in v]).any(1); r[f'esticada mm {k}'] = float(1000 * g[m].max()); r[f'esticadas {k}'] = int((g[m] > .025).sum())
    for k, (a, b) in PAR.items():
        for l, s in zip('ED', 'LR'): r[f'{k} {l}'] = ang(R3(j, f'{a}.{s}'), R3(j, f'{b}.{s}'))
    pe = lambda l: x[c.pv == ID(f'pe.{l}')][:, 2].min(); r['pé E alto mm'], r['pé D alto mm'] = float(1000 * pe('E')), float(1000 * pe('D')); h = np.r_[cab['hips'], 1]; r['quadril z mm'] = float(1000 * (L.M[j, no.index('hips')] @ h)[2]); q = R3(j, 'chest') @ np.array([0, 0, 1.]); r['tronco para a frente'] = float(np.degrees(np.arctan2(-q[1], q[2]))); return r
if __name__ == '__main__':
    AC = [a for a in dict.fromkeys(fac) if not a.startswith(('Cauda_', 'Boca_', 'Lingua_', 'Piscar', 'Pose_'))]; J = [j for j in range(len(fac)) if fac[j] in AC]
    with ProcessPoolExecutor(4) as ex: X = list(ex.map(quadro, J, chunksize=16))
    T = {}
    for j, r in zip(J, X): T.setdefault(fac[j], []).append(r)
    json.dump({a: {k: [round(float(r[k]), 1) for r in v] for k in v[0]} for a, v in T.items()}, open(OUT, 'w'), ensure_ascii=False)
    for a, v in T.items(): m = lambda k: (round(max(r[k] for r in v)), max(range(len(v)), key=lambda i: v[i][k])); print(a, {k: m(k) for k in v[0] if not k.startswith('esticadas') and 'alto' not in k and 'quadril' not in k})
