"""Corpos de cada quadro para fotografar com agachar/poses.py (malha=). python3 src/joelho/malhas_video.py <poses.json> <pasta com hF, hE, cF, cE.npz (agachar/fundo/caminho.py)> <c_oficial> <m_oficial> <c_copia> <m_copia> <pasta de saida>
  h = oficial, c = cópia; F = agachar fundo, E = agachar ereto (quadros 00 a 24). hX/cX, X = W Caminhar, R Correr, P Pular (a cada 2 quadros)."""
import sys, json, os, numpy as np; sys.path.insert(0, 'src/juntas_ombro'); from lbs import LBS
CFG, D, CA, MA, CB, MB, OUT = sys.argv[1:8]; P = json.load(open(CFG)); o, cfg = {}, {}; os.makedirs(OUT + '/m', exist_ok=True)
for k, p in (('hF', 'Fundo'), ('hE', 'Ereto'), ('cF', 'Fundo'), ('cE', 'Ereto')):
    V = np.load(f'{D}/{k}.npz')['V']
    for i in range(25): o[f'{k}{i:02d}'] = V[i].astype(np.float32); cfg[f'{k}{i:02d}'] = P[p]
for k, c, m in (('h', CA, MA), ('c', CB, MB)):
    L = LBS(m, c); W = np.load(c)['W']
    for q, a in (('W', 'Caminhar'), ('R', 'Correr'), ('P', 'Pular')):
        for i, j in enumerate(np.where(L.fac == a)[0][::2]): o[f'{k}{q}{i:02d}'] = L.deform(W, j, np.arange(len(L.co))).astype(np.float32); cfg[f'{k}{q}{i:02d}'] = {'acao': 'Parado:0'}
np.savez(OUT + '/malhas_v.npz', **o); json.dump(cfg, open(OUT + '/cfg.json', 'w')); np.savez(OUT + '/m/malhas.npz', **{n: o[k] for n, k in (('oficial_em_pe', 'hF00'), ('copia_em_pe', 'cF00'), ('oficial_Fundo', 'hF24'), ('copia_Fundo', 'cF24'), ('oficial_Ereto', 'hE24'), ('copia_Ereto', 'cE24'))}); print('MALHAS_OK', len(o), {k[1]: 0 for k in o}.keys())
