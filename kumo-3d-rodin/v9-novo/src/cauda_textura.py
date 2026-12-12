"""v9: passa a pintura da cauda original (corpo inteiro) para a cauda nova (tubo).

  blender -b <v9_cauda.blend> --python cauda_textura.py -- <v9_base.blend> <cauda_antiga_vertices.npy> <saida.blend> [tamanho]

A cauda nova mantém a forma da peça separada (para poder esticar), mas recebe, por bake "selected to active",
as três texturas do modelo original: cor e metal/rugosidade (cópia direta da textura) e relevo (normal map).
O material é uma cópia do material do corpo, só com as imagens trocadas: mesmo brilho, mesmo relevo, mesma cor.
"""
import bpy, bmesh, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
BASE, TAILV, SAIDA = a[:3]; TAM = int(a[3]) if len(a) > 3 else 1024
cena = bpy.context.scene
rig = bpy.data.objects['Kumo_Rig']; corpo = bpy.data.objects['Kumo']; tubo = bpy.data.objects['Kumo_Cauda']
rig.data.pose_position = 'REST'

# fonte: só a cauda original, tirada do modelo de corpo inteiro
with bpy.data.libraries.load(BASE) as (src, dst): dst.objects = ['Kumo']
fonte = dst.objects[0]; fonte.name = 'Cauda_Original'; fonte.data = fonte.data.copy(); cena.collection.objects.link(fonte)
manter = set(np.load(TAILV).tolist())
bm = bmesh.new(); bm.from_mesh(fonte.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in manter], context='VERTS'); bm.to_mesh(fonte.data); bm.free()
fonte.matrix_world = corpo.matrix_world.copy()
mat_src = fonte.data.materials[0]; nts = mat_src.node_tree
saida_src = next(n for n in nts.nodes if n.type == 'OUTPUT_MATERIAL'); bsdf = nts.nodes['Principled BSDF']
emis = nts.nodes.new('ShaderNodeEmission')
img_cor = next(n for n in nts.nodes if n.type == 'TEX_IMAGE' and 'diffuse' in n.image.name)
img_mr = next(n for n in nts.nodes if n.type == 'TEX_IMAGE' and 'metallic' in n.image.name)

# UV das pontas do tubo: copia do anel vizinho (antes ficavam todas em 0,0)
me = tubo.data; uvl = me.uv_layers['UVMap']
for p in me.polygons:
    if len(p.vertices) == 3:
        for li in p.loop_indices:
            if uvl.data[li].uv.length < 1e-9:
                outros = [uvl.data[l].uv for l in p.loop_indices if uvl.data[l].uv.length > 1e-9]
                if outros: uvl.data[li].uv = sum(outros, outros[0] * 0) / len(outros)

# material do tubo = cópia do material do corpo, com imagens novas
mat = corpo.data.materials[0].copy(); mat.name = 'Kumo_Cauda'
me.materials.clear(); me.materials.append(mat); nt = mat.node_tree
def nova(nome, cor):
    im = bpy.data.images.new(nome, TAM, TAM, alpha=False, float_buffer=not cor)
    im.colorspace_settings.name = 'sRGB' if cor else 'Non-Color'; return im
alvo = {}
for n in nt.nodes:
    if n.type != 'TEX_IMAGE': continue
    if 'diffuse' in n.image.name: n.image = alvo.setdefault('cor', nova('cauda_cor', True))
    elif 'metallic' in n.image.name: n.image = alvo.setdefault('mr', nova('cauda_metal_rug', False))
    elif 'normal' in n.image.name: n.image = alvo.setdefault('nor', nova('cauda_normal', False))
no_alvo = {k: next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image == im) for k, im in alvo.items()}

cena.render.engine = 'CYCLES'; cena.cycles.device = 'CPU'; cena.cycles.samples = 4
bk = cena.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = 0.06; bk.max_ray_distance = 0.15; bk.margin = 16
bpy.ops.object.select_all(action='DESELECT'); fonte.select_set(True); tubo.select_set(True); bpy.context.view_layer.objects.active = tubo
MASCARA = None
def preenche(im, chave):
    """Onde o raio não achou a cauda original (voltas grudadas) o bake deixa preto: completa com a cor vizinha."""
    global MASCARA
    px = np.array(im.pixels[:]).reshape(TAM, TAM, 4)
    if chave == 'cor':   # sem acerto = escuro; alarga 3 px para pegar a borda serrilhada
        m = px[..., :3].mean(-1) < 0.12
        for _ in range(3): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
        MASCARA = m
    buraco = MASCARA.copy()
    if chave == 'nor':   # relevo muito torto = raio bateu numa volta grudada por dentro: vira liso
        buraco |= (px[..., 2] < 0.8)
        px[buraco] = (0.5, 0.5, 1.0, 1.0); im.pixels[:] = px.ravel(); print('BURACOS', chave, int(buraco.sum())); return
    print('BURACOS', chave, int(buraco.sum()))
    for _ in range(400):
        if not buraco.any(): break
        acc = np.zeros_like(px); n = np.zeros((TAM, TAM, 1))
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ok = np.roll(~buraco, (dy, dx), (0, 1))[..., None]; acc += np.roll(px, (dy, dx), (0, 1)) * ok; n += ok
        novo = buraco & (n[..., 0] > 0); px[novo] = (acc / np.maximum(n, 1))[novo]; buraco &= ~novo
    im.pixels[:] = px.ravel()
def assa(chave, tipo, no_src=None):
    nt.nodes.active = no_alvo[chave]
    for l in list(saida_src.inputs['Surface'].links): nts.links.remove(l)
    if no_src: nts.links.new(no_src.outputs['Color'], emis.inputs['Color']); nts.links.new(emis.outputs['Emission'], saida_src.inputs['Surface'])
    else: nts.links.new(bsdf.outputs['BSDF'], saida_src.inputs['Surface'])
    bpy.ops.object.bake(type=tipo); preenche(alvo[chave], chave); alvo[chave].pack(); print('ASSADO', chave)
assa('cor', 'EMIT', img_cor)
assa('mr', 'EMIT', img_mr)
assa('nor', 'NORMAL')
bpy.data.objects.remove(fonte)
rig.data.pose_position = 'POSE'
for im in alvo.values():
    px = np.array(im.pixels[:]).reshape(-1, 4); print('IMG', im.name, px[:, :3].mean(0).round(3))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
