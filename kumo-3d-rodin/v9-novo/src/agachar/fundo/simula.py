"""SIMULAÇÃO, nada é gravado em .blend: o Kumo desce até a pose com uma perna de carne. O osso passa no centro da perna, a coxa se separa da canela ao dobrar (como no vídeo do Ramón Arango),
o volume se mantém e a pele encosta em vez de atravessar. Só a parte de baixo é simulada; o resto do corpo vem do rig de hoje.
  CARNE_SO=<carne.so> ENTERRADO_SO=<enterrado.so> python3 src/agachar/fundo/simula.py <tet.npz> <c_versao.npz> <caminho.npz> <saida.npz> [opção=valor]
  sep: quanto a coxa se separa da canela, mm. bola: raio do osso extra do joelho, mm. empurra: quanto ele vai para fora, mm. frente: quanto o eixo do joelho fica à frente do centro da perna, mm. extra: joelho para fora além da ponta do pé, graus. mole, pele: rigidez da carne e da pele. nu: quanto guarda volume.
  rel, rel2, maxi, fmax: força do contato. sub, fim, frio: passos por quadro, no fim e para assentar. amort: freio."""
import sys, ctypes, time; sys.path.insert(0, 'src/auditoria_corpo'); from corpo import *
from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Ro, Slerp
import os; TET, CF, CAM, OUT = sys.argv[1:5]; op = dict(x.split('=') for x in sys.argv[5:]); g = lambda k, d: float(op.get(k, d)); lib = ctypes.CDLL(os.environ['CARNE_SO']); t0 = time.time()
Z = np.load(TET); v, t = Z['v'].astype(float), Z['t'].astype(np.int32); c = Corpo(CF); C = np.load(CAM); nm = [str(x) for x in C['nomes']]; MB = np.concatenate([np.eye(4)[None, None].repeat(len(nm), 1), C['M'][:]]) ; B = {n: i for i, n in enumerate(nm)}
us = np.unique(t); mp = np.full(len(v), -1); mp[us] = np.arange(len(us)); v = v[us]; t = mp[t].astype(np.int32); Dm = np.stack([v[t[:, i]] - v[t[:, 0]] for i in (1, 2, 3)], 2); de = np.linalg.det(Dm); t[de < 0] = t[de < 0][:, [0, 2, 1, 3]]; Dm = np.stack([v[t[:, i]] - v[t[:, 0]] for i in (1, 2, 3)], 2); vol = np.linalg.det(Dm) / 6; k = vol > 1e-12; t, Dm, vol = t[k], Dm[k], vol[k]; Di = np.linalg.inv(Dm); nn = len(v)
fs = np.concatenate([t[:, i] for i in ([0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3])]); ch = np.sort(fs, 1); _, ix, ct = np.unique(ch, axis=0, return_index=True, return_counts=True); Tf = fs[ix[ct == 1]].astype(np.int32); S = np.unique(Tf).astype(np.int32)
perto = cKDTree(v[Tf].mean(1)).query(v[t].mean(1), 8)[1].astype(np.int32)   # faces de pele mais próximas de cada tetraedro, no repouso
# pesos e partes dos nós: dos vértices da pele mais próximos
reg = np.where(c.corpo & (c.co[:, 2] < .80) & (c.co[:, 1] < .55) & np.isin(c.pv, [PARTES.index(x) for x in ('tronco', 'coxa.E', 'coxa.D', 'canela.E', 'canela.D', 'pe.E', 'pe.D', 'cauda')]))[0]; d, q = cKDTree(c.co[reg]).query(v, 6); w = 1 / np.maximum(d, 1e-4) ** 2; w /= w.sum(1, keepdims=True); gi = np.array([B[n] for n in c.gn if n in B]); gw = c.W[:, [i for i, n in enumerate(c.gn) if n in B]]; gw = gw / np.maximum(gw.sum(1, keepdims=True), 1e-9); WN = np.einsum('nk,nkb->nb', w, gw[reg[q]]); fundo = cKDTree(v[S]).query(v)[0]; par = np.stack([np.where(c.pv[reg[q]] == j, w, 0).sum(1) for j in range(len(PARTES))], 1); wn = lambda n: WN[:, [i for i, j in enumerate(gi) if nm[j] == n]].sum(1)
ARTIC = {'L': dict(H=[28, 0, 400], K=[44, 26, 215], A=[56, 20, 95], az=10.3), 'R': dict(H=[-267, 45, 400], K=[-281, 71, 215], A=[-298, 68, 95], az=20.0)}; u = lambda x: x / np.linalg.norm(x); ap = lambda M, x: x @ M[:3, :3].T + M[:3, 3]
hz = lambda a, s: np.array([s * np.sin(np.radians(a)), -np.cos(np.radians(a)), 0])
for a in ARTIC.values(): a['K'][1] -= g('frente', 18)   # à frente da linha quadril-tornozelo: atrás dela o joelho dobraria ao contrário
SEP, BOLA, EMP, EXTRA = g('sep', 60) / 1000, g('bola', 55) / 1000, g('empurra', 12) / 1000, g('extra', -8); RC = g('miolo', 35) / 1000
dono = np.zeros(nn, int)   # 0 livre; 1 pesos; 2 bacia; 3 pé E; 4 pé D; 5/6/7 coxa, joelho, canela E; 8/9/10 D
tor = par[:, [PARTES.index('tronco'), PARTES.index('cauda')]].sum(1); dono[(v[:, 2] > .60) | (v[:, 1] > .30)] = 1; dono[(tor > .5) & (fundo > .055) & (v[:, 2] > .44) & (dono == 0)] = 2; PER = {}
for j, (l, s) in enumerate((('L', 1), ('R', -1))):
    a = {k: np.array(x) / 1000 if k != 'az' else x for k, x in ARTIC[l].items()}; lado = par[:, [PARTES.index(f'{p}.{"ED"[j]}') for p in ('coxa', 'canela', 'pe')]].sum(1) > .5; pe = lado & ((v[:, 2] < .085) | ((v[:, 1] < a['A'][1] - .115) & (v[:, 2] < .15))); dono[pe] = 3 + j
    def seg(p, q, i, f, r): L = np.linalg.norm(q - p); e = (q - p) / L; z = (v - p) @ e; return (np.linalg.norm(v - p - z[:, None] * e, axis=1) < r) & (z > i) & (z < L + f)
    m = lado & (dono == 0); dono[m & seg(a['H'], a['K'], .015, -.07, RC)] = 5 + 3 * j; dono[m & seg(a['K'], a['A'], .06, -.015, RC)] = 7 + 3 * j; dono[m & (np.linalg.norm(v - a['K'], axis=1) < BOLA) & (dono == 0)] = 6 + 3 * j
    a['F'] = hz(a['az'], s); PER[l] = a
