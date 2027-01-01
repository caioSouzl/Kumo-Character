"""Toco de madeira só para as fotos das poses sentadas. Carregar antes de src/agachar/poses.py; não entra em nenhum .blend.   TOCO="x,y,raio,altura" em metros"""
import bpy, os
x, y, r, h = map(float, os.environ.get('TOCO', '-.12,.345,.14,.105').split(','))
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=h, location=(x, y, h / 2)); o = bpy.context.object; o.name = '_toco'
for n, c in (('_casca', (.30, .17, .09, 1)), ('_topo', (.72, .52, .32, 1))): m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = c; o.data.materials.append(m)
for p in o.data.polygons: p.material_index = int(p.normal.z > .5)
