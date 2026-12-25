"""Números soltos do manual (só leitura). python3 src/manual_animacao/numeros.py <pasta npz> <versao> <peso.json> <saida.json>
  descida: quanto o quadril pode baixar, com os pés no chão, até o joelho chegar a cada dobra. gravidade: a que o centro do peso segue no ar (100 = real, 1 unidade = 1 m)."""
import sys, json, glob; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from scipy.spatial.transform import Rotation as Ro
D, v, pj, out = sys.argv[1:5]; c = Corpo(f'{D}/c_{v}.npz'); R = {}
for l, s in (('E', 'L'), ('D', 'R')):
    q, j, t = c.cab[f'thigh.{s}'], c.cab[f'shin.{s}'], c.cab[f'foot.{s}']; d0 = np.linalg.norm(t - q); R[f'descida_cm.{l}'] = {a: round(100 * float(d0 - np.linalg.norm(j + Ro.from_rotvec([np.radians(a), 0, 0]).apply(t - j) - q)), 1) for a in (30, 45, 60, 70, 90, 110)}
    R[f'perna.{l}'] = {'coxa': round(float(np.linalg.norm(j - q)), 3), 'canela': round(float(np.linalg.norm(t - j)), 3), 'quadril_tornozelo': round(float(d0), 3)}
W = {}
for f in glob.glob(pj + '.*'): W.update(json.load(open(f)))
W.pop('repouso'); k = sorted(map(int, W))
for a, (i, f) in {'Pular': (17, 26), 'Comemorar': (15, 23)}.items():   # só da parte em que cai livre, do alto até antes do pouso
    z = np.array([W[str(x)][3] for x in k if W[str(x)][0] == a]); n = np.arange(i, f + 1) / 24; g = -2 * np.polyfit(n, z[i:f + 1], 2)[0]; R[f'gravidade_pct.{a}'] = round(100 * g / 9.81)
R['quadros_no_ar'] = {h: [round(24 * 2 * (2 * h / 100 / (9.81 * p)) ** .5) for p in (1, .7)] for h in (10, 20, 30, 45)}
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False))