def quadro(x, n): x = u(x); n = u(n - x * (n @ x)); return np.stack([x, n, np.cross(x, n)], 1)
INFO, NOVOS = {}, {}
def alvo(i):   # posição dos nós presos a osso no passo i
    M = MB[i]; X = v.copy(); m = dono == 1; X[m] = np.einsum('nb,bij,nj->ni', WN[m], M[gi][:, :3, :3], v[m]) + WN[m] @ M[gi][:, :3, 3]; m = dono == 2; X[m] = ap(M[B['hips']], v[m]); f = max(i - 1, 0) / (len(MB) - 2)
    for j, (l, s) in enumerate((('L', 1), ('R', -1))):
        a = PER[l]; m = dono == 3 + j; X[m] = ap(M[B[f'foot.{l}']], v[m])
        if i == 0: continue
        H, A = ap(M[B['hips']], a['H']), ap(M[B[f'foot.{l}']], a['A']); F = M[B[f'foot.{l}'], :3, :3] @ a['F']; az = np.degrees(np.arctan2(s * F[0], -F[1])) + EXTRA * f; h = hz(az, s); lt, ls = np.linalg.norm(a['K'] - a['H']), np.linalg.norm(a['A'] - a['K']); d = H - A; D = min(np.linalg.norm(d), .9995 * (lt + ls)); y = d / np.linalg.norm(d); e = u(h - y * (h @ y)); x = (ls * ls - lt * lt + D * D) / (2 * D); r = np.sqrt(max(ls * ls - x * x, 0)); K = A + y * x + e * r
        dob = np.pi - np.arccos(np.clip(u(H - K) @ u(A - K), -1, 1)); b = u(u(H - K) + u(A - K)) if dob > .02 else -e; mm = u((H - K) - b * ((H - K) @ b)); se = SEP * np.clip((np.degrees(dob) - 40) / 80, 0, 1); K1, K2 = K + mm * se / 2, K - mm * se / 2; n0 = np.cross(u(a['H'] - a['A']), a['F']); n1 = np.cross(y, e)
        Rt = quadro(K1 - H, n1) @ quadro(a['K'] - a['H'], n0).T; Rs = quadro(A - K2, n1) @ quadro(a['A'] - a['K'], n0).T; Rk = Slerp([0, 1], Ro.from_matrix(np.stack([Rt, Rs])))(.5).as_matrix(); P = [(H, a['H'], Rt), (K - b * EMP * min(1, dob / 2), a['K'], Rk), (A, a['A'], Rs)]
        for o, on in enumerate(('coxa', 'joelho', 'canela')): G = np.eye(4); G[:3, :3] = P[o][2]; G[:3, 3] = P[o][0] - P[o][2] @ P[o][1]; NOVOS[i, f'{on}.{l}'] = G
        for o in range(3): m = dono == 5 + 3 * j + o; X[m] = (v[m] - P[o][1]) @ P[o][2].T + P[o][0]
        c1 = K - H; INFO[l] = dict(dobra=round(np.degrees(dob)), joelho=[round(1000 * z) for z in K], quadril=[round(1000 * z) for z in H], coxa_para_fora=round(np.degrees(np.arctan2(s * c1[0], -c1[1])), 1), pe=round(az - EXTRA * f, 1), canela=round(np.degrees(np.arccos(u(K - A)[2]))))
    return X
