"""Separa peso, pivô e animação nas pernas por SIMULAÇÃO fora do Blender. Nenhum modelo é lido para gravação nem alterado.

    python3 src/pernas/simular.py <polys.npz> <conf.npz> <pesos.npz> <saida.json> anim=<mat.npz> [anim2=<mat2.npz> ...]

Pesos simulados (só para medir quanto do defeito é peso; não são uma proposta final):
  pe<h>  tornozelo por um plano que passa acima do peito do pé e dos dedos, com faixa de +-h mm: o pé inteiro segue o osso do pé
  jo<h>  joelho centrado no pivô, faixa de +-h mm
Regiões por altura (iguais às de juntas_ombro/fechamento.py). 'lâmina': quanto a parte do pé à frente do tornozelo se deforma em
relação ao osso do pé (RMS em mm; pé rígido = 0). Dobras: ângulo entre faces vizinhas cresce mais de 60 graus."""
import sys, os, json, collections, multiprocessing
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'juntas_ombro')); from lbs import LBS
a = sys.argv[1:]; Z = np.load(a[0]); AN = [x.split('=') for x in a[4:]]; W0 = np.load(a[2])['W'].astype(np.float64)
B = LBS(AN[0][1], a[1]); co = B.co; gn = B.gn; g = lambda k: gn.index(k); x, y, z = co.T
soma = lambda W, *p: W[:, [i for i, n in enumerate(gn) if n.startswith(p)]].sum(1)
cauda = soma(W0, 'tail') > .05; mao = soma(W0, 'hand', 'dedo', 'polegar', 'metacarpo') > .05
liso = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip((t + 1) / 2, 0, 1))
PL = {'R': ((-.06, .15), (.20, .095)), 'L': ((-.10, .15), (.14, .095))}   # (y, z) da frente e de trás do plano do tornozelo


def sim(pe=None, jo=None, lados='RL'):
    W = W0.copy()
    for s in lados:
        T, H, F = g('thigh.' + s), g('shin.' + s), g('foot.' + s); perna = (W0[:, T] + W0[:, H] + W0[:, F] > .3) & ~cauda & ~mao & (z < .75)
        if jo:
            m = perna & (z < .36); t = W[m, T] + W[m, H]; k = liso((z[m] - .22) / (jo / 1000)); W[m, T], W[m, H] = t * k, t * (1 - k)
        if pe:
            (y0, z0), (y1, z1) = PL[s]; n = np.array([z0 - z1, y1 - y0]); n /= np.linalg.norm(n); d = (y - y0) * n[0] + (z - z0) * n[1]
            m = perna & (z < .30); t = W[m, H] + W[m, F] + (W[m, T] if not jo else 0) * (d[m] < 0); k = liso(d[m] / (pe / 1000))
            W[m, T] *= ~((d[m] < 0) & (not jo)); W[m, F], W[m, H] = t * (1 - k), t * k
    return W


REG = {}
for s, n in (('R', 'D'), ('L', 'E')):
    p = (soma(W0, f'thigh.{s}', f'shin.{s}', f'foot.{s}') > .3) & ~cauda & ~mao & (z < .75)
    REG[f'tornozelo e pé {n}'] = p & (z < .16); REG[f'joelho {n}'] = p & (z >= .14) & (z < .34); REG[f'quadril {n}'] = p & (z >= .32)
E = B.edges; C0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1); ok = (C0 >= .005) & (z[E] < .75).all(1); E = E[ok]; C0 = C0[ok]; rE = {k: m[E].all(1) for k, m in REG.items()}
st = np.r_[0, np.cumsum(Z['n'])]; F = [Z['flat'][st[i]:st[i + 1]] for i in range(len(Z['n']))]; F = [f for f in F if (z[f] < .75).all()]
T, dono, ed = [], [], collections.defaultdict(list)
for q, f in enumerate(F):
    for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); dono.append(q)
    for u, v in zip(f, np.roll(f, -1)): ed[(min(u, v), max(u, v))].append(q)
