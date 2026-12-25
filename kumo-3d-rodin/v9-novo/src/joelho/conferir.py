"""A cópia só tem de diferente o que o passo 1 autoriza? (só leitura) blender -b --python src/joelho/conferir.py -- <oficial.blend> <copia.blend> <saida.json>
  Ossos, restrições, pose, formas e drivers antigos: iguais, um por um. Pesos: iguais fora da lista de passo1.json. O resto do arquivo: src/giro_bracos/integridade.py."""
import bpy, sys, json, hashlib
A, B, OUT = sys.argv[sys.argv.index('--') + 1:]; T15 = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]; val = lambda x: tuple(round(float(y), 9) for y in x) if hasattr(x, '__len__') and not isinstance(x, str) else x
def props(o): return {p.identifier: (getattr(o, p.identifier).name if p.type == 'POINTER' and getattr(o, p.identifier) else str(val(getattr(o, p.identifier))) if p.type != 'POINTER' else None) for p in o.bl_rna.properties if p.type in ('BOOLEAN', 'INT', 'FLOAT', 'ENUM', 'STRING', 'POINTER') and p.identifier not in ('is_valid', 'error_location', 'error_rotation', 'rna_type')}
def le(f):
    bpy.ops.wm.open_mainfile(filepath=f); o, r = bpy.data.objects['Kumo'], bpy.data.objects['Kumo_Rig']; k = o.data.shape_keys; D = {}
    for b in r.data.bones: D['osso ' + b.name] = [b.parent.name if b.parent else '', [val(x) for x in b.matrix_local], val(b.head_local), val(b.tail_local), b.use_deform, b.use_connect, b.inherit_scale]
    for b in r.pose.bones: D['pose ' + b.name] = [b.rotation_mode, val(b.location), val(b.rotation_quaternion), val(b.scale), [(c.name, props(c)) for c in b.constraints]]
    for q in k.key_blocks: D['forma ' + q.name] = [q.slider_min, q.slider_max, q.relative_key.name, hashlib.md5(repr([val(p.co) for p in q.data]).encode()).hexdigest()]
    for d in k.animation_data.drivers: D['driver ' + d.data_path] = [d.driver.expression, [(v.name, v.type, [props(t) for t in v.targets]) for v in d.driver.variables], [val(p.co) for p in d.keyframe_points]]
    for v in o.data.vertices: D[f'peso {v.index}'] = sorted((o.vertex_groups[g.group].name, round(g.weight, 7)) for g in v.groups if g.weight > 0)
    return json.loads(json.dumps(D)), hashlib.md5(open(f, 'rb').read()).hexdigest()
(a, ma), (b, mb) = le(A), le(B); P = json.load(open('V9-O/correcao/joelho/passo1.json')); mud = [k for k in a if a[k] != b.get(k)]; novos = sorted(set(b) - set(a)); lista = {f'peso {i}' for i in P['pesos']}; quem = lambda k: {n for n, _ in a[k] + b[k]}
R = {'md5 [oficial, cópia]': [ma, mb], 'itens antigos comparados': len(a), 'vértices com peso novo': len(mud), 'mudanças fora da lista': [k for k in mud if k not in lista], 'itens novos': novos, 'dos 15 travados': [i for i in T15 if f'peso {i}' in mud], 'com peso da cauda': [k for k in mud if any(n.startswith('tail') for n in quem(k))], 'máximo de ossos': max(len(b[f'peso {i}']) for i in P['pesos']), 'pior soma': max(abs(sum(w for _, w in b[f'peso {i}']) - 1) for i in P['pesos']),
     'peso de quadril e pé mudou (maior)': max(abs(dict(a[k]).get(n, 0) - dict(b[k]).get(n, 0)) for k in mud for n in quem(k) if n.startswith(('foot', 'hips')))}
ok = not R['mudanças fora da lista'] and not R['dos 15 travados'] and not R['com peso da cauda'] and R['máximo de ossos'] <= 4 and len(novos) == 12
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False)); print('CONFERIR_OK' if ok else 'CONFERIR_FALHOU')
