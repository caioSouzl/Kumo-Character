"""Confere o que foi entregue, reabrindo os FBX num Blender limpo e comparando com as regras do Roblox lidas em 02/01/2027. Só lê.
   blender -b --python conferir.py -- <pasta com Kumo_Roblox.fbx e Kumo_Cauda.fbx>"""
import bpy, bmesh, sys, collections, math, numpy as np
from mathutils import Vector
D = sys.argv[-1]; falhas = []
def regra(nome, ok, medida): print('CONF', 'ok   ' if ok else 'FALHA', nome, '|', medida); falhas.append(nome) if not ok else None
def fechada(me): bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0); return sum(not e.is_manifold for e in bm.edges)
def ilhas(me):
    bm = bmesh.new(); bm.from_mesh(me); vis = set(); q = []
    for v in bm.verts:
        if v in vis: continue
        p = [v]; vis.add(v); n = 0
        while p:
            x = p.pop(); n += 1
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in vis: vis.add(y); p.append(y)
        q.append(n)
    return sorted(q, reverse=True)
def sobreposta(me, N=1024):
    me.calc_loop_triangles(); u = np.zeros(len(me.uv_layers[0].data) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); g = np.zeros((N, N), np.int16)
    for t in me.loop_triangles:
        p = u[list(t.loops)] * N; a, b = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int); X, Y = np.meshgrid(np.arange(max(a[0], 0), min(b[0], N)) + .5, np.arange(max(a[1], 0), min(b[1], N)) + .5); d = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[2][0] - p[0][0]) * (p[1][1] - p[0][1])
        if abs(d) < 1e-9 or not X.size: continue
        s = ((X - p[0][0]) * (p[2][1] - p[0][1]) - (p[2][0] - p[0][0]) * (Y - p[0][1])) / d; r = ((p[1][0] - p[0][0]) * (Y - p[0][1]) - (X - p[0][0]) * (p[1][1] - p[0][1])) / d; k = (s > .001) & (r > .001) & (s + r < .999); g[Y[k].astype(int), X[k].astype(int)] += 1
    return int((g > 1).sum()), u.min(), u.max()
def material(me, nome):
    im = [n.image for m in me.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]; regra(nome + ': um material, texturas até 1024', len(me.materials) == 1 and im and all(max(i.size) <= 1024 for i in im), (len(me.materials), [(i.name, i.size[0]) for i in im]))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{D}/Kumo_Roblox.fbx'); sc = bpy.context.scene; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ms = [o for o in bpy.data.objects if o.type == 'MESH']; o = ms[0]; me = o.data; mw = o.matrix_world
