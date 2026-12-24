"""Mede o que as fotos mostram, quadro a quadro (só leitura): pose do braço, silhueta em 4 ângulos e folga entre os membros.
python3 src/avaliacao_visual/medir.py <c_versao.npz> <m_versao.npz> <saida.npz> k/n     (junta com --juntar <saida> n)
  mao[q,l,3]      centro da mão                 maoR[q,l,3,3]  giro da mão desde o repouso (ajuste rígido dos vértices da mão)
  omb, cot        centro do anel do ombro e do cotovelo (os mesmos vértices em todas as versões)
  cabR, cabC      giro e centro da cabeça       z0  ponto mais baixo do corpo
  sil[q,v,l,:]    pixels da mão, da mão fora do contorno, do braço todo, do braço todo fora (v = ângulo 0, 45E, 45D, 90)
  bits            imagem empacotada por quadro e ângulo: corpo com braços
  folga[q,l,m,a]  menor distância (mm) de antebraço (m=0) ou mão (m=1) até tronco, cabeça, pernas, outro braço, cauda"""
import sys, os, ctypes; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS
_r = ctypes.CDLL(os.environ.get('RASTER_SO', '/tmp/claude-0/s/812997477648/scratchpad/av/raster.so')); N = 280; ESC = 2.5 / N; ANG = (0, 45, -45, 90); I = PARTES.index
ALVO = (('tronco',), ('cabeca', 'pescoco'), ('coxa.E', 'coxa.D', 'canela.E', 'canela.D'), None, ('cauda',))
def bits_tri(c): b = {'braco.E': 2, 'antebraco.E': 2, 'mao.E': 4, 'braco.D': 8, 'antebraco.D': 8, 'mao.D': 16, 'cauda': 32}; return np.array([b.get(p, 1) for p in PARTES], np.uint8)[c.pf[c.dono]]
def imagem(c, X, bt, ang, n=N, esc=ESC, cx=0., cy=.1, z=1.02):   # ortográfica; ang 0 = de frente, 45 = lado esquerdo dele à vista, 90 = perfil
    a = np.radians(ang); u = (X[:, 0] - cx) * np.cos(a) + (X[:, 1] - cy) * np.sin(a); P = np.ascontiguousarray(np.c_[u / esc + n / 2, n / 2 - (X[:, 2] - z) / esc]); im = np.zeros((n, n), np.uint8); _r.raster(P.ctypes.data_as(ctypes.c_void_p), c.T.ctypes.data_as(ctypes.c_void_p), len(c.T), bt.ctypes.data_as(ctypes.c_void_p), n, im.ctypes.data_as(ctypes.c_void_p)); return im
def rigido(A, B): a, b = A - A.mean(0), B - B.mean(0); U, _, Vt = np.linalg.svd(a.T @ b); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); return Vt.T @ D @ U.T
def conjuntos(c):   # vértices iguais em todas as versões: malha e numeração são as mesmas
    r = {}
    for l, s in (('E', 'L'), ('D', 'R')):
        b = np.where((c.pv == I(f'braco.{l}')) & c.corpo)[0]; m = np.where((c.pv == I(f'mao.{l}')) & c.corpo)[0]; e = np.where(np.isin(c.pv, [I(f'braco.{l}'), I(f'antebraco.{l}')]) & c.corpo)[0]; H, C_ = c.co[m].mean(0), c.co[b]; d = np.linalg.norm(C_ - H, axis=1); r[l] = {'mao': m, 'omb': b[d >= np.percentile(d, 80)]}
        ab = np.where((c.pv == I(f'antebraco.{l}')) & c.corpo)[0]; dd = np.linalg.norm(c.co[ab] - H, axis=1); r[l]['cot'] = ab[dd >= np.percentile(dd, 80)]
    r['cab'] = np.where((c.pv == I('cabeca')) & c.corpo)[0]; return r
if __name__ == '__main__':
    if sys.argv[1] == '--juntar':
        o, n = sys.argv[2], int(sys.argv[3]); P = [np.load(f'{o}.{k}.npz') for k in range(n)]; j = np.concatenate([p['js'] for p in P]).argsort(); np.savez_compressed(o, **{k: np.concatenate([p[k] for p in P])[j] for k in P[0].files}); [os.remove(f'{o}.{k}.npz') for k in range(n)]; print('JUNTO', len(j)); sys.exit()
    cv, mv, out, kn = sys.argv[1:5]; k, n = map(int, kn.split('/')); c = Corpo(cv); L = LBS(mv, cv); bt = bits_tri(c); V = conjuntos(np.load and Corpo('/tmp/claude-0/s/812997477648/scratchpad/ac/c_G25.npz')); fT = c.pf[c.dono]; boca = np.isin(c.T, np.where(c.w0[:c.nv] != 0)[0]).any(1); js = list(range(k, len(L.fac), n)); R = collections.defaultdict(list)
    oks = {(l, a): np.isin(fT, [I(x) for x in (al or [f'{m}.{"D" if l == "E" else "E"}' for m in ('braco', 'antebraco', 'mao')])]) & ~boca for l in 'ED' for a, al in enumerate(ALVO)}; vm = {(l, m): np.where((c.pv == I(f'{p}.{l}')) & c.corpo)[0] for l in 'ED' for m, p in enumerate(('antebraco', 'mao'))}
    for j in js:
        X = L.deform(c.W, j, np.arange(c.nv)); R['js'].append(j); R['fac'].append(str(L.fac[j])); [R[q].append([X[V[l][q]].mean(0) for l in 'ED']) for q in ('mao', 'omb', 'cot')]; R['maoR'].append([rigido(c.co[V[l]['mao']], X[V[l]['mao']]) for l in 'ED']); R['cabR'].append(rigido(c.co[V['cab']], X[V['cab']])); R['cabC'].append(X[V['cab']].mean(0)); R['z0'].append(X[c.corpo, 2].min())
        s, b = [], []
        for g in ANG:
            im = imagem(c, X, bt, g); r = []
            for h, a in ((4, 2), (16, 8)): m = (im & h) > 0; f = (im & (255 - h - a)) == 0; t = (im & (h | a)) > 0; r.append([m.sum(), (m & f).sum(), t.sum(), (t & f).sum()])
            s.append(r); b.append(np.packbits(im > 0))
        R['sil'].append(s); R['bits'].append(b); R['folga'].append([[[1000 * c.perto(X, oks[l, a], X[vm[l, m]])[0].min() for a in range(5)] for m in (0, 1)] for l in 'ED'])
    np.savez(f'{out}.{k}.npz', **{k_: np.array(x) for k_, x in R.items()}); print('MEDIR_OK', len(js))
