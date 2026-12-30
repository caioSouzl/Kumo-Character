"""Contorno de desenho e Chromatic Shift no v9, numa CÓPIA experimental.
  blender -b <cópia do e1e14> --python src/estilo/estilo_v9.py -- montar <saida.blend>
  blender -b <saida.blend> --python src/estilo/estilo_v9.py -- fotos <pasta> <parte> <partes> <lista.json>
Na cópia: propriedades cs_progress, cs_activation e cs_afterglow no objeto Kumo; o contorno é o modificador "Contorno"."""
import sys, os, json, math, colorsys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, chromatic_shift as cs
from mathutils import Vector

ESPESSURA = 0.007                                                          # metros (o Kumo tem 1,96 de altura)
MARROM = tuple(((c / 255 + .055) / 1.055) ** 2.4 for c in (0x5B, 0x3A, 0x2E))     # #5B3A2E da folha de modelo, em linear


def material_contorno():
    m = bpy.data.materials.new('Kumo_Contorno'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    N = nt.nodes.new; out, mix, tr, em, lp, geo, mul, inv = (N(t) for t in ('ShaderNodeOutputMaterial', 'ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeEmission', 'ShaderNodeLightPath', 'ShaderNodeNewGeometry', 'ShaderNodeMath', 'ShaderNodeMath'))
    em.inputs['Color'].default_value = (*MARROM, 1); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; mul.operation = 'MULTIPLY'
    L = nt.links.new; L(geo.outputs['Backfacing'], inv.inputs[1]); L(lp.outputs['Is Camera Ray'], mul.inputs[0]); L(inv.outputs[0], mul.inputs[1])
    L(mul.outputs[0], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs['Surface'])
    return m


def globo_do_olho(o):
    """Vértices das faces douradas do olho (cor da textura, acima da boca)."""
    img = bpy.data.images['texture_diffuse']; W, H = img.size; px = img.pixels[:]; uv = o.data.uv_layers.active.data; V = set()
    lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    for p in o.data.polygons:
        if p.center.z <= 1.22: continue
        u, v = uv[p.loop_start].uv
        for l in p.loop_indices[1:]: u += (uv[l].uv.x - uv[p.loop_start].uv.x) / p.loop_total; v += (uv[l].uv.y - uv[p.loop_start].uv.y) / p.loop_total
        i = 4 * (int(v % 1 * (H - 1)) * W + int(u % 1 * (W - 1))); h, s, _ = colorsys.rgb_to_hsv(*(lin(c) for c in px[i:i + 3]))
        if h < .17 and s > .3: V.update(p.vertices)
    return V


def contorno(o):
    o.data.materials.append(material_contorno())
    md = o.modifiers.new('Contorno', 'SOLIDIFY'); md.thickness = ESPESSURA; md.offset = 1; md.use_flip_normals = True; md.use_rim = False; md.material_offset = len(o.data.materials) - 1
    g = o.vertex_groups.new(name='contorno_peso'); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE'); g.add(sorted(globo_do_olho(o)), 0.08, 'REPLACE'); md.vertex_group = g.name      # quase sem linha dentro do olho


def marca_olho(o):
    """cs_olho = 1 nas faces acima da boca (z de repouso > 1,22 m): ali o laranja é olho, e não barriga."""
    me = o.data; a = me.attributes.get('cs_olho') or me.attributes.new('cs_olho', 'FLOAT', 'FACE')
    a.data.foreach_set('value', [1.0 if p.center.z > 1.22 else 0.0 for p in me.polygons])


def montar(saida):
    o = bpy.data.objects['Kumo']; iris = bpy.data.objects['Kumo_Iris']
    info = cs.bake_attributes(o, region='body'); marca_olho(o)
    me = o.data; d = [0.0] * len(me.vertices); me.attributes['cs_dist'].data.foreach_get('value', d)
    perto = [v.index for v in me.vertices if v.co.z > 1.22 and abs(v.co.x) > .12]          # a onda chega ao olho no tempo da pele em volta
    t_olho = sum(d[i] for i in perto) / len(perto)
    for nome, dom, val in (('cs_dist', 'POINT', t_olho), ('cs_noise', 'POINT', .5), ('cs_facet_t', 'FACE', t_olho), ('cs_facet_rand', 'FACE', 0.0), ('cs_olho', 'FACE', 1.0)):
        a = iris.data.attributes.new(nome, 'FLOAT', dom); a.data.foreach_set('value', [val] * len(a.data))
    for p in ('cs_progress', 'cs_activation', 'cs_afterglow'):
        o[p] = 0.0; o.id_properties_ui(p).update(min=0.0, max=1.0)
    for m in [bpy.data.materials['model']] + [sl.material for sl in iris.material_slots]:
        g = cs.attach(m, o); g.inputs['Eye Mode'].default_value = 0.0 if m.name == 'model' else 1.0; cs.add_glow_output(m, 1.4)      # só o anel da íris troca
    contorno(o)
    bpy.ops.wm.save_as_mainfile(filepath=saida, compress=True)
    print('ESTILO_OK', json.dumps(info), 'tempo do olho', round(t_olho, 3))


def cena(vista, escala, alvo, res):
    s = bpy.context.scene
    for x in list(bpy.data.objects):
        if x.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(x)
    s.render.engine = 'CYCLES'; s.cycles.samples = 14; s.cycles.use_denoising = False; s.cycles.max_bounces = 2; s.cycles.transparent_max_bounces = 16; s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True; s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = res
    w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    L = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); L.data.energy = 1.6; L.data.angle = .3; L.rotation_euler = (math.radians(50), 0, math.radians(25)); s.collection.objects.link(L)
    cd = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cd); s.collection.objects.link(c); s.camera = c; cd.type = 'ORTHO'; cd.ortho_scale = escala
    a = math.radians(vista); d = Vector((math.sin(a), -math.cos(a), .04)).normalized(); c.location = Vector(alvo) + d * 6; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()


def fotos(pasta, parte, partes, lista):
    L = json.load(open(lista)); o = bpy.data.objects['Kumo']; s = bpy.context.scene
    for f in L[parte::partes]:
        cena(f.get('vista', 30), f.get('escala', 2.15), f.get('alvo', (0, 0, .99)), f.get('res', (460, 640)))
        for p in ('cs_progress', 'cs_activation', 'cs_afterglow'): o[p] = float(f.get(p, 0))
        for m in bpy.data.materials:
            if m.use_nodes and 'CS' in m.node_tree.nodes: cs.set_palette(m, f.get('paleta', 'cibernetico'))
        o.modifiers['Contorno'].show_render = bool(f.get('contorno', True))
        o.update_tag(); s.frame_set(s.frame_current); s.render.filepath = os.path.join(pasta, f['nome'] + '.png'); bpy.ops.render.render(write_still=True)
    print('FOTOS_OK', len(L[parte::partes]))


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]
    if A[0] == 'montar': montar(os.path.abspath(A[1]))
    else: fotos(os.path.abspath(A[1]), int(A[2]), int(A[3]), A[4])
