"""Quanto da torção do braço é à toa? Compara o giro percorrido com o menor giro que liga as poses paradas (só leitura).
  python3 src/rigidez/desnecessaria.py <quadros.npz de medir.py> <saida.json>
  Pose parada: 4 quadros ou mais mudando menos de 0,5 grau. Entre duas paradas, o necessário é só a diferença entre elas; o resto é ida e volta.
  No meio de um ciclo (sem paradas) a conta não vale, e a ação fica de fora."""
import sys, json, numpy as np
Z = np.load(sys.argv[1]); L = [str(x) for x in Z['linhas']]; R = {}
for a in Z.files:
    if a == 'linhas': continue
    for l in ('esquerdo', 'direito'):
        v = Z[a][L.index('ombro ' + l)]; n = len(v); q = np.r_[np.abs(np.diff(v)) < .5, False]; P = []; i = 0
        while i < n:
            k = i
            while k < n - 1 and q[k]: k += 1
            if k - i >= 3: P.append((i, k))
            i = k + 1
        if not P or P[0][0] > 6: P.insert(0, (0, 0))
        if P[-1][1] < n - 7: P.append((n - 1, n - 1))
        tot = float(np.abs(np.diff(v)).sum())
        if tot < 30 or len(P) < 2: continue
        P = ([(0, 0)] if P[0][0] > 0 else []) + P + ([(n - 1, n - 1)] if P[-1][1] < n - 1 else [])   # as pontas contam nas duas contas (achado do Codex, 31/12)
        nec = sum(abs(float(v[c[0]] - v[b[1]])) for b, c in zip(P, P[1:])); teto = int(((np.abs(np.diff(v)) > 13) & (np.abs(np.diff(v)) < 17.5)).sum())
        R.setdefault(a, {})[l] = {'paradas (quadros)': [list(map(int, p)) for p in P], 'percorrido (graus)': round(tot), 'necessário (graus)': round(nec), 'à toa (graus)': round(tot - nec), 'inversões acima de 10 graus': int(sum(1 for b, c in zip(P, P[1:]) if (lambda s: s.max() - max(s[0], s[-1]) > 10 or min(s[0], s[-1]) - s.min() > 10)(v[b[1]:c[0] + 1]))), 'quadros no teto de 15 graus': teto}
json.dump(R, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
for a, r in R.items(): print(a, {l: (x['percorrido (graus)'], x['necessário (graus)'], x['à toa (graus)'], x['inversões acima de 10 graus'], x['quadros no teto de 15 graus']) for l, x in r.items()})
