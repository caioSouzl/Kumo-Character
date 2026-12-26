"""Quanto o agachar melhora só abrindo os pés? (só leitura)
  1) python3 src/agachar/abertura.py gerar <trabalho>              parte0.json a parte3.json, para rodar as quatro ao mesmo tempo
  2) poses.py em cada parte, com saída em <trabalho>/0 a <trabalho>/3
  3) python3 src/agachar/abertura.py acertar <trabalho>            muda a descida do quadril para a cabeça baixar o que o nome da pose pede; rode poses.py de novo e depois medir.py em cada parte
  4) python3 src/agachar/abertura.py resumo <trabalho> <saida.json>
  Nome da pose: d = quanto a cabeça baixa (mm), a = pés mais afastados (% da distância entre os tornozelos), r = quadril para trás (mm), l = quadril para o lado direito dele (mm), t = ponta dos pés para fora (graus).
  Em todas, a coxa aponta para onde o pé aponta e o tronco inclina só o que mantém a cabeça sobre os pés, até 13 graus.
  Passa quem tem: os dois joelhos com 71% do volume ou mais (o pior joelho do Médio A), pele entrando até 40 mm (corte do manual), canela até 30 graus para o lado (a régua de volume não vê esse defeito: conferido de perto, o tornozelo direito começa a escapar do pé perto de 35 e a 40 é evidente), peso pelo menos 15 mm dentro dos pés, com a cabeça pesando 1, 1/2 ou 1/5 do que o volume dela indica, e a perna alcançando o pé."""
import sys, json, math, re
O, T = sys.argv[1:3]; AB = (0, 10, 20, 30, 45, 60)


def pose(alvo, ab, r, la, t):
    b = min(18, round(math.degrees(math.asin((r + 18) / 610)) / .73, 1)); return f'd{alvo}_a{ab:02d}_r{r:03d}_l{-la:02d}_t{t}', {'desce': round(alvo - 23 * (b / 18) ** 1.7), 'recua': r, 'lado': la, 'bacia': b, 'coluna': round(-b / 3, 1), 'peito': round(-b / 6, 1), 'pescoco': round(-b * .28, 1), 'joelhos': 'pes', 'pes': {'abre': ab, 'vira': [round(t - 10.3, 1), round(t - 20.0, 1)]}, 'cauda': [6, 0], 'bracos': {'E': [17, 8, 0], 'D': [15, 3, 0]}, 'antebracos': {'E': [11, 0, 0], 'D': [21, 0, 0]}}   # braços um pouco à frente e longe dos joelhos, iguais em todas


if O in ('gerar', 'acertar'):
    C = dict(pose(119, ab, r, la, t) for ab in AB for r in range(50, 121, 5) for la in (0, -15) for t in (25, 30, 35, 45))   # a mesma altura do Médio A
    C |= dict(pose(d, ab, r, la, t) for ab, de, ate in zip(AB, (125, 125, 125, 135, 150, 140), (130, 135, 145, 155, 170, 180)) for d in range(de, ate + 1, 5) for r in (118, 122, 126, 130) for la in (0, -15, -20) for t in (25, 30, 35))   # mais fundo
    C |= dict(pose(d, ab, r, -15, 45) for ab in (30, 45, 60) for d in range(125, 156, 5) for r in range(70, 121, 10))   # mais fundo, com a ponta do pé bem para fora
    C |= dict(pose(119, ab, 110, -15, t) for ab in (0, 10, 20, 30, 45, 60) for t in (25, 35, 45))   # o que abre os joelhos?
    if O == 'acertar':
        M = {}; [M.update(json.load(open(f'{T}/{i}/medidas.json'))) for i in range(4)]
        for n in C: C[n]['desce'] = round(C[n]['desce'] + int(n[1:4]) - M[n]['cabeca_desce_mm'])
    N = list(C); [json.dump({n: C[n] for n in N[i::4]}, open(f'{T}/parte{i}.json', 'w')) for i in range(4)]; print(len(N)); sys.exit()
M, D, Q = {}, {}, {}
for i in range(4): M |= json.load(open(f'{T}/{i}/medidas.json')); D |= json.load(open(f'{T}/{i}/deforma.json'))
for n, m in M.items():
    d, a, r, l, t = map(int, re.match(r'd(\d+)_a(\d+)_r(\d+)_l(\d+)_t(\d+)', n).groups()); p = m['pernas']; Q[n] = {'pose': n, 'd': d, 'a': a, 'r': r, 'l': l, 't': t, 'cabeca_desce_mm': m['cabeca_desce_mm'], 'quadril_recua_mm': r, 'tronco_graus': m['tronco_inclina_graus'], 'joelhos_pct': [D[n]['volume_pct'][f'joelho.{k}'] for k in 'ED'], 'canela_para_o_lado': [p[k]['canela_para_o_lado'] for k in 'ED'], 'pele_entra_mm': max([v['mm'] for k, v in D[n]['entra'].items() if 'mao' not in k], default=0), 'peso_folga_mm': min(m['peso_folga_mm'].values()), 'entre_tornozelos_mm': m['entre_tornozelos_mm'], 'entre_joelhos_mm': m['entre_joelhos_mm'], 'fora_do_alvo_mm': max(p[k]['pe_longe_do_alvo_mm'] for k in 'ED'), 'coxa_fora_do_pe_graus': max(abs(p[k]['coxa_para_fora'] - p[k]['pe_para_fora']) for k in 'ED')}
passa = lambda q: min(q['joelhos_pct']) >= 71 and q['pele_entra_mm'] <= 40 and max(map(abs, q['canela_para_o_lado'])) <= 30 and q['peso_folga_mm'] >= 15 and q['fora_do_alvo_mm'] < 1 and q['coxa_fora_do_pe_graus'] < 1; vis = lambda q: {k: v for k, v in q.items() if k not in ('d', 'a', 'r', 'l', 't', 'fora_do_alvo_mm', 'coxa_fora_do_pe_graus')} if q else None
melhor = lambda ab, f, cond: min((q for q in Q.values() if q['a'] == ab and passa(q) and cond(q)), key=f, default=None)
R = {'sobre': __doc__.split('Nome da pose')[1].join(['Nome da pose', '']), 'quantas': len(Q), 'cabeca_fora_do_pedido_mm': max(abs(q['cabeca_desce_mm'] - q['d']) for q in Q.values()), 'por_abertura': {}, 'o_que_abre_os_joelhos (12 cm, quadril 110 mm para trás): entre os joelhos, mm': {f'pés +{ab}%': {f'ponta a {t}°': Q[f'd119_a{ab:02d}_r110_l15_t{t}']['entre_joelhos_mm'] for t in (25, 35, 45)} for ab in AB}}
for ab in AB: R['por_abertura'][f'+{ab}%'] = {'joelho_mais_cheio (12 cm, quadril para trás como no Médio A)': vis(melhor(ab, lambda q: -min(q['joelhos_pct']), lambda q: q['d'] == 119 and q['r'] == 120)), 'tronco_mais_reto_a_12_cm': vis(melhor(ab, lambda q: (q['tronco_graus'], -min(q['joelhos_pct'])), lambda q: q['d'] == 119)), 'mais_fundo': vis(melhor(ab, lambda q: (-q['d'], q['pele_entra_mm'] > 30, -min(q['joelhos_pct'])), lambda q: True))}
json.dump(R, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=1))
