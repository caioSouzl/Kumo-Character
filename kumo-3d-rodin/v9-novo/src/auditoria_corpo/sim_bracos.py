"""SIMULAÇÃO (nada é gravado em .blend): os braços da G25 com o mesmo giro de PELE do V9-O original, nos pivôs novos.
  python3 src/auditoria_corpo/sim_bracos.py <m_orig.npz> <m_base.npz> <c_base.npz> <saida m.npz>
  A etapa 1 (pivôs) manteve a direção do OSSO no mundo, mas o repouso do osso mudou; a pele ficou com um giro extra constante. Aqui ele é desfeito."""
import sys; from corpo import *
mo, mb, cb, out = sys.argv[1:5]; O, B, c = np.load(mo), dict(np.load(mb)), Corpo(cb); no = [str(x) for x in O['nomes']]; nb = [str(x) for x in B['nomes']]; M = B['M'].astype(float); V = M.copy(); ordem = [b for b in c.ossos if b in nb]
for b in ordem:
    lado = b[-2:]; braco = lado in ('.L', '.R') and b.startswith(('shoulder', 'upper_arm', 'forearm', 'hand', 'metacarpo', 'dedo', 'polegar')); i = nb.index(b); p = c.pai[c.ossos.index(b)]
    if braco:
        V[:, i, :3, :3] = O['M'][:, no.index(b), :3, :3]; h = c.cab[b]; k = nb.index(p) if p in nb else None; pos = V[:, k, :3, :3] @ h + V[:, k, :3, 3]; V[:, i, :3, 3] = pos - V[:, i, :3, :3] @ h
    elif b.startswith('corr_trapezio'): k = nb.index(p); V[:, i] = V[:, k] @ np.linalg.inv(M[:, k]) @ M[:, i]
B['M'] = V.astype(np.float32); np.savez_compressed(out, **B); print('SIM_OK', float(np.abs(V - M).max()))
