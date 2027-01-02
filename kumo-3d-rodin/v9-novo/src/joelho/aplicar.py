"""Passo 1 do joelho novo: grava o osso extra dos joelhos, os pesos e as formas de passo1.json (pesos.py) numa CÓPIA do oficial e1e8. O oficial nunca é gravado.
  blender -b <oficial e1e8.blend> --python src/joelho/aplicar.py -- <passo1.json> <copia.blend>
Para sem gravar se: a base não for o e1e8 (md5); a saída já existir; um vértice tiver peso da cauda ou for um dos 15 travados; um osso não for da perna do mesmo lado, hips, ou já não estivesse no vértice; passar de 4 ossos; ou a releitura não bater."""
import bpy, sys, os, json, hashlib; from mathutils import Vector
E1E8 = 'fe19bb85ae2c7acc3795669e5ae68849'; T15 = {1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142}
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); ENT, OUT = sys.argv[sys.argv.index('--') + 1:]; BASE = bpy.data.filepath; OUT = os.path.realpath(OUT)
if md5(BASE) != E1E8: para('a base aberta não é o oficial e1e8')
if os.path.lexists(OUT) or not OUT.endswith('.blend') or '/experimental/' not in OUT and '/scratchpad/' not in OUT: para('a saída precisa ser um .blend novo na pasta experimental')
J = json.load(open(ENT)); ob = bpy.data.objects['Kumo']; me = ob.data; rig = bpy.data.objects['Kumo_Rig']; VG = ob.vertex_groups; P = {int(k): v for k, v in J['pesos'].items()}; le = lambda i: {VG[g.group].name: g.weight for g in me.vertices[i].groups if g.weight > 0}; antes = [le(i) for i in range(len(me.vertices))]
for i, w in P.items():
    l = '.L' if me.vertices[i].co.x > -.11 else '.R'
    if i in T15 or any(g.startswith('tail') for g in antes[i]): para(f'o vértice {i} é da cauda ou travado')
    if len(w) > 4 or abs(sum(w.values()) - 1) > 1e-4: para(f'vértice {i}: mais de 4 ossos ou soma errada')
    if [g for g in w if g not in ('hips', 'thigh' + l, 'shin' + l, 'joelho_extra' + l) and g not in antes[i]]: para(f'vértice {i}: osso não autorizado')
# osso extra: filho da coxa, no lugar e na direção da canela; copia metade do giro dela
bpy.context.view_layer.objects.active = rig; RB = rig.data.bones; antes_ossos = {b.name: [tuple(x) for x in b.matrix_local] for b in RB}; [o.select_set(o == rig) for o in bpy.context.scene.objects]; bpy.ops.object.mode_set(mode='EDIT')
for n in J['osso_extra']:
    s = rig.data.edit_bones['shin.' + n[-1]]; b = rig.data.edit_bones.new(n); b.head = s.head; b.tail = s.head + (s.tail - s.head) * .5; b.roll = s.roll; b.parent = rig.data.edit_bones['thigh.' + n[-1]]; b.use_connect = False; b.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT'); RB = rig.data.bones
for n in J['osso_extra']:
    s = 'shin.' + n[-1]; p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'; q = p.constraints.new('COPY_ROTATION'); q.name = 'Metade da canela'; q.target = rig; q.subtarget = s; q.owner_space = q.target_space = 'LOCAL'; q.influence = .5; VG.new(name=n); [col.assign(RB[n]) for col in RB[s].collections]
    if max(abs(x) for r in (RB[n].matrix_local.to_3x3() - RB[s].matrix_local.to_3x3()) for x in r) > 1e-5: para('o osso extra não ficou na direção da canela')
if any([tuple(x) for x in RB[n].matrix_local] != m for n, m in antes_ossos.items()): para('um osso antigo saiu do lugar')
for i, w in P.items():
    for g in list(me.vertices[i].groups): VG[g.group].remove([i])
    for n, x in w.items(): VG[n].add([i], x, 'REPLACE')
for l, F in J['formas'].items():
    e = rig.data.bones[f'shin.{l}'].matrix_local.to_3x3().inverted() @ Vector(F['eixo_do_giro'])   # eixo do joelho nas direções do osso da canela
    for q, (cur, D) in enumerate(zip(F['curvas'], F['formas']), 1):
        k = ob.shape_key_add(name=f'Corr_joelho_em_pe_{q}.{l}', from_mix=False); k.slider_min, k.slider_max = -1, 1
        for i, d in zip(F['vertices'], D): k.data[i].co = me.shape_keys.key_blocks['Basis'].data[i].co + Vector(d)
        fc = k.driver_add('value'); dr = fc.driver; dr.type = 'SCRIPTED'
        for v, t in zip('xyzw', ('ROT_X', 'ROT_Y', 'ROT_Z', 'ROT_W')):
            a = dr.variables.new(); a.name = v; a.type = 'TRANSFORMS'; a = a.targets[0]; a.id = rig; a.bone_target = f'shin.{l}'; a.transform_type = t; a.transform_space = 'LOCAL_SPACE'; a.rotation_mode = 'QUATERNION'
        dr.expression = f'degrees(2 * atan2({e.x:.7f} * x + {e.y:.7f} * y + {e.z:.7f} * z, w))'
        for m in list(fc.modifiers): fc.modifiers.remove(m)
        while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0], fast=True)
        fc.keyframe_points.add(len(cur))
        for p, x, y in zip(fc.keyframe_points, F['dobra_graus'], cur): p.co = (x, y); p.interpolation = 'LINEAR'
        fc.extrapolation = 'CONSTANT'; fc.update()
for i, a in enumerate(antes):
    n = le(i); esp = P.get(i, a)
    if set(n) != set(esp) or any(abs(n[g] - esp[g]) > 1e-6 for g in n): para(f'releitura diferente no vértice {i}')
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True)
if md5(BASE) != E1E8: para('A BASE MUDOU NO DISCO')
print('APLICAR_OK', len(P), 'vértices', md5(OUT))
