"""Tabela das 43 ações: canais mudados, graus por osso, mão deslocada e invasão. python3 src/validacao_passo1/tabela_43.py <chaves_antes_depois.json> <movimento_igual.json> <tab_quadros.json> <tabela.json> <tabela.jpg> <tabela.md>"""
import sys, json; import numpy as np; from scipy.spatial.transform import Rotation as Ro; sys.path.insert(0, 'src/auditoria_corpo'); from folha import f; from PIL import Image, ImageDraw
K, M, T = (json.load(open(x)) for x in sys.argv[1:4]); K = K['chaves']; O = [f'{b}.{s}' for s in 'LR' for b in ('shoulder', 'upper_arm', 'forearm', 'hand')]; NO = ['clavícula E', 'braço E', 'antebraço E', 'mão E', 'clavícula D', 'braço D', 'antebraço D', 'mão D']; q = lambda x: Ro.from_quat([x[1], x[2], x[3], x[0]]); R = {}
for a in T['g1']['acoes']:
    r = {'canais': 0, 'chaves': 0, 'graus': {}}
    for o, reg in K.get(a, {}).items(): r['graus'][o] = round(max(float(np.degrees((q(x[1]).inv() * q(x[2])).magnitude())) for x in reg), 1); r['canais'] += 1; r['chaves'] += len(reg)
    m = M['mao'].get(a, {}); r['mao_longe_da_G25_mm'] = max([x['longe_da_G25_mm'] for x in m.values()] or [0]); r['mao_longe_do_original_mm'] = max([x['longe_do_original_mm'] for x in m.values()] or [0]); r['invasao'] = {v: [T[v]['acoes'][a]['entra'], T[v]['acoes'][a]['pior_mm']] for v in ('orig', 'G25', 'g1')}; r['quadros'] = T['g1']['acoes'][a]['quadros']; r['preso_no_limite'] = {o: M['ossos'][o]['acoes_fora'][a] for o in ('forearm.L', 'upper_arm.R') if a in M['ossos'][o]['acoes_fora']}; R[a] = r
json.dump(R, open(sys.argv[4], 'w'), ensure_ascii=False, indent=1); mud = [a for a in R if R[a]['canais']]; nao = [a for a in R if not R[a]['canais']]; assert len(mud) == 29 and len(nao) == 14
cor = {'melhor': (214, 240, 218), 'pior': (250, 214, 208), 'igual': (255, 255, 255), 'misto': (252, 236, 190)}
def juizo(a):   # alvo por alvo (tronco, cabeça, perna, outro braço): melhora num e piora noutro = misto
    G, C = T['G25']['acoes'][a], T['g1']['acoes'][a]; s = set()
    for k in ('tronco', 'cabeça', 'perna', 'outro braço'):
        g_, c_ = G.get(k, [0, 0]), C.get(k, [0, 0]); (c_[0] > g_[0] or c_[1] > g_[1] + 5) and s.add('pior'); (c_[0] < g_[0] or c_[1] < g_[1] - 5) and s.add('melhor')
    if 'pior' not in s and C['entra'] == G['entra'] and abs(C['pior_mm'] - G['pior_mm']) <= 5: return 'igual'   # o total não mudou
    return 'misto' if len(s) == 2 else s.pop() if s else 'igual'
X0 = 190; CW = [66] * 8 + [70, 92, 92, 92]; H = 27; L = X0 + sum(CW) + 12; g = Image.new('RGB', (L, 118 + H * 29 + 118), 'white'); d = ImageDraw.Draw(g); d.text((12, 10), 'G25 × corrigida nas 43 ações: graus mudados em cada osso e invasão no corpo', font=f(21), fill='black'); cab = [n.replace(' ', '\n') for n in NO] + ['mão andou\n(mm)', 'original', 'G25', 'corrigida']; x = X0
d.text((X0 + sum(CW[:8]) // 2, 44), 'maior mudança na chave de rotação (graus)', font=f(13), fill=(70, 70, 70), anchor='ma'); d.text((X0 + sum(CW[:9]) + 138, 44), 'quadros com braço dentro / pior mm', font=f(13), fill=(70, 70, 70), anchor='ma')
for w, n in zip(CW, cab): d.multiline_text((x + w // 2, 68), n, font=f(12), fill='black', anchor='ma', align='center'); x += w
for i, a in enumerate(mud):
    r = R[a]; y = 112 + i * H; i % 2 == 0 and d.rectangle((0, y, L, y + H), fill=(245, 246, 249)); d.text((12, y + 5), a, font=f(14), fill='black'); x = X0; j = juizo(a)
    v = [f"{r['graus'][o]:.0f}" for o in O] + [str(r['mao_longe_da_G25_mm'])] + [('–' if not r['invasao'][k][0] else f"{r['invasao'][k][0]} / {r['invasao'][k][1]}") for k in ('orig', 'G25', 'g1')]
    for k, (w, t) in enumerate(zip(CW, v)): k == 11 and j != 'igual' and d.rectangle((x + 2, y + 2, x + w - 2, y + H - 2), fill=cor[j]); d.text((x + w // 2, y + 5), t, font=f(14), fill='black', anchor='ma'); x += w
y = 118 + H * 29; d.text((12, y + 4), 'Sem nenhum canal mudado (14): ' + ', '.join(nao[:7]) + ',', font=f(13), fill='black'); d.text((12, y + 24), ', '.join(nao[7:]) + '.', font=f(13), fill='black')
d.rectangle((12, y + 52, 32, y + 68), fill=cor['melhor']); d.text((38, y + 52), 'melhor que a G25', font=f(13), fill='black'); d.rectangle((190, y + 52, 210, y + 68), fill=cor['misto']); d.text((216, y + 52), 'melhor num ponto, pior em outro', font=f(13), fill='black'); d.rectangle((480, y + 52, 500, y + 68), fill=cor['pior']); d.text((506, y + 52), 'pior que a G25 em algum ponto', font=f(13), fill='black'); d.text((12, y + 78), 'Só a rotação mudou (928 curvas, 8.520 chaves). Tempos das chaves, posição e escala: iguais. "Dentro" = superfícies cruzadas e mais de 15 mm.', font=f(13), fill='black'); g.save(sys.argv[5], quality=92)
with open(sys.argv[6], 'w') as h:
    h.write('| Ação | ' + ' | '.join(NO) + ' | Chaves | Mão até a G25 (mm) | Mão até o original (mm) | Dentro: original | G25 | corrigida |\n|' + '---|' * 15 + '\n')
    for a in mud: r = R[a]; h.write(f"| {a} | " + ' | '.join(f"{r['graus'][o]:.1f}".replace('.', ',') for o in O) + f" | {r['chaves']} | {r['mao_longe_da_G25_mm']} | {r['mao_longe_do_original_mm']} | " + ' | '.join(f"{r['invasao'][k][0]} / {r['invasao'][k][1]} mm" if r['invasao'][k][0] else '–' for k in ('orig', 'G25', 'g1')) + ' |\n')
J = {a: juizo(a) for a in mud}; print({k: [a for a in mud if J[a] == k] for k in ('melhor', 'misto', 'igual', 'pior')}); print('chaves', sum(R[a]['chaves'] for a in mud), 'canais', sum(R[a]['canais'] for a in mud))
