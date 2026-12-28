"""Estudo de poses do agachar. Monta poses a partir do Parado (quadro 0), mede e fotografa. Só leitura: o .blend aberto não é salvo.
  blender -b <oficial.blend> --python src/agachar/poses.py -- <poses.json> <peso.npz (preparar.py)> <pasta> [fotos=perfil+frente+tresq] [px=LxA] [amostras=N] [so=Nome+Nome] [malha=<npz>] [jogo=1: luz do jogo na pálpebra] [bracos=1: dados para src/comemorar/medir_poses.py]
  Cada pose é {"acao": "Nome:quadro"} (pose que já existe) ou, em mm e graus a partir do Parado:
    desce, recua, lado     quadril para baixo, para trás e para o lado esquerdo dele
    gira [quadril, coluna, peito]   giro de cada trecho em volta do eixo vertical, em graus (positivo = para a esquerda dele)
    bacia, coluna, peito, pescoco   giro de cada trecho para a frente (cada um soma com o de baixo)
    cabeca                 inclinação final da cabeça (0 = a do Parado; positivo olha para baixo)
    joelhos [E, D]         para fora, a partir de reto para a frente; ou "pes": a coxa aponta para onde o pé aponta
    pes {"abre": %, "vira": [E, D]}   afasta os tornozelos (metade para cada lado) e vira as pontas para fora, em graus, com a sola no chão
    pes {"sobe": [E, D], "frente": [E, D], "ponta": [E, D]}   tira o pé do chão (mm para cima e para a frente) e aponta a ponta para baixo (graus)
    tomba [bacia, coluna, peito, cabeça]   inclina para o lado, em graus (positivo = para a esquerda dele); vira   gira a cabeça para a esquerda dele
    boca                   abre a boca, em graus (o Comemorar usa 45); palpebras [E, D]   fecha os olhos (0 = abertos, 1 = fechados)
    ombros/bracos/antebracos/maos {"E": [frente, fora, torce], "D": [...]}   giro no espaço, com o braço pendurado como no Parado; frente = mão vai para a frente
    punhos {"E": [x, y, z], "D": [...]}   em vez dos giros do braço: leva o punho até esse ponto, em mm; dedos e palmas {"E": [fora, frente, cima], ...} dizem para onde os dedos apontam e a palma olha
    do_ombro {"E": [fora, frente, cima], "D": [...]}   o mesmo que punhos, mas em mm a partir do ombro
    cotovelos {"E": graus, "D": graus}   para onde o cotovelo aponta, visto de cima (0 = para fora, 90 = para trás; sem isto, 37)
    curva {"E": [base, ponta, polegar], "D": [...]}   dobra dos dedos, em graus, somada à do Parado
    cauda [base, resto]    graus para cima na base (6 ossos) e no resto
  Grava <pasta>/medidas.json, <pasta>/malhas.npz (o corpo de cada pose, para medir.py) e <pasta>/ossos.json (posição e giro locais dos ossos que saem do Parado, prontos para virar chave)."""
import bpy, sys, os, json, math; import numpy as np; from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--') + 1:]; CFG, PESO, P = A[:3]; op = dict(x.split('=') for x in A[3:]); os.makedirs(P, exist_ok=True); rig = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; sc = bpy.context.scene; PB = rig.pose.bones; RB = rig.data.bones; NV = len(ob.data.vertices); Z = np.load(PESO)
C = json.load(open(CFG)); C = {k: v for k, v in C.items() if k in op['so'].split('+')} if 'so' in op else C; X = Vector((1, 0, 0)); up = lambda: bpy.context.view_layer.update(); rad = math.radians


def acao(n, q):
    rig.animation_data.action = None
    for b in PB: b.matrix_basis = Matrix()
    a = bpy.data.actions[n]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; sc.frame_set(int(q)); up()


def malha(): e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); c = np.empty(NV * 3); m.vertices.foreach_get('co', c); e.to_mesh_clear(); return c.reshape(-1, 3)


