"""Até onde o Kumo agacha sem estragar o joelho? (só leitura)
  1) python3 src/agachar/varrer.py gerar <trabalho>             reta.json (o quadril desce reto) e recuo.json (o quadril desce e vai para trás; o tronco inclina só o que mantém a cabeça sobre os pés, até 13 graus)
  2) poses.py e medir.py em cada um, com saída em <trabalho>/reta e <trabalho>/recuo; joelho_pe_plantado.py e medir.py com saída em <trabalho>/joelho
  3) python3 src/agachar/varrer.py resumo <trabalho> <saida.json>
  Tudo conta a partir do Parado (some 12 mm para contar o quadril a partir do repouso). Passa quem tem os dois joelhos com 70% do volume ou mais, pele entrando até 40 mm (cortes do manual) e o centro do peso pelo menos 12 mm dentro dos pés, com a cabeça pesando 1, 1/2 ou 1/5 do que o volume dela indica."""
import sys, json, math
O, T = sys.argv[1:3]; RZ = (0, .25, .5, .75, 1, 1.25)
if O == 'gerar':
    json.dump({f'd{d:03d}': {'desce': d} for d in range(0, 101, 2)}, open(f'{T}/reta.json', 'w')); C = {}
    for k in RZ:
        for d in range(20, 141, 4): r = round(d * k); b = min(18, round(math.degrees(math.asin((r + 18) / 610)) / .73, 1)); C[f'k{k}_d{d:03d}'] = {'desce': d, 'recua': r, 'bacia': b, 'coluna': round(-b / 3, 1), 'peito': round(-b / 6, 1), 'pescoco': round(-b * .28, 1), 'joelhos': [6, 10], 'cauda': [5, 0]}
    json.dump(C, open(f'{T}/recuo.json', 'w')); print(len(C)); sys.exit()
L = lambda p: json.load(open(f'{T}/{p}.json')); M, D = L('reta/medidas'), L('reta/deforma'); R = {'sobre': __doc__.split('Tudo conta')[1].join(['Tudo conta', '']).strip(), 'descida_reta': {}, 'descendo_e_recuando': [], 'joelho_gira_de_5_em_5_graus': {}}; jo = lambda d, l: d['volume_pct'][f'joelho.{l}']; pior = lambda d: max([v['mm'] for t, v in d['entra'].items() if 'mao' not in t], default=0)
for l in 'ED':
    a = None
    for k in M:
        x, v = M[k]['quadril_desce_mm'], jo(D[k], l)
        if v < 70: R['descida_reta'][f'joelho {l} passa do limite em mm'] = round(a[0] + (a[1] - 70) / (a[1] - v) * (x - a[0])); break
        a = (x, v)
M, D = L('recuo/medidas'), L('recuo/deforma')
for k in RZ:
    q = [n for n in M if n.startswith(f'k{k}_d') and min(jo(D[n], 'E'), jo(D[n], 'D')) >= 70 and pior(D[n]) <= 40 and min(M[n]['peso_folga_mm'].values()) >= 12]; n = max(q, key=lambda n: M[n]['cabeca_desce_mm']) if q else None; R['descendo_e_recuando'].append({'recuo por cm de descida': k} | ({'cabeca_desce_mm': M[n]['cabeca_desce_mm'], 'quadril_desce_mm': M[n]['quadril_desce_mm'], 'quadril_recua_mm': M[n]['quadril_recua_mm'], 'tronco_graus': M[n]['tronco_inclina_graus'], 'joelhos_avancam_mm': [M[n]['pernas'][l]['joelho_avanca_mm'] for l in 'ED'], 'joelhos_pct': [jo(D[n], 'E'), jo(D[n], 'D')], 'pele_entra_mm': pior(D[n]), 'peso_folga_mm': min(M[n]['peso_folga_mm'].values())} if n else {'nenhuma passa': True}))
D = L('joelho/deforma')
for modo in ('pe_acompanha', 'pe_plantado'):
    for l in 'ED':
        z = [(a, jo(D[f'{modo}_{a:02d}'], l), max([v['mm'] for t, v in D[f'{modo}_{a:02d}']['entra'].items() if f'.{l}' in t and 'mao' not in t], default=0)) for a in range(0, 91, 5)]; R['joelho_gira_de_5_em_5_graus'][f'{modo} {l}'] = {'livre_abaixo': next((a for a, v, f in z if v < 85 or f > 15), None), 'defeito_em': next((a for a, v, f in z if v < 70 or f > 40), None)}
json.dump(R, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=1))
