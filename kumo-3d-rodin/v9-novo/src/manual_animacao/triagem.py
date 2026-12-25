"""Triagem pose × rig das ações de corpo (só leitura). python3 src/manual_animacao/triagem.py <pasta npz> <versao> <pasta de trabalho> <pasta medidas>
  rig: quadros em que a junta dobra além do ponto em que perde 30% do volume ou enterra mais de 40 mm (medidas/dobras.json).
  pose: braço dentro do corpo (medidas/contato.json), os outros alertas de src/conferir_animacao.py, joelho dobrando ao contrário (mais de 15°) e, nas ações paradas, centro do peso mais de 10 mm fora dos pés."""
import sys, json, glob; import numpy as np
D, v, W, O = sys.argv[1:5]; z = np.load(f'{D}/m_{v}.npz'); c = np.load(f'{D}/c_{v}.npz'); n = [str(x) for x in z['nomes']]; M = z['M'].astype(float); fac = z['fac'].astype(str); B = dict(zip([str(x) for x in c['ossos']], c['pon'] - c['cab']))
LI = json.load(open(f'{O}/dobras.json')); MO = json.load(open(f'{O}/movimento.json')); CO = {}
for f in sorted(glob.glob(f'{W}/conf_[abc].json')): CO.update(json.load(open(f))['acoes'])
EN = json.load(open(f'{O}/contato.json'))['entra']   # antebraço e mão contra tronco, cabeça, perna e o outro braço (contato.py); o conferidor só olha a mão
def rel(o, p): return np.einsum('nji,njk->nik', M[:, n.index(p), :3, :3], M[:, n.index(o), :3, :3])
def dobra(o, p, d): d = d / np.linalg.norm(d); e = rel(o, p) @ d; return np.degrees(np.arccos(np.clip(e @ d, -1, 1))), e - d
J, contra = {}, {}
for l, s in (('E', 'L'), ('D', 'R')):
    a, e = dobra(f'shin.{s}', f'thigh.{s}', B[f'shin.{s}']); J[f'joelho.{l}'] = (a, LI[f'joelho dobra .{l}']); contra[l] = (a > 15) & (e[:, 1] < 0)
    a, e = dobra(f'foot.{s}', f'shin.{s}', np.array([0, -1., 0])); J[f'tornozelo.{l}'] = (np.where(e[:, 2] < 0, a, 0), LI[f'tornozelo ponta desce .{l}'])
    a, e = dobra(f'forearm.{s}', f'upper_arm.{s}', B[f'forearm.{s}']); J[f'cotovelo.{l}'] = (a, LI[f'cotovelo dobra .{l}'])
a, e = dobra('head', 'chest', np.array([0, -1., 0])); J['cabeça para trás'] = (np.where(e[:, 2] > 0, a, 0), LI['cabeça atrás'])
nao = {j: min(x for x in (l['vol_70'], l['dentro_40']) if x) for j, (a, l) in J.items()}; PARADAS = ('Parado', 'Acenar', 'Apontar', 'KQ_Parado', 'KQ_Conversar', 'KQ_Mexer'); R = {'limites': nao}
for a in CO:
    k = fac == a; N = int(k.sum()); rig = {j: [int((x[k] >= nao[j]).sum()), round(float(x[k].max()))] for j, (x, l) in J.items() if (x[k] >= nao[j]).any()}; q = np.zeros(N, bool)
    for j, (x, l) in J.items(): q |= x[k] >= nao[j]
    p = [x for x in CO[a]['alertas'] if not x.startswith('mão entra')] + [f'braço entra {"na" if t in ("cabeça", "perna") else "no"} {t} ({n_} de {N} quadros, até {mm} mm)' for t, (n_, mm) in EN[a].items()]; jc = int((contra['E'] | contra['D'])[k].sum())
    if jc: p.append(f'joelho ao contrário ({jc} quadros)')
    if a in PARADAS or a.startswith('O_') and a not in ('O_Andar', 'O_Correr'):
        pi = -MO[a]['pior_margem_mm']
        if pi > 10: p.append(f'peso fora dos pés (até {pi:.0f} mm)')
    R[a] = {'quadros': N, 'pose': p, 'rig': rig, 'quadros_rig': int(q.sum()), 'causa': ' + '.join(x for x, y in (('pose', p), ('rig', rig)) if y) or 'limpa'}
S_ = {'junta: limite 10 graus menor': lambda x, l, n_: x >= n_ - 10, 'junta: limite 5 graus menor': lambda x, l, n_: x >= n_ - 5, 'como no manual': lambda x, l, n_: x >= n_, 'junta: limite 5 graus maior': lambda x, l, n_: x >= n_ + 5, 'junta: limite 10 graus maior': lambda x, l, n_: x >= n_ + 10}
json.dump({n_: sorted(a for a in CO if any(f(x[fac == a], l, nao[j]).any() for j, (x, l) in J.items())) for n_, f in S_.items()}, open(f'{O}/sensibilidade_juntas.json', 'w'), ensure_ascii=False, indent=1)
json.dump(R, open(f'{O}/triagem.json', 'w'), ensure_ascii=False, indent=1); print(nao)
for a, r in R.items():
    if a != 'limites': print(a, '|', r['causa'], '|', '; '.join(r['pose']), '|', r['quadros_rig'], r['quadros'], r['rig'])