regra('uma malha só', len(ms) == 1, [x.name for x in ms]); me.calc_loop_triangles(); G = [g.name for g in o.vertex_groups]
parte = lambda n: 'Head' if any(k in n for k in ('Lid', 'Eye', 'Lip', 'Cheek', 'Brow', 'Jaw', 'Chin', 'DynamicHead')) else n
dom = [parte(G[max(v.groups, key=lambda g: g.weight).group]) for v in me.vertices]; c = collections.Counter(collections.Counter(dom[i] for i in t.vertices).most_common(1)[0][0] for t in me.loop_triangles); lado = lambda l, *p: sum(c[l + x] for x in p)
regra('total até 10.742 triângulos', sum(c.values()) <= 10742, sum(c.values())); regra('cabeça até 4.000, com folga de 100 para a tampa', c['Head'] <= 3900, c['Head']); regra('tronco até 1.750', c['UpperTorso'] + c['LowerTorso'] <= 1750, c['UpperTorso'] + c['LowerTorso'])
for l in ('Left', 'Right'): a, p = lado(l, 'UpperArm', 'LowerArm', 'Hand'), lado(l, 'UpperLeg', 'LowerLeg', 'Foot'); regra(f'braço e perna {l} até 1.248', max(a, p) <= 1248, (a, p))
regra('15 partes com pele', len(c) == 15, len(c)); regra('malha fechada', fechada(me) == 0, fechada(me)); q = ilhas(me); regra('corpo + 2 olhos + 2 gengivas + língua', len(q) == 6, q)
co = np.array([(mw @ v.co)[:] for v in me.vertices]); t = co.max(0) - co.min(0); regra('tamanho total (larg 1–8, prof 0,5–4, alt 4–10)', 1 <= t[0] <= 8 and .5 <= t[1] <= 4 and 4 <= t[2] <= 10, t.round(2)); h = co[[d == 'Head' for d in dom]]; th = h.max(0) - h.min(0); regra('cabeça até 3×3×3', (th <= 3).all(), th.round(2))
from collections import defaultdict
dist = lambda A, B: max(np.min(np.linalg.norm(B - a, axis=1)) for a in A); regra('simétrico', dist(co[::7] * [-1, 1, 1], co) < 2e-3, round(float(dist(co[::7] * [-1, 1, 1], co)), 5)); W = [[(G[g.group], g.weight) for g in v.groups if g.weight > 1e-4] for v in me.vertices]; regra('até 4 ossos por ponto, somando 1', max(map(len, W)) <= 4 and max(abs(sum(w for _, w in x) - 1) for x in W) < 1e-3, max(map(len, W))); regra('nada preso em Root', not any(n in ('Root', 'HumanoidRootNode') for x in W for n, _ in x), 'ok')
PAI = {'Root': None, 'HumanoidRootNode': 'Root', 'LowerTorso': 'HumanoidRootNode', 'UpperTorso': 'LowerTorso', 'Head': 'UpperTorso', 'DynamicHead': 'Head', **{l + a: (b if b in ('UpperTorso', 'LowerTorso') else l + b) for l in ('Left', 'Right') for a, b in (('UpperArm', 'UpperTorso'), ('LowerArm', 'UpperArm'), ('Hand', 'LowerArm'), ('UpperLeg', 'LowerTorso'), ('LowerLeg', 'UpperLeg'), ('Foot', 'LowerLeg'))}}
B = rig.data.bones; regra('esqueleto R15', all(n in B and (B[n].parent.name if B[n].parent else None) == p for n, p in PAI.items()), f'{len(PAI)} nomes e pais'); regra('ossos do rosto dentro de DynamicHead', all('DynamicHead' in [p.name for p in b.parent_recursive] for b in B if b.name not in PAI), sum(b.name not in PAI for b in B)); hb = lambda n: np.array((rig.matrix_world @ B[n].head_local)[:]); regra('quadril na origem', max(np.abs(hb(n)).max() for n in ('Root', 'HumanoidRootNode', 'LowerTorso')) < 1e-3, hb('LowerTorso').round(4)); regra('olha para a frente do Roblox', co[[('Jaw' in [n for n, w in x if w > .5]) for x in W]][:, 1].mean() < 0, 'bico em -Y do Blender')
OBR = 'LeftEyeClosed RightEyeClosed EyesLookDown JawDrop Pucker LeftLipCornerPuller RightLipCornerPuller ChinRaiser ChinRaiserUpperLip LeftCheekRaiser RightCheekRaiser LeftInnerBrowRaiser RightInnerBrowRaiser LeftLipCornerDown RightLipCornerDown LeftLowerLipDepressor RightLowerLipDepressor'.split()
fr = {o[k]: int(k[5:]) for k in o.keys() if k.startswith('Frame')}; regra('quadro 0 = Neutral e RootFaceJoint', fr.get('Neutral') == 0 and o.get('RootFaceJoint') == 'DynamicHead', (fr.get('Neutral'), o.get('RootFaceJoint'))); regra('17 expressões obrigatórias', all(n in fr for n in OBR), f'{sum(n in fr for n in OBR)} de 17; {len(fr)} quadros')
ac = rig.animation_data.action; f0 = ac.frame_range[0]; fa = sc.render.fps / 30; dg = bpy.context.evaluated_depsgraph_get()
def pose(n): x = f0 + fr[n] * fa; sc.frame_set(int(x), subframe=x % 1); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); return np.array([v.co[:] for v in e.data.vertices])
base = pose('Neutral'); esq = np.array([v.co[:] for v in me.vertices]); regra('neutro não mexe nada', np.abs(base - esq).max() < 2e-3, round(float(np.abs(base - esq).max()), 5)); mv = {n: float(np.linalg.norm(pose(n) - base, axis=1).max()) for n in fr if n != 'Neutral'}; regra('cada expressão mexe o rosto', min(mv.values()) > .03, {n: round(x, 2) for n, x in mv.items()}); fora = [i for i, d in enumerate(dom) if d != 'Head']; regra('expressões não mexem o corpo', max(np.linalg.norm((pose(n) - base)[fora], axis=1).max() for n in ('JawDrop', 'LeftEyeClosed', 'Pucker', 'ChinRaiser')) < .01, 'ok')
# piscada: o que se vê do olho aberto, de 60 direções em volta da cabeça, precisa sumir com ele fechado (bordas incluídas)
from mathutils.bvhtree import BVHTree
def visto(p, oi, tr, W3):   # matriz ponto do olho × direção: dá para ver?
    arv = BVHTree.FromPolygons([tuple(x) for x in p], [t for t in tr if t[0] not in oi]); T_ = [t for t in tr if t[0] in oi]; cl = p[sorted(oi)].mean(0); P_, N_ = [], []
    for t in T_:
        a, b, c3 = (p[i] for i in t); n = np.cross(b - a, c3 - a); n /= np.linalg.norm(n); P_ += [w_ @ np.array([a, b, c3]) for w_ in W3]; N_ += [n] * len(W3)
    P_, N_ = np.array(P_), np.array(N_); V = np.zeros((len(P_), len(DIR)), bool)
    for k, d in enumerate(DIR):
        for i in np.where(N_ @ d > .1)[0]: V[i, k] = arv.ray_cast(Vector(P_[i] + N_[i] * 1e-4), Vector(d), 6)[0] is None
    return V
