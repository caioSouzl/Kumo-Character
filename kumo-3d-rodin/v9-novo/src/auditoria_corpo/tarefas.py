"""Monta as tarefas de fotos.py: deforma na memória e pinta. Cores: partes do corpo, ou vermelho = pele enterrada."""
import sys; sys.path.insert(0, 'src/juntas_ombro'); from corpo import *; from lbs import LBS
COR = {'cabeca': (.60, .57, .52), 'pescoco': (.60, .57, .52), 'tronco': (.62, .58, .53), 'cauda': (.45, .62, .42), 'braco.E': (.30, .50, .80), 'antebraco.E': (.30, .50, .80), 'mao.E': (.12, .30, .70), 'braco.D': (.86, .55, .22), 'antebraco.D': (.86, .55, .22), 'mao.D': (.80, .36, .08), 'coxa.E': (.52, .42, .74), 'canela.E': (.42, .32, .64), 'pe.E': (.36, .26, .54), 'coxa.D': (.80, .66, .30), 'canela.D': (.72, .56, .22), 'pe.D': (.60, .46, .16)}
VI = {'frente': (0, -1, .06), 'tras': (0, 1, .1), 'E': (1, -.12, .06), 'D': (-1, -.12, .06), 'tqE': (.75, -1, .15), 'tqD': (-.75, -1, .15), 'tqtE': (.8, 1, .15), 'tqtD': (-.8, 1, .15)}


class Tarefas:
    def __init__(s, D): s.D = D; s.v = {}; s.t = collections.defaultdict(list); s.c0 = Corpo(f'{D}/c_G25.npz')
    def versao(s, v):
        if v not in s.v: c = Corpo(f'{s.D}/c_{v}.npz'); s.v[v] = (c, LBS(f'{s.D}/m_{v}.npz', f'{s.D}/c_{v}.npz'))
        return s.v[v]
    def malha(s, v, ac, q):
        c, L = s.versao(v)
        if ac == 'repouso': return c, c.co.copy()
        j = int(np.where(L.fac == ac)[0][0]) + q; return c, L.deform(c.W, j, np.arange(c.nv))
    def cores(s, c, X, modo, f=None):
        if modo == 'argila': return np.tile((.56, .51, .47), (c.nv, 1))
        P_ = np.array([COR[PARTES[p]] for p in s.c0.pv])
        if modo == 'partes': return P_
        if f is None: _, f, _ = c.medir(X)
        t = np.clip(f[:c.nv] * 1000 / 30, 0, 1)[:, None]; m = f[:c.nv] > .003; C = np.tile((.60, .57, .53), (c.nv, 1)); C[m] = (1 - .35 * t[m]) * np.array((.95, .10, .06)); return C
    def add(s, nome, c, X, vista, alvo=None, escala=1.75, modo='partes', raio=0, cor=None):
        b = X[c.corpo]; alvo = (b.min(0) + b.max(0)) / 2 if alvo is None else alvo
        for k, x in zip(('X', 'cor', 'alvo', 'dir', 'escala', 'nome', 'raio'), (X.astype(np.float32), (s.cores(c, X, modo) if cor is None else cor).astype(np.float32), alvo, VI[vista] if isinstance(vista, str) else vista, escala, nome, raio)): s.t[k].append(x)
    def salvar(s, arq):
        C = np.load(f'{s.D}/c_G25.npz'); np.savez(arq, flat=C['flat'], nf=C['n'], **{k: np.array(x) for k, x in s.t.items()}); print('TAREFAS', len(s.t['nome']))
