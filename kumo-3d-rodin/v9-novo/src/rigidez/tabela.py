"""Junta as três medidas numa tabela por animação.   python3 src/rigidez/tabela.py <medir.json> <fatias.json> <desnecessaria.json> <saida.md>
  Os cortes abaixo foram escolhidos pelo Claude para separar os casos; não são norma."""
import sys, json
m, f, d = [json.load(open(x)) for x in sys.argv[1:4]]; m, f = m['acoes'], f['acoes']; am = lambda t: t['maior'] - t['menor']; S = ['| Animação | Giro do ombro E / D (graus) | Ida e volta à toa E / D | Ombro mais estrangulado E / D | Cintura torce | Quadril anda / mão anda (mm) | O que aparece |', '|---|---|---|---|---|---|---|']; LOOP = ('Caminhar', 'Correr', 'O_Andar', 'O_Correr', 'Parado', 'Acenar', 'O_Acenar', 'Cair', 'Pular', 'Comemorar'); C = {}
for a in m:
    t = m[a]['torção (graus)']; ae, ad = am(t['ombro esquerdo']), am(t['ombro direito']); ci = am(t['cintura (bacia → costelas)']); q = f[a]['anda no máximo (mm)']; se, sd = [f[a]['braço ' + l]['menor seção (1 = repouso)']['0.0'] for l in ('esquerdo', 'direito')]; ge, gd = [f[a]['braço ' + l]['maior giro entre fatias vizinhas (graus)'] for l in ('esquerdo', 'direito')]; ge, gd = list(ge.values())[0], list(gd.values())[0]
    conta = a not in LOOP and not a.startswith('KQ_'); x = [d.get(a, {}).get(l, {}).get('à toa (graus)', 0) if conta else None for l in ('esquerdo', 'direito')]; mao = max(q['hand.L'], q['hand.R']); o = []
    if conta and max(x) > 45: o.append('A: torce à toa')
    if max(ge, gd) >= 30: o.append('B: giro preso no ombro')
    if mao > 300 and q['hips'] < 20: o.append('C: só o braço se mexe')
    if ci > 25: o.append('D: tronco torce')
    for k in o: C.setdefault(k, []).append(a)
    S.append(f"| `{a}` | {ae:.0f} / {ad:.0f} | " + (f'{x[0]} / {x[1]}' if conta else '–') + f" | {se:.2f} / {sd:.2f}".replace('.', ',') + f" | {ci:.0f} | {q['hips']} / {mao} | {'; '.join(o) or '–'} |")
open(sys.argv[4], 'w').write('\n'.join(S) + '\n'); print('\n'.join(S)); print(C)
