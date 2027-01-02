"""Passo 1 do joelho novo: um osso extra em cada joelho, que gira metade do que a canela gira, com os pesos dele, e as formas que mantêm o Kumo em pé igual ao oficial. Fora do Blender, não grava .blend.
  python3 src/joelho/pesos.py <c_oficial.npz (auditoria_corpo/extrair.py)> <m_oficial.npz (pernas/matrizes_limpas.py)> <caminho.npz> <ajuste.npz (agachar/fundo)> <saida.json> [opção=valor]
  Alvo dos pesos: a perna simulada do agachar fundo. Só se redivide o peso que hoje é de thigh e shin, entre thigh, shin e o osso extra, em vértices da coxa e da canela abaixo de 36 cm. O peso de hips e foot fica como está: com o pé livre, os pesos decoravam o agachar e quebravam Correr e Caminhar. Quem tem peso da cauda e os 15 vértices travados fica de fora.
  Formas: 2 por perna, movidas pela dobra do joelho. De 0° a 30° (o Kumo em pé) devolvem a pele de hoje; de 30° a 80° somem.
  suave: quanto cada peso acompanha os vizinhos. voltas: quantas vezes. some: em que dobra as formas acabam."""
import sys, json, numpy as np; sys.path[:0] = ['src/auditoria_corpo']; from corpo import *; from scipy.optimize import nnls; from scipy.sparse import coo_matrix; from scipy.spatial.transform import Rotation as Ro
CF, MF, CAM, AJ, OUT = sys.argv[1:6]; op = dict(x.split('=') for x in sys.argv[6:]); SUAVE, VOLTAS, SOME = float(op.get('suave', .5)), int(op.get('voltas', 3)), float(op.get('some', 80)); c = Corpo(CF); Z, C, A = np.load(MF), np.load(CAM), np.load(AJ); gn = c.gn; assert [str(x) for x in Z['nomes']] == gn; G = gn.index; W = c.W / c.W.sum(1, keepdims=True); fac = Z['fac']; M = Z['M'].astype(float); nmC = [str(x) for x in C['nomes']]; MF_ = C['M'][:, [nmC.index(x) for x in gn]]; EX = [f'joelho_extra.{l}' for l in 'LR']; r = A['reg']; V = A['alvo'].astype(float); n = c.nv
T15 = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]; rabo = W[:, [i for i, g in enumerate(gn) if g.startswith('tail')]].sum(1); viz = coo_matrix((np.ones(2 * len(c.edges)), np.r_[c.edges, c.edges[:, ::-1]].T), (n, n)).tocsr(); gr = np.maximum(np.asarray(viz.sum(1)), 1)
pos = np.full(n, -1); pos[r] = np.arange(len(r)); livre = (pos >= 0) & (rabo < 1e-6) & np.isin(c.pv, [PARTES.index(p) for p in ('coxa.E', 'coxa.D', 'canela.E', 'canela.D')]) & (c.co[:, 2] < .36); livre[T15] = False; vs = np.where(livre)[0]; LADO = np.where(c.co[:, 0] > -.11, 'L', 'R'); PF = np.ones(len(MF_)); PF[0] = 4
def extra(M):   # metade do giro da canela em relação à coxa, no mesmo ponto em que o joelho dobra
    o = []
    for l in 'LR':
        K = c.cab['shin.' + l]; T, S = M[:, G('thigh.' + l)], M[:, G('shin.' + l)]; R = T[:, :3, :3]; d = Ro.from_matrix(np.einsum('fji,fjk->fik', R, S[:, :3, :3])).as_rotvec(); g = np.zeros_like(T); g[:, 3, 3] = 1; g[:, :3, :3] = np.einsum('fij,fjk->fik', R, Ro.from_rotvec(d / 2).as_matrix()); g[:, :3, 3] = R @ K + T[:, :3, 3] - g[:, :3, :3] @ K; o.append(g)
    return np.concatenate([M, np.stack(o, 1)], 1)
M, MF_ = extra(M), extra(MF_); gn = gn + EX; G = gn.index; W = np.c_[W, np.zeros((n, 2))]; dados = {}
for v in vs:
    bs = [G(f'{p}.{LADO[v]}') for p in ('thigh', 'shin', 'joelho_extra')]; ph = np.r_[c.co[v], 1]; X = np.einsum('fbij,j->fbi', MF_[:, :, :3], ph); w0 = W[v].copy(); w0[bs] = 0; dados[v] = (bs, (X[:, bs].transpose(0, 2, 1) * PF[:, None, None]).reshape(-1, 3), ((V[:, pos[v]] - np.einsum('b,fbi->fi', w0, X)) * PF[:, None]).ravel(), 1 - w0.sum())
