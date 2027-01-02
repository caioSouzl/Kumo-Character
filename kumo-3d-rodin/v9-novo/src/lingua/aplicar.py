"""Põe a língua que faltava no Kumo v9, numa cópia do oficial. O arquivo de base não muda.
  blender -t 1 -b <oficial.blend> --python src/lingua/aplicar.py -- <saida.blend> <medidas.json> [busca]
  O que muda: (1) entra a peça `Kumo_Lingua`, na cor da língua já pintada no chão da boca; (2) os 14 ossos `lingua_*`, que ficavam 5 cm abaixo do chão da boca e 4 cm fora do centro, vão para dentro dela;
  (3) `lingua_mira` passa a girar em XYZ, sem o que a conta que ergue a língua quando a boca abre não tinha efeito. Pele, pesos, outros ossos e animações ficam iguais.
  busca: só mede vários lugares e não grava nada."""
import bpy, os, sys, json, math, numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; SAI, FICHA = A[:2]; BUSCA = 'busca' in A; assert 'experimental' in SAI and SAI != bpy.data.filepath
rig = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; me = ob.data; pb = rig.pose.bones; sc = bpy.context.scene; ad = rig.animation_data; QUADRO = sc.frame_current; ACAO = ad.action and ad.action.name
XC, Y0, L0, N, NA = -.158, -.242, .146, 10, 14                    # meio da boca, começo e comprimento guardada, segmentos, lados
SEG = [f'lingua_{i:02d}' for i in range(N + 1)]; OSSOS = ['lingua_mira', *SEG, 'lingua_ponta', 'lingua_controle']
antes = {b.name: (np.array(b.matrix_local), b.length, b.parent and b.parent.name) for b in rig.data.bones}
# ---- onde a boca é rosa (chão) e vermelha (céu)
uv = me.uv_layers.active.data; im = next(n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image); px = np.array(im.pixels).reshape(im.size[1], im.size[0], -1); ROSA = (204, 107, 107)
def cor(f): u = np.mean([uv[l].uv[:] for l in f.loop_indices], 0); return px[int(u[1] * im.size[1]) % im.size[1], int(u[0] * im.size[0]) % im.size[0]][:3] * 255, u
chao = {}
for f in me.polygons:
    if 1.2 < f.center.z < 1.42 and f.center.y < -.05:
        k, u = cor(f)
        if abs(k - np.array(ROSA)).max() < 3: chao[f.index] = u
UVR = np.mean(list(chao.values()), 0); k = px[int(UVR[1] * im.size[1]), int(UVR[0] * im.size[0])][:3] * 255; assert abs(k - np.array(ROSA)).max() < 3, k


def ossos(z0, graus):   # recoloca os ossos: em linha reta para a frente, no meio da boca, com a inclinação dada
    a = math.radians(graus); e = np.array([0, -math.cos(a), math.sin(a)]); cima = Vector((0, math.sin(a), math.cos(a))); base = np.array([XC, Y0, z0])
    bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); EB = rig.data.edit_bones
    def por(n, cab, comp): b = EB[n]; b.head = Vector(cab); b.tail = Vector(cab + e * comp); b.align_roll(cima)
    por('lingua_mira', base - e * .02, .07); por('lingua_ponta', base + e * L0, .05); por('lingua_controle', base - e * .05 + np.array(cima) * .06, .05)
    for i, n in enumerate(SEG): por(n, base + e * L0 * i / N, .03)
    bpy.ops.object.mode_set(mode='OBJECT'); pb['lingua_mira'].rotation_mode = 'XYZ'
    return base, e, np.array(cima)


