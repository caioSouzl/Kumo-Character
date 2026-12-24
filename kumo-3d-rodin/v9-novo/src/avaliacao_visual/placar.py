"""Junta as quatro dimensões por ação e versão. python3 src/avaliacao_visual/placar.py <pasta av> <tab_trocas.json> <saida.json>
Cortes propostos (não aprovados): SILHUETA pela mão do gesto: passa = lê de frente em 90% dos quadros e em mais um ângulo; não passa = lê de frente em menos de 50%.
DISTÂNCIA: % dos quadros com braço dentro (>15 mm), que passou a encostar, ou que descolou mais de 25 mm em relação ao original: até 5% passa, mais de 25% não passa.
TRANSIÇÕES (entrar e sair de Parado): % da mistura com braço dentro: até 5% passa, mais de 25% não passa; giro ou tranco são iguais nas duas versões e ficam à parte."""
import sys, json, numpy as np
D, TT, out = sys.argv[1:4]; Q = json.load(open(f'{D}/quadros.json')); S = json.load(open(f'{D}/silhueta.json'))['acoes']; Z = np.load(f'{D}/distancia.npz'); fac = Z['fac']; TC = json.load(open(TT)); TR = json.load(open(f'{D}/trocas.json')); V = ('orig', 'G25', 'g1'); R = {}
for a, q in Q.items():
    k = fac == a; o = Z['orig'][k].min(2); r = {}; h = 'ED'.index(q['mao'])
    for v in V:
        x = Z[v][k].min(2); den = x < -15; enc = (o > 15) & (x < 5); des = (o >= 0) & (o < 60) & (x > o + 25); p = (den | enc | des).any((1, 2)); s = [S[a][v][g][h] for g in ('0', '45', '-45', '90')]; r[v] = {'sil_frente': s[0], 'sil_angulos': sum(y >= 50 for y in s), 'dist_%': round(100 * float(p.mean())), 'dentro_%': round(100 * float(den.any((1, 2)).mean())), 'descolou_%': round(100 * float((des.any((1, 2))).mean())), 'encostou_%': round(100 * float((enc.any((1, 2))).mean()))}
        r[v]['silhueta'] = 'passa' if s[0] >= 90 and r[v]['sil_angulos'] >= 2 else 'não passa' if s[0] < 50 else 'atenção'; r[v]['distancia'] = 'passa' if r[v]['dist_%'] <= 5 else 'não passa' if r[v]['dist_%'] > 25 else 'atenção'
        if v in TC:
            t = [TC[v]['acoes'][y] for y in (f'Parado > {a}', f'{a} > Parado') if y in TC[v]['acoes']]
            if t: e = sum(y['entra'] for y in t); n = sum(y['quadros'] for y in t); r[v]['troca_%'] = round(100 * e / n); r[v]['troca_pior_mm'] = max(y['pior_mm'] for y in t); r[v]['transicao'] = 'passa' if r[v]['troca_%'] <= 5 else 'não passa' if r[v]['troca_%'] > 25 else 'atenção'
        t = [TR[f'{y} @100'][v] for y in (f'Parado > {a}', f'{a} > Parado') if f'{y} @100' in TR]; r[v]['tranco_mm'] = max([y[l]['tranco'] for y in t for l in 'ED'] or [0]); r[v]['giro'] = max([y[l]['giro'] for y in t for l in 'ED'] or [0])
    R[a] = r
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); L = lambda d: ' '.join(f"{d.get(k, '-')}".rjust(5) for k in ('sil_frente', 'sil_angulos', 'dist_%', 'dentro_%', 'encostou_%', 'descolou_%', 'troca_%', 'troca_pior_mm', 'tranco_mm', 'giro'))
print(' ' * 18, 'sil frente, ang, dist, dentro, encostou, descolou, troca%, pior, tranco, giro')
for a in R: [print(f'{a:18s} {v:5s}', L(R[a][v]), R[a][v]['silhueta'], '|', R[a][v]['distancia'], '|', R[a][v].get('transicao')) for v in V]
for c in ('silhueta', 'distancia', 'transicao'): print(c, {v: {s: sum(R[a][v].get(c) == s for a in R) for s in ('passa', 'atenção', 'não passa')} for v in V})