T = np.array(T); dono = np.array(dono); K = np.array([e for e, q in ed.items() if len(q) == 2]); Q = np.array([q for q in ed.values() if len(q) == 2]); rK = {k: m[K].all(1) for k, m in REG.items()}
US = np.where(z < .75)[0]


def ang(X):
    n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); N = np.stack([np.bincount(dono, n[:, i], len(F)) for i in range(3)], 1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); return np.degrees(np.arccos(np.clip((N[Q[:, 0]] * N[Q[:, 1]]).sum(1), -1, 1)))


A0 = ang(co); FR = {s: np.where((W0[:, g('foot.' + s)] > .15) & (z < .14) & (y < {'R': -.06, 'L': -.10}[s]))[0] for s in 'RL'}


def caso(c):
    nome, mt, W = c; L = LBS(mt, a[1]); fac = np.array([str(f) for f in L.fac]); n = len(fac); X = co.copy(); c3, c1 = np.zeros(len(E)), np.zeros(len(E)); mx = np.full(len(E), -1.); cd = np.zeros(len(K))
    pq = {k: np.zeros(n, int) for k in REG}; lam = {s: np.zeros(n) for s in 'RL'}
    for j in range(n):
        X[US] = L.deform(W, j, US); l = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / C0 - 1; h = l > 1; c3 += l > .3; c1 += h; mx = np.maximum(mx, l); cd += ang(X) - A0 > 60
        for k, m in rE.items(): pq[k][j] = (h & m).sum()
        for s in 'RL':
            M = L.M[j, L.nomes.index('foot.' + s)]; lam[s][j] = 1000 * np.sqrt((((co[FR[s]] @ M[:3, :3].T + M[:3, 3]) - X[FR[s]]) ** 2).sum(1).mean())
    r = {}
    for k, m in rE.items():
        pa = {f: int(pq[k][fac == f].sum()) for f in dict.fromkeys(fac)}; q = np.argsort(-pq[k])[:1]
        r[k] = {'>30%': int(c3[m].sum()), '>100%': int(c1[m].sum()), 'cronicas': int((c1[m] > n / 2).sum()), 'max_%': round(100 * float(mx[m].max())), 'dobras': int(cd[rK[k]].sum()),
                'por_animacao_>100%': {f: v for f, v in sorted(pa.items(), key=lambda t: -t[1]) if v}, 'quadro_critico': {f: [int(np.argmax(pq[k][fac == f])), int(pq[k][fac == f].max())] for f, v in sorted(pa.items(), key=lambda t: -t[1])[:8] if v}}
    for s, nn in (('R', 'D'), ('L', 'E')): r[f'lâmina {nn} mm'] = {'mediana': round(float(np.median(lam[s])), 1), 'max': round(float(lam[s].max()), 1), 'por_animacao_max': {f: round(float(lam[s][fac == f].max()), 1) for f in dict.fromkeys(fac)}}
    return nome, r


if __name__ == '__main__':
    V = {'atual': W0, 'pe30': sim(30), 'pe45': sim(45), 'pe60': sim(60), 'jo50': sim(None, 50), 'jo70': sim(None, 70), 'pe45+jo70': sim(45, 70)}
    CS = [(f'{an}|{v}', mt, W) for an, mt in AN for v, W in V.items()]; out = {}
    with multiprocessing.get_context('fork').Pool(4) as p:
        for nm, r in p.imap(caso, CS):
            out[nm] = r; print(f'== {nm:18s}', ' | '.join(f"{k.replace('tornozelo e pé','pé')}: {v['>30%']}/{v['>100%']}/{v['max_%']}%/d{v['dobras']}" if '>30%' in v else f"{k} {v['mediana']}/{v['max']}" for k, v in r.items()), flush=True)
    json.dump(out, open(a[3], 'w'), indent=1, ensure_ascii=False)
