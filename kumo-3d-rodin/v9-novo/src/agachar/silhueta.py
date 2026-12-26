"""Silhueta de cada pose, em números (só leitura). ENTERRADO_SO=<enterrado.so> python3 src/agachar/silhueta.py <c_versao.npz> <pasta de poses.py> <saida.json>
  base: largura dos pés, de fora a fora. queixo: altura do ponto mais baixo da cabeça. base_por_queixo acima de 1 quer dizer que, do queixo para baixo, ele está mais largo do que alto.
  tronco_acima_dos_joelhos: do ponto mais baixo do tronco até a altura média dos joelhos (ossos). mao_ate_a_perna: menor distância entre a pele da mão e a da coxa ou da canela do mesmo lado, de vértice a vértice."""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial import cKDTree
c = Corpo(sys.argv[1]); P = sys.argv[2]; Z = np.load(f'{P}/malhas.npz'); M = json.load(open(f'{P}/medidas.json')); I = PARTES.index; de = lambda *n: c.corpo & np.isin(c.pv, [I(x) for x in n]); r = lambda x, d=0: round(float(x), d); R = {}
for n in Z.files:
    X = Z[n].astype(float) * 1000; pe = X[de('pe.E', 'pe.D')]; q = X[de('cabeca')][:, 2].min(); base = np.ptp(pe[:, 0]); jo = M[n].get('joelhos_altura_mm')
    R[n] = {'base_mm': r(base), 'queixo_mm': r(q), 'base_por_queixo': r(base / q, 2), 'tronco_acima_dos_joelhos_mm': r(X[de('tronco')][:, 2].min() - np.mean(jo)), 'mao_ate_a_perna_mm': {k: r(cKDTree(X[de(f'coxa.{k}', f'canela.{k}')]).query(X[de(f'mao.{k}')])[0].min()) for k in 'ED'}, 'sola_do_chao_mm': {k: r(X[de(f'pe.{k}')][:, 2].min(), 1) for k in 'ED'}, 'entre_joelhos_mm': M[n]['entre_joelhos_mm'], 'entre_tornozelos_mm': M[n]['entre_tornozelos_mm']}; print(n, R[n])
json.dump(R, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print('SILHUETA_OK', len(R))
