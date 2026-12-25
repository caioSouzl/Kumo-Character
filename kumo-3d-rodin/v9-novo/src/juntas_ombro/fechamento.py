"""Auditoria de fechamento da parte superior (e ponto de partida das pernas), fora do Blender, nas 43 animações.

    python3 src/juntas_ombro/fechamento.py <polys.npz> <juntas.json> <saida.json> rotulo=mat.npz,conf.npz,pesos.npz ...

juntas.json: {osso: [x, y, z]} com a cabeça de cada osso no repouso. As regiões são as mesmas em todos os casos.
Por região: arestas de 5 mm ou mais que esticam >30% e >100%, crônicas (>100% em mais da metade dos quadros), maior
esticamento, dobras (o ângulo entre faces vizinhas cresce mais de 60°; conta a aresta com os dois vértices na região,
sem corte de face) e as animações com mais arestas >100%. Todos os casos precisam ter a mesma malha."""
import sys, os, json, collections, multiprocessing
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lbs import LBS
a = sys.argv[1:]; z = np.load(a[0]); J = {k: np.array(v) for k, v in json.load(open(a[1])).items()}
CASOS = [(s.split('=')[0], *s.split('=')[1].split(',')) for s in a[3:]]
L0_ = LBS(CASOS[0][1], CASOS[0][2]); co = L0_.co; E = L0_.edges; x, y, zz = co.T
W0 = np.load(CASOS[0][3])['W']; gn = L0_.gn
soma = lambda *p: W0[:, [i for i, n in enumerate(gn) if n.startswith(p)]].sum(1)
cauda, cab, mao, dedos = soma('tail') > 0.05, soma('head', 'palpebra', 'jaw', 'lingua') > 0.5, soma('hand', 'dedo', 'polegar', 'metacarpo') > 0.05, None
perto = lambda o, r: np.linalg.norm(co - J[o], axis=1) < r
r = np.linalg.norm(co[:, :2] - [-0.07, -0.02], axis=1); livre = ~cauda & ~cab & ~mao
REG = {'pescoço': (r < 0.13) & (zz > 1.0) & (zz < 1.2) & ~cab,
       'ombro e axila D': (x < -0.20) & (zz > 0.84) & (zz < 1.12) & livre, 'ombro e axila E': (x > 0.02) & (zz > 0.84) & (zz < 1.12) & livre,
       'peito e costas': (x >= -0.20) & (x <= 0.02) & (zz > 0.84) & (zz < 1.06) & (r >= 0.05) & livre,
       'cotovelo D': perto('forearm.R', 0.13) & (soma('upper_arm.R', 'forearm.R') > 0.5), 'cotovelo E': perto('forearm.L', 0.13) & (soma('upper_arm.L', 'forearm.L') > 0.5)}
for s, n in (('R', 'D'), ('L', 'E')):   # pernas por altura (o pé é bem mais largo que o osso): quadril z > 0,32, joelho 0,14 a 0,34, tornozelo e pé < 0,16
    perna = (soma(f'thigh.{s}', f'shin.{s}', f'foot.{s}') > 0.3) & ~cauda & ~mao & (zz < 0.75)
    REG[f'quadril {n}'] = perna & (zz >= 0.32); REG[f'joelho {n}'] = perna & (zz >= 0.14) & (zz < 0.34); REG[f'tornozelo e pé {n}'] = perna & (zz < 0.16)
REG['foco E (costas da axila E)'] = np.isin(np.arange(len(co)), E[np.isin(E, [613, 616, 617]).any(1)].ravel())
C0 = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1); ok = C0 >= 0.005; E = E[ok]; C0 = C0[ok]
regE = {k: m[E[:, 0]] & m[E[:, 1]] for k, m in REG.items()}
st = np.concatenate([[0], np.cumsum(z['n'])]); F = [z['flat'][st[i]:st[i + 1]] for i in range(len(z['n']))]
T, dono, ed = [], [], collections.defaultdict(list)
for q, f in enumerate(F):
    for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); dono.append(q)
    for u, v in zip(f, np.roll(f, -1)): ed[(min(u, v), max(u, v))].append(q)
T = np.array(T); dono = np.array(dono); K = np.array([e for e, q in ed.items() if len(q) == 2]); Q = np.array([q for q in ed.values() if len(q) == 2])
regA = {k: m[K[:, 0]] & m[K[:, 1]] for k, m in REG.items()}


def ang(X):
    n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); N = np.stack([np.bincount(dono, n[:, i], len(F)) for i in range(3)], 1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); return np.degrees(np.arccos(np.clip((N[Q[:, 0]] * N[Q[:, 1]]).sum(1), -1, 1)))


A0 = ang(co); tudo = np.arange(len(co)); out = {'vertices_por_regiao': {k: int(m.sum()) for k, m in REG.items()}, 'casos': {}}
def caso(c):
    nm, mt, cf, ps = c
    L = LBS(mt, cf); assert np.array_equal(L.co, co) and L.gn == gn; W = np.load(ps)['W']; fac = np.array([str(f) for f in L.fac]); n = len(fac)
    c30 = np.zeros(len(E)); c100 = np.zeros(len(E)); mx = np.full(len(E), -1.0); cd = np.zeros(len(K)); pa = {k: collections.Counter() for k in REG}
    for j in range(n):
        X = L.deform(W, j, tudo); l = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / C0 - 1; g = l > 1
        c30 += l > 0.3; c100 += g; mx = np.maximum(mx, l); cd += ang(X) - A0 > 60
        for k, m in regE.items(): pa[k][fac[j]] += int((g & m).sum())
    return nm, {k: {'>30%': int(c30[m].sum()), '>100%': int(c100[m].sum()), 'cronicas': int((c100[m] > n / 2).sum()), 'max_%': round(100 * float(mx[m].max())),
                    'dobras': int(cd[regA[k]].sum()), 'piores_animacoes': [f'{an} {v}' for an, v in pa[k].most_common(4) if v]} for k, m in regE.items()}


if __name__ == '__main__':
    with multiprocessing.get_context('fork').Pool(min(4, len(CASOS))) as pool:
        for nm, r_ in pool.imap(caso, CASOS):
            out['casos'][nm] = r_; print('==', nm); [print(f'  {k:28s}', *[v[c] for c in ('>30%', '>100%', 'cronicas', 'max_%', 'dobras')], v['piores_animacoes']) for k, v in r_.items()]
    json.dump(out, open(a[2], 'w'), indent=1, ensure_ascii=False)
