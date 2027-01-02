"""Antes e depois, quadro a quadro, nas quatro ações (só leitura): por onde cotovelo e pulso passam, poses paradas e quanto o braço entra no corpo.
  ENTERRADO_SO=<enterrado.so> python3 src/braco_reto/medir.py <m antes.npz> <m depois.npz> <c.npz> <aplicar.json> <saida.json>"""
import sys, json; sys.dont_write_bytecode = True; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS
MA, MB, CO, AP, OUT = sys.argv[1:6]; c = Corpo(CO); A, B = LBS(MA, CO), LBS(MB, CO); fac = A.fac.astype(str); al = np.arange(c.nv); Z = np.load(CO); os_ = [str(x) for x in Z['ossos']]; no = [str(x) for x in A.nomes]; ap = json.load(open(AP))['ações']; R = {}; ID = PARTES.index
mud = np.abs(A.M - B.M).max((1, 2, 3)) > 1e-4; assert set(fac[mud]) == set(ap)
def area(P):
    _, f, q = c.medir(P); o = np.where(q >= 0, c.pf[q], -1); r = []
    for l in 'ED': br = [ID(f'{p}.{l}') for p in ('antebraco', 'mao')]; fora = [i for i, p in enumerate(PARTES) if p not in (f'braco.{l}', f'antebraco.{l}', f'mao.{l}', 'pescoco')]; g = ((np.isin(c.pq, br) & np.isin(o, fora)) | (np.isin(c.pq, fora) & np.isin(o, br))) & (f > .005); r.append(float(c.aq[g].sum() * 1e4))
    return r
for a in ap:
    J = np.where(fac == a)[0]; R[a] = {'cotovelo e pulso saem do caminho antigo, no máximo (mm)': round(max(1000 * np.linalg.norm(((A.M[J, no.index(b)] - B.M[J, no.index(b)]) @ np.r_[Z['cab'][os_.index(b)], 1])[:, :3], axis=1).max() for b in ('forearm.L', 'forearm.R', 'hand.L', 'hand.R')), 2)}
    x, y = [np.array([area(L.deform(c.W, j, al)) for j in J]) for L in (A, B)]
    for k, l in enumerate(('esquerdo', 'direito')): R[a][l] = {'braço dentro do corpo, pior quadro (cm²) [antes, depois]': [round(x[:, k].max(), 1), round(y[:, k].max(), 1)], 'soma nos quadros (cm²) [antes, depois]': [round(x[:, k].sum()), round(y[:, k].sum())], 'maior piora num quadro (cm²)': [round((y - x)[:, k].max(), 1), int((y - x)[:, k].argmax())]}
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=0))