Wn = W.copy(); med = W * 0
for it in range(1 + VOLTAS):   # 1a volta quase livre; depois, perto da média dos vizinhos, para não ficar em degraus
    N = Wn.copy()
    for v, (bs, B, b, s) in dados.items():
        if s < 1e-6: continue
        l = .02 if it == 0 else SUAVE; w = nnls(np.r_[B, l * np.eye(3), np.full((1, 3), 20.)], np.r_[b, l * med[v, bs], 20 * s])[0]; N[v, bs] = w * s / w.sum()
    Wn = N; med = np.asarray(viz @ Wn) / gr
for v in vs:
    k = np.argsort(-Wn[v]); Wn[v, k[4:]] = 0; Wn[v, Wn[v] < 1e-4] = 0; Wn[v] /= Wn[v].sum()
mud = np.where(np.abs(Wn - W).max(1) > 1e-5)[0]; Wn = np.where(np.isin(np.arange(n), mud)[:, None], Wn, W)
# formas: o que cada ponto precisa andar, antes dos ossos, para a pele sair igual à de hoje
kq = np.array([str(a).startswith('KQ_') for a in fac]); fr = np.where(fac == 'Parado')[0]; FO, ang = {}, {}
for l in 'LR':
    R = np.einsum('fji,fjk->fik', M[:, G('thigh.' + l), :3, :3], M[:, G('shin.' + l), :3, :3]); rv = Ro.from_matrix(R).as_rotvec(); m = ~kq & (np.linalg.norm(rv, axis=1) > .14); ax = rv[m].sum(0); ax /= np.linalg.norm(ax); th = np.degrees(rv @ ax); ang[l] = th[fr]; vl = mud[LADO[mud] == l]
    a = np.einsum('vb,fbij->fvij', W[vl], M[fr][:, :, :3]); b = np.einsum('vb,fbij->fvij', Wn[vl], M[fr][:, :, :3]); P = np.einsum('fvij,vj->fvi', a[..., :3], c.co[vl]) + a[..., 3]; D = np.linalg.solve(b[..., :3], (P - b[..., 3])[..., None])[..., 0] - c.co[vl]; Y = D.reshape(len(fr), -1); t = np.radians(th[fr])
    base = lambda t: np.stack([np.sin(t), 1 - np.cos(t), (1 - np.cos(t)) * np.sin(t)], 1); u, s, vt = np.linalg.svd(Y, full_matrices=False); q = np.linalg.lstsq(base(t), u[:, :2] * s[:2], rcond=None)[0]   # quanto de cada forma, em função da dobra
    g = np.arange(0, 31); cur = base(np.radians(g)) @ q; k = np.abs(cur).max(0); fim = lambda x: 1 - (lambda y: y * y * (3 - 2 * y))(np.clip((x - 30) / (SOME - 30), 0, 1)); g2 = np.linspace(30, SOME, 11)[1:]; cur = np.r_[cur, cur[-1:] * fim(g2)[:, None]] / k; g = np.r_[g, g2]
    e = np.linalg.norm(np.stack([np.interp(th[fr], g, cur[:, i]) for i in (0, 1)], 1) @ (vt[:2] * k[:, None]) - Y, axis=None); rs = np.linalg.norm((np.stack([np.interp(th[fr], g, cur[:, i]) for i in (0, 1)], 1) @ (vt[:2] * k[:, None]) - Y).reshape(len(fr), -1, 3), axis=2).max() * 1000
    FO[l] = {'eixo_do_giro': ax.tolist(), 'dobra_graus': g.tolist(), 'curvas': cur.T.round(6).tolist(), 'vertices': vl.tolist(), 'formas': (vt[:2] * k[:, None]).reshape(2, -1, 3).round(7).tolist()}; print(l, 'vértices', len(vl), 'dobra no Parado', th[fr].min().round(1), th[fr].max().round(1), 'resto (mm)', rs.round(3), 'tamanho das formas (mm)', [round(float(np.linalg.norm(np.array(f), axis=1).max() * 1000), 1) for f in FO[l]['formas']])
ig = lambda v: {gn[b]: round(float(Wn[v, b]), 6) for b in np.where(Wn[v] > 0)[0]}
json.dump({'base': 'kumo_v9_O_corrigido_e1e8.blend', 'osso_extra': EX, 'opções': [SUAVE, VOLTAS, SOME], 'pesos': {int(v): ig(v) for v in mud}, 'formas': FO}, open(OUT, 'w')); print('PESOS_OK', len(mud), 'máx ossos', max((Wn[v] > 0).sum() for v in mud), 'com cauda', int((rabo[mud] > 0).sum()), 'dos 15', len(set(mud) & set(T15)))
