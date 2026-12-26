"""Passo 3 do joelho novo: grava as formas que arredondam o joelho, de passo3.json (joelho_redondo.py), numa CÓPIA da cópia do passo 2. Nada existente é gravado por cima.
  blender -b <copia do passo 2.blend> --python src/joelho/aplicar_passo3.py -- <passo3.json> <copia nova.blend>
Só acrescenta formas Corr_joelho_redondo_N.L/R e o driver de cada uma (dobra do joelho). Não toca em pesos, ossos, malha nem nas formas antigas.
Para sem gravar se: a base não for a cópia do passo 2 (md5); a saída já existir; a forma já existir; um vértice tiver peso da cauda, for um dos 15 travados ou do outro lado; ou a forma não for zero até 30° de dobra."""
import bpy, sys, os, json, hashlib; from mathutils import Vector
PASSO2 = '0dded8bd6f58fdaf569669d8e955131d'; T15 = {1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142}
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); ENT, OUT = sys.argv[sys.argv.index('--') + 1:]; BASE = bpy.data.filepath; OUT = os.path.realpath(OUT)
if md5(BASE) != PASSO2: para('a base aberta não é a cópia do passo 2')
if os.path.lexists(OUT) or not OUT.endswith('.blend') or '/experimental/' not in OUT and '/scratchpad/' not in OUT: para('a saída precisa ser um .blend novo na pasta experimental')
J = json.load(open(ENT)); ob = bpy.data.objects['Kumo']; me = ob.data; rig = bpy.data.objects['Kumo_Rig']; VG = ob.vertex_groups; KB = me.shape_keys.key_blocks; bas = KB['Basis'].data
for l, F in J['formas'].items():
    if F['dobra_graus'][0] < 30 or any(abs(c[0]) > 1e-9 for c in F['curvas']): para('a forma não começa em zero depois de 30°')
    for i in F['vertices']:
        if i in T15 or any(VG[g.group].name.startswith('tail') and g.weight > 1e-6 for g in me.vertices[i].groups): para(f'o vértice {i} é da cauda ou travado')
        if (me.vertices[i].co.x > -.11) != (l == 'L'): para(f'o vértice {i} é da outra perna')
    e = rig.data.bones[f'shin.{l}'].matrix_local.to_3x3().inverted() @ Vector(F['eixo_do_giro'])   # eixo do joelho nas direções do osso da canela
    for q, (cur, D) in enumerate(zip(F['curvas'], F['formas']), 1):
        n = f'Corr_joelho_redondo_{q}.{l}'
        if n in KB: para('a forma já existe')
        k = ob.shape_key_add(name=n, from_mix=False); k.slider_min, k.slider_max = -1, 1
        for i, d in zip(F['vertices'], D): k.data[i].co = bas[i].co + Vector(d)
        fc = k.driver_add('value'); dr = fc.driver; dr.type = 'SCRIPTED'
        for v, t in zip('xyzw', ('ROT_X', 'ROT_Y', 'ROT_Z', 'ROT_W')): a = dr.variables.new(); a.name = v; a.type = 'TRANSFORMS'; a = a.targets[0]; a.id = rig; a.bone_target = f'shin.{l}'; a.transform_type = t; a.transform_space = 'LOCAL_SPACE'; a.rotation_mode = 'QUATERNION'
        dr.expression = f'degrees(2 * atan2({e.x:.7f} * x + {e.y:.7f} * y + {e.z:.7f} * z, w))'
        for m in list(fc.modifiers): fc.modifiers.remove(m)
        while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0], fast=True)
        fc.keyframe_points.add(len(cur))
        for p, x, y in zip(fc.keyframe_points, F['dobra_graus'], cur): p.co = (x, y); p.interpolation = 'LINEAR'
        fc.extrapolation = 'CONSTANT'; fc.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True)
if md5(BASE) != PASSO2: para('A BASE MUDOU NO DISCO')
print('APLICAR_OK', sum(len(F['formas']) for F in J['formas'].values()), 'formas', md5(OUT))