acao('Parado', 0); BASE = {b.name: b.matrix_basis.copy() for b in PB}; M0 = {b.name: b.matrix.copy() for b in PB}; V0 = malha(); E = np.array([e.vertices[:] for e in ob.data.edges]); REP = np.array([v.co[:] for v in ob.data.vertices]); L0 = np.linalg.norm(REP[E[:, 0]] - REP[E[:, 1]], axis=1)
delta = lambda n: (PB[n].matrix.to_3x3() @ M0[n].to_3x3().inverted()); arfagem = lambda n: math.degrees(math.atan2(delta(n)[2][1], delta(n)[2][2]))   # giro em x (positivo = para a frente)
def local(n, g): PB[n].matrix_basis = BASE[n] @ Matrix.Rotation(rad(g), 3, RB[n].matrix_local.to_3x3().inverted() @ X).to_4x4()
def mundo(n, R): h = PB[n].matrix.translation.copy(); PB[n].matrix = Matrix.Translation(h) @ R.to_4x4() @ Matrix.Translation(-h) @ PB[n].matrix; up()



azim = lambda v, s: math.degrees(math.atan2(s * v.x, -v.y)); ponta = lambda l: PB[f'pe_ik.{l}'].tail - PB[f'pe_ik.{l}'].head   # para fora, a partir de reto para a frente
def joelho_no_pe(l, s, corr):   # direção do joelho em que a coxa, vista de cima, aponta para onde o pé aponta
    h, t = PB[f'thigh.{l}'].head, PB[f'pe_ik.{l}'].head; a, b = RB[f'thigh.{l}'].length, RB[f'shin.{l}'].length; u = h - t; n = min(u.length, .999 * (a + b)); u.normalize(); x = (b * b - a * a + n * n) / (2 * n); r = math.sqrt(max(b * b - x * x, 0)); e = (Vector((0, -1, 0)) - u * -u.y).normalized(); f = u.cross(e); alvo = azim(ponta(l), s) - corr
    return min((e * math.cos(w) + f * math.sin(w) for w in (rad(i / 4) for i in range(-360, 361))), key=lambda d: abs((azim(t + u * x + d * r - h, s) - alvo + 180) % 360 - 180))


def casco(P):   # contorno do apoio visto de cima, como retas (normal para fora, distância)
    P = sorted(set(map(tuple, P))); q = []
    for pts in (P, P[::-1]):
        k = []
        for c in pts:
            while len(k) > 1 and (k[-1][0] - k[-2][0]) * (c[1] - k[-2][1]) - (k[-1][1] - k[-2][1]) * (c[0] - k[-2][0]) <= 0: k.pop()
            k.append(c)
        q += k[:-1]
    q = np.array(q); d = np.roll(q, -1, 0) - q; n = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; return q, np.c_[n, -(n * q).sum(1)]


def mao_ate(l, s, alvo, dedos=None, palma=None, cotovelo=None):   # punho no alvo, com o cotovelo para fora e para trás; depois aponta os dedos e vira a palma, com parte do giro no antebraço
    A, B, H = (PB[f'{n}.{l}'] for n in ('upper_arm', 'forearm', 'hand')); a, b = RB[A.name].length, RB[B.name].length; S = A.head.copy(); d = alvo - S; n = min(d.length, .995 * (a + b)); u = d.normalized(); x = (a * a - b * b + n * n) / (2 * n); r = math.sqrt(max(a * a - x * x, 0)); c = Vector((s * .8, .6, 0)) if cotovelo is None else Vector((s * math.cos(rad(cotovelo)), math.sin(rad(cotovelo)), 0)); c -= u * c.dot(u); cot = S + u * x + c.normalized() * r
    for o, para in ((A.name, cot), (B.name, S + u * n)): mundo(o, PB[o].vector.rotation_difference(para - PB[o].head).to_matrix())
    if not dedos: return
    q3 = lambda f, p: (lambda f, p: Matrix((f, p, f.cross(p))).transposed())(f.normalized(), (p - f.normalized() * p.dot(f.normalized())).normalized()); D = [(PB[f'dedo{i}_1.{l}'], PB[f'dedo{i}_2.{l}']) for i in (1, 2, 3)]; hoje = lambda: q3(sum((i.head for i, _ in D), Vector()) / 3 - H.head, sum((k.tail - i.head for i, k in D), Vector())); falta = lambda: q3(dedos, palma) @ hoje().inverted()
    q = falta().to_quaternion(); e = B.vector.normalized(); g = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(e), q.w); g = (g + math.pi) % (2 * math.pi) - math.pi; mundo(B.name, Matrix.Rotation(.6 * g, 3, e)); mundo(H.name, falta())


