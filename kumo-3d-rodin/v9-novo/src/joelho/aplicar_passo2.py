"""Passo 2 do joelho novo: grava os pesos do peito do pé e as formas do Kumo em pé, de passo2.json (peito_do_pe.py), numa CÓPIA da cópia do passo 1. Nada existente é gravado por cima.
  blender -b <copia do passo 1.blend> --python src/joelho/aplicar_passo2.py -- <passo2.json> <copia nova.blend>
Para sem gravar se: a base não for a cópia do passo 1 (md5); a saída já existir; um vértice tiver peso da cauda ou for um dos 15 travados; um osso não for thigh, shin, joelho_extra ou foot do mesmo lado; o pé perder peso; passar de 4 ossos; ou a releitura não bater."""
import bpy, sys, os, json, hashlib; from mathutils import Vector
PASSO1 = '6b20a2539733378d22e1c8d7c16762d2'; T15 = {1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142}
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); ENT, OUT = sys.argv[sys.argv.index('--') + 1:]; BASE = bpy.data.filepath; OUT = os.path.realpath(OUT)
if md5(BASE) != PASSO1: para('a base aberta não é a cópia do passo 1')
if os.path.lexists(OUT) or not OUT.endswith('.blend') or '/experimental/' not in OUT and '/scratchpad/' not in OUT: para('a saída precisa ser um .blend novo na pasta experimental')
J = json.load(open(ENT)); ob = bpy.data.objects['Kumo']; me = ob.data; rig = bpy.data.objects['Kumo_Rig']; VG = ob.vertex_groups; P = {int(k): v for k, v in J['pesos'].items()}; KB = me.shape_keys.key_blocks; bas = KB['Basis'].data; le = lambda i: {VG[g.group].name: g.weight for g in me.vertices[i].groups if g.weight > 0}; antes = [le(i) for i in range(len(me.vertices))]
for i, w in P.items():
    l = '.L' if me.vertices[i].co.x > -.11 else '.R'
    if i in T15 or any(g.startswith('tail') for g in antes[i]): para(f'o vértice {i} é da cauda ou travado')
    if len(w) > 4 or abs(sum(w.values()) - 1) > 1e-4: para(f'vértice {i}: mais de 4 ossos ou soma errada')
    if [g for g in (*w, *antes[i]) if g not in ('thigh' + l, 'shin' + l, 'joelho_extra' + l, 'foot' + l)]: para(f'vértice {i}: osso não autorizado')
    if w.get('foot' + l, 0) < antes[i].get('foot' + l, 0) - 1e-5: para(f'vértice {i}: o pé perderia peso')
for i, w in P.items():
    for g in list(me.vertices[i].groups): VG[g.group].remove([i])
    for n, x in w.items(): VG[n].add([i], x, 'REPLACE')
def curva(fc, X, Y):
    for m in list(fc.modifiers): fc.modifiers.remove(m)
    while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0], fast=True)
    fc.keyframe_points.add(len(X))
    for p, x, y in zip(fc.keyframe_points, X, Y): p.co = (x, y); p.interpolation = 'LINEAR'
    fc.extrapolation = 'CONSTANT'; fc.update()
ang = lambda e, v: f'degrees(2*atan2({e.x:.6f}*{v[0]}+{e.y:.6f}*{v[1]}+{e.z:.6f}*{v[2]},{v[3]}))'; eixo = lambda osso, e: rig.data.bones[osso].matrix_local.to_3x3().inverted() @ Vector(e)
def giro(dr, osso, nomes):
    for v, t in zip(nomes, ('ROT_X', 'ROT_Y', 'ROT_Z', 'ROT_W')): a = dr.variables.new(); a.name = v; a.type = 'TRANSFORMS'; a = a.targets[0]; a.id = rig; a.bone_target = osso; a.transform_type = t; a.transform_space = 'LOCAL_SPACE'; a.rotation_mode = 'QUATERNION'
for l, F in J['formas'].items():
    for q, (cur, D) in enumerate(zip(F['curvas'], F['formas']), 1):   # as do passo 1: driver igual, curva e pontos novos
        k = KB[f'Corr_joelho_em_pe_{q}.{l}']; fc = me.shape_keys.animation_data.drivers.find(f'key_blocks["{k.name}"].value')
        for p, b in zip(k.data, bas): p.co = b.co
        for i, d in zip(F['vertices'], D): k.data[i].co = bas[i].co + Vector(d)
        curva(fc, F['dobra_graus'], cur)
    k = ob.shape_key_add(name=f'Corr_pe_em_pe.{l}', from_mix=False); k.slider_min, k.slider_max = -1, 1
    for i, d in zip(F['vertices'], F['formas'][2]): k.data[i].co = bas[i].co + Vector(d)
    fc = k.driver_add('value'); fc.driver.type = 'SCRIPTED'; giro(fc.driver, f'foot.{l}', 'xyzw'); giro(fc.driver, f'shin.{l}', 'abcd'); lim, (de, ate) = F['pe_graus'][-1], F['some_graus']
    fc.driver.expression = f"clamp({ang(eixo('foot.' + l, F['eixo_do_pe']), 'xyzw')}/{lim:.4f},-1,1)*(1-smoothstep({de:g},{ate:g},{ang(eixo('shin.' + l, F['eixo_do_giro']), 'abcd')}))"; curva(fc, (-1, 1), (-1, 1))
    if len(fc.driver.expression) > 255: para('a expressão do driver não cabe')
for i, a in enumerate(antes):
    n = le(i); esp = P.get(i, a)
    if set(n) != set(esp) or any(abs(n[g] - esp[g]) > 1e-6 for g in n): para(f'releitura diferente no vértice {i}')
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True)
if md5(BASE) != PASSO1: para('A BASE MUDOU NO DISCO')
print('APLICAR_OK', len(P), 'vértices', md5(OUT))
