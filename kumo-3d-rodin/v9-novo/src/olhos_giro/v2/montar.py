"""Segunda versão do olho que gira, numa cópia nova do e1e13.
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e13.blend --python src/olhos_giro/v2/montar.py -- <pasta v1> <pasta de pecas.py> <limites.json ou -> <reflexo|cornea> <saida.blend>
  Muda da primeira: borda lisa, anel e reflexo com borda suave, limite próprio e gradual em cada olho, um controle por olho.
  reflexo: a pontinha branca segue 30% do olho. cornea: ela sai, e entra uma camada transparente fixa que reflete a luz."""
import bpy, sys, os, json, hashlib, numpy as np
from mathutils import Vector
sys.path.insert(0, 'src/olhos_giro/v2'); from borda import alisa; import cilios
D1, D, LIMI, MODO, OUT = sys.argv[sys.argv.index('--') + 1:]; assert hashlib.md5(open(bpy.data.filepath, 'rb').read()).hexdigest() == '2576ec09f8ea9a7f8c27df78012a42f7'; assert 'experimental' in OUT and not os.path.exists(OUT) and MODO in ('reflexo', 'cornea')
z = np.load(D + '/v2.npz'); LIM, LB = float(z['lim']), float(z['lb']); rig, kumo = bpy.data.objects['Kumo_Rig'], bpy.data.objects['Kumo']; SOBE, SOBE_B, SOBE_C = .0013, .0021, .0030; T11 = float(np.tan(np.radians(11))); DIST = 1.35
LI = json.load(open(LIMI)) if LIMI != '-' else {s: {'direita': 60, 'esquerda': 60, 'cima': 60, 'baixo': 60, 'direita e cima': 60, 'direita e baixo': 60, 'esquerda e cima': 60, 'esquerda e baixo': 60} for s in 'LR'}
def canto(x, y, d):                                                                                # expoente da curva que passa pelos limites x, y e pelo da diagonal
    n = np.linspace(.6, 12, 4000); m = min(d / np.sqrt(2), .97 * min(x, y)); return float(n[np.argmin(abs((m / x) ** n + (m / y) ** n - 1))])
rel = alisa(kumo, z); antes = [cilios.le(n) for n in cilios.IM]
for n in ('texture_diffuse', 'texture_metallic-texture_roughness', 'texture_normal'): b = open(f'{D1}/novo_{n}.png', 'rb').read(); bpy.data.images[n].pack(data=b, data_len=len(b)); bpy.data.images[n].reload()
rel.update(cilios.move(kumo, antes))
def imagem(nome, dado=False): i = bpy.data.images.load(f'{D}/{nome}.png'); i.name = nome; i.pack(); i.colorspace_settings.name = 'Non-Color' if dado else i.colorspace_settings.name; return i
def material(nome, img=None, mr=None, brilho=0.):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .85 if mr else .28; m.use_backface_culling = True; m.surface_render_method = 'BLENDED'
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.links.new(t.outputs[0], p.inputs['Base Color']); nt.links.new(t.outputs[1], p.inputs['Alpha'])
    if mr: u = nt.nodes.new('ShaderNodeTexImage'); u.image = mr; q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(u.outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], p.inputs['Roughness']); nt.links.new(q.outputs[2], p.inputs['Metallic'])
    if brilho: nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = brilho
    return m
