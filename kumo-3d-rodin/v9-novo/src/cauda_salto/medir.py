"""Pele da cauda antes e depois, quadro a quadro (só leitura).
  ENTERRADO_SO=<so> python3 src/cauda_salto/medir.py <antes.npz> <depois.npz> <c.npz de extrair.py> <saida.json>"""
import sys, json; sys.dont_write_bytecode = True; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from concurrent.futures import ProcessPoolExecutor
A, B, CO, OUT = sys.argv[1:5]; c = Corpo(CO); al = np.arange(c.nv); T = c.pv == PARTES.index('cauda'); tq = c.pq == PARTES.index('cauda')
Ed = np.array(sorted({(min(a, b), max(a, b)) for f in c.F for a, b in zip(f, np.roll(f, -1))})); Ed = Ed[T[Ed].any(1)]; l0 = np.linalg.norm(c.co[Ed[:, 0]] - c.co[Ed[:, 1]], axis=1); LB = {k: LBS(p, CO) for k, p in (('antes', A), ('depois', B))}
def um(t):
    k, j = t; x = LB[k].deform(c.W, j, al); _, f, q = c.medir(x); o = np.where(q >= 0, c.pf[q], -1); ti = PARTES.index('cauda'); g = np.linalg.norm(x[Ed[:, 0]] - x[Ed[:, 1]], axis=1); fu = f > .005
    return {'cauda na cauda cm²': float(c.aq[fu & tq & (o == ti)].sum() * 1e4), 'cauda no corpo cm²': float(c.aq[fu & ((tq & (o >= 0) & (o != ti)) | (~tq & (o == ti)))].sum() * 1e4), 'arestas dobradas de tamanho': int((g > 2 * l0).sum()), 'altura mínima cm': float(-100 * x[T][:, 2].min())}
if __name__ == '__main__':
    fac = LB['antes'].fac.astype(str); R = {}
    for a in ('Cauda_Contracao', 'Cauda_Curva', 'Cauda_Extensao', 'Cauda_Irritada', 'Cauda_Alegre'):
        J = np.where(fac == a)[0]
        with ProcessPoolExecutor(4) as ex: X = list(ex.map(um, [(k, int(j)) for k in LB for j in J], chunksize=4))
        n = len(J); R[a] = {m: {k: [round(r[m], 1) for r in X[i * n:(i + 1) * n]] for i, k in enumerate(LB)} for m in X[0]}
        print(a, {m: {k: round(max(v), 1) if m[0] != 'altura'[0] or 'arestas' in m else round(-max(v), 1) for k, v in d.items()} for m, d in R[a].items()})
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