def curvar(l, base, ponta, pol):
    for n, a in [(f'dedo{i}_{j}.{l}', (base, ponta)[j - 1]) for i in (1, 2, 3) for j in (1, 2)] + [(f'polegar_{j}.{l}', pol) for j in (1, 2)]: PB[n].matrix_basis = BASE[n] @ Matrix.Rotation(rad(a), 4, 'X')
    up()


FECHA = {l: dict(zip([f'palpebra_sup_{i}.{l}' for i in range(4)] + [f'palpebra_inf.{l}'], a)) for l, a in (('L', (72, 68, 43.7, 21.3, -16.3)), ('R', (79.1, 75.1, 48.1, 23, -17.6)))}   # olho fechado, em graus, igual à ação Piscar


def montar(p):
    if 'acao' in p: return acao(*p['acao'].split(':'))
    acao('Parado', 0); rig.animation_data.action = None
    for b in PB: b.matrix_basis = BASE[b.name].copy()
    up(); g = lambda k, d=0: p.get(k, d); pe = g('pes', {}); ab = pe.get('abre', 0) / 200 * (M0['pe_ik.L'].translation - M0['pe_ik.R'].translation).x; m = M0['hips']
    for l, k, s in (('L', 0, 1), ('R', 1, -1)): q = M0[f'pe_ik.{l}']; z = lambda n: pe.get(n, [0, 0])[k]; PB[f'pe_ik.{l}'].matrix = Matrix.Translation(q.translation + Vector((s * ab, -z('frente') / 1000, z('sobe') / 1000))) @ (Matrix.Rotation(rad(s * z('vira')), 3, 'Z') @ Matrix.Rotation(rad(z('ponta')), 3, 'X') @ q.to_3x3()).to_4x4()
    PB['hips'].matrix = Matrix.Translation(m.translation + Vector((g('lado') / 1000, g('recua') / 1000, -g('desce') / 1000))) @ Matrix.Rotation(rad(g('gira', [0, 0, 0])[0]), 4, 'Z') @ Matrix.Rotation(rad(g('bacia')), 4, 'X') @ m.to_3x3().to_4x4()
    for n, k in (('spine', 'coluna'), ('chest', 'peito'), ('neck', 'pescoco')): local(n, g(k))
    up()
    for n, a in zip(('spine', 'chest'), g('gira', [0, 0, 0])[1:]): mundo(n, Matrix.Rotation(rad(a), 3, 'Z')) if a else None
    tb = g('tomba', [0, 0, 0, 0])
    if tb[0]: mundo('hips', Matrix.Rotation(rad(tb[0]), 3, 'Y'))
    for n, a in zip(('spine', 'chest'), tb[1:3]): mundo(n, Matrix.Rotation(rad(a), 3, 'Y')) if a else None
    o, corr = g('joelhos', [0, 0]), {'L': 0, 'R': 0}
    for _ in range(4 if o == 'pes' else 1):   # joelho: alvo do IK a 45 cm do meio da perna, na direção pedida; com "pes", corrige até a coxa apontar para onde o pé aponta
        for l, k, s in (('L', 'E', 1), ('R', 'D', -1)):
            q = PB[f'joelho.{l}']; h = PB[f'thigh.{l}'].head; t = PB[f'pe_ik.{l}'].head; me = (h + t) / 2; d = joelho_no_pe(l, s, corr[l]) if o == 'pes' else Vector((s * math.sin(rad(o['ED'.index(k)])), -math.cos(rad(o['ED'.index(k)])), 0)); q.matrix = Matrix.Translation(me + d * .45) @ q.matrix.to_3x3().to_4x4()
        up()
        for l, s in (('L', 1), ('R', -1)): corr[l] = max(-40, min(40, corr[l] + azim(PB[f'thigh.{l}'].vector, s) - azim(ponta(l), s)))
    up(); tronco = arfagem('chest')
    for grupo, osso in (('ombros', 'shoulder'), ('bracos', 'upper_arm'), ('antebracos', 'forearm'), ('maos', 'hand')):
        for l, k, s in (('L', 'E', 1), ('R', 'D', -1)):
            f, fo, to = (g(grupo, {}).get(k) or [0, 0, 0]); n = f'{osso}.{l}'; f = f + (tronco if osso == 'upper_arm' else 0)
            R = Matrix.Rotation(rad(-f), 3, 'X') @ Matrix.Rotation(rad(-fo * s), 3, 'Y')
            if f or fo: mundo(n, R)
            if to: PB[n].matrix_basis = PB[n].matrix_basis @ Matrix.Rotation(rad(to * s), 4, 'Y'); up()
    for l, k, s in (('L', 'E', 1), ('R', 'D', -1)):
        v = lambda q: Vector((s * q[0], -q[1], q[2]))
        if g('punhos') or g('do_ombro'): mao_ate(l, s, PB[f'upper_arm.{l}'].head + v(g('do_ombro')[k]) / 1000 if g('do_ombro') else Vector(g('punhos')[k]) / 1000, *(v(g(n)[k]) if (g(n) or {}).get(k) else None for n in ('dedos', 'palmas')), (g('cotovelos') or {}).get(k))
    for l, k in (('L', 'E'), ('R', 'D')):
        if g('curva'): curvar(l, *g('curva')[k])
    b, r = g('cauda', [0, 0])
    for i in range(1, 27): PB[f'tail_{i:02d}'].matrix_basis = BASE[f'tail_{i:02d}'] @ Matrix.Rotation(rad((b / 6 if i <= 6 else r / 20)), 3, RB[f'tail_{i:02d}'].matrix_local.to_3x3().inverted() @ X).to_4x4()
    if g('boca'): PB['jaw'].matrix_basis = BASE['jaw'] @ Matrix.Rotation(rad(-g('boca')), 4, 'X')
    for l, f in zip('LR', g('palpebras', [0, 0])):
        for n, a in FECHA[l].items(): PB[n].matrix_basis = BASE[n] @ Matrix.Rotation(rad(a * f), 4, 'Y')
    if tb[3] or g('vira'): up(); mundo('MCH_cabeca_mundo', Matrix.Rotation(rad(tb[3] / .8), 3, 'Y') @ Matrix.Rotation(rad(g('vira') / .8), 3, 'Z'))
    for _ in range(4): up(); PB['MCH_cabeca_mundo'].matrix_basis = PB['MCH_cabeca_mundo'].matrix_basis @ Matrix.Rotation(rad((g('cabeca') - arfagem('head')) / .8), 3, RB['MCH_cabeca_mundo'].matrix_local.to_3x3().inverted() @ X).to_4x4()
    up()


