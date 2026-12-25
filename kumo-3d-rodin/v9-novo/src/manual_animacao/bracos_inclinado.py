"""Teto dos braços com a cabeça e o tronco inclinados (só leitura, na memória). A versão 1.0 do manual só mediu em repouso.
python3 src/manual_animacao/bracos_inclinado.py <pasta npz> <versao> <pasta de trabalho> k/n
python3 src/manual_animacao/bracos_inclinado.py resumo <pasta de trabalho> <saida.json>"""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial.transform import Rotation as Ro
if sys.argv[1] == 'resumo':
    import glob; O, out = sys.argv[2:4]; Z = np.concatenate([np.load(f) for f in sorted(glob.glob(f'{O}/bracos.*.npy'))]); N = json.load(open(f'{O}/bracos_poses.json')); R = {'sobre': 'maior elevação do braço, em graus acima da horizontal, sem entrar mais de 5 mm na cabeça; colunas = 0 frente, 25, 50, 75, 90 lado; teste de 10 em 10 graus acima da horizontal, até 50'}
    for q in (0, 60, 90):
        for l in (0, 1):
            for p, n in enumerate(N):
                t = []
                for a in (0, 25, 50, 75, 90): z = Z[(Z[:, 0] == p) & (Z[:, 1] == l) & (Z[:, 2] == a) & (Z[:, 4] == q)]; z = z[z[:, 3].argsort()]; b = np.where(z[:, 5] > 5)[0]; t.append(50 if not len(b) else int(z[b[0] - 1, 3]) if b[0] else None)
                R.setdefault(f'cotovelo {q}, braço {"direito" if l else "esquerdo"}', {})[n] = t
    json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); sys.exit()
D, v, O = sys.argv[1:4]; c = Corpo(f'{D}/c_{v}.npz'); I = PARTES.index; X = c.co
k0, kn = map(int, sys.argv[4].split('/')); W = c.W / np.maximum(c.W.sum(1, keepdims=True), 1e-12); filhos = {}
for o, p in zip(c.ossos, c.pai): filhos.setdefault(p, []).append(o)
def desc(o): return [o] + [y for x in filhos.get(o, []) for y in desc(x)]
def giro(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ p; return M
rv = lambda e, g: Ro.from_rotvec(np.radians(g) * np.array(e, float)).as_matrix(); XX, YY, ZZ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
# poses do corpo: (giro do tronco, giro da cabeça no mundo). x + = para a frente (cabeça −y desce); y + = topo para a direita da imagem de frente (+x = esquerda dele)
POSES = {'repouso': (np.eye(3), np.eye(3)), 'cabeça 15° à frente': (np.eye(3), rv(XX, 15)), 'cabeça 15° para trás': (np.eye(3), rv(XX, -15)), 'cabeça 15° para o lado do braço': (np.eye(3), 'L+'), 'cabeça 15° para o outro lado': (np.eye(3), 'L-'), 'cabeça girada 30° para o braço': (np.eye(3), 'G+'), 'tronco 15° à frente, cabeça firme': (rv(XX, 15), np.eye(3)), 'tronco 15° para o lado do braço, cabeça firme': ('L+', np.eye(3))}
AZ, EL, CO = [0, 25, 50, 75, 90], [-60, -45, -30, -15, 0, 10, 20, 30, 40, 50], [0, 60, 90]; R = []; G = [(p, l, a, e, q) for p in range(len(POSES)) for l in 'LR' for a in AZ for e in EL for q in CO]
res = lambda g, s: g if not isinstance(g, str) else (rv(YY, s * (15 if g == 'L+' else -15)) if g[0] == 'L' else rv(ZZ, s * 30))
tronco = set(desc('chest')); cabeca = set(desc('head')); nk = {'neck'}
for p, l, a, e, q in G[k0::kn]:
    s = 1 if l == 'L' else -1; n = {'L': 'E', 'R': 'D'}[l]; gt, gc = (res(g, s) for g in list(POSES.values())[p]); Mt = giro(gt, c.cab['chest']); pc = (Mt @ np.r_[c.cab['head'], 1])[:3]; Mc = np.eye(4); Mc[:3, :3] = gc; Mc[:3, 3] = pc - gc @ c.cab['head']
    om, br, an = (f'{x}.{l}' for x in ('shoulder', 'upper_arm', 'forearm')); d0 = c.pon[br] - c.cab[br]; d0 /= np.linalg.norm(d0); a_, e_ = np.radians([a, e]); d1 = np.array([s * np.sin(a_) * np.cos(e_), -np.cos(a_) * np.cos(e_), np.sin(e_)])   # direção no mundo
    dl = gt.T @ d1; x = np.cross(d0, dl); t = np.arctan2(np.linalg.norm(x), d0 @ dl); x = x / max(np.linalg.norm(x), 1e-9); Rt = Ro.from_rotvec(x * t).as_matrix(); Rs = Ro.from_rotvec(x * t * .25).as_matrix()
    Ms = giro(Rs, c.cab[om]); pb = (Ms @ np.r_[c.cab[br], 1])[:3]; Mb = np.eye(4); Mb[:3, :3] = Rt; Mb[:3, 3] = pb - Rt @ c.cab[br]; Ma = Mb @ giro(Ro.from_rotvec([-np.radians(q), 0, 0]).as_matrix(), c.cab[an])
    M = np.tile(np.eye(4), (len(c.gn), 1, 1)); sa, sb = set(desc(an)), set(desc(br))
    for i, g in enumerate(c.gn): M[i] = Mt @ (Ma if g in sa else Mb if g in sb else Ms) if (g in sa or g in sb or g == om) else Mc if g in cabeca else Mt if g in tronco else np.eye(4)
    Y = np.einsum('vij,vj->vi', np.einsum('vb,bij->vij', W, M), np.c_[X, np.ones(c.nv)])[:, :3]; _, f, qf = c.medir(Y); m = np.isin(c.pq, [I(f'mao.{n}'), I(f'antebraco.{n}')]) & (qf >= 0); o = lambda P: float((f * (m & np.isin(c.pf[qf], [I(i) for i in P]))).max() * 1000)
    R.append([p, l == 'R', a, e, q, o(('cabeca', 'pescoco')), o(('tronco', f'coxa.{n}'))])
np.save(f'{O}/bracos.{k0}.npy', np.array(R)); print('OK', len(R)); k0 == 0 and json.dump(list(POSES), open(f'{O}/bracos_poses.json', 'w'), ensure_ascii=False)