K = np.where(dono > 0)[0].astype(np.int32); mas = np.bincount(t.ravel(), np.repeat(vol, 4) * 250., nn); W = 1 / np.maximum(mas, 1e-9); W[K] = 0; E = 4e4 * g('mole', .1); nu = g('nu', .46); mu = np.full(len(t), E / (2 * (1 + nu))); lam = 2 * nu / (1 - 2 * nu); vivo = (W[t] > 0).any(1); ps = np.zeros(nn, bool); ps[S] = True; mu[ps[t].sum(1) >= int(g('camada', 1))] *= g('pele', 5); P = lambda a: a.ctypes.data_as(ctypes.c_void_p); D = ctypes.c_double
print('nós', nn, 'tetraedros', len(t), 'soltos', vivo.sum(), 'presos', {int(a): int(b) for a, b in zip(*np.unique(dono, return_counts=True))}, 'pele', len(Tf), 'área fechada', round(vol.sum() * 1000, 1), 'L')
tv = np.ascontiguousarray(t[vivo]); Dv = np.ascontiguousarray(Di[vivo]); vv = np.ascontiguousarray(vol[vivo]); mv = np.ascontiguousarray(mu[vivo]); x = v.copy(); ve = np.zeros_like(x); rep = v.copy(); a0 = np.ascontiguousarray(x[K])
# pele original presa aos tetraedros
nv = c.nv; rv = np.unique(Z['us'][Z['us'] < nv]); ce = v[t].mean(1); _, cq = cKDTree(ce).query(c.co[rv], 40); bb = np.einsum('nkij,nkj->nki', Di[cq], c.co[rv][:, None] - v[t[cq, 0]]); bb = np.concatenate([1 - bb.sum(2, keepdims=True), bb], 2); me = bb.min(2).argmax(1); r_ = np.arange(len(rv)); bar, tq = bb[r_, me], t[cq[r_, me]]
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); mis = 1 - np.maximum(sm((c.co[rv, 2] - .64) / .10), sm((c.co[rv, 1] - .33) / .10)); rabo = c.W[rv][:, [i for i, n in enumerate(c.gn) if n.startswith('tail')]].sum(1); mis = (mis * np.clip(1 - rabo, 0, 1))[:, None]   # a cauda fica como é hoje
SAI = []; sub = int(g('sub', 60)); dt = D(1e-3)
def roda(a1, n, am=None): return lib.passos(nn, P(x), P(ve), P(W), len(K), P(K), P(a0), P(a1), len(tv), P(tv), P(Dv), P(vv), P(mv), D(lam), len(S), P(S), len(Tf), P(Tf), P(rep), D(.045), D(.045), D(.0005), D(g('fmax', 10) / 1000), dt, D(am or g('amort', .92)), D(g('rel', .3)), n, 6, len(t), P(t), P(perto), D(g('rel2', .3)), D(g('maxi', 1) / 1000))
def fundo_mm():   # quanto a pele ainda atravessa, em mm (metade, 95% e pior dos pontos que estão dentro)
    cf, cb = np.zeros(len(S), np.int32), np.zeros((len(S), 3)); lib.busca2(P(x), P(W), P(rep), len(S), P(S), len(t), P(t), P(perto), P(Tf), D(.045), D(.03), P(cf), P(cb)); i = np.where(cf >= 0)[0]
    if not len(i): return [0, 0, 0]
    f = Tf[cf[i]]; s_ = (cb[i][:, :, None] * x[f]).sum(1); N = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True); d = np.maximum(-((x[S[i]] - s_) * N).sum(1), 0) * 1000; return [round(float(a), 1) for a in np.percentile(d, [50, 95, 100])]
