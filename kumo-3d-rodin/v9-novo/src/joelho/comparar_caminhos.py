"""Por onde começar o joelho novo: mudar o eixo, só os pesos ou pôr um osso extra? Simulação fora do Blender, nada é gravado em .blend.
  ENTERRADO_SO=<enterrado.so> python3 src/joelho/comparar_caminhos.py <c_oficial.npz> <m_oficial.npz> <caminho.npz> <ajuste.npz> <saida.json>
  Eixos: o de hoje; joelho = só o joelho recua; joelho e tornozelo; quadril, joelho e tornozelo no centro da perna. Pé e quadril ficam no lugar e a perna é resolvida de novo, dobrando para o mesmo lado.
  Pesos: refeitos com o mesmo alvo e as mesmas regras de pesos.py, só entre coxa, canela e (se houver) o osso extra. 1 quadro a cada 2. O Parado NÃO é segurado aqui; quem faz isso é pesos.py."""
import sys, json, numpy as np; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from volume import Juntas; from scipy.optimize import nnls; from scipy.sparse import coo_matrix; from scipy.spatial.transform import Rotation as Ro; from concurrent.futures import ProcessPoolExecutor
CF, MF, CAM, AJ, OUT = sys.argv[1:6]; c = Corpo(CF); JV = Juntas(c); Z = dict(np.load(MF)); C = dict(np.load(CAM)); A = dict(np.load(AJ)); G = c.gn.index; W = c.W / c.W.sum(1, keepdims=True); nB = W.shape[1]; nC = [str(x) for x in C['nomes']]; M0 = np.concatenate([Z['M'].astype(float), C['M'][:, [nC.index(x) for x in c.gn]]]); fac = np.r_[Z['fac'], ['Fundo'] * len(C['M'])]; ff = np.where(fac == 'Fundo')[0]; kq = np.array([str(a).startswith('KQ_') for a in fac]); r = A['reg']; V = A['alvo'].astype(float); u = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
T15 = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]; rabo = W[:, [i for i, g in enumerate(c.gn) if g.startswith('tail')]].sum(1); viz = coo_matrix((np.ones(2 * len(c.edges)), np.r_[c.edges, c.edges[:, ::-1]].T), (c.nv, c.nv)).tocsr(); gr = np.maximum(np.asarray(viz.sum(1)), 1); pos = np.full(c.nv, -1); pos[r] = np.arange(len(r)); livre = (pos >= 0) & (rabo < 1e-6) & np.isin(c.pv, [PARTES.index(p) for p in ('coxa.E', 'coxa.D', 'canela.E', 'canela.D')]) & (c.co[:, 2] < .36); livre[T15] = False; vs = np.where(livre)[0]; LADO = np.where(c.co[:, 0] > -.11, 'L', 'R')
leg = W[:, [G(f'{p}.{l}') for p in ('thigh', 'shin', 'foot') for l in 'LR']].sum(1) > 1e-6; E = c.edges[(leg & c.corpo)[c.edges].any(1) & c.corpo[c.edges].all(1)]; L0 = np.linalg.norm(c.co[E[:, 0]] - c.co[E[:, 1]], axis=1); E, L0 = E[L0 > .005], L0[L0 > .005]; ph = np.c_[c.co, np.ones(c.nv)]
HOJE = {l: [1000 * c.cab[f'{p}.{l}'] for p in ('thigh', 'shin', 'foot')] for l in 'LR'}; HC, AC = {'L': [28, 0, 400], 'R': [-267, 45, 400]}, {'L': [56, 20, 95], 'R': [-298, 68, 95]}; FR = {'L': (.274, -.962), 'R': (-.196, -.981)}   # centros da perna medidos no estudo do agachar fundo; FR = para onde o joelho dobra
def eixo(l, H, A_, mm): H, A_ = np.array(H, float), np.array(A_, float); t = (H[2] - 215) / (H[2] - A_[2]); return [H, H + (A_ - H) * t + mm * np.array([*FR[l], 0]), A_]
EIXOS = {'hoje': None, 'joelho': {l: eixo(l, HOJE[l][0], HOJE[l][2], 8) for l in 'LR'}, 'joelho e tornozelo': {l: eixo(l, HOJE[l][0], AC[l], 10) for l in 'LR'}, 'quadril, joelho e tornozelo': {l: eixo(l, HC[l], AC[l], 10) for l in 'LR'}}
def resolve(l, novo):   # perna de dois ossos: quadril preso à bacia, tornozelo preso ao pé, dobra no plano de hoje
    Mh, Mf, Mt, Ms = (M0[:, G(n)] for n in ('hips', f'foot.{l}', f'thigh.{l}', f'shin.{l}')); H, K, A_ = [np.array(x) / 1000 for x in novo]; Ho, Ko, Ao = [np.array(x) / 1000 for x in HOJE[l]]; ap = lambda M, p: M[:, :3, :3] @ p + M[:, :3, 3]; h, a, k0 = ap(Mh, H), ap(Mf, A_), ap(Ms, Ko); lt, ls = np.linalg.norm(K - H), np.linalg.norm(A_ - K); d = h - a; D0 = np.linalg.norm(d, axis=1); D = np.minimum(D0, .99999 * (lt + ls)); y = u(d)
    yo = u(Ho - Ao); eo = u((Ko - Ao) - yo * ((Ko - Ao) @ yo)); n = Mt[:, :3, :3] @ np.cross(yo, eo); n = u(n - y * (n * y).sum(1, keepdims=True)); e = np.cross(n, y); sg = np.sign(((k0 - a) * e).sum(1)); sg[sg == 0] = 1; x = (ls * ls - lt * lt + D * D) / (2 * D); q = np.sqrt(np.maximum(ls * ls - x * x, 0)); a2 = h - y * D[:, None]; k = a2 + y * x[:, None] + e * (q * sg)[:, None]; y0 = u(H - A_); e0 = K - A_; e0 = u(e0 - y0 * (e0 @ y0)); n0 = np.cross(y0, e0)
    def mat(p0, p1, P0, P1): t0, t = u(p1 - p0), u(P1 - P0); R = np.stack([t, n, np.cross(t, n)], -1) @ np.stack([t0, n0, np.cross(t0, n0)], -1).T; o = np.zeros((len(P0), 4, 4)); o[:, :3, :3] = R; o[:, :3, 3] = P0 - R @ p0; o[:, 3, 3] = 1; return o
    return mat(H, K, h, k), mat(K, A_, k, a2)
