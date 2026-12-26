"""Virilha direita: grava a forma de virilha.json (virilha.py) numa CÓPIA do oficial e1e9. Nada existente é gravado por cima.
  blender -b <kumo_v9_O_corrigido_e1e9.blend> --python src/virilha/aplicar_virilha.py -- <virilha.json> <copia nova.blend>
Só acrescenta a forma Corr_virilha.R e o driver dela (giro da coxa para a frente). Não toca em pesos, ossos, malha nem nas formas antigas.
Para sem gravar se: a base não for o e1e9 (md5); a saída já existir; a forma já existir; um vértice tiver peso da cauda, for um dos 15 travados ou do outro lado; a forma ligar abaixo de 82°; ou a coxa não for filha do quadril."""
import bpy, sys, os, json, hashlib; from mathutils import Vector
E1E9 = '3a3a5c2a5788f7e0ff32855234b162c0'; T15 = {1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142}
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); ENT, OUT = sys.argv[sys.argv.index('--') + 1:]; BASE = bpy.data.filepath; OUT = os.path.realpath(OUT)
if md5(BASE) != E1E9: para('a base aberta não é o oficial e1e9')
if os.path.lexists(OUT) or not OUT.endswith('.blend') or '/experimental/' not in OUT and '/scratchpad/' not in OUT: para('a saída precisa ser um .blend novo na pasta experimental')
F = json.load(open(ENT))['formas']['R']; ob = bpy.data.objects['Kumo']; me = ob.data; rig = bpy.data.objects['Kumo_Rig']; VG = ob.vertex_groups; KB = me.shape_keys.key_blocks; bas = KB['Basis'].data; n = 'Corr_virilha.R'; osso = rig.data.bones['thigh.R']; cur, D = F['curvas'][0], F['formas'][0]
if n in KB: para('a forma já existe')
if osso.parent.name != 'hips': para('a coxa não é filha do quadril')
if F['dobra_graus'][0] < 82 or abs(cur[0]) > 1e-9: para('a forma liga cedo demais')
for i in F['vertices']:
    if i in T15 or any(VG[g.group].name.startswith('tail') and g.weight > 1e-6 for g in me.vertices[i].groups): para(f'o vértice {i} é da cauda ou travado')
    if me.vertices[i].co.x > -.11: para(f'o vértice {i} é da outra perna')
e = osso.matrix_local.to_3x3().inverted() @ Vector(F['eixo_do_giro']); k = ob.shape_key_add(name=n, from_mix=False); k.slider_min, k.slider_max = 0, 1   # e: eixo do giro nas direções do osso da coxa
for i, d in zip(F['vertices'], D): k.data[i].co = bas[i].co + Vector(d)
fc = k.driver_add('value'); dr = fc.driver; dr.type = 'SCRIPTED'
for v, t in zip('xyzw', ('ROT_X', 'ROT_Y', 'ROT_Z', 'ROT_W')): a = dr.variables.new(); a.name = v; a.type = 'TRANSFORMS'; a = a.targets[0]; a.id = rig; a.bone_target = 'thigh.R'; a.transform_type = t; a.transform_space = 'LOCAL_SPACE'; a.rotation_mode = 'QUATERNION'
dr.expression = f'degrees(2 * atan2({e.x:.7f} * x + {e.y:.7f} * y + {e.z:.7f} * z, w))'
for m in list(fc.modifiers): fc.modifiers.remove(m)
while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0], fast=True)
fc.keyframe_points.add(len(cur))
for p, x, y in zip(fc.keyframe_points, F['dobra_graus'], cur): p.co = (x, y); p.interpolation = 'LINEAR'
fc.extrapolation = 'CONSTANT'; fc.update(); bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True)
if md5(BASE) != E1E9: para('A BASE MUDOU NO DISCO')
print('APLICAR_OK', len(D), 'pontos', md5(OUT))
