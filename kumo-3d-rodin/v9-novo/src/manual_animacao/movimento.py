"""Quanto cada parte se mexe e em que ordem, por ação (só leitura). python3 src/manual_animacao/movimento.py <pasta npz> <versao> <peso.json> <saida.json>
  cabeca/peito/quadril_graus: maior giro em relação à pose média. atraso: quadros em que a velocidade de B melhor repete a de A (positivo = B depois)."""
import sys, json, glob; import numpy as np; from scipy.spatial.transform import Rotation as Ro
D, v, pj, out = sys.argv[1:5]; z = np.load(f'{D}/m_{v}.npz'); c = np.load(f'{D}/c_{v}.npz'); n = [str(x) for x in z['nomes']]; M = z['M'].astype(float); fac = z['fac'].astype(str); cab = dict(zip([str(x) for x in c['ossos']], c['cab'])); pon = dict(zip([str(x) for x in c['ossos']], c['pon']))
W = {}
for f in glob.glob(pj + '.*'): W.update(json.load(open(f)))
P = lambda o, k, p=None: np.einsum('fij,j->fi', M[k][:, n.index(o)], np.r_[cab[o] if p is None else p, 1])[:, :3]; Q = lambda o, k: Ro.from_matrix(M[k][:, n.index(o), :3, :3]); R = {'repouso': W['repouso']}
vel = lambda r: np.degrees((r[1:] * r[:-1].inv()).magnitude())
def atraso(a, b, mx=8):
    if a.std() < .05 or b.std() < .05 or len(a) < 12: return None
    a, b = a - a.mean(), b - b.mean(); s = {}
    for d in range(-mx, mx + 1):
        x, y = (a[:len(a) - d], b[d:]) if d >= 0 else (a[-d:], b[:d]); s[d] = (x * y).sum() / max(np.sqrt((x * x).sum() * (y * y).sum()), 1e-9)
    d = max(s, key=s.get); return [d, round(s[d], 2)]
for a in dict.fromkeys(fac):
    k = np.where(fac == a)[0]; r = {'quadros': len(k)}
    for o, m in (('hips', 'quadril'), ('chest', 'peito'), ('head', 'cabeca')): q = Q(o, k); r[m + '_graus'] = round(float(np.degrees((q * q.mean().inv()).magnitude().max())), 1)
    h = P('hips', k); r['quadril_sobe_desce_mm'] = round(1000 * float(np.ptp(h[:, 2]))); r['quadril_lado_mm'] = round(1000 * float(np.ptp(h[:, 0])))
    r['atraso_peito_cabeca'] = atraso(vel(Q('chest', k)), vel(Q('head', k))); r['atraso_quadril_ponta_cauda'] = atraso(vel(Q('hips', k)), np.linalg.norm(np.diff(P('tail_26', k) - h, axis=0), axis=1) * 1000)
    mg = [W[str(j)][4] for j in k]; b = [x for x in mg if x is not None]; r['com_apoio'] = len(b); r['fora_do_apoio'] = sum(x < 0 for x in b); r['pior_margem_mm'] = min(b) if b else None; R[a] = r
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1)
for a, r in R.items():
    if a != 'repouso' and not a.startswith(('Cauda', 'Boca', 'Lingua', 'Piscar')): print(a, *r.values())
for a in ('Pular', 'Comemorar', 'O_Agachar', 'KQ_Pousar'): k = np.where(fac == a)[0]; h = P('hips', k)[:, 2]; pe = np.minimum(P('foot.L', k)[:, 2], P('foot.R', k)[:, 2]); print(a, 'quadril', ((h - .45) * 1000).round().astype(int).tolist(), 'pe', ((pe - .09) * 1000).round().astype(int).tolist())