def calota(c, R, E, raio, voltas, gomos, lim):                                                    # pontos em anéis, na esfera de raio R
    P, U = [Vector(c + E[0] * R)], [(.5, .5)]; t = np.arange(gomos) * 2 * np.pi / gomos; r = np.interp(np.degrees(t), np.arange(361), np.append(raio, raio[0]))
    for k in range(1, voltas + 1): a = r * k / voltas; d = np.cos(a)[:, None] * E[0] + (np.sin(a) * np.cos(t))[:, None] * E[1] + (np.sin(a) * np.sin(t))[:, None] * E[2]; P += [Vector(c + v * R) for v in d]; U += [(.5 + x * np.cos(q) / (2 * lim), .5 + x * np.sin(q) / (2 * lim)) for x, q in zip(a, t)]
    i = lambda k, j: 1 + (k - 1) * gomos + j % gomos; F = [(0, i(1, j), i(1, j + 1)) for j in range(gomos)] + [(i(k, j), i(k + 1, j), i(k + 1, j + 1), i(k, j + 1)) for k in range(1, voltas) for j in range(gomos)]
    if np.dot(np.cross(P[F[0][1]] - P[0], P[F[0][2]] - P[0]), E[0]) < 0: F = [f[::-1] for f in F]
    return P, U, F, c
def objeto(nome, partes, mats):
    V, U, F, M, G, N = [], [], [], [], {}, []
    for (P, u, f, c), grupo, mi in partes: o = len(V); V += P; U += u; N += [(v - Vector(c)).normalized() for v in P]; F += [tuple(x + o for x in q) for q in f]; M += [mi] * len(f); G.setdefault(grupo, []).extend(range(o, len(V)))
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(F)); l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', U[x.vertex_index]) for i, x in enumerate(me.loops)]; me.normals_split_custom_set_from_vertices(N); me.update(); ob = bpy.data.objects.new(nome, me); kumo.users_collection[0].objects.link(ob)
    for g, ix in G.items(): ob.vertex_groups.new(name=g).add(ix, 1, 'REPLACE')
    ob.parent = rig; ob.matrix_parent_inverse = rig.matrix_world.inverted(); m = ob.modifiers.new('Armature', 'ARMATURE'); m.object = rig; ob.visible_shadow = False; return ob
g = lambda s, k: z[s + '_' + k]; Rr = lambda s: float(z[s + '_R'])
objeto('Kumo_Iris', [(calota(g(s, 'c'), Rr(s) + SOBE, g(s, 'I'), g(s, 'ria'), 10, 64, LIM), 'olho.' + s, k) for k, s in enumerate('LR')], [material('iris_' + s, imagem('iris_' + s), imagem('iris_mr_' + s, True)) for s in 'LR'])
if MODO == 'reflexo': objeto('Kumo_Brilho', [(calota(g(s, 'c'), Rr(s) + SOBE_B, g(s, 'BE'), np.full(360, LB * .95), 4, 24, LB), 'brilho.' + s, k) for k, s in enumerate('LR')], [material('brilho_' + s, imagem('brilho_' + s)) for s in 'LR'])
else:
    m = bpy.data.materials.new('cornea'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .06; fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.376
    nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); m.use_backface_culling = True
    objeto('Kumo_Cornea', [(calota(g(s, 'c'), Rr(s) + SOBE_C, g(s, 'E'), g(s, 'rm') + .01, 14, 64, 1.2), 'head', 0) for s in 'LR'], [m])
# ossos: só os que não movem pele
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones; co = eb['controle_olhar']
for s, lado in (('L', 1), ('R', -1)):
    c, I = Vector(g(s, 'c')), Vector(g(s, 'I')[0]); o = eb['olho.' + s]; al = eb['MCH_alvo_olho.' + s]; L = o.length; o.head = c; o.tail = c + I * L; o.align_roll(Vector((0, 0, 1))); la = al.length; al.head = c + I * DIST; al.tail = al.head + I * la; al.align_roll(Vector((0, 0, 1)))
    n = eb.new('controle_olho.' + s); d = Vector((.12 * lado, 0, 0)); n.head = co.head + d; n.tail = co.tail + d; n.roll = co.roll; n.parent = co.parent; n.use_deform = False
    if MODO == 'reflexo': n = eb.new('brilho.' + s); n.head = c; n.tail = c + Vector(g(s, 'BE')[0]) * L; n.align_roll(Vector((0, 0, 1))); n.parent = eb['head']; n.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT'); pb = rig.pose.bones; AR = 'pose.bones["%s"]'
