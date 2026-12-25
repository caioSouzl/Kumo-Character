"""Linha central 2D da peça Rodin "cauda enrolada" (numpy puro; usado no Blender e fora dele)."""
import json, math
import numpy as np

def perfil(p):
    d = json.load(open(p)); L = np.array(d['L']); R = np.array(d['R'])
    P2 = np.stack([L[:, 0], L[:, 2]], 1)
    seg = np.linalg.norm(P2[1:] - P2[:-1], axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    ang = np.unwrap(np.arctan2(P2[1:, 1] - P2[:-1, 1], P2[1:, 0] - P2[:-1, 0]))
    return s, ang, R

def linha2d(p, reto, ds=0.04):
    """-> t (comprimento), pts (n,2), A (ângulo), RR (raio), ini_esp (onde a espiral começa, em t)."""
    s, ang, R = perfil(p); R = R.copy()
    ini = s[np.argmax(ang > ang[:len(ang) // 3].mean() + 0.6)]
    s2 = np.where(s < ini, s * reto, ini * reto + (s - ini)); R[:4] = R[4]
    sm = (s2[1:] + s2[:-1]) / 2; t = np.arange(0, s2[-1], ds)
    A = np.interp(t, sm, ang); RR = np.interp(t, s2, R); A = A - A[0]
    pts = [np.zeros(2)]
    for k in range(1, len(t)):
        d = t[k] - t[k - 1]; pts.append(pts[-1] + d * np.array([math.cos(A[k]), math.sin(A[k])]))
    return t, np.array(pts), A, RR, ini * reto

def rot(rv):
    th = np.linalg.norm(rv)
    if th < 1e-12: return np.eye(3)
    k = rv / th; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K

def coloca(pts, enc):
    """enc: base (3), rv (3) rotação, esc, espelho. Plano local: u=X, v=Z antes da rotação."""
    p = pts * enc['esc']; v = p[:, 1] * (-1 if enc.get('espelho') else 1)
    loc = np.stack([p[:, 0], np.zeros(len(p)), v], 1)
    M = rot(np.array(enc['rv']))
    return np.array(enc['base'])[None] + loc @ M.T, M