inv = np.array(mw.to_3x3().inverted()); DIR = np.array([inv @ np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]) for a in np.radians(range(-110, 111, 20)) for e in np.radians((-40, -20, 0, 20, 40))]); DIR /= np.linalg.norm(DIR, axis=1)[:, None]
W3 = np.random.default_rng(3).dirichlet((1, 1, 1), 24); tr = [tuple(t.vertices) for t in me.loop_triangles]
for l in ('Left', 'Right'):
    oi = {i for i, x in enumerate(W) if x and x[0][0] == l + 'Eye'}; ab, fe = visto(pose('Neutral'), oi, tr, W3), visto(pose(l + 'EyeClosed'), oi, tr, W3); resto = fe.sum() / ab.sum()
    regra(f'piscada {l}: olho some por inteiro, de {len(DIR)} direções', resto < .005, f'sobra {100 * resto:.2f}% do que se vê aberto ({int(fe.any(1).sum())} de {int(ab.any(1).sum())} pontos); frente {int(fe[:, [i for i, d in enumerate(DIR) if abs((mw.to_3x3() @ Vector(d)).normalized().x) < .2]].any(1).sum())}')
# olho inteiro sem tinta verde de pele, também na parte que só aparece quando ele olha para os lados
im = next(n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and 'ALB' in n.image.name); px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px); px = px.reshape(im.size[1], im.size[0], -1); u = np.zeros(len(me.uv_layers[0].data) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); w = np.random.default_rng(2).dirichlet((1, 1, 1), 200)
ho = np.concatenate([w @ u[list(t.loops)] for t in me.loop_triangles if all(W[i][0][0].endswith('Eye') and len(W[i]) == 1 for i in t.vertices)]); c_ = px[(ho[:, 1] * im.size[1]).astype(int).clip(0, im.size[1] - 1), (ho[:, 0] * im.size[0]).astype(int).clip(0, im.size[0] - 1)]; vd = float((c_[:, 1] > c_[:, 0] * 1.05 + .02).mean()); regra('olho sem mancha verde', vd < .002, f'{100 * vd:.2f}% de {len(ho)} pontos')
s, a, b = sobreposta(me); regra('UV sem sobreposição, dentro do quadro', s < 60 and a >= 0 and b <= 1, (s, round(float(a), 3), round(float(b), 3))); material(me, 'corpo')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{D}/Kumo_Cauda.fbx'); o = next(x for x in bpy.data.objects if x.type == 'MESH'); me = o.data; me.calc_loop_triangles(); regra('cauda: uma malha fechada até 4.000', len(bpy.data.objects) == 1 and fechada(me) == 0 and len(me.loop_triangles) <= 4000 and len(ilhas(me)) == 1, (len(me.loop_triangles), fechada(me))); co = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); co -= np.array(o.matrix_world.translation[:]); m, x = co.min(0), co.max(0); regra('cauda no lugar do encaixe', np.allclose(o.matrix_world.translation[:], (0, .4125, -.09625), atol=1e-3), [round(v, 3) for v in o.matrix_world.translation]); regra('cauda cabe no encaixe da cintura nas 3 escalas', max(-m[0], x[0]) <= 1.88 and x[2] <= 1.414 and -m[2] <= 1.885 and max(-m[1], x[1]) <= 3.36, (m.round(2), x.round(2))); s, a, b = sobreposta(me); regra('cauda: UV sem sobreposição', s < 60, s); material(me, 'cauda')
print('CONF', 'PASSOU' if not falhas else f'FALHOU: {falhas}')
