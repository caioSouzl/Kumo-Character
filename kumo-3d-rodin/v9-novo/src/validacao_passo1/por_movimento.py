"""Tipos de movimento do braço (perto do tronco, para o lado, à frente, erguido) e trechos presos no limite do rig. Só leitura.
python3 src/validacao_passo1/por_movimento.py <pasta npz> <pasta ct_> <saida.json>     o tipo de cada quadro vem da pose do V9-O original, para comparar as três versões nos mesmos quadros"""
import sys, json, os; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial.transform import Rotation as Ro
D, CT, out = sys.argv[1:4]; V = ('orig', 'G25', 'g1'); I = PARTES.index; nP = len(PARTES); Z = {v: np.load(f'{D}/m_{v}.npz') for v in V}; fac = Z['g1']['fac'].astype(str); N = {v: [str(x) for x in Z[v]['nomes']] for v in V}; q0 = {a: int(np.where(fac == a)[0][0]) for a in dict.fromkeys(fac)}; semb = lambda a: a.startswith('Cauda_') or a in ('Boca_Abrir', 'Lingua_Lancar', 'Piscar'); util = np.array([not semb(a) for a in fac]); R = {}
c = Corpo(f'{D}/c_orig.npz'); cen = lambda p: c.co[np.where((c.pv == I(p)) & c.corpo)[0]].mean(0); FR = {}
def pena(v, l):
    O = f'{CT}/ct_{v}'; n = len([f for f in os.listdir(O) if f.startswith('cx_')]); A = [np.load(f'{O}/cx_{k}.npz') for k in range(n)]; B = [np.load(f'{O}/cy_{k}.npz') for k in range(n)]; o = np.concatenate([a['js'] for a in A]).argsort(); Y = np.concatenate([b['Y'] for b in B])[o][1:, :nP, :nP]; G = np.concatenate([a['G'] for a in A])[o][1:]; Y = Y + Y.transpose(0, 2, 1); G = np.maximum(G, G.transpose(0, 2, 1)); u = 'D' if l == 'E' else 'E'; al = [I(x) for x in ('tronco', 'cabeca', 'pescoco', 'coxa.E', 'coxa.D', 'canela.E', 'canela.D', f'mao.{u}', f'antebraco.{u}')]; return np.max([np.where(Y[:, I(f'{m}.{l}')][:, al] > 0, G[:, I(f'{m}.{l}')][:, al], 0).max(1) for m in ('antebraco', 'mao')], 0), G[:, I('tronco'), I(f'braco.{l}')]
rep = json.load(open(f'{D}/../br/rep_orig.json'))
for l, s in (('E', 'L'), ('D', 'R')):
    M = Z['orig']['M'].astype(float); p = lambda b, x: np.einsum('jab,b->ja', M[:, N['orig'].index(b)], np.r_[x, 1])[:, :3]; o0, c0 = np.array(rep[f'upper_arm.{s}'])[:3, 3], np.array(rep[f'forearm.{s}'])[:3, 3]; om, co = p(f'upper_arm.{s}', o0), p(f'upper_arm.{s}', c0); d = co - om; d /= np.linalg.norm(d, axis=1, keepdims=True); pe = [b for b in ('chest', 'spine_02', 'spine') if b in N['orig']][0]; d = np.einsum('jba,jb->ja', M[:, N['orig'].index(pe), :3, :3], d); el = np.degrees(np.arccos(np.clip(-d[:, 2], -1, 1))); lado = np.abs(d[:, 0]) > np.abs(d[:, 1]); T = np.where(el < 35, 'perto do tronco', np.where(el > 80, 'erguido', np.where(lado, 'para o lado', np.where(d[:, 1] < 0, 'à frente', 'atrás')))); FR[l] = T; P = {v: pena(v, l) for v in V}
    for t in ('perto do tronco', 'para o lado', 'à frente', 'atrás', 'erguido'):
        k = (T == t) & util; k.any() and R.setdefault(t, {}).update({l: {'quadros': int(k.sum()), 'acoes': sorted(set(fac[k].tolist())), **{v: {'entra': int((P[v][0][k] > 15).sum()), 'pior_mm': round(float(P[v][0][k].max())), 'axila': int((P[v][1][k] > 15).sum())} for v in V}}})
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1)
for t, x in R.items():
    for l, r in x.items(): print(f"{t:16s} {l} {r['quadros']:4d} quadros | " + ' | '.join(f"{v} entra {r[v]['entra']:3d} pior {r[v]['pior_mm']:3d} axila {r[v]['axila']:3d}" for v in V), len(r['acoes']))
# trechos em que a cópia não chega na pose do original porque o limite do rig segura
nr = lambda M: Ro.from_matrix(M / np.linalg.norm(M, axis=-2, keepdims=True)); print()
for b in ('forearm.L', 'upper_arm.R'):
    X = {v: nr(Z[v]['M'][:, N[v].index(b), :3, :3].astype(float)) for v in V}; e = np.degrees((X['orig'].inv() * X['g1']).magnitude())
    for a in dict.fromkeys(fac[e > .1]):
        k = np.where((fac == a) & (e > .1))[0]; w = {v: np.degrees((X[v][k[0] - 1:k[-1] + 1].inv() * X[v][k[0]:k[-1] + 2]).magnitude()) for v in ('orig', 'g1', 'G25')} if k[-1] + 1 < len(fac) else {}; print(b, a, 'quadros', [int(x - q0[a]) for x in k][:8], len(k), 'falta', np.round(e[k][:10], 1).tolist(), {v: np.round(x[:9], 1).tolist() for v, x in w.items()})
