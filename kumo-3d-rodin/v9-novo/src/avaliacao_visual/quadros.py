"""Escolhe o quadro que conta a ideia, pelo V9-O original: o meio do trecho em que a mão do gesto está mais longe de onde começou. python3 src/avaliacao_visual/quadros.py <orig.npz> <saida.json>"""
import sys, json, numpy as np
Z = np.load(sys.argv[1]); fac = Z['fac']; R = {}
for a in dict.fromkeys(fac.tolist()):
    if a.startswith('Cauda_') or a in ('Boca_Abrir', 'Lingua_Lancar', 'Piscar'): continue
    k = np.where(fac == a)[0]; P = np.einsum('qij,qlj->qli', Z['cabR'][k].transpose(0, 2, 1), Z['mao'][k] - Z['omb'][k]); d = np.linalg.norm(P - P[:1], axis=2); per = np.linalg.norm(np.diff(Z['mao'][k], axis=0), axis=2).sum(0); l = int(d.max(0).argmax()); s = d[:, l]; q = np.where(s >= .9 * s.max())[0]; i = int(q[np.abs(q - np.median(q)).argmin()]); R[a] = {'q': i, 'mao': 'ED'[l], 'quadros': len(k), 'anda_cm': (d.max(0) * 100).round(1).tolist(), 'percurso_cm': (per * 100).round(0).tolist()}; print(a, R[a])
json.dump(R, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
