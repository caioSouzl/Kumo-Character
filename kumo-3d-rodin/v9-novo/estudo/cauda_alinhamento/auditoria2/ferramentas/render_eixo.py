"""Vista superior (e de costas) em repouso, sem deformação, com o eixo do corpo e as medidas desenhadas.
  blender -b modelo.blend --python render_eixo.py -- auditoria.npz saida_prefixo
Verde: eixo do corpo (plano x=-0.09, rumo 0°, meio dos pés, canelas, quadris e ombros).
Vermelho: centro da raiz (anel 0) e direção inicial. Laranja: plano da espiral."""
import bpy, sys, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; Z = np.load(a[0]); OUT = a[1]
X0 = -0.09
sc = bpy.context.scene; o = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']
for m in o.modifiers: m.show_render = False; m.show_viewport = False
rig.data.pose_position = 'REST'
def mat(nome, cor):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = cor + (1,); e.inputs[1].default_value = 1.5
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], out.inputs[0]); return m
VERDE, VERM, LAR = mat('v', (0.0, 0.75, 0.1)), mat('r', (0.9, 0.0, 0.0)), mat('l', (1.0, 0.45, 0.0))
def barra(p, q, r, m):
    p, q = Vector(p), Vector(q); d = q - p
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(p + q) / 2)
    ob = bpy.context.object; ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); ob.data.materials.append(m); return ob
def bola(p, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p); bpy.context.object.data.materials.append(m)
cen = Z['cen']; ZT = 0.93
# eixo tracejado
for y in np.arange(-0.75, 1.3, 0.06): barra((X0, y, ZT), (X0, y + 0.035, ZT), 0.004, VERDE)
c0 = cen[0]; bola((c0[0], c0[1], ZT), 0.018, VERM)
t = cen[3] - cen[0]; t[2] = 0; t /= np.linalg.norm(t); barra((c0[0], c0[1], ZT), (c0[0] + 0.35 * t[0], c0[1] + 0.35 * t[1], ZT), 0.006, VERM)
d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))]; esp = cen[d > 0.35]; c = esp.mean(0)
u, s, vt = np.linalg.svd(esp - c); h = np.cross([0, 0, 1], vt[2]); h /= np.linalg.norm(h)
if h[1] < 0: h = -h
barra((c[0] - 0.45 * h[0], c[1] - 0.45 * h[1], ZT), (c[0] + 0.45 * h[0], c[1] + 0.45 * h[1], ZT), 0.004, LAR)
# linha da raiz até o eixo (deslocamento lateral)
barra((X0, c0[1], ZT), (c0[0], c0[1], ZT), 0.003, VERM) if abs(c0[0] - X0) > 0.01 else None
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
sun = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.2; sun.rotation_euler = (math.radians(35), 0, math.radians(35))
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9; sc.world = w
sc.render.resolution_x = sc.render.resolution_y = 1000; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
# superior: corta a cabeça (z > 0.95), cima da imagem = frente do Kumo (-y)
cam.data.ortho_scale = 1.9; cam.data.clip_start = 2.0; cam.data.clip_end = 10; cam.location = (X0, 0.25, 3.0); cam.rotation_euler = (0, 0, math.pi)
sc.render.filepath = OUT + '_superior.png'; bpy.ops.render.render(write_still=True)
print('OK')
