"""SIMULAÇÃO: quanto cada braço teria de abrir (girar para fora no ombro) para sair do corpo. python3 abrir_bracos.py <m.npz> <c.npz> <saida.npz> parte/total [passo]
  Testa 0..70 graus, de 5 em 5, num quadro a cada <passo>; fica com o menor ângulo em que nenhum ponto do antebraço ou da mão passa de 5 mm dentro do tronco (ou o melhor)."""
import sys; sys.path.insert(0, 'src/juntas_ombro'); from corpo import *; from lbs import LBS
from scipy.spatial.transform import Rotation as Ro
def abrir(M, nm, c, l, g):
    M = M.copy(); s = 1 if l == 'L' else -1; ch = M[nm.index('chest'), :3, :3]; k = [i for i, n in enumerate(nm) if n.endswith('.' + l) and n.startswith(('upper_arm', 'forearm', 'hand', 'metacarpo', 'dedo', 'polegar'))]; u = nm.index(f'upper_arm.{l}'); p = M[u, :3, :3] @ c.cab[f'upper_arm.{l}'] + M[u, :3, 3]; R = Ro.from_rotvec(ch @ np.array([0, -s, 0]) * np.radians(g)).as_matrix()
    M[k, :3, :3] = R @ M[k, :3, :3]; M[k, :3, 3] = (M[k, :3, 3] - p) @ R.T + p; return M
if __name__ == '__main__':
    m, cf, out, pt = sys.argv[1:5]; a, b = map(int, pt.split('/')); st = int(sys.argv[5]) if len(sys.argv) > 5 else 6; c = Corpo(cf); L = LBS(m, cf); nm = [str(x) for x in L.nomes]; J = np.arange(0, len(L.fac), st)[a::b]; G = np.zeros((len(J), 2)); R0 = np.zeros((len(J), 2)); R1 = R0.copy(); tr = PARTES.index('tronco'); I = np.arange(c.nv)
    for i, j in enumerate(J):
        for h, l in enumerate('LR'):
            pa = np.isin(c.pq, [PARTES.index(f"{x}.{'ED'[h]}") for x in ('antebraco', 'mao')]); base = L.M[j].copy(); best = (9e9, 0)
            for g in range(0, 75, 5):
                L.M[j] = abrir(base, nm, c, l, g); _, f, q = c.medir(L.deform(c.W, j, I)); k = pa & (f > 0); k[k] &= np.isin(c.pf[q[k]], [tr] + [PARTES.index(f"{x}.{'ED'[h]}") for x in ('braco', 'antebraco', 'mao')]) ; d = 1000 * f[k].max() if k.any() else 0
                if g == 0: R0[i, h] = d
                if d < best[0] - 1: best = (d, g)
                if d <= 5: break
            L.M[j] = base; R1[i, h], G[i, h] = best
    np.savez(out, J=J, G=G, antes=R0, depois=R1); print('ABRIR_OK', len(J))
