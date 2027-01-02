"""Braço esquerdo com o mesmo gesto do direito. Só contas: nada é gravado.
  Para cada osso, o giro que a pele do braço direito fez desde o repouso é espelhado, visto do peito. Como os dois braços não são iguais em repouso, braço e antebraço ainda recebem o menor giro que deixa o osso apontado para a direção espelhada, e a mão recebe a diferença entre as duas mãos em repouso (tirada dos ossos dos dedos)."""
import numpy as np
from mathutils import Matrix, Vector, Quaternion
M = Matrix.Diagonal((-1, 1, 1)); ORDEM = ('shoulder', 'upper_arm', 'forearm', 'hand'); DEDOS = tuple(f'{d}_{k}' for d in ('dedo1', 'dedo2', 'dedo3', 'polegar') for k in (1, 2))
rot = lambda m: m.to_3x3().normalized()
class Espelho:
    def __init__(s, rig):
        s.P = rig.pose.bones; B = rig.data.bones; s.B = {b.name: rot(b.matrix_local) for b in B}; s.pai = {b.name: b.parent.name if b.parent else None for b in B}
        p = lambda l: np.array([list(q) for d in DEDOS for q in (B[f'{d}.{l}'].head_local, B[f'{d}.{l}'].tail_local)]); a, b = p('R') * [-1, 1, 1], p('L'); a, b = a - a.mean(0), b - b.mean(0)
        u, _, v = np.linalg.svd(a.T @ b); d = np.sign(np.linalg.det(v.T @ u.T)); s.A = Matrix((v.T @ np.diag([1, 1, d]) @ u.T).tolist()); s.erro_mm = float(np.sqrt(((a @ np.array(s.A).T - b) ** 2).sum(1)).max() * 1000)
    def giros(s, punho=1.):
        """{osso do lado esquerdo: giro local} com o gesto do braço direito no quadro atual."""
        P, B = s.P, s.B; pele = lambda n: rot(P[n].matrix) @ B[n].transposed(); C = pele('chest'); R = {}; mundo = {'chest': rot(P['chest'].matrix)}
        esp = lambda n: C @ M @ (C.transposed() @ pele(n)) @ M
        for n in ORDEM:
            l, r = n + '.L', n + '.R'; G = esp(r)
            if n in ('upper_arm', 'forearm'):
                alvo = C @ M @ C.transposed() @ rot(P[r].matrix).col[1]; hoje = (G @ B[l]).col[1]; G = hoje.rotation_difference(alvo).to_matrix() @ G
            if n == 'hand': G = G @ s.A.transposed()
            m = G @ B[l]; pai = s.pai[l]; mundo[l] = m; base = B[pai].transposed() @ B[l]; R[l] = (base.transposed() @ mundo[pai].transposed() @ m).to_quaternion()
        for d in DEDOS:                                                            # os ossos dos dedos esquerdos já são o espelho dos direitos: o giro local é o mesmo, com o lado trocado
            q = P[d + '.R'].matrix_basis.to_quaternion(); R[d + '.L'] = Quaternion((q.w, q.x, -q.y, -q.z))
        return R
