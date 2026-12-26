"""Passo 3 do joelho novo: formas que arredondam o joelho dobrado. Fora do Blender, não grava .blend.
  ENTERRADO_SO=<enterrado.so> python3 src/joelho/joelho_redondo.py <c_passo2> <passo2.json> <caminho da pose.npz> <saida.json> [opção=valor]
  c_: auditoria_corpo/extrair.py; caminho: agachar/fundo/caminho.py, com a cópia do passo 2 aberta, do Parado até a pose de agachar.
  Para cada passo do caminho, a pele do joelho vai para onde deveria estar:
    arco: em vez da linha reta entre coxa e canela, que esvazia a dobra, cada ponto gira em volta do joelho e mantém a distância até ele;
    domo: a frente do joelho cresce para fora (domoL, domoR, em mm), e logo abaixo dela a canela recua um pouco (cintura, em mm), para separar joelho, canela e pé;
    contato: onde uma parte entra na outra, as duas recuam até encostar.
  O resultado vira 2 formas por perna, movidas só pela dobra do joelho para a frente. Zero até 40 graus (o Kumo parado chega a 28). Joelho que dobra ao contrário, como nas KQ, não usa.
  Não mudam: cauda, os 15 travados, a prega da virilha direita (que viraria do avesso) e os vizinhos deles; o efeito some a uns 17 cm do joelho."""
import sys, json, numpy as np; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial.transform import Rotation as Ro; from scipy.sparse import diags; from scipy.sparse.csgraph import dijkstra
T15 = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]; PREGA = [527, 557, 2218, 2219, 2221, 2232, 2234, 2235, 2237, 2238]; s3 = lambda x: (lambda y: y * y * (3 - 2 * y))(np.clip(x, 0, 1))
OP = dict(domoL=15, domoR=55, cintura=20, arco_de=40, arco_ate=75, domo_de=45, domo_ate=110, voltas=12, raio=.21, carne=.3, comp=3, liso=5)


class Joelho:
    def __init__(s, conf, passo2, carne=.3):
        c = s.c = Corpo(conf); n = s.n = c.nv; s.G = c.gn.index; s.W = c.W / c.W.sum(1, keepdims=True); s.X1 = np.c_[c.co, np.ones(n)]; s.lado = np.where(c.co[:, 0] > -.11, 'L', 'R'); s.eixo = {l: np.array(F['eixo_do_giro']) for l, F in json.load(open(passo2))['formas'].items()}
        v = coo_matrix((np.ones(2 * len(c.edges)), np.r_[c.edges, c.edges[:, ::-1]].T), (n, n)).tocsr(); s.viz = diags(1 / np.maximum(np.asarray(v.sum(1)).ravel(), 1)) @ v
        t = s.W[:, [i for i, g in enumerate(c.gn) if g.startswith('tail')]].sum(1) > 1e-6; t[T15] = t[PREGA] = True; s.trava = t | ~c.corpo; g = coo_matrix((np.linalg.norm(c.co[c.edges[:, 0]] - c.co[c.edges[:, 1]], axis=1), c.edges.T), (n, n)).tocsr(); d = dijkstra(g, False, indices=np.where(t & c.corpo)[0], min_only=True, limit=.4); d[~np.isfinite(d)] = .4
        s.perna = sum(s.W[:, s.G(f'{p}.{l}')] for p in ('thigh', 'shin', 'joelho_extra') for l in 'LR'); s.kd = np.min([np.linalg.norm(c.co - c.cab['shin.' + l], axis=1) + 9 * (s.lado != l) for l in 'LR'], 0); s.solto = s3((d - .01) / .05); s.livre = s3((d - .03) / .06) * s3(s.perna / carne); s.solto[s.trava] = s.livre[s.trava] = 0

    def dobra(s, M, l): return float(np.degrees(Ro.from_matrix(M[s.G('thigh.' + l), :3, :3].T @ M[s.G('shin.' + l), :3, :3]).as_rotvec() @ s.eixo[l]))

    def alvo(s, M, X, op):
        c, W, X1, co = s.c, s.W, s.X1, s.c.co; Y = X.copy(); fim = s.solto * s3((op['raio'] - s.kd) / .07)
        for l, ang, ce in (('L', 8, .06), ('R', 18, .08)):   # ang: para onde a frente do joelho olha em pé; ce: quanto o meio da perna fica atrás do osso
            th = s.dobra(M, l); t, a, e = (s.G(f'{x}.{l}') for x in ('thigh', 'shin', 'joelho_extra')); T, S, E = M[t], M[a], M[e]; g = W[:, t] + W[:, a] + W[:, e]; i = np.where((g > .02) & ~s.trava & (s.lado == l))[0]
            if th <= op['arco_de']: continue
            K0 = c.cab['shin.' + l]; K = T[:3, :3] @ K0 + T[:3, 3]; rv = Ro.from_matrix(S[:3, :3] @ T[:3, :3].T).as_rotvec(); ax = rv / np.linalg.norm(rv); w = (W[i, a] + .5 * W[i, e]) / g[i]
            lin = W[i, t, None] * (X1[i] @ T[:3].T) + W[i, a, None] * (X1[i] @ S[:3].T) + W[i, e, None] * (X1[i] @ E[:3].T); arco = K + Ro.from_rotvec(rv[None] * w[:, None]).apply(X1[i] @ T[:3].T - K); Y[i] += s3((th - op['arco_de']) / (op['arco_ate'] - op['arco_de'])) * (g[i, None] * arco - lin)
            ct, cs = T[:3, :3] @ (c.cab['thigh.' + l] - K0), S[:3, :3] @ (c.pon['shin.' + l] - K0); b = -(ct / np.linalg.norm(ct) + cs / np.linalg.norm(cs)); b -= ax * (b @ ax); b /= np.linalg.norm(b)   # b: para onde o joelho aponta
            fr = np.array([np.sin(np.radians(ang)), -np.cos(np.radians(ang))]); r = co[:, :2] - K0[:2] + fr * ce; az = np.degrees(np.arctan2(r @ [-fr[1], fr[0]], r @ fr)); h = co[:, 2] - K0[2]; onde = lambda z, sz: np.exp(-((h - z) / sz) ** 2 - (az / 42) ** 2) * g * (s.lado == l) * ~s.trava
            D = Y - (K - b * ce); D -= .6 * np.outer(D @ ax, ax); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6); Y += s3((th - op['domo_de']) / (op['domo_ate'] - op['domo_de'])) / 1000 * ((op['domo' + l] * onde(0, .06) - op['cintura'] * onde(-.085, .035))[:, None] * D)
        return X + (Y - X) * fim[:, None]

    def contato(s, Y, op):
        c, n = s.c, s.n; D = np.zeros_like(Y); ok = s.livre[:, None]
        for it in range(op['voltas']):
            Z = Y + D; _, f, q = c.medir(Z); nv, nf, _ = c.normais(Z); f = np.where(c.valido, f, 0); f[(c.pq == 0) & (c.pf[q] == 0)] = 0; g = np.zeros((n, 3)); k = np.zeros(n); i = np.where(f[:n] > .002)[0]; g[i] -= nv[i] * f[i, None]; k[i] += 1
            for u in np.where(f[n:] > .002)[0]: g[c.F[u]] -= .7 * nf[u] * f[n + u]; k[c.F[u]] += 1
            g *= ok / np.maximum(k, 1)[:, None]
            for _ in range(2): g = (.5 * g + .5 * (s.viz @ g)) * ok
            D += .5 * g; D = (.7 * D + .3 * (s.viz @ D)) * ok if it % 4 == 3 else D
        return Y + D


