"""Junta os 25 passos da descida: h00 a h24 = rig de hoje; n00 a n24 = joelho novo refeito só com ossos e 2 formas corretivas (ajuste.py). ossos = o último passo só com ossos.
  python3 src/agachar/fundo/passos.py <poses.json> <pose> <caminho.npz> <ajuste.npz> <medidas.json de poses.py> <pasta de saida>"""
import sys, os, json, numpy as np
CFG, NOME, CAM, AJ, MED, OUT = sys.argv[1:7]; C, A = np.load(CAM), np.load(AJ); r = A['reg']; o = {}; os.makedirs(f'{OUT}/m', exist_ok=True)
for i in range(len(C['V'])): h = C['V'][i].astype(np.float32); n = h.copy(); n[r] = A['Y'][i]; o[f'h{i:02d}'], o[f'n{i:02d}'] = h, n
b = C['V'][-1].astype(np.float32).copy(); b[r] = A['Y2'][-1]; o['ossos'] = b; np.savez(f'{OUT}/passos.npz', **o); json.dump({k: json.load(open(CFG))[NOME] for k in o}, open(f'{OUT}/passos.json', 'w'))
f = f'{len(C["V"]) - 1:02d}'; m = json.load(open(MED))[NOME]; np.savez(f'{OUT}/m/malhas.npz', hoje=o[f'h{f}'], novo=o[f'n{f}'], so_ossos=b, em_pe=o['h00']); json.dump({k: m for k in ('hoje', 'novo', 'so_ossos', 'em_pe')}, open(f'{OUT}/m/medidas.json', 'w')); print('PASSOS_OK', len(o))