def peca(base, e, cima, larg, alt, bola):   # tubo achatado com ponta em bola
    la = np.array([1.0, 0, 0]); V = []; U = []; NR = 3 * N; circ = [2 * math.pi * j / NA for j in range(NA)]
    for k in range(NR + 1):
        u = k / NR; r = (1 - .25 * u) * (1 if k else .6)
        for a in circ: V.append(base + e * L0 * u + la * math.cos(a) * larg * r + cima * math.sin(a) * alt * r); U.append(u)
    cb = base + e * (L0 + bola * .6); NB = 7
    for k in range(1, NB + 1):
        th = math.pi * (.25 + .75 * k / (NB + 1)); rr = bola * math.sin(th)
        for a in circ: V.append(cb - e * bola * math.cos(th) + (la * math.cos(a) + cima * math.sin(a) * .8) * rr); U.append(2)
    V += [cb + e * bola, base - e * .008]; U += [2, 0]; topo, fundo = len(V) - 2, len(V) - 1; F = []; ult = (NR + NB) * NA
    for k in range(NR + NB): F += [(k * NA + j, k * NA + (j + 1) % NA, (k + 1) * NA + (j + 1) % NA, (k + 1) * NA + j) for j in range(NA)]
    F += [(ult + j, ult + (j + 1) % NA, topo) for j in range(NA)] + [(fundo, (j + 1) % NA, j) for j in range(NA)]
    m = bpy.data.meshes.new('Kumo_Lingua'); m.from_pydata([tuple(v) for v in V], [], F); m.update()
    vol = sum(Vector(V[f[0]]).dot(Vector(V[f[i]]).cross(Vector(V[f[i + 1]]))) for f in F for i in range(1, len(f) - 1)); m.flip_normals() if vol < 0 else None
    for p in m.polygons: p.use_smooth = True
    m.materials.append(me.materials[0]); l = m.uv_layers.new(name=me.uv_layers.active.name)
    for x in l.data: x.uv = UVR
    o = bpy.data.objects.new('Kumo_Lingua', m); ob.users_collection[0].objects.link(o); G = {n: o.vertex_groups.new(name=n) for n in (*SEG, 'lingua_ponta')}
    for v, u in enumerate(U):
        if u > 1.5: G['lingua_ponta'].add([v], 1, 'REPLACE'); continue
        i = min(int(u * N), N - 1); t = u * N - i
        if t < 1 - 1e-6: G[SEG[i]].add([v], 1 - t, 'REPLACE')
        if t > 1e-6: G[SEG[i + 1]].add([v], t, 'REPLACE')
    o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); o.modifiers.new('Armature', 'ARMATURE').object = rig
    return o


def usar(n):
    ad.action = None
    for b in pb: b.matrix_basis.identity()
    if n: a = bpy.data.actions[n]; ad.action = a; ad.action_slot = a.slots[0]


def medir(o, quadros=None):   # em cada quadro: triângulos da língua que cortam a pele (sem contar o chão rosa, de onde ela sai)
    R = {}
    for q in quadros or range(1, 29):
        sc.frame_set(q); dg = bpy.context.evaluated_depsgraph_get(); X = []
        for x, fora in ((ob, chao), (o, {})):
            m = x.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); X.append(BVHTree.FromPolygons([v.co.copy() for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles if t.polygon_index not in fora])); x.evaluated_get(dg).to_mesh_clear()
        R[q] = len({b for _, b in X[0].overlap(X[1])})
    return R


for t in ad.nla_tracks: t.mute = True
if BUSCA:
    res = []
    for g in (8, 10, 12, 14):
        for z in (1.26, 1.27, 1.28, 1.29):
            B = ossos(z, g)
            for med in ((.045, .022, .032), (.038, .019, .028), (.03, .017, .023)):
                o = peca(*B, *med); usar('Lingua_Lancar'); r = medir(o, (1, 3, 4, 5, 7, 8, 9, 13, 16, 19, 21, 23, 26)); res.append((sum(r.values()), z, g, med, r)); usar(None); m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    for r in sorted(res, key=lambda r: r[0])[:12]: print('BUSCA', r)
    raise SystemExit
Z, G, MED = 1.28, 10, (.038, .019, .028)   # o mais grosso que não corta nada, com folga para os dois lados
usar(None); B = ossos(Z, G); o = peca(*B, *MED)
fora = [b.name for b in rig.data.bones if b.name not in OSSOS and (np.abs(antes[b.name][0] - np.array(b.matrix_local)).max() > 1e-6 or (b.parent and b.parent.name) != antes[b.name][2])]; assert not fora, fora
F = {'lugar': {'altura do começo (m)': Z, 'inclinação guardada (graus)': G, 'meia largura, meia altura e raio da ponta (m)': MED}, 'vértices': len(o.data.vertices), 'triângulos': sum(len(p.vertices) - 2 for p in o.data.polygons), 'ossos recolocados': OSSOS, 'triângulos da língua que cortam a pele, por quadro': {}}
for a in sorted(a.name for a in bpy.data.actions):
    c = bpy.data.actions[a]; i, e = map(int, c.frame_range); usar(a); r = medir(o, range(i, e + 1) if a in ('Lingua_Lancar', 'Boca_Abrir') else sorted({i, (i + e) // 2, e})); F['triângulos da língua que cortam a pele, por quadro'][a] = {q: n for q, n in r.items() if n}
usar(None); F['alcance'] = {}; usar('Lingua_Lancar')
for q in range(1, 29):
    sc.frame_set(q); p = pb['lingua_ponta'].matrix.translation; F['alcance'][q] = [round(x, 3) for x in p]
usar(ACAO); sc.frame_set(QUADRO); rig.select_set(False)
json.dump(F, open(FICHA, 'w'), ensure_ascii=False, indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAI), copy=True, relative_remap=False)
print('LINGUA_OK', F['vértices'], F['triângulos'], {a: v for a, v in F['triângulos da língua que cortam a pele, por quadro'].items() if v}, F['alcance'][9])