if __name__ == '__main__':
    CO, J2, CAM, OUT = sys.argv[1:5]; op = OP | {k: float(v) for k, v in (x.split('=') for x in sys.argv[5:])}; op['voltas'] = int(op['voltas']); J = Joelho(CO, J2, op['carne']); N = int(op['comp']); c = J.c; z = np.load(CAM); nm = [str(x) for x in z['nomes']]; MM = z['M'][:, [nm.index(g) for g in c.gn]].astype(float); VV = z['V'].astype(float); A = np.einsum('vb,fbij->fvij', J.W, MM[:, :, :3, :3])
    TH = {l: np.array([J.dobra(M, l) for M in MM]) for l in 'LR'}; De = []
    for f, (M, X) in enumerate(zip(MM, VV)):
        Y = J.alvo(M, X, op); t = max(TH[l][f] for l in 'LR'); u = s3((t - op['arco_de']) / (op['arco_ate'] - op['arco_de'])); Y = Y + u * (J.contato(Y, op) - Y) if u > 0 else Y; De.append(np.linalg.solve(A[f], (Y - X)[..., None])[..., 0])   # quanto a pele muda antes de os ossos a dobrarem
    De = np.array(De); FO = {}
    for l in 'LR':
        vl = np.where((np.linalg.norm(De, axis=2).max(0) > 2e-4) & (J.lado == l))[0]; Y = De[:, vl].reshape(len(MM), -1); th = TH[l]; g = np.linspace(op['arco_de'], th.max(), round((th.max() - op['arco_de']) / 5) + 1); H = np.stack([np.interp(th, g, x) for x in np.eye(len(g))], 1)[:, 1:]; L2 = np.diff(np.eye(len(g)), 2, 0)[:, 1:] * op['liso']; C = np.linalg.lstsq(np.r_[H, L2], np.r_[Y, np.zeros((len(L2), Y.shape[1]))], rcond=None)[0]   # valor em cada dobra, sem saltos
        u, sv, vt = np.linalg.svd(C, full_matrices=False); cur = np.r_[np.zeros((1, N)), u[:, :N] * sv[:N]]; k = cur[np.abs(cur).argmax(0), np.arange(N)]; cur /= k; S = vt[:N] * k[:, None]; e = np.linalg.norm((np.stack([np.interp(th, g, x) for x in cur.T], 1) @ S - Y).reshape(len(MM), -1, 3), axis=2)
        FO[l] = {'eixo_do_giro': J.eixo[l].tolist(), 'dobra_graus': g.round(3).tolist(), 'curvas': cur.T.round(6).tolist(), 'vertices': vl.tolist(), 'formas': S.reshape(N, -1, 3).round(7).tolist()}; print(l, 'vértices', len(vl), 'dobra', th.min().round(1), th.max().round(1), 'resto (mm) médio/maior', (e.mean() * 1000).round(2), (e.max() * 1000).round(1), 'tamanho (mm)', [round(float(np.linalg.norm(x, axis=1).max() * 1000)) for x in S.reshape(N, -1, 3)])
    json.dump({'base': 'kumo_v9_O_exp_e1e8_joelho_2_pe.blend', 'opções': op, 'formas': FO}, open(OUT, 'w')); print('REDONDO_OK', len(set(T15) & set(sum((F['vertices'] for F in FO.values()), []))), 'travados')
