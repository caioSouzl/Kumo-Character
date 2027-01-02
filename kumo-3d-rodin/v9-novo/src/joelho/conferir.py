"""A cópia só tem de diferente o que o passo 1 autoriza? (só leitura) blender -b --python src/joelho/conferir.py -- <oficial.blend> <copia.blend> <saida.json>
  Passo 2: -- <copia do passo 1> <copia do passo 2> <saida.json> <passo2.json>. Aí também podem mudar os pontos e as curvas das 4 formas Corr_joelho_em_pe, e o pé só pode ganhar peso.
  Passo 3: -- <copia do passo 2> <copia do passo 3> <saida.json> <passo3.json>. Só podem aparecer as formas Corr_joelho_redondo e seus drivers; nada antigo muda.
  Virilha: -- <e1e9> <copia> <saida.json> <virilha.json>. O mesmo, com o nome da forma lido do .json (campo nome).
  Ossos, restrições, pose, formas e drivers antigos: iguais, um por um. Pesos: iguais fora da lista de passo1.json. O resto do arquivo: src/giro_bracos/integridade.py."""
import bpy, sys, json, hashlib
A, B, OUT, *P2 = sys.argv[sys.argv.index('--') + 1:]; T15 = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]; val = lambda x: tuple(round(float(y), 9) for y in x) if hasattr(x, '__len__') and not isinstance(x, str) else x
def props(o): return {p.identifier: (getattr(o, p.identifier).name if p.type == 'POINTER' and getattr(o, p.identifier) else str(val(getattr(o, p.identifier))) if p.type != 'POINTER' else None) for p in o.bl_rna.properties if p.type in ('BOOLEAN', 'INT', 'FLOAT', 'ENUM', 'STRING', 'POINTER') and p.identifier not in ('is_valid', 'error_location', 'error_rotation', 'rna_type')}
def le(f):
    bpy.ops.wm.open_mainfile(filepath=f); o, r = bpy.data.objects['Kumo'], bpy.data.objects['Kumo_Rig']; k = o.data.shape_keys; D = {}
    for b in r.data.bones: D['osso ' + b.name] = [b.parent.name if b.parent else '', [val(x) for x in b.matrix_local], val(b.head_local), val(b.tail_local), b.use_deform, b.use_connect, b.inherit_scale]
    for b in r.pose.bones: D['pose ' + b.name] = [b.rotation_mode, val(b.location), val(b.rotation_quaternion), val(b.scale), [(c.name, props(c)) for c in b.constraints]]
    for q in k.key_blocks: D['forma ' + q.name] = [q.slider_min, q.slider_max, q.relative_key.name, hashlib.md5(repr([val(p.co) for p in q.data]).encode()).hexdigest()]
    for d in k.animation_data.drivers: D['driver ' + d.data_path] = [d.driver.expression, [(v.name, v.type, [props(t) for t in v.targets]) for v in d.driver.variables], [val(p.co) for p in d.keyframe_points]]
    for v in o.data.vertices: D[f'peso {v.index}'] = sorted((o.vertex_groups[g.group].name, round(g.weight, 7)) for g in v.groups if g.weight > 0)
    return json.loads(json.dumps(D)), hashlib.md5(open(f, 'rb').read()).hexdigest()
(a, ma), (b, mb) = le(A), le(B); P = json.load(open(P2[0] if P2 else 'V9-O/correcao/joelho/passo1.json')); dif = [k for k in a if a[k] != b.get(k)]; mud = [k for k in dif if k.startswith('peso ')] if P2 else dif; formas = [k for k in dif if k not in mud]; novos = sorted(set(b) - set(a)); lista = {f'peso {i}' for i in P.get('pesos', [])}; quem = lambda k: {n for n, _ in a[k] + b[k]}
if 'pesos' not in P:
    nome = lambda q, l: f"{P['nome']}.{l}" if 'nome' in P else f'Corr_joelho_redondo_{q}.{l}'
    certo = sorted(f'{t}{n}' for l, F in P['formas'].items() for q in range(1, len(F['formas']) + 1) for t, n in (('forma ', nome(q, l)), ('driver ', f'key_blocks["{nome(q, l)}"].value')))
    R = {'md5 [base, cópia]': [ma, mb], 'itens antigos comparados': len(a), 'itens antigos que mudaram': dif, 'itens novos': novos, 'vértices das formas': {l: len(F['vertices']) for l, F in P['formas'].items()}, 'dos 15 travados': sorted(set(T15) & {i for F in P['formas'].values() for i in F['vertices']}), 'com peso da cauda': [i for F in P['formas'].values() for i in F['vertices'] if any(n.startswith('tail') and w > 1e-6 for n, w in a[f'peso {i}'])]}
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False)); print('CONFERIR_OK' if not dif and novos == certo and not R['dos 15 travados'] and not R['com peso da cauda'] else 'CONFERIR_FALHOU'); sys.exit()
R = {'md5 [oficial, cópia]': [ma, mb], 'itens antigos comparados': len(a), 'vértices com peso novo': len(mud), 'mudanças fora da lista': [k for k in mud if k not in lista], 'itens novos': novos, 'dos 15 travados': [i for i in T15 if f'peso {i}' in mud], 'com peso da cauda': [k for k in mud if any(n.startswith('tail') for n in quem(k))], 'máximo de ossos': max(len(b[f'peso {i}']) for i in P['pesos']), 'pior soma': max(abs(sum(w for _, w in b[f'peso {i}']) - 1) for i in P['pesos']),
     'peso de quadril e pé mudou (maior)': max(abs(dict(a[k]).get(n, 0) - dict(b[k]).get(n, 0)) for k in mud for n in quem(k) if n.startswith(('foot', 'hips')))}
if P2:
    R['formas e drivers que mudaram'] = formas; R['mudanças fora da lista'] += [k for k in formas if 'Corr_joelho_em_pe_' not in k or a[k][:-1] != b[k][:-1]]; pe = lambda x: sum(w for n, w in x if n.startswith('foot')); R['pé perdeu peso (maior)'] = max(pe(a[k]) - pe(b[k]) for k in mud); R['ossos fora da perna'] = sorted({n for k in mud for n in quem(k) if n.split('.')[0] not in ('thigh', 'shin', 'joelho_extra', 'foot')}); del R['peso de quadril e pé mudou (maior)']
ok = (len(novos) == 4 and R['pé perdeu peso (maior)'] < 1e-5 and not R['ossos fora da perna'] if P2 else len(novos) == 12) and not R['mudanças fora da lista'] and not R['dos 15 travados'] and not R['com peso da cauda'] and R['máximo de ossos'] <= 4
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False)); print('CONFERIR_OK' if ok else 'CONFERIR_FALHOU')
