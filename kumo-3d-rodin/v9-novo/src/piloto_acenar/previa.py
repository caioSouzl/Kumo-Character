"""Monta poses.json e lista.json para previa.gd. python3 src/piloto_acenar/previa.py <pasta pa> <x_A.json,...> [quadros] [ângulos]"""
import sys, json; sys.path.insert(0, 'src/piloto_acenar'); from modelo import *
D, ns = sys.argv[1], sys.argv[2].split(','); qs = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0,8,12,18').split(',')]; angs = [float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '0').split(',')]; b = Braco(); P = {}; L = []
for n in ns:
    x = json.load(open(f'{D}/x_{n}.json')) if n != 'atual' else {}; P[n] = {q: [np.roll(r.as_quat(), 1).tolist() for r in b.chaves(q, x.get('antes', {}), x.get('depois', {}))] for q in CAD}
    for i, q in enumerate(qs):
        for g in angs: L.append(dict(nome=f'{n}_{q}_{g:.0f}', acao=ACAO, t=q / 24, ang=g, alvo=[0, 0, 1.0], tam=2.15, **({'pose': n, 'diz': 1} if i == 0 and g == angs[0] else {})))
json.dump(P, open(f'{D}/poses.json', 'w')); json.dump(L, open(f'{D}/lista.json', 'w')); print(len(L))