for i in range(len(MB)):
    a1 = np.ascontiguousarray(alvo(i)[K]); n = roda(a1, sub); a0 = a1.copy()
    if i == len(MB) - 1: n = roda(a1, int(g('fim', 400))); n = roda(a1, int(g('frio', 300)), .7)
    if i > 0: Y = C['V'][i - 1].astype(float).copy(); Y[rv] = (bar[:, :, None] * x[tq]).sum(1) * mis + Y[rv] * (1 - mis); SAI.append(Y.astype(np.float32))
F = np.einsum('nij,njk->nik', np.stack([x[t[:, i]] - x[t[:, 0]] for i in (1, 2, 3)], 2), Di); J = np.linalg.det(F); print('fim', round(time.time() - t0), 's | pontos dentro', n, 'de', len(S), fundo_mm(), '| volume', round((J * vol).sum() / vol.sum(), 3), '| virados do avesso', int((J[vivo] <= 0).sum()), '| velocidade', np.round(np.percentile(np.linalg.norm(ve,axis=1)[W>0],[50,99,99.9,100]),3)); [print(l, z) for l, z in INFO.items()]
on = [f'{a}.{l}' for l in 'LR' for a in ('coxa', 'joelho', 'canela')]; np.savez(OUT, dentro=np.array([n, len(S)]), entra_mm=np.array(fundo_mm(), float), artic=np.array([[ARTIC[l][k] for k in 'HKA'] for l in 'LR']), novos=np.array(on), MN=np.array([[NOVOS[i, a] for a in on] for i in range(1, len(MB))]), V=np.array(SAI), reg=rv, x=x.astype(np.float32), t=t, dono=dono, v=v.astype(np.float32), J=J.astype(np.float32), pele=Tf); r = np.linalg.norm(ve, axis=1) > 1; print('agitados', r.sum(), 'na pele', (r & ps).sum(), 'altura no repouso', np.round(np.percentile(v[r, 2], [5, 50, 95]), 2) if r.any() else ''); print('CARNE_OK')
