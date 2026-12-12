"""Encaixa o tubo da peça Rodin na posição da cauda original do corpo inteiro (fora do Blender).
  python3 src/encaixe_cauda.py perfil_cauda_enrolada.json <velha.json> encaixe_cauda.json
cauda_antiga_pontos.json (= velha.json): vértices da cauda antiga (V) medidos no v9_base. Custo = distância entre superfícies nos dois sentidos."""
import sys, json, math
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import minimize
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import perfil_cauda as pc
PE, VJ, SAI = sys.argv[1:4]
V = np.array(json.load(open(VJ))['V']); arv = cKDTree(V)
AFINA, LADOS = 0.8, 12
def superficie(x, esp):
    base, rv, le, reto = x[:3], x[3:6], x[6], x[7]
    t, pts, A, RR, ini = pc.linha2d(PE, float(np.clip(reto, 0.1, 1.0)), ds=0.02)
    enc = {'base': base, 'rv': rv, 'esc': math.exp(le), 'espelho': esp}
    L, M = pc.coloca(pts, enc); r = RR * math.exp(le) * AFINA
    tg = np.gradient(L, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]
    nrm = M[:, 1]; b1 = np.cross(tg, nrm); b1 /= np.linalg.norm(b1, axis=1)[:, None]
    ang = 2 * np.pi * np.arange(LADOS) / LADOS
    S = L[:, None] + r[:, None, None] * (np.cos(ang)[None, :, None] * b1[:, None] + np.sin(ang)[None, :, None] * nrm[None, None])
    return S.reshape(-1, 3), L, r
def custo(x, esp):
    if not (math.log(0.3) < x[6] < math.log(1.0)) or not (0.1 <= x[7] <= 1.0): return 10.0
    S, L, r = superficie(x, esp)
    if not np.isfinite(S).all(): return 10.0
    d1 = np.minimum(cKDTree(S).query(V)[0], 0.12).mean()      # cauda antiga -> tubo
    d2 = np.minimum(arv.query(S)[0], 0.12).mean()             # tubo -> cauda antiga
    chao = max(0.0, 0.05 - (L[:, 2] - r).min())
    return d1 + d2 + 20 * chao
melhor = None
for esp in (False, True):
    for phi in range(0, 360, 45):
        for incl in (-60, -20, 20):
            # plano da espiral virado para trás (normal ~ -Y), giro phi no plano
            M0 = pc.rot(np.array([0, math.radians(phi), 0])) ; rv0 = np.array([0, math.radians(phi), 0]) + np.array([0, 0, math.radians(incl)]) * 0
            x0 = np.array([0.05, 0.22, 0.55, 0, math.radians(phi), math.radians(incl) * 0.3, math.log(0.6), 0.35])
            res = minimize(custo, x0, args=(esp,), method='Nelder-Mead', options={'maxiter': 1500, 'xatol': 1e-4, 'fatol': 1e-6})
            if melhor is None or res.fun < melhor[0]: melhor = (res.fun, res.x, esp); print('melhor', round(res.fun, 4), esp, phi, incl, flush=True)
f, x, esp = melhor
res = minimize(custo, x, args=(esp,), method='Nelder-Mead', options={'maxiter': 4000, 'xatol': 1e-5, 'fatol': 1e-7}); x = res.x
S, L, r = superficie(x, esp)
d1 = cKDTree(S).query(V)[0]; d2 = arv.query(S)[0]
out = {'base': x[:3].tolist(), 'rv': x[3:6].tolist(), 'esc': math.exp(x[6]), 'reto': float(x[7]), 'espelho': bool(esp), 'afina': AFINA,
       'custo': float(res.fun), 'dist_media_antiga_ao_tubo_m': float(d1.mean()), 'dist_media_tubo_a_antiga_m': float(d2.mean()),
       'dist_p90_m': float(np.percentile(np.concatenate([d1, d2]), 90))}
json.dump(out, open(SAI, 'w'), indent=1); print(out)
