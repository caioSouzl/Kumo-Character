"""Compara dois .blend por dentro, propriedade por propriedade, sem lista do que olhar (só leitura). É uma segunda opinião sobre src/giro_bracos/integridade.py, que compara uma lista escolhida por mim.
 1) blender -b <arquivo.blend> --python src/validacao_passo1/varredura.py -- <saida.json>
 2) python3 src/validacao_passo1/varredura.py <G25.json> <copia.json> <saida.json>"""
import sys, json, hashlib, collections
if '--' in sys.argv:
    import bpy, numpy as np
    R = {}; visto = set(); PULA = {'rna_type', 'is_evaluated', 'original', 'users', 'is_updated', 'is_updated_data', 'session_uid', 'filepath', 'filepath_raw', 'has_data', 'preview', 'window_manager', 'screen', 'id_data', 'path_from_id', 'persistent_uid', 'execution_time', 'bindcode', 'cursor', 'depsgraph', 'object_instances'}
    H = lambda b: hashlib.sha256(b).hexdigest()[:20]
    def valor(v):
        if isinstance(v, float): return float(np.float32(v))
        if isinstance(v, (int, str, bool, type(None))): return v
        if isinstance(v, set): return sorted(v)
        if isinstance(v, bytes): return H(v)
        try: return [valor(x) for x in v]
        except TypeError: return str(v)
    def anda(o, cam, f=0):
        if f > 9: return
        try: ch = (o.as_pointer(), type(o).__name__)
        except Exception: ch = None
        if ch in visto: return
        visto.add(ch)
        for p in o.bl_rna.properties:
            i = p.identifier
            if i in PULA: continue
            try: v = getattr(o, i)
            except Exception: continue
            if p.type == 'POINTER':
                if v is None: R[f'{cam}.{i}'] = None
                elif isinstance(v, bpy.types.ID) and not isinstance(v, (bpy.types.NodeTree, bpy.types.Key)): R[f'{cam}.{i}'] = '→' + v.name
                else: anda(v, f'{cam}.{i}', f + 1)
            elif p.type == 'COLLECTION':
                n = len(v); R[f'{cam}.{i}#'] = n
                if not n: continue
                e = v[0]
                if e is None: continue
                nums = [q for q in e.bl_rna.properties if q.type in ('FLOAT', 'INT', 'BOOLEAN', 'ENUM') and q.identifier not in PULA]
                if n > 300 or isinstance(e, bpy.types.Keyframe):   # listas grandes: tudo de uma vez, como bytes
                    for q in nums:
                        if q.type == 'ENUM': R[f'{cam}.{i}[*].{q.identifier}'] = H(repr([sorted(x) if isinstance(x, set) else x for x in (getattr(y, q.identifier) for y in v)]).encode()); continue
                        t = max(1, q.array_length); 
                        try: b = np.zeros(n * t, {'FLOAT': np.float32, 'INT': np.int32, 'BOOLEAN': bool}[q.type]); v.foreach_get(q.identifier, b); R[f'{cam}.{i}[*].{q.identifier}'] = H(b.tobytes())
                        except Exception as x: R[f'{cam}.{i}[*].{q.identifier}'] = H(repr([valor(getattr(y, q.identifier)) for y in v]).encode())
                    if isinstance(e, bpy.types.Keyframe): b = np.zeros(n * 2, np.float32); v.foreach_get('co', b); R[f'{cam}.{i}[*].so_o_tempo'] = H(b[::2].tobytes())
                    if isinstance(e, bpy.types.MeshVertex): R[f'{cam}.{i}[*].groups'] = H(repr([[(g.group, g.weight) for g in y.groups] for y in v]).encode())
                    if isinstance(e, bpy.types.MeshPolygon): R[f'{cam}.{i}[*].vertices'] = H(repr([list(y.vertices) for y in v]).encode())
                    continue
                for k, y in enumerate(v):
                    if y is None: continue
                    if isinstance(y, bpy.types.ID): R[f'{cam}.{i}[{k}]'] = '→' + y.name; continue
                    nm = getattr(y, 'name', '') or ''; nm = f'{y.data_path}[{y.array_index}]' if isinstance(y, bpy.types.FCurve) else nm; anda(y, f'{cam}.{i}[{k}:{nm}]', f + 1)
            else: R[f'{cam}.{i}'] = valor(v)
        for k in (o.keys() if isinstance(o, (bpy.types.ID, bpy.types.PoseBone, bpy.types.Bone)) else []):
            try: R[f'{cam}["{k}"]'] = repr(o[k])[:200]
            except Exception: pass
    for c in bpy.data.bl_rna.properties:
        if c.type != 'COLLECTION' or c.identifier in ('window_managers', 'screens', 'workspaces', 'libraries', 'brushes', 'palettes'): continue
        L = getattr(bpy.data, c.identifier); R[f'{c.identifier}#'] = len(L)
        for d in L: R[f'{c.identifier}/{d.name}'] = 1; anda(d, f'{c.identifier}/{d.name}')
    for im in bpy.data.images: R[f'images/{im.name}.bytes'] = H(im.packed_file.data) if im.packed_file else ''
    json.dump(R, open(sys.argv[-1], 'w'), ensure_ascii=False); print('VARREDURA_OK', len(R)); sys.exit()
import re
a, b = (json.load(open(x)) for x in sys.argv[1:3]); d = sorted(k for k in set(a) | set(b) if a.get(k, '∅') != b.get(k, '∅')); C = collections.defaultdict(lambda: collections.defaultdict(set)); fora = []
for k in d:
    m = re.match(r'actions/(.+?)\..*\[\d+:pose\.bones\["([^"]+)"\]\.(\w+)\[(\d)\]\]\.(.*)', k)   # guloso: pega a última curva do caminho
    if m: C[(m[2], m[3], m[5])][m[1]].add(int(m[4]))
    else: fora.append([k, str(a.get(k, '∅'))[:80], str(b.get(k, '∅'))[:80]])
R = {'itens comparados': len(set(a) | set(b)), 'itens diferentes': len(d), 'canais': [{'osso': o, 'canal': c, 'propriedade': p, 'acoes': len(x), 'curvas': sum(len(v) for v in x.values())} for (o, c, p), x in sorted(C.items())], 'fora dos canais de osso': fora}
json.dump(R, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print(R['itens comparados'], R['itens diferentes']); [print(x) for x in R['canais'][:40]]; print('FORA', len(fora)); [print(x) for x in fora[:40]]