def medir(V):
    M = np.array([np.array(PB[n].matrix @ RB[n].matrix_local.inverted()) for n in map(str, Z['ossos'])]); r = lambda x, d=1: round(float(x), d); SO = Z['pes'][REP[Z['pes']][:, 2] < .015]; cont, H = casco(V[SO][:, :2]); cp = [np.einsum('bkl,bl->k', M[:, :3], a) for a in Z['A']]; folga = [-1000 * float((H[:, :2] @ c[:2] + H[:, 2]).max()) for c in cp]
    li = lambda a, b: math.degrees(math.atan2(-(b - a).y, (b - a).z)); h, n = PB['hips'].head, PB['neck'].head; T = {'coluna': arfagem('spine'), 'bacia': arfagem('hips'), 'peito': arfagem('chest'), 'pescoco': arfagem('neck'), 'cabeca': arfagem('head')}
    L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) / np.maximum(L0, 1e-9); L[L0 < .005] = 1; perna = {}
    for l, k in (('L', 'E'), ('R', 'D')): c, s = PB[f'thigh.{l}'], PB[f'shin.{l}']; perna[k] = {'joelho': r(math.degrees(c.vector.angle(s.vector)), 0), 'coxa_da_vertical': r(math.degrees(c.vector.angle(Vector((0, 0, -1)))), 0), 'canela_da_vertical': r(math.degrees(s.vector.angle(Vector((0, 0, -1)))), 0), 'canela_para_o_lado': r(math.degrees(math.atan2((1 if l == 'L' else -1) * s.vector.x, -s.vector.z))), 'pe_para_fora': r(azim(ponta(l), 1 if l == 'L' else -1)), 'coxa_para_fora': r(azim(c.vector, 1 if l == 'L' else -1)), 'joelho_avanca_mm': r(-1000 * (s.head.y - M0[f'shin.{l}'].translation.y), 0), 'pe_longe_do_alvo_mm': r(1000 * (PB[f'foot.{l}'].head - PB[f'pe_ik.{l}'].head).length)}
    cc = V[Z['cabeca']].mean(0); cab = cc - V0[Z['cabeca']].mean(0); return {'cabeca_centro_mm': [r(1000 * x, 0) for x in cc], 'quadril_desce_mm': r(-1000 * (h - M0['hips'].translation).z, 0), 'quadril_recua_mm': r(1000 * (h - M0['hips'].translation).y, 0), 'cabeca_avanca_mm': r(-1000 * cab[1], 0), 'cabeca_desce_mm': r(-1000 * cab[2], 0), 'topo_mm': r(1000 * V[:, 2].max(), 0), 'tronco_inclina_graus': r(li(h, n) - li(M0['hips'].translation, M0['neck'].translation)), 'giro_por_trecho_graus': {k: r(v) for k, v in T.items()}, 'peso_folga_mm': dict(zip(['cabeça igual ao corpo', 'cabeça 2x mais leve', 'cabeça 5x mais leve'], [r(f, 0) for f in folga])), 'centro_do_peso': [r(1000 * x, 0) for x in cp[0]], 'pernas': perna,
        'pes_saem_do_lugar_mm': r(1000 * np.linalg.norm(V[Z['pes']] - V0[Z['pes']], axis=1).max()), 'sola_sai_do_lugar_mm': r(1000 * np.linalg.norm((V - V0)[Z['pes']][V0[Z['pes']][:, 2] < .015], axis=1).max()), 'sola_sai_do_chao_mm': r(1000 * np.abs(V[SO][:, 2] - V0[SO][:, 2]).max()), 'entre_tornozelos_mm': r(1000 * (PB['foot.L'].head - PB['foot.R'].head).x, 0), 'entre_joelhos_mm': r(1000 * (PB['shin.L'].head - PB['shin.R'].head).x, 0), 'joelhos_altura_mm': [r(1000 * PB[f'shin.{l}'].head.z, 0) for l in 'LR'], 'apoio_contorno_mm': [[r(1000 * a, 0), r(1000 * b, 0)] for a, b in cont], 'ponto_mais_baixo_mm': r(1000 * V[:, 2].min()), 'cauda_mais_baixa_mm': r(1000 * V[Z['cauda'], 2].min()), 'arestas_acima_de_2x': int((L > 2).sum()), 'pior_esticada': r(L.max(), 2), 'arestas_abaixo_de_0,4x': int((L < .4).sum())}


