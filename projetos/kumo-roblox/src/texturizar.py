"""Etapa 3: UV nova sem sobreposição e um atlas só (cor, relevo, aspereza, metal), assado das texturas do oficial.
   blender -b <montado.blend> --python texturizar.py -- <kumo.npz> <pecas.npz> <olho.npz> <pasta das texturas> <pasta de saida> [lado]"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector, bvhtree, geometry
ent, pec, olh, TEX, OUT, N = sys.argv[-6:]; N = int(N); z = np.load(ent); q = np.load(pec); E = np.load(olh); sc = bpy.context.scene; o = bpy.data.objects['Body_Geo']; me = o.data
def le(n): i = bpy.data.images.load(f'{TEX}/{n}.png'); a = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], -1); bpy.data.images.remove(i); return a
def amostra(t, uv): h, w = t.shape[:2]; x = np.clip(uv[:, 0] * w - .5, 0, w - 1.001); y = np.clip(uv[:, 1] * h - .5, 0, h - 1.001); a, b = x.astype(int), y.astype(int); fx, fy = (x - a)[:, None], (y - b)[:, None]; return (t[b, a] * (1 - fx) + t[b, a + 1] * fx) * (1 - fy) + (t[b + 1, a] * (1 - fx) + t[b + 1, a + 1] * fx) * fy
# 1. disco do olho: branco, íris e brilho vistos do centro do olho
t = math.radians(-11); ax, ay = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0]); meio = lambda Z: np.interp(Z, [.35, .5, 1.0, 1.16], [-.126, -.118, -.116, -.092]); reto = lambda p: np.c_[p @ ax - meio(p[:, 2]), p @ ay, p[:, 2]]
ID = 640; yy, xx = np.mgrid[0:ID, 0:ID]; u, v = (xx + .5) / ID * 2 - 1, (yy + .5) / ID * 2 - 1; a = np.clip(np.hypot(u, v), 0, 1) * E['UVM']; f = np.arctan2(v, u); D = (np.cos(a)[..., None] * E['EIXO'] + np.sin(a)[..., None] * (np.cos(f)[..., None] * E['LADO'] + np.sin(f)[..., None] * E['CIMA'])).reshape(-1, 3)
pele = le('texture_diffuse')
def disco(lado):
    s = 1 if lado == 'L' else -1; esp = np.array([s, 1, 1.])
    def raio(nome, tri, uv, tex, C):
        co = reto(z[nome + '.co']) * esp if nome != 'Kumo' else q['P']; b = bvhtree.BVHTree.FromPolygons([tuple(x) for x in co], [tuple(x) for x in tri]); out = np.zeros((len(D), 4), np.float32)
        ok, U = [], []
        for i, d in enumerate(D):
            p, _, k, _ = b.ray_cast(Vector(C), Vector(d), .4)
            if k is None: continue
            A, B, G = (Vector(co[j]) for j in tri[k]); w = geometry.barycentric_transform(p, A, B, G, *(Vector((*uv[k][j], 0)) for j in range(3))); ok.append(i); U.append(w[:2])
        if ok: out[ok] = amostra(tex, np.array(U))[:, :4]
        return out, np.array(ok, int)
    T = z['Kumo_Iris.tri']; co = reto(z['Kumo_Iris.co']) * esp; sel = co[T].mean(1)[:, 0] > 0; V = np.unique(T[sel]); Cc = np.linalg.lstsq(np.c_[2 * co[V], np.ones(len(V))], (co[V] ** 2).sum(1), rcond=None)[0][:3]; print('TEX centro', lado, Cc.round(3), 'esquerdo', E['C'].round(3))
    # branco do olho: o degradê creme do oficial (lado esquerdo, que vale para os dois); fora dele, a cor da borda continua
    c, ok = raio('Kumo', z['Kumo.tri'][q['olho']], z['Kumo.uv'][q['olho']], pele, E['C']); tem = np.zeros(len(D), bool); tem[ok] = True; img = np.where(tem[:, None], c[:, :3], 0).reshape(ID, ID, 3).astype(np.float32); tem = tem.reshape(ID, ID); print('TEX branco do olho', len(ok), 'pontos, cor no centro', img[ID // 2, ID // 2].round(2))
    # fora da parte que aparece no oficial, continua só o creme: pontos verdes (pele na beirada do recorte) não contam
    creme = tem & (img[..., 0] > img[..., 1] * 1.04); fr = np.fft.fftfreq(ID)[:, None] ** 2 + np.fft.rfftfreq(ID)[None] ** 2; borra = lambda x, s: np.fft.irfft2(np.fft.rfft2(x) * np.exp(-2 * (math.pi * s) ** 2 * fr), (ID, ID))
    creme &= borra(creme * 1., 3) > .97; ch = np.zeros_like(img); resta = np.ones((ID, ID))
    for s_ in (6, 20, 60, 160):
        w = np.maximum(borra(creme * 1., s_), 0); k = resta * np.clip(w * 4, 0, 1) if s_ < 160 else resta; ch += np.stack([np.maximum(borra(img[..., i] * creme, s_), 0) / np.maximum(w, 1e-6) for i in range(3)], -1) * k[..., None]; resta = resta - k
    m_ = np.clip(borra(creme * 1., 2) * 2 - 1, 0, 1)[..., None]; img = (img * m_ + ch * (1 - m_)).astype(np.float32); print('TEX creme', int(creme.sum()), 'verde no branco', int((img[..., 1] > img[..., 0]).sum()))
    img = img.reshape(-1, 3)
    for nome, tx in (('Kumo_Iris', le(f'iris_{lado}')), ('Kumo_Brilho', le(f'brilho_{lado}'))):
        T = z[nome + '.tri']; co = reto(z[nome + '.co']) * esp; sel = co[T].mean(1)[:, 0] > 0; c, ok = raio(nome, T[sel], z[nome + '.uv'][sel], tx, E['C']); al = c[:, 3:4] if tx.shape[2] == 4 else (c.sum(1, keepdims=True) > 0) * 1.; print('TEX', nome, lado, 'acertos', len(ok), 'alfa médio', al[ok].mean().round(2)); img = img * (1 - al) + c[:, :3] * al
    im = bpy.data.images.new('olho_' + lado, ID, ID); im.pixels.foreach_set(np.c_[img, np.ones(len(img))].astype(np.float32).ravel()); im.filepath_raw = f'{OUT}/olho_{lado}.png'; im.file_format = 'PNG'; im.save(); im.pack(); return im
IL, IR = disco('L'), disco('R')
# 2. UV nova
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; nu = me.uv_layers.new(name='UVMap'); me.uv_layers.active = nu
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0, area_weight=.3, correct_aspect=True); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
tn = np.empty(len(me.polygons), np.int32); me.attributes['tinta'].data.foreach_get('value', tn)
# pálpebras: usam a forma aberta, na mesma escala do resto
nu = me.uv_layers['UVMap']
me.calc_loop_triangles(); a3 = sum(p.area for p in me.polygons if tn[p.index] < 2); U = np.zeros(len(nu.data) * 2, np.float32); nu.data.foreach_get('uv', U); U = U.reshape(-1, 2); a2 = sum(abs(np.cross(U[t.loops[1]] - U[t.loops[0]], U[t.loops[2]] - U[t.loops[0]])) / 2 for t in me.loop_triangles if tn[t.polygon_index] < 2); esc = math.sqrt(a2 / a3) * 2 * math.pi * .70 * float(E['RAIO'] * E['ESC']); ol = me.uv_layers['olho'].data
for p in me.polygons:
    if tn[p.index] >= 4:
        for l in p.loop_indices: U[l] = np.array(ol[l].uv) * esc + (3 * tn[p.index], 0)
nu.data.foreach_set('uv', U.ravel())
def empacotar(): bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin_method='FRACTION', margin=.003, rotate=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
def ler(): u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', u); return u.reshape(-1, 2)
def dobras(u, M=1024):   # faces que caem umas sobre as outras no atlas
    g = {}; me.calc_loop_triangles()
    for k, t in enumerate(me.loop_triangles):
        p = u[list(t.loops)] * M; a, b = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int); d = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[2][0] - p[0][0]) * (p[1][1] - p[0][1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(a[0], b[0]) + .5, np.arange(a[1], b[1]) + .5); s = ((X - p[0][0]) * (p[2][1] - p[0][1]) - (p[2][0] - p[0][0]) * (Y - p[0][1])) / d; r = ((p[1][0] - p[0][0]) * (Y - p[0][1]) - (X - p[0][0]) * (p[1][1] - p[0][1])) / d; m = (s > .001) & (r > .001) & (s + r < .999)
        for q in zip(X[m].astype(int), Y[m].astype(int)): g.setdefault(q, []).append(t.polygon_index)
    return [q for q in g.values() if len(set(q)) > 1]
empacotar()
for volta in range(5):
    u = ler(); q = dobras(u); print('TEX dobras', len(q))
    if not q: break
    conta = {}
    for x in q:
        for f in set(x): conta[f] = conta.get(f, 0) + 1
    solta = set()
    for x in q:
        x = set(x) - solta
        if len(x) > 1: solta.add(max(x, key=lambda f: conta[f]))
    for i, f in enumerate(solta):
        for l in me.polygons[f].loop_indices: u[l] += (10 + 2 * i, 10 * (volta + 1))
    me.uv_layers['UVMap'].data.foreach_set('uv', u.ravel()); empacotar()
# 3. assar
mt = bpy.data.materials.new('assar'); mt.use_nodes = True; nt = mt.node_tree; n = nt.nodes; L = nt.links.new; n.clear(); saida = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission'); bs = n.new('ShaderNodeBsdfPrincipled')
def tex(img, uv, cor=True): x = n.new('ShaderNodeTexImage'); x.image = img; img.colorspace_settings.name = 'sRGB' if cor else 'Non-Color'; m = n.new('ShaderNodeUVMap'); m.uv_map = uv; L(m.outputs[0], x.inputs[0]); return x
ca = lambda nome: bpy.data.images.load(f'{TEX}/{nome}.png'); dif, nor, mr = tex(ca('texture_diffuse'), 'velha'), tex(ca('texture_normal'), 'velha', False), tex(ca('texture_metallic-texture_roughness'), 'velha', False); el, er = tex(IL, 'olho'), tex(IR, 'olho')
at = n.new('ShaderNodeAttribute'); at.attribute_name = 'tinta'; cv = n.new('ShaderNodeVertexColor'); cv.layer_name = 'cor'
def igual(k): m = n.new('ShaderNodeMath'); m.operation = 'COMPARE'; m.inputs[1].default_value = k; m.inputs[2].default_value = .4; L(at.outputs['Fac'], m.inputs[0]); return m.outputs[0]
def pintado():   # 1 (peças novas), 4 e 5 (pálpebras) usam a cor por vértice
    a, b = n.new('ShaderNodeMath'), n.new('ShaderNodeMath'); a.operation, b.operation = 'GREATER_THAN', 'MAXIMUM'; a.inputs[1].default_value = 3.5; L(at.outputs['Fac'], a.inputs[0]); L(a.outputs[0], b.inputs[0]); L(igual(1), b.inputs[1]); return b.outputs[0]
def mistura(f, a, b):
    m = n.new('ShaderNodeMix'); m.data_type = 'RGBA'; L(f, m.inputs['Factor']); A, B = [s for s in m.inputs if s.type == 'RGBA'][:2]
    for s, x in ((A, a), (B, b)):
        if isinstance(x, tuple): s.default_value = x
        else: L(x, s)
    return next(s for s in m.outputs if s.type == 'RGBA')
t1, t2, t3 = pintado(), igual(2), igual(3); cor = mistura(t3, mistura(t2, mistura(t1, dif.outputs[0], cv.outputs[0]), el.outputs[0]), er.outputs[0])
sp = n.new('ShaderNodeSeparateColor'); L(mr.outputs[0], sp.inputs[0]); cin = lambda s: s
liso = n.new('ShaderNodeMath'); liso.operation = 'GREATER_THAN'; liso.inputs[1].default_value = .5; L(at.outputs['Fac'], liso.inputs[0]); nm = n.new('ShaderNodeNormalMap'); nm.uv_map = 'velha'; fo = n.new('ShaderNodeMath'); fo.operation = 'SUBTRACT'; fo.inputs[0].default_value = 1; L(liso.outputs[0], fo.inputs[1]); L(fo.outputs[0], nm.inputs['Strength']); L(nor.outputs[0], nm.inputs['Color']); L(nm.outputs[0], bs.inputs['Normal'])
olhoq = n.new('ShaderNodeMath'); olhoq.operation = 'COMPARE'; olhoq.inputs[1].default_value = 2.5; olhoq.inputs[2].default_value = .6; L(at.outputs['Fac'], olhoq.inputs[0]); rug = mistura(olhoq.outputs[0], mistura(t1, sp.outputs[1], (.6, .6, .6, 1)), (.35, .35, .35, 1)); met = mistura(liso.outputs[0], sp.outputs[2], (0, 0, 0, 1))
me.materials.clear(); me.materials.append(mt); alvo = n.new('ShaderNodeTexImage'); n.active = alvo; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.device = 'CPU'; bk = sc.render.bake; bk.margin = 12; bk.margin_type = 'EXTEND'
for p in me.polygons: p.material_index = 0
imgs = {}
for suf, tipo, fonte, srgb in (('ALB', 'EMIT', cor, True), ('RGH', 'EMIT', rug, False), ('MET', 'EMIT', met, False), ('NOR', 'NORMAL', None, False)):
    im = bpy.data.images.new('Kumo_' + suf, N, N, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; alvo.image = im; [nt.links.remove(l) for l in list(saida.inputs[0].links)]
    if fonte: [nt.links.remove(l) for l in list(em.inputs[0].links)]; L(fonte, em.inputs[0]); L(em.outputs[0], saida.inputs[0])
    else: L(bs.outputs[0], saida.inputs[0])
    bpy.ops.object.bake(type=tipo); im.filepath_raw = f'{OUT}/Kumo_{suf}.png'; im.file_format = 'PNG'; im.save(); px = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, 4)[:, :3]; print('TEX', suf, 'média', px.mean(0).round(3), 'máx', px.max(0).round(3)); imgs[suf] = im
# 4. material final
mf = bpy.data.materials.new('Kumo_Mat'); mf.use_nodes = True; n, L = mf.node_tree.nodes, mf.node_tree.links.new; b = n['Principled BSDF']
def no(s): x = n.new('ShaderNodeTexImage'); x.image = imgs[s]; return x
d = no('ALB'); L(d.outputs[0], b.inputs['Base Color']); L(no('RGH').outputs[0], b.inputs['Roughness']); L(no('MET').outputs[0], b.inputs['Metallic']); m = n.new('ShaderNodeNormalMap'); L(no('NOR').outputs[0], m.inputs['Color']); L(m.outputs[0], b.inputs['Normal']); n.active = d
me.materials.clear(); me.materials.append(mf); bpy.data.materials.remove(mt)
for nome in ('velha', 'olho'): me.uv_layers.remove(me.uv_layers[nome])
me.color_attributes.remove(me.color_attributes['cor']); me.uv_layers[0].active_render = True
ar = np.zeros(len(me.uv_layers[0].data) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', ar); ar = ar.reshape(-1, 2); me.calc_loop_triangles(); tl = np.array([t.loops[:] for t in me.loop_triangles]); e1, e2 = ar[tl[:, 1]] - ar[tl[:, 0]], ar[tl[:, 2]] - ar[tl[:, 0]]; print('TEX uso do atlas', round(float(np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2), 3), 'UV', ar.min().round(3), ar.max().round(3))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/texturizado.blend'); print('TEX_OK')
