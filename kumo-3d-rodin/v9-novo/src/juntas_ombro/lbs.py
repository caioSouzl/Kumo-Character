"""Deformação fora do Blender (Armature sem preservar volume = combinação linear; pesos normalizados pela soma dos ossos)."""
import numpy as np
class LBS:
    def __init__(self, mat_npz, conf_npz):
        M = np.load(mat_npz); C = np.load(conf_npz)
        self.nomes = list(M['nomes']); self.M = M['M'].astype(np.float64); self.fac = M['fac']
        self.gn = list(C['gnomes']); self.co = C['co']; self.sel = C['sel']; self.edges = C['edges']
        self.ix = [self.gn.index(n) for n in self.nomes]
        sk = M['sk'].astype(np.float64); rel = list(M['skrel']); nm = list(M['sknome']); self.skv = M['skv']
        self.d = np.stack([sk[i] - sk[nm.index(rel[i])] for i in range(len(nm))])   # deslocamento de cada shape key
        self.d[0] = 0
    def base(self, j):
        return self.co + np.tensordot(self.skv[j], self.d, 1)
    def deform(self, W, j, idx=None):
        """W: pesos (NV, len(gnomes)); j: quadro; idx: vértices (padrão: sel)."""
        idx = np.where(self.sel)[0] if idx is None else idx
        w = W[idx][:, self.ix]; s = w.sum(1, keepdims=True); w = np.where(s > 0, w / np.maximum(s, 1e-12), 0)
        b = self.base(j)[idx]; bh = np.c_[b, np.ones(len(b))]
        T = np.einsum('vb,bij->vij', w, self.M[j])   # matriz combinada por vértice
        return np.einsum('vij,vj->vi', T, bh)[:, :3]