if 'fotos' in op:
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(op.get('amostras', 16)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; w, h = map(int, op.get('px', '480x560').split('x')); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.render.use_persistent_data = True; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes.get('Background') or wd.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.80, .85, .92, 1); bg.inputs[1].default_value = 1.0
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = float(op.get('escala', 2.3)); lz = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); lz.data.energy = 2.2; lz.data.angle = rad(25); sc.collection.objects.link(lz)
    VIS = {'perfil': (-1, 0, 0), 'frente': (0, -1, 0), 'tresq': (-.62, -.78, .10), 'tras': (0, 1, 0), 'perfilE': (1, 0, 0), 'tresqE': (.62, -.78, .10), 'topo': (0, 0, 1), 'toposem': (0, 0, 1)}   # topo: de cima, com a frente dele embaixo e os lados iguais aos da frente; toposem: o mesmo, cortado na cintura para ver as pernas
    CB = {'chest'} | {b.name for b in PB['chest'].children_recursive}; gi = {x.index for x in ob.vertex_groups if x.name in CB}; vg = ob.vertex_groups.new(name='_de_cima'); vg.add([v.index for v in ob.data.vertices if sum(x.weight for x in v.groups if x.group in gi) > .5], 1, 'REPLACE'); MK = ob.modifiers.new('_so_as_pernas', 'MASK'); MK.vertex_group = vg.name; MK.invert_vertex_group = True; MK.show_viewport = MK.show_render = False
    if 'jogo' in op: sys.path.insert(0, 'src/agachar/animar'); from luz import fabrica; jogo = fabrica(ob, rig)
    if 'malha' in op: SIM = np.load(op['malha']); me = ob.data.copy(); o2 = bpy.data.objects.new('_simulado', me); o2.shape_key_clear(); sc.collection.objects.link(o2); o2.matrix_world = ob.matrix_world; ob.hide_render = True   # fotografa outro corpo na mesma pose (simulação), sem mexer no Kumo
