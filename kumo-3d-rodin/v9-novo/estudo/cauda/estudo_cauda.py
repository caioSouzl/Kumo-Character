"""Estudo da cauda na peça separada (Rodin cauda_enrolada), sem tocar no corpo.
  blender -b --python estudo_cauda.py -- <enrolada.glb> <esticada.glb> <perfil_enrolada.json> <perfil_esticada.json> <pasta_saida>

1. Importa a peça, liga as costuras da UV, mede a linha central (perfil) e o raio.
2. 26 ossos ao longo da linha (comprimentos geométricos, como no v8), eixo X = normal do plano da espiral.
3. Pesos por anel: cada vértice vai para o ponto mais próximo da linha e fica entre os 2 ossos vizinhos.
4. Ação "Cauda_Esticar": quadro 1 enrolada, 24 esticada (rotação em X = diferença de curva por osso).
5. Mede como a malha se comporta (raio perdido, dobras) e grava a ficha + fotos ao lado da peça esticada real.
"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
GE, GS, PE, PS, OUT = a
N = 26
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def importa(p, nome):
    bpy.ops.import_scene.gltf(filepath=p)
    ms = [o for o in bpy.context.selected_objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = nome
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for e in [x for x in bpy.data.objects if x.type == 'EMPTY']: bpy.data.objects.remove(e)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
    return o
peca = importa(GE, 'Peca_Enrolada'); alvo = importa(GS, 'Peca_Esticada')
P = np.array([v.co[:] for v in peca.data.vertices])
d = json.load(open(PE)); L = np.array(d['L']); R = np.array(d['R'])
# o perfil foi medido nesta mesma peça? confere: distância vértice→linha ~ raio
seg = np.linalg.norm(L[1:] - L[:-1], axis=1); s = np.concatenate([[0], np.cumsum(seg)]); TOT = s[-1]
def proj(p):
    best = (1e9, 0.0)
    a_ = L[:-1]; b_ = L[1:]; ab = b_ - a_; t = np.clip(((p - a_) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
    q = a_ + ab * t[:, None]; dd = np.linalg.norm(q - p, axis=1)
    rr = np.interp(s[:-1] + t * seg, s, R); k = int(np.argmin(np.abs(dd - rr) + 0.3 * np.maximum(0, dd - rr * 1.6)))
    return dd[k], s[k] + t[k] * seg[k]
pr = np.array([proj(p) for p in P]); dist, sv = pr[:, 0], pr[:, 1]
# PONTES: faces que ligam duas voltas diferentes (voltas grudadas). Corta e fecha cada lado.
def cortar_pontes(limite=0.10):
    global P, sv, dist
    bm = bmesh.new(); bm.from_mesh(peca.data); bm.faces.ensure_lookup_table()
    pontes = [f for f in bm.faces if (lambda xs: max(xs) - min(xs))([sv[v.index] for v in f.verts]) > limite]
    bmesh.ops.delete(bm, geom=pontes, context='FACES_ONLY')
    soltos = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=soltos, context='VERTS')
    borda = [e for e in bm.edges if e.is_boundary]
    r = bmesh.ops.holes_fill(bm, edges=borda, sides=0)
    bmesh.ops.triangulate(bm, faces=r['faces'])
    bm.to_mesh(peca.data); bm.free(); peca.data.update()
    P = np.array([v.co[:] for v in peca.data.vertices]); pr_ = np.array([proj(p) for p in P]); dist, sv = pr_[:, 0], pr_[:, 1]
    return len(pontes)
# conserta pontos ligados à volta errada: a posição na linha tem que ser contínua pela malha
viz0 = [[] for _ in P]
for e in peca.data.edges: i_, j_ = e.vertices; viz0[i_].append(j_); viz0[j_].append(i_)
for it in range(30):
    trocou = 0; novo = sv.copy()
    for vi in range(len(P)):
        if not viz0[vi]: continue
        m_ = np.median(sv[viz0[vi]])
        if abs(sv[vi] - m_) > 0.06: novo[vi] = m_; trocou += 1
    sv = novo
    if not trocou: break
print('VOLTA_ERRADA_CORRIGIDOS', it)
# pontinha: o miolo da espiral é um nó grudado; refaz os últimos PONTA unid como cone liso (raio medido)
PONTA_INI, PONTA_FIM = TOT - 0.40, TOT - 0.20
def em_np(x): return np.array([np.interp(x, s, L[:, k]) for k in range(3)])
mexidos = 0
for vi in np.where(sv > PONTA_INI)[0]:
    x = min(sv[vi], TOT - 1e-4); c_ = em_np(x); tg = em_np(min(x + 0.01, TOT)) - em_np(max(x - 0.01, 0)); tg /= np.linalg.norm(tg)
    rad = P[vi] - c_; rad -= tg * (rad @ tg); n_ = np.linalg.norm(rad)
    if n_ < 1e-6: continue
    f = min(1.0, (sv[vi] - PONTA_INI) / (PONTA_FIM - PONTA_INI)); f = f * f * (3 - 2 * f)
    r_alvo = np.interp(x, s, R) * (1 - max(0, sv[vi] - (TOT - 0.03)) / 0.03 * 0.7)
    alvo_p = c_ + rad / n_ * r_alvo + tg * max(0, sv[vi] - x)
    P[vi] = P[vi] * (1 - f) + alvo_p * f; mexidos += 1
# fora da ponta: ponto longe demais da linha (mais de 1,5 raio) volta para perto da superfície
puxados = 0
for vi in np.where(sv <= PONTA_INI)[0]:
    x = sv[vi]; c_ = em_np(x); rr = np.interp(x, s, R); v_ = P[vi] - c_; n_ = np.linalg.norm(v_)
    if n_ > 1.5 * rr: P[vi] = c_ + v_ / n_ * 1.15 * rr; puxados += 1
print('PUXADOS', puxados)
liso = np.where(sv > TOT - 0.25)[0]   # desdobra as faces da pontinha: alisa só ela (o resto fica fixo)
for _ in range(25):
    Pn = P.copy()
    for vi in liso:
        if viz0[vi]: Pn[vi] = P[viz0[vi]].mean(0)
    P = Pn
for vi, co in enumerate(P): peca.data.vertices[vi].co = co.tolist()
print('PONTA_REFEITA', mexidos, 'vertices')
Rv = np.interp(sv, s, R); erro = np.median(np.abs(dist - Rv))
print('CONFERE_PERFIL erro_mediano', round(float(erro), 4), 'raio_medio', round(float(R.mean()), 3))
# plano da espiral
c0 = L.mean(0); _, _, vt = np.linalg.svd(L - c0); NP = Vector(vt[2].tolist())
# ossos
r_ = (0.012 / 0.09) ** (1 / (N - 1)); comp = 0.09 * r_ ** np.arange(N); comp *= TOT / comp.sum(); cort = np.concatenate([[0], np.cumsum(comp)])
def em(x): return Vector([float(np.interp(x, s, L[:, i])) for i in range(3)])
arm = bpy.data.armatures.new('Estudo_Cauda'); rig = bpy.data.objects.new('Estudo_Cauda', arm); bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for i in range(N):
    b = arm.edit_bones.new(f'tail_{i + 1:02d}'); b.head = em(cort[i]); b.tail = em(cort[i + 1])
    b.align_roll(NP.cross((b.tail - b.head).normalized()))
    if i: b.parent = arm.edit_bones[f'tail_{i:02d}']; b.use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')
peca.parent = rig; m = peca.modifiers.new('Armature', 'ARMATURE'); m.object = rig
gs = [peca.vertex_groups.new(name=f'tail_{i + 1:02d}') for i in range(N)]
for vi, x in enumerate(sv):
    k = min(int(np.searchsorted(cort, x, side='right') - 1), N - 1); cen = (cort[k] + cort[k + 1]) / 2
    w = {k: 1.0}
    if x > cen and k + 1 < N: u = (x - cen) / comp[k]; w = {k: 1 - u * .5, k + 1: u * .5}
    elif x < cen and k > 0: u = (cen - x) / comp[k]; w = {k: 1 - u * .5, k - 1: u * .5}
    for kk, ww in w.items(): gs[kk].add([vi], ww, 'REPLACE')
# alisa os pesos pelos vizinhos da malha, só entre vértices da mesma volta (sv próximo): tira dobras sem misturar voltas
Wm = np.zeros((len(P), N))
for gi, g in enumerate(gs):
    for vi in range(len(P)):
        try: Wm[vi, gi] = g.weight(vi)
        except RuntimeError: pass
viz = [[] for _ in P]
for e in peca.data.edges:
    i_, j_ = e.vertices
    if abs(sv[i_] - sv[j_]) < 0.05: viz[i_].append(j_); viz[j_].append(i_)
for _ in range(8):
    Wn = Wm.copy()
    for vi in range(len(P)):
        if viz[vi]: Wn[vi] = 0.5 * Wm[vi] + 0.5 * Wm[viz[vi]].mean(0)
    Wm = Wn
Wm /= Wm.sum(1, keepdims=True)
for gi, g in enumerate(gs):
    for vi in range(len(P)):
        if Wm[vi, gi] > 0.01: g.add([vi], float(Wm[vi, gi]), 'REPLACE')
        else: g.remove([vi])
# curvas (ângulo no plano) por osso: enrolada e esticada
def angulos(Lx):
    u = Vector(vt[0].tolist()); v = Vector(vt[1].tolist())
    p2 = np.stack([(Lx - c0) @ np.array(u), (Lx - c0) @ np.array(v)], 1)
    sg = np.linalg.norm(p2[1:] - p2[:-1], axis=1); ss = np.concatenate([[0], np.cumsum(sg)])
    an = np.unwrap(np.arctan2(p2[1:, 1] - p2[:-1, 1], p2[1:, 0] - p2[:-1, 0])); return ss, an
def cordas(pts):   # ângulo assinado entre a corda de cada osso e a do anterior, no plano da espiral
    u = np.array(vt[0]); v = np.array(vt[1]); d_ = pts[1:] - pts[:-1]; an = np.unwrap(np.arctan2(d_ @ v, d_ @ u))
    return [0.0] + [float(an[i] - an[i - 1]) for i in range(1, N)]
pts_e = np.array([np.interp(cort, s, L[:, k]) for k in range(3)]).T; ce_ = cordas(pts_e)
de = json.load(open(PS)); Ls = np.array(de['L'])
# esticada: mesma corda por osso, medida na peça esticada alinhada pela ponta (no plano dela)
c2 = Ls.mean(0); _, _, w2 = np.linalg.svd(Ls - c2); sl = np.concatenate([[0], np.cumsum(np.linalg.norm(Ls[1:] - Ls[:-1], axis=1))])
pos = np.clip(cort - (TOT - sl[-1]), 0, sl[-1]); q2 = np.array([np.interp(pos, sl, Ls[:, k]) for k in range(3)]).T
d2 = q2[1:] - q2[:-1]; a2 = np.unwrap(np.arctan2(d2 @ w2[1], d2 @ w2[0]))
cs_ = [0.0] + [float(a2[i] - a2[i - 1]) if pos[i] > 0 else 0.0 for i in range(1, N)]
if np.sign(sum(cs_[-6:])) != np.sign(sum(ce_[-6:])): cs_ = [-x for x in cs_]   # mesmo sentido de enrolar da enrolada
RETA = []
for i in range(N):
    b = rig.data.bones[f'tail_{i + 1:02d}']
    if b.parent is None: RETA.append(Quaternion()); continue
    rel = b.parent.matrix_local.inverted() @ b.matrix_local          # osso no espaço do pai
    y_pai = (rel.inverted().to_3x3() @ Vector((0, 1, 0))).normalized() # direção do pai vista pelo osso
    RETA.append(Vector((0, 1, 0)).rotation_difference(y_pai))
# o sentido da rotação: o que afasta a ponta da base
def ponta(fator, sinal, reta=0.0):
    """fator 0 = enrolada, 1 = esticada (como a peça); reta 1 = toda reta (curva zero em todos os ossos)."""
    for i in range(N):
        pb = rig.pose.bones[f'tail_{i + 1:02d}']; pb.rotation_mode = 'QUATERNION'
        q_cur = Quaternion((1, 0, 0), (cs_[i] - ce_[i]) * fator * sinal)
        q_reta = RETA[i]   # alinha o osso com o pai em 3D (zera também a curva fora do plano)
        pb.rotation_quaternion = q_cur.slerp(q_reta, reta) if reta else q_cur
    bpy.context.view_layer.update(); return (rig.matrix_world @ rig.pose.bones['tail_26'].tail - rig.matrix_world @ rig.pose.bones['tail_01'].head).length
SINAL = max((1, -1), key=lambda sg: ponta(1, sg))
print('SINAL', SINAL, 'ponta_enrolada', round(ponta(0, 1), 3), 'ponta_esticada', round(ponta(1, SINAL), 3))
# ação
ac = bpy.data.actions.new('Cauda_Esticar'); rig.animation_data_create(); rig.animation_data.action = ac
for fr, f, rt in ((1, 0.0, 0.0), (12, 0.5, 0.0), (24, 1.0, 0.0), (36, 1.0, 1.0)):
    ponta(f, SINAL, rt)
    for i in range(N): rig.pose.bones[f'tail_{i + 1:02d}'].keyframe_insert('rotation_quaternion', frame=fr)
# medidas da malha deformada: raio em volta da linha em cada quadro (perda de volume nas dobras)
med = {}
dg = bpy.context.evaluated_depsgraph_get()
for fr in (1, 12, 24, 36):
    bpy.context.scene.frame_set(fr); dg.update()
    me = peca.evaluated_get(dg).to_mesh(); Pd = np.array([v.co[:] for v in me.vertices])
    cent = np.array([(rig.matrix_world @ rig.pose.bones[f'tail_{i + 1:02d}'].head)[:] for i in range(N)] + [(rig.matrix_world @ rig.pose.bones['tail_26'].tail)[:]])
    raios = []
    for i in range(N):
        msk = (sv >= cort[i]) & (sv < cort[i + 1])
        if msk.sum() < 3: raios.append(None); continue
        a_, b_ = cent[i], cent[i + 1]; ab = b_ - a_; t = np.clip(((Pd[msk] - a_) @ ab) / (ab @ ab), 0, 1)
        raios.append(float(np.median(np.linalg.norm(Pd[msk] - (a_ + ab * t[:, None]), axis=1))))
    med[fr] = raios; peca.evaluated_get(dg).to_mesh_clear()
r0 = np.array([x or 0 for x in med[1]]); r1 = np.array([x or 0 for x in med[24]]); r2 = np.array([x or 0 for x in med[36]])
perda = [round(float(1 - b / a), 3) if a > 0 else None for a, b in zip(r0, r1)]
perda_reta = [round(float(1 - b / a), 3) if a > 0 else None for a, b in zip(r0, r2)]
# comparação com a peça esticada real: alinha base e direção, mede a diferença da forma
def cadeia():
    bpy.context.view_layer.update()
    return np.array([(rig.matrix_world @ rig.pose.bones[f'tail_{i + 1:02d}'].head)[:] for i in range(N)] + [(rig.matrix_world @ rig.pose.bones['tail_26'].tail)[:]])
def erro_forma(C):   # compara com a linha da peça esticada real, pela ponta, depois de alinhar (Kabsch)
    f = cort / TOT; dist_tip = TOT - cort
    sl = np.concatenate([[0], np.cumsum(np.linalg.norm(Ls[1:] - Ls[:-1], axis=1))]); st = sl[-1] - sl
    Q = np.array([[np.interp(-x, -st, Ls[:, k]) for k in range(3)] for x in dist_tip]); ok = dist_tip <= sl[-1]
    A_, B_ = C[ok] - C[ok].mean(0), Q[ok] - Q[ok].mean(0); U, _, Vt = np.linalg.svd(A_.T @ B_)
    Rm = (U @ Vt).T
    if np.linalg.det(Rm) < 0: Vt[-1] *= -1; Rm = (U @ Vt).T
    return float(np.sqrt(((A_ @ Rm.T - B_) ** 2).sum(1).mean()))
ponta(1, SINAL); ERRO_ESTIC = erro_forma(cadeia()); ponta(0, 1); ERRO_ENR = erro_forma(cadeia())
print('ERRO_FORMA esticada', round(ERRO_ESTIC, 3), 'enrolada(referencia)', round(ERRO_ENR, 3))
ficha = {
 'erro_forma_esticada_vs_peca_real_unid': round(ERRO_ESTIC, 3),
 'peca': 'cauda_enrolada da4ac27e (alvo cauda_esticada 1663ff59)',
 'confere_perfil_erro_mediano': round(float(erro), 4),
 'comprimento_unid': round(float(TOT), 3), 'raio_base_ponta_unid': [round(float(R[0]), 3), round(float(R[-1]), 3)],
 'raio_ponta_sobre_base': round(float(R[-1] / R[0]), 3),
 'ossos': N, 'comprimento_osso_frac': [round(float(c / TOT), 4) for c in comp],
 'curva_enrolada_graus_por_osso': [round(math.degrees(c), 1) for c in ce_],
 'curva_esticada_graus_por_osso': [round(math.degrees(c), 1) for c in cs_],
 'voltas_enrolada': round(float(sum(ce_) / (2 * math.pi)), 2), 'voltas_esticada': round(float(sum(cs_) / (2 * math.pi)), 2),
 'sinal_esticar_em_X': SINAL,
 'perda_de_raio_ao_esticar_por_osso': perda,
 'perda_de_raio_toda_reta_por_osso': perda_reta,
 'comprimento_reta_unid': round(float(TOT), 3),
 'distancia_base_ponta_unid': {'enrolada': round(ponta(0, 1), 3), 'esticada': round(ponta(1, SINAL), 3)},
}
json.dump(ficha, open(f'{OUT}/ficha_cauda.json', 'w'), indent=1); print('FICHA', json.dumps({k: ficha[k] for k in ('voltas_enrolada', 'voltas_esticada', 'raio_ponta_sobre_base', 'distancia_base_ponta_unid')}))
print('PERDA_RETA', perda_reta)
print('PERDA_MAX', max(x for x in perda if x is not None), 'osso', int(np.nanargmax([x if x is not None else -1 for x in perda])) + 1)
# fotos: câmera olhando o plano da espiral; peça esticada real ao lado
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'
sc.render.resolution_x = 500; sc.render.resolution_y = 500
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.9, 0.9, 0.9, 1)
Ls_ = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); Ls_.data.energy = 3; Ls_.rotation_euler = (0.7, 0, 0.5); sc.collection.objects.link(Ls_)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 3.4
cam.location = Vector(c0.tolist()) + Vector((0.45, 0, 0)) + NP * 6; cam.rotation_euler = (-NP).to_track_quat('-Z', 'Y').to_euler()
alvo.hide_render = True; fotos = []
for fr in (1, 12, 24, 36):
    sc.frame_set(fr); sc.render.filepath = f'{OUT}/cauda_q{fr:02d}.png'; bpy.ops.render.render(write_still=True); fotos.append(sc.render.filepath)
peca.hide_render = True; alvo.hide_render = False
sc.render.filepath = f'{OUT}/cauda_peca_esticada_real.png'; bpy.ops.render.render(write_still=True); fotos.append(sc.render.filepath)
peca.hide_render = False
print('FOTOS', ' '.join(fotos))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/estudo_cauda.blend')
