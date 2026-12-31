"""Conferidor de animação do Kumo (feito para o V9-O; também lê o V9-R e o oficial). Só lê; não salva nada no .blend.

  blender -b V9-O/kumo_v9_O.blend --python src/conferir_animacao.py -- <relatorio.json> [Acao1,Acao2,...]

Sem lista de ações, confere todas as do corpo (deixa de fora Cauda_*, Boca_Abrir, Lingua_Lancar, Piscar e
Pose_Apresentacao). Regras e fontes: skill animacao-blender, estudos-animacao/02-TEMPO.md e 03-GESTOS.md.

Mede, quadro a quadro:
- braco_max_graus       quanto o braço sobe (0 = caído, 90 = na horizontal). Acima de ~120° some atrás da cabeça.
- mao_na_cabeca_mm      quanto a mão entra na malha da cabeça; mao_no_tronco_mm, no tronco.
- silhueta_frente/lado  % dos quadros com a mão do gesto fora do contorno do corpo, de frente e de lado.
- pes                   parado: quanto o pé escorrega; andar: quadros sem pé no chão (deve ser 0);
                        correr: quadros no ar (deve ter); ciclo no lugar: desvio da esteira.
- loop                  se o último quadro emenda no primeiro (pose) e se a emenda dá tranco maior que o resto do ciclo.
- olhos_antes           quantos quadros os olhos se mexem antes da cabeça (o atraso que melhor alinha as duas velocidades; regra: 2).
- piscadas              quadros fechando / fechado / abrindo (regra: 2 / 1 / 3).
- quinas                trocas bruscas de direção no caminho do quadril e da mão (arco quebrado).
- passa_do_ponto_mm     quanto a mão passa da pose final e volta (gestos que seguram uma pose).
- limites               ossos que a ação manda além do limite da junta (o limite corta o movimento).
- avisos                o que passa na tolerância e antes não aparecia: piscada fora do manual, piscada a 1 quadro da Piscar, mão que
                        encosta de leve. Não reprova a ação; o antebraço no corpo e as trocas ficam em src/trocas/ (src/conferir_tudo.py roda tudo).
- gemeos_pct            % dos quadros com os dois braços erguidos em espelho (pose dura).
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index('--') + 1:]
REL = A[0]
sc = bpy.context.scene
rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; me = bpy.data.objects['Kumo']
FORA = ('Cauda_', 'Boca_Abrir', 'Lingua_Lancar', 'Piscar', 'Pose_Apresentacao')
ACOES = A[1].split(',') if len(A) > 1 else [a.name for a in bpy.data.actions if not a.name.startswith(FORA)]
ANDAR = ('Caminhar', 'KQ_Andar', 'UAL_Andar', 'Andar', 'O_Andar')
CORRER = ('Correr', 'KQ_Trotar', 'UAL_Correr', 'O_Correr')
LIM = [p for p in pb if any(c.type == 'LIMIT_ROTATION' for c in p.constraints)]

# ---------------------------------------------------------------- regiões da malha pelo osso de maior peso
nomes = {g.index: g.name for g in me.vertex_groups}
def regiao(osso):
    if osso.startswith(('hand.', 'metacarpo.', 'dedo', 'polegar')): return 'mao' + osso[-2:]
    if osso.startswith(('upper_arm.', 'forearm.')): return 'braco'
    if osso.startswith(('head', 'jaw', 'olho', 'corr_borda', 'lingua', 'labio', 'palpebra')): return 'cabeca'
    if osso.startswith(('hips', 'spine', 'chest', 'neck', 'corr_', 'shoulder')): return 'tronco'
    if osso.startswith('tail'): return 'cauda'
    return 'perna'
REG = []
for v in me.data.vertices:
    gs = [(g.weight, nomes[g.group]) for g in v.groups if g.weight > 0]
    REG.append(regiao(max(gs)[1]) if gs else 'tronco')
REG = np.array(REG)
POLY = [tuple(p.vertices) for p in me.data.polygons]
MAO = {s: np.where(REG == 'mao.' + s)[0] for s in 'LR'}
CORPO = np.where(~np.isin(REG, ('braco', 'mao.L', 'mao.R')))[0]

def coords():
    dg = bpy.context.evaluated_depsgraph_get(); ev = me.evaluated_get(dg); m = ev.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); ev.to_mesh_clear()
    c = c.reshape(-1, 3); W = np.array(me.matrix_world)
    return c @ W[:3, :3].T + W[:3, 3]

def usar(ac):
    rig.animation_data_create(); rig.animation_data.action = ac
    if ac.slots: rig.animation_data.action_slot = ac.slots[0]

rig.animation_data_create(); rig.animation_data.action = None; sc.frame_set(0)
C0 = coords(); H = float(C0[:, 2].max() - C0[:, 2].min()); CEL = H / 150
def W(n): return rig.matrix_world @ pb[n].matrix
Z0 = {s: W('foot.' + s).translation.z for s in 'LR'}
# pálpebra: giro das palpebra_sup_* em relação à cabeça (elas giram no próprio eixo), normalizado pela piscada toda fechada
SUP = [p.name for p in pb if p.name.startswith('palpebra_sup')]
def _q(n): return (W('head').to_3x3().inverted() @ W(n).to_3x3()).to_quaternion()
P0 = {n: _q(n) for n in SUP}
def palp(): return sum(math.degrees(_q(n).rotation_difference(P0[n]).angle) for n in SUP) / len(SUP)
PISC = 1e-6
if 'Piscar' in bpy.data.actions:
    usar(bpy.data.actions['Piscar'])
    for f in range(1, 8): sc.frame_set(f); PISC = max(PISC, palp())
    REF_P = []
    for f in range(1, 8): sc.frame_set(f); REF_P.append(palp() / PISC)
    rig.animation_data.action = None

def piscadas(p):
    """piscada = trecho fechado (>= 90%); devolve [quadros fechando, fechado, abrindo] contados até o mínimo vizinho."""
    out, i = [], 0
    while i < len(p):
        if p[i] >= 0.9:
            j = i
            while j < len(p) and p[j] >= 0.9: j += 1
            a = i
            while a > 0 and p[a - 1] < p[a] - 0.02: a -= 1
            b = j - 1
            while b + 1 < len(p) and p[b + 1] < p[b] - 0.02: b += 1
            out.append([i - a - 1, j - i, b - j + 1]); i = j
        else: i += 1
    return out
PISCA_MANUAL = [2, 1, 3]   # estudos-animacao/MANUAL-KUMO.md
PISCA_REF = piscadas(REF_P)[0] if 'Piscar' in bpy.data.actions else PISCA_MANUAL

# para cada mão: as faces do corpo sem essa mão e sem os braços, e quais encostam numa borda (buraco do recorte)
def _sub(s_):
    from collections import Counter
    fs = [k for k, p in enumerate(POLY) if not all(REG[i] in ('mao.' + s_, 'braco') for i in p)]
    ar = Counter(tuple(sorted((POLY[k][j], POLY[k][(j + 1) % len(POLY[k])]))) for k in fs for j in range(len(POLY[k])))
    bv = {v for e, n in ar.items() if n == 1 for v in e}
    return fs, [any(v in bv for v in POLY[k]) for k in fs], [max(('cabeca', 'tronco'), key=lambda r: sum(REG[i] == r for i in POLY[k])) if any(REG[i] in ('cabeca', 'tronco') for i in POLY[k]) else None for k in fs]
SUB = {s_: _sub(s_) for s_ in 'LR'}

def dentro(c, s_):
    """vértices da mão s_ dentro da cabeça ou do tronco: a face mais perto (do corpo sem essa mão e sem os braços)
    é da cabeça ou do tronco, não encosta em buraco do recorte, e o vértice fica atrás dela.
    Um vértice solto numa quina engana: vale a partir de 3 vértices (o 3º mais fundo)."""
    fs, borda, reg = SUB[s_]
    t = BVHTree.FromPolygons([Vector(v) for v in c], [POLY[k] for k in fs])
    fundo = {'cabeca': [], 'tronco': []}
    for i in MAO[s_]:
        p = Vector(c[i]); h = t.find_nearest(p, 0.1 * H)
        if h[0] is None or borda[h[2]] or reg[h[2]] is None: continue
        dd = (p - h[0]).dot(h[1])
        if dd < 0: fundo[reg[h[2]]].append(-dd)
    return {k: (sorted(v)[-3] if len(v) >= 3 else 0.0) for k, v in fundo.items()}

def silhueta(c, s, eixos):
    corpo = set(map(tuple, np.floor(c[CORPO][:, eixos] / CEL).astype(int)))
    dil = {(a + i, b + j) for a, b in corpo for i in (-1, 0, 1) for j in (-1, 0, 1)}
    m = np.floor(c[MAO[s]][:, eixos] / CEL).astype(int)
    return np.mean([tuple(p) not in dil for p in m]) if len(m) else 1.0

def ang(a, b): return math.degrees(a.angle(b)) if a.length > 1e-9 and b.length > 1e-9 else 0.0
def elev(s):
    m = W('upper_arm.' + s); return ang((m.to_3x3() @ Vector((0, 1, 0))), Vector((0, 0, -1)))
EL0 = {s: elev(s) for s in 'LR'}   # braço em repouso
def olho_rel():
    return (W('head').to_3x3().inverted() @ W('olho.L').to_3x3()).to_quaternion()
def quinas(pts):
    v = [pts[i + 1] - pts[i] for i in range(len(pts) - 1)]; vmax = max((x.length for x in v), default=0)
    return sum(1 for i in range(1, len(v)) if min(v[i].length, v[i - 1].length) > 0.3 * vmax and ang(v[i], v[i - 1]) > 75)

REP = {'altura_m': round(H, 3), 'piscar_referencia': PISCA_REF, 'piscar_manual': PISCA_MANUAL, 'acoes': {}}
for nome in ACOES:
    ac = bpy.data.actions.get(nome)
    if not ac: REP['acoes'][nome] = 'não existe'; continue
    usar(ac); f0, f1 = int(ac.frame_range[0]), int(ac.frame_range[1])
    loop = bool(ac.get('loop')) or any(m.type == 'CYCLES' for l in ac.layers for st in l.strips
                                       for cb in st.channelbags for fc in cb.fcurves for m in fc.modifiers)
    Q = range(f0, f1 + 1); d = {k: [] for k in ('el', 'cab', 'tro', 'sf', 'sl', 'pe', 'hip', 'mao', 'cabq', 'olho', 'palp', 'gem')}
    for f in Q:
        sc.frame_set(f); c = coords()
        d['el'].append({s: elev(s) for s in 'LR'})
        d['pe'].append({s: W('foot.' + s).translation.copy() for s in 'LR'})
        d['hip'].append(W('hips').translation.copy())
        d['mao'].append({s: Vector(c[MAO[s]].mean(0)) for s in 'LR'})
        d['cabq'].append(W('head').to_quaternion()); d['olho'].append(olho_rel()); d['palp'].append(palp() / PISC)
        dd = {s: dentro(c, s) for s in 'LR'}
        d['cab'].append({s: dd[s]['cabeca'] for s in 'LR'}); d['tro'].append({s: dd[s]['tronco'] for s in 'LR'})
        d['sf'].append({s: silhueta(c, s, [0, 2]) for s in 'LR'}); d['sl'].append({s: silhueta(c, s, [1, 2]) for s in 'LR'})
        if loop: d.setdefault('ossos', []).append({p.name: W(p.name) for p in pb if not p.name.startswith('root')})
    # mão do gesto = a que mais anda
    ativa = max('LR', key=lambda s: sum((d['mao'][i + 1][s] - d['mao'][i][s]).length for i in range(len(Q) - 1)))
    r = {'quadros': len(Q), 'loop': loop, 'mao_do_gesto': ativa,
         'braco_max_graus': {s: round(max(e[s] for e in d['el']), 1) for s in 'LR'},
         'mao_na_cabeca_mm': round(1000 * max(max(x.values()) for x in d['cab']), 1),
         'mao_no_tronco_mm': round(1000 * max(max(x.values()) for x in d['tro']), 1),
         'quadro_pior_cabeca': f0 + max(range(len(Q)), key=lambda i: max(d['cab'][i].values())),
         'quadro_pior_tronco': f0 + max(range(len(Q)), key=lambda i: max(d['tro'][i].values()))}
    erg = [i for i, e in enumerate(d['el']) if e[ativa] > EL0[ativa] + 25]
    if erg:
        r['silhueta_frente_pct'] = round(100 * np.mean([d['sf'][i][ativa] > 0.5 for i in erg]))
        r['silhueta_lado_pct'] = round(100 * np.mean([d['sl'][i][ativa] > 0.5 for i in erg]))
    # pés
    zc = {s: min(p[s].z for p in d['pe']) + 0.005 * H for s in 'LR'}   # chão = o ponto mais baixo de cada pé + 0,5% da altura
    ch = [{s: p[s].z <= zc[s] for s in 'LR'} for p in d['pe']]
    if nome in ANDAR or nome in CORRER:
        r['quadros_no_ar'] = sum(1 for x in ch if not (x['L'] or x['R']))
        vel = [];
        for s in 'LR':
            for i in range(len(Q) - 1):
                if ch[i][s] and ch[i + 1][s]: vel.append(d['pe'][i + 1][s] - d['pe'][i][s])
        if vel:
            med = sum(vel, Vector()) / len(vel)
            r['esteira_mm_por_quadro'] = round(1000 * med.length, 1)
            r['desvio_da_esteira_mm'] = round(1000 * max((v - med).length for v in vel), 1)
    else:
        no_chao = [(p[s] - d['pe'][0][s]).length for i, p in enumerate(d['pe']) for s in 'LR' if ch[i][s] and ch[0][s]]
        r['pe_escorrega_mm'] = round(1000 * max(no_chao, default=0), 1)
    # loop
    if loop:
        O = d['ossos']; B0, Bn = O[0], O[-1]
        r['loop_pose_graus'] = round(max(ang(B0[n].to_quaternion() @ Vector((0, 1, 0)), Bn[n].to_quaternion() @ Vector((0, 1, 0))) for n in B0), 2)
        r['loop_pose_mm'] = round(1000 * max((B0[n].translation - Bn[n].translation).length for n in B0), 1)
        # tranco na emenda: a 2ª diferença no quadro da emenda comparada com a maior do resto do ciclo
        P = [{n: m.translation for n, m in o.items()} for o in O[:-1]]; N = len(P)
        def d2(i, n): return (P[(i + 1) % N][n] - 2 * P[i][n] + P[(i - 1) % N][n]).length
        emenda = max(d2(0, n) for n in B0); resto = max(d2(i, n) for i in range(1, N) for n in B0)
        r['loop_tranco_mm'] = round(1000 * emenda, 1); r['loop_tranco_resto_mm'] = round(1000 * resto, 1)
    # olhos antes da cabeça
    cab = [math.degrees(q.rotation_difference(d['cabq'][0]).angle) for q in d['cabq']]
    olh = [math.degrees(q.rotation_difference(d['olho'][0]).angle) for q in d['olho']]
    if max(olh) - min(olh) < 1: r['olhos_antes'] = 'olhos não se mexem sozinhos'
    elif max(cab) - min(cab) < 2: r['olhos_antes'] = 'cabeça quase parada'
    else:   # atraso que melhor alinha a velocidade dos olhos com a da cabeça (+ = olhos antes)
        ve = np.abs(np.diff(olh)); vc = np.abs(np.diff(cab))
        def corr(l): a_, b_ = (ve[:len(ve) - l], vc[l:]) if l >= 0 else (ve[-l:], vc[:len(vc) + l]); return float(np.dot(a_, b_)) / max(1, len(a_))
        r['olhos_antes'] = max(range(-6, 7), key=corr)
    # piscadas
    pis = piscadas(d['palp'])
    r['piscadas'] = pis
    r['quinas'] = {'quadril': quinas(d['hip']), 'mao': quinas([m[ativa] for m in d['mao']])}
    if not loop and len(Q) > 6:
        ps, pe_ = d['mao'][0][ativa], d['mao'][-1][ativa]; di = pe_ - ps
        if di.length > 0.05 * H:
            di.normalize(); r['passa_do_ponto_mm'] = round(1000 * max(0, max((m[ativa] - pe_).dot(di) for m in d['mao'])), 1)
    gem = [i for i, e in enumerate(d['el']) if e['L'] > EL0['L'] + 25 and e['R'] > EL0['R'] + 25]
    r['gemeos_pct'] = round(100 * len([i for i in gem if abs(d['el'][i]['L'] - d['el'][i]['R']) < 8]) / len(Q))
    # limites: mesma ação com os Limites desligados
    rel = lambda p: (p.parent.matrix.inverted() @ p.matrix) if p.parent else p.matrix
    com = {}
    for f in Q:
        sc.frame_set(f); com[f] = {p.name: rel(p).to_quaternion() for p in LIM}
    for p in LIM:
        for c in p.constraints:
            if c.type == 'LIMIT_ROTATION': c.mute = True
    corte = {}
    for f in Q:
        sc.frame_set(f)
        for p in LIM:
            g = math.degrees(com[f][p.name].rotation_difference(rel(p).to_quaternion()).angle); g = min(g, 360 - g)
            if g > 2: corte[p.name] = round(max(corte.get(p.name, 0), g), 1)
    for p in LIM:
        for c in p.constraints:
            if c.type == 'LIMIT_ROTATION': c.mute = False
    r['limites_corte_graus'] = corte
    # veredito
    al = []
    if max(r['braco_max_graus'].values()) > 120: al.append('braço acima de 120°')
    if r['mao_na_cabeca_mm'] > 5: al.append('mão entra na cabeça')
    if r['mao_no_tronco_mm'] > 10: al.append('mão entra no tronco')
    if r.get('silhueta_frente_pct', 100) < 70: al.append('mão some na silhueta de frente')
    if loop and (r['loop_pose_graus'] > 0.5 or r['loop_pose_mm'] > 3 or r['loop_tranco_mm'] > 1.2 * r['loop_tranco_resto_mm'] + 1): al.append('loop não emenda')
    if nome in ANDAR and r.get('quadros_no_ar', 0): al.append('andar com quadros no ar')
    if nome in CORRER and not r.get('quadros_no_ar'): al.append('corrida sem quadro no ar')
    if r.get('pe_escorrega_mm', 0) > 10: al.append('pé escorrega')
    if r.get('desvio_da_esteira_mm', 0) > 15: al.append('pé escorrega na esteira')
    if isinstance(r['olhos_antes'], int) and not 1 <= r['olhos_antes'] <= 3: al.append('olhos fora do tempo da cabeça')
    if any(any(abs(x - y) > 1 for x, y in zip(p_, PISCA_REF)) for p_ in pis): al.append('piscada diferente da Piscar')
    if r['quinas']['quadril'] or r['quinas']['mao']: al.append('arco quebrado')
    if corte and max(corte.values()) > 5: al.append('limite de junta cortando')
    if r['gemeos_pct'] > 30: al.append('braços em espelho')
    r['alertas'] = al
    av = []
    if any(p_ != PISCA_MANUAL for p_ in pis): av.append('piscada fora do manual (2/1/3)')
    if any(0 < max(abs(x - y) for x, y in zip(p_, PISCA_REF)) <= 1 for p_ in pis): av.append('piscada a 1 quadro da Piscar')
    if 0 < r['mao_na_cabeca_mm'] <= 5: av.append('mão encosta na cabeça')
    if 0 < r['mao_no_tronco_mm'] <= 10: av.append('mão encosta no tronco')
    r['avisos'] = av
    REP['acoes'][nome] = r
    print('CONF', nome, json.dumps(r, ensure_ascii=False))
rig.animation_data.action = None; sc.frame_set(0)
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False)