def motor(dono, prop, indice, expr, vs):
    f = dono.driver_add(prop, indice) if indice is not None else dono.driver_add(prop); d = f.driver; d.type = 'SCRIPTED'; [f.modifiers.remove(m) for m in list(f.modifiers)]
    for n, caminho in vs.items(): v = d.variables.new(); v.name = n; v.type = 'SINGLE_PROP'; v.targets[0].id = rig; v.targets[0].data_path = caminho
    d.expression = expr; assert len(expr) < 256, len(expr); assert d.is_simple_expression, expr
for s in 'LR':
    C, A = 'controle_olho.' + s, 'MCH_alvo_olho.' + s; l = {k: float(np.tan(np.radians(v)) / T11) for k, v in LI[s].items()}; al = pb[A]
    for k in [k for k in al.constraints if k.type == 'TRANSFORM']: al.constraints.remove(k)
    pb[C]['sem_limite'] = 0.; pb[C].id_properties_ui('sem_limite').update(min=0., max=1., description='0 respeita o limite do olho; 1 deixa passar, para expressões especiais'); pb[C]['alcance'] = 0.; pb[C]['canto'] = 2.; N = {(h, v): canto(l[h], l[v], l[f'{h} e {v}']) for h in ('direita', 'esquerda') for v in ('cima', 'baixo')}
    XY = {n: AR % b + f'.location[{i}]' for n, b, i in (('a', 'controle_olhar', 0), ('b', 'controle_olhar', 1), ('c', C, 0), ('d', C, 1))}
    motor(pb[C], '["alcance"]', None, f"pow(pow(abs(a+c)/({l['direita']:.4f} if a+c>0 else {l['esquerda']:.4f}),n)+pow(abs(b+d)/({l['cima']:.4f} if b+d>0 else {l['baixo']:.4f}),n),1/n)", XY | {'n': AR % C + '["canto"]'})
    motor(pb[C], '["canto"]', None, f"({N['direita', 'cima']:.3f} if b+d>0 else {N['direita', 'baixo']:.3f}) if a+c>0 else ({N['esquerda', 'cima']:.3f} if b+d>0 else {N['esquerda', 'baixo']:.3f})", XY)
    freio = '(q+(1-q)*(1 if r<0.8 else (1-0.2*exp(4-5*r))/r))'; ex = {'r': AR % C + '["alcance"]', 'q': AR % C + '["sem_limite"]'}
    motor(al, 'location', 0, f'{T11 * DIST:.6f}*(a+c)*{freio}', {k: v for k, v in (XY | ex).items() if k in 'acrq'}); motor(al, 'location', 2, f'{T11 * DIST:.6f}*(b+d)*{freio}', {k: v for k, v in (XY | ex).items() if k in 'bdrq'})
    if MODO == 'reflexo': k = pb['brilho.' + s].constraints.new('COPY_ROTATION'); k.target = rig; k.subtarget = 'olho.' + s; k.owner_space = k.target_space = 'LOCAL'; k.influence = .3; k.name = 'segue o olho'
bpy.context.view_layer.update()
for s in 'LR':
    p = pb['olho.' + s]; print('REPOUSO', s, round(float(np.degrees((p.matrix @ p.bone.matrix_local.inverted()).to_quaternion().angle)), 4), 'graus')
for x, y in ((2, 0), (0, 2)):
    pb['controle_olhar'].location = (x, y, 0); bpy.context.view_layer.update(); print('SINAL', (x, y), [(np.array((pb['olho.' + s].matrix @ pb['olho.' + s].bone.matrix_local.inverted()).to_3x3() @ Vector(g(s, 'I')[0])) - g(s, 'I')[0]).round(2).tolist() for s in 'LR'])
pb['controle_olhar'].location = (0, 0, 0); bpy.context.view_layer.update(); json.dump(rel, open(OUT + '.json', 'w'), indent=1, ensure_ascii=False); bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True); print('MONTAR_OK', json.dumps(rel, ensure_ascii=False))