R, MA, OS = {}, {}, {}
for nome, p in C.items():
    montar(p); V = malha(); R[nome] = medir(V); MA[nome] = V.astype(np.float32); OS[nome] = {b.name: [[round(x, 7) for x in b.matrix_basis.to_translation()], [round(x, 7) for x in b.matrix_basis.to_quaternion()]] for b in PB if max(abs(x) for l in b.matrix_basis - BASE[b.name] for x in l) > 1e-6}; m = R[nome]; k = m['pernas']; print(f"{nome:22s} desce {m['quadril_desce_mm']:4.0f} recua {m['quadril_recua_mm']:4.0f} | tronco {m['tronco_inclina_graus']:5.1f} cabeça avança {m['cabeca_avanca_mm']:4.0f} desce {m['cabeca_desce_mm']:4.0f} inclina {m['giro_por_trecho_graus']['cabeca']:5.1f} | peso {list(m['peso_folga_mm'].values())} | joelho {k['E']['joelho']:.0f}/{k['D']['joelho']:.0f} coxa {k['E']['coxa_da_vertical']:.0f}/{k['D']['coxa_da_vertical']:.0f} canela {k['E']['canela_da_vertical']:.0f}/{k['D']['canela_da_vertical']:.0f} | sola {m['sola_sai_do_lugar_mm']} chão {m['ponto_mais_baixo_mm']} cauda {m['cauda_mais_baixa_mm']} | >2x {m['arestas_acima_de_2x']} pior {m['pior_esticada']} <0,4x {m['arestas_abaixo_de_0,4x']}")
    if 'malha' in op: me.vertices.foreach_set('co', SIM[nome].astype(np.float32).ravel()); me.update()
    for l in 'LR': a, b, h = (PB[f'{n}.{l}'] for n in ('upper_arm', 'forearm', 'hand')); w = h.head - a.head; OS[nome].update({f'_punho.{l}': list(h.matrix_basis.to_quaternion()), f'_braco.{l}': {'cotovelo': round(math.degrees(a.vector.angle(b.vector))), 'teto': round(math.degrees(math.asin(w.normalized().z)))}}) if 'bracos' in op else None
    if 'jogo' in op and 'fotos' in op: jogo()
    for v in op.get('fotos', '').split('+') if 'fotos' in op else []:
        d = Vector(VIS[v]).normalized(); al = Vector((-.07, .06, float(op.get('alvo', 1.02)))); MK.show_render = v == 'toposem'; ob.update_tag(); up(); al = Vector((-.08, .22, 1.02)) if 'topo' in v else al; gc = Matrix.Identity(3) if 'topo' in v else d.to_track_quat('Z', 'Y').to_matrix(); cam.location = al + d * 6; cam.rotation_euler = gc.to_euler(); lz.rotation_euler = (gc @ Matrix.Rotation(rad(-38), 3, 'X') @ Matrix.Rotation(rad(-28), 3, 'Y')).to_euler(); sc.render.filepath = f'{P}/{nome}_{v}.png'; bpy.ops.render.render(write_still=True)
json.dump(R, open(f'{P}/medidas.json', 'w'), ensure_ascii=False, indent=1); json.dump(OS, open(f'{P}/ossos.json', 'w')); np.savez(f'{P}/malhas.npz', **MA); print('POSES_OK', len(R))