def caso(x):
    nome, tem = x; arts = EIXOS[nome]; MM = np.concatenate([M0, np.zeros((len(M0), 2, 4, 4))], 1); Wn = np.c_[W, np.zeros((c.nv, 2))]
    for i, l in enumerate('LR'):
        if arts: MM[:, G('thigh.' + l)], MM[:, G('shin.' + l)] = resolve(l, arts[l])
        K = np.array((arts or HOJE)[l][1]) / 1000; T, S = MM[:, G('thigh.' + l)], MM[:, G('shin.' + l)]; R = T[:, :3, :3]; d = Ro.from_matrix(np.einsum('fji,fjk->fik', R, S[:, :3, :3])).as_rotvec(); g = np.zeros_like(T); g[:, 3, 3] = 1; g[:, :3, :3] = np.einsum('fij,fjk->fik', R, Ro.from_rotvec(d / 2).as_matrix()); g[:, :3, 3] = R @ K + T[:, :3, 3] - g[:, :3, :3] @ K; MM[:, nB + i] = g
    if tem != 'pesos de hoje':
        PF = np.ones(len(ff)); PF[0] = 4; med, W0 = Wn * 0, Wn.copy()
        for it in range(4):
            N = Wn.copy()
            for v in vs:
                l = LADO[v]; bs = [G('thigh.' + l), G('shin.' + l)] + ([nB + 'LR'.index(l)] if tem == 'osso extra' else []); n = len(bs); w0 = W0[v].copy(); w0[bs] = 0; s = 1 - w0.sum()
                if s < 1e-6: continue
                X = np.einsum('fbij,j->fbi', MM[ff][:, :, :3], ph[v]); lam = .02 if it == 0 else .5; w = nnls(np.r_[(X[:, bs].transpose(0, 2, 1) * PF[:, None, None]).reshape(-1, n), lam * np.eye(n), np.full((1, n), 20.)], np.r_[((V[:, pos[v]] - np.einsum('b,fbi->fi', w0, X)) * PF[:, None]).ravel(), lam * med[v, bs], 20 * s])[0]; N[v, bs] = w * s / w.sum()
            Wn = N; med = np.asarray(viz @ Wn) / gr
        for v in vs: k = np.argsort(-Wn[v]); Wn[v, k[4:]] = 0; Wn[v] /= Wn[v].sum()
    Q = MM[::2]; f, k = fac[::2], kq[::2]; X = np.concatenate([np.einsum('fvij,vj->fvi', np.einsum('vb,fbij->fvij', Wn, Q[i:i + 64, :, :3]), ph) for i in range(0, len(Q), 64)]); vol = np.array([[100 * JV.volume(q, n) / JV.volume(c.co, n) for n in ('joelho.E', 'joelho.D')] for q in X]); a = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0 - 1; fim = np.einsum('vij,vj->vi', np.einsum('vb,bij->vij', Wn, MM[ff[-1], :, :3]), ph); _, fu, q = c.medir(fim); fu = np.where(c.valido, fu, 0); fu[(c.pq == 0) & (c.pf[q] == 0)] = 0; so = lambda m: {'arestas acima de 100%': int((a[m] > 1).sum()), 'arestas esmagadas': int((a[m] < -.6).sum()), 'menor volume dos joelhos [E, D]': [round(x) for x in vol[m].min(0)]}
    return nome, tem, {'agachar fundo: volume [E, D]': [round(100 * JV.volume(fim, n) / JV.volume(c.co, n)) for n in ('joelho.E', 'joelho.D')], 'agachar fundo: entra (mm)': round(float(fu.max() * 1000)), 'fora das KQ': so(~k), 'KQ': so(k), 'menor volume por ação': {n: [round(x) for x in vol[f == n].min(0)] for n in ('O_Agachar', 'Pular', 'Correr', 'O_Correr', 'Caminhar')}}
if __name__ == '__main__':
    R = {}
    with ProcessPoolExecutor(3) as ex:
        for n, t, d in ex.map(caso, [('hoje', 'pesos de hoje')] + [(e, t) for e in EIXOS for t in ('pesos refeitos', 'osso extra')] + [('joelho', 'pesos de hoje')]): R[f'eixo: {n} | {t}'] = d; print(f'{n:28s} {t:15s}', json.dumps(d, ensure_ascii=False))
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print('CAMINHOS_OK', len(R))
