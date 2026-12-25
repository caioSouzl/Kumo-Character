"""O que muda entre dois .glb, canal por canal (só leitura). É o arquivo que vai para o jogo.
python3 src/validacao_passo1/comparar_glb.py <G25.glb> <copia.glb> <saida.json>"""
import sys, json, struct, hashlib, collections; import numpy as np; from scipy.spatial.transform import Rotation as Ro
def le(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); bi = b[28 + n:]
    def ac(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']] if 'bufferView' in a else None; t = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        x = np.frombuffer(bi, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k).copy() if v else np.zeros((a['count'], k), t)
        if 'sparse' in a: s = a['sparse']; vi, vv = g['bufferViews'][s['indices']['bufferView']], g['bufferViews'][s['values']['bufferView']]; ix = np.frombuffer(bi, {5121: 'u1', 5123: '<u2', 5125: '<u4'}[s['indices']['componentType']], s['count'], vi.get('byteOffset', 0) + s['indices'].get('byteOffset', 0)); x[ix] = np.frombuffer(bi, t, s['count'] * k, vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0)).reshape(-1, k)
        return x
    D = {'nos': [{k: v for k, v in x.items()} for x in g['nodes']], 'materiais': g['materials'], 'cena': g['scenes']}; I = {}
    for i, m in enumerate(g['meshes']):
        for j, p in enumerate(m['primitives']):
            for k, a in p['attributes'].items(): I[f'malha {m["name"]}/{j} {k}'] = ac(a)
            I[f'malha {m["name"]}/{j} triangulos'] = ac(p['indices'])
            for q, t in enumerate(p.get('targets', [])):
                for k, a in t.items(): I[f'malha {m["name"]}/{j} shape key {m.get("extras", {}).get("targetNames", list(range(99)))[q]} {k}'] = ac(a)
    for i, s in enumerate(g['skins']): I[f'pele {i} matrizes'] = ac(s['inverseBindMatrices']); D[f'pele {i} ossos'] = [g['nodes'][q]['name'] for q in s['joints']]
    for i, m in enumerate(g.get('images', [])): v = g['bufferViews'][m['bufferView']]; D[f'imagem {i}'] = hashlib.sha256(bi[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]).hexdigest()
    A = {}
    for a in g['animations']:
        for c in a['channels']: s = a['samplers'][c['sampler']]; A[(a['name'], g['nodes'][c['target']['node']]['name'], c['target']['path'])] = (ac(s['input'])[:, 0], ac(s['output']), s.get('interpolation', 'LINEAR'))
    return D, I, A
(Da, Ia, Aa), (Db, Ib, Ab) = le(sys.argv[1]), le(sys.argv[2]); R = {'fora das animacoes': {'comparados': len(Da) + len(Ia), 'diferentes': [k for k in Da if Da[k] != Db.get(k)] + [k for k in Ia if k not in Ib or Ia[k].shape != Ib[k].shape or not np.array_equal(Ia[k], Ib[k])] + [k for k in set(Ib) - set(Ia)] + [k for k in set(Db) - set(Da)]}}
df, tempo, C = [], [], collections.defaultdict(lambda: {'acoes': set(), 'maior_graus': 0.}); assert len(Aa) > 14000
for k in sorted(set(Aa) | set(Ab)):
    if k not in Aa or k not in Ab: df.append(['só em um arquivo', *k]); continue
    (ta, va, ia), (tb, vb, ib) = Aa[k], Ab[k]
    if len(ta) != len(tb):   # o exportador grava 1 chave só quando o canal fica parado; compara no mesmo tempo
        n = max(len(ta), len(tb)); tempo.append([*k, len(ta), len(tb)]); va, vb = (np.repeat(v, n, 0) if len(v) in (1, 2) and n > 2 and np.allclose(v[0], v[-1]) else v for v in (va, vb)); 
        if len(va) != len(vb): df.append(['número de chaves', *k, len(ta), len(tb)]); continue
    elif not np.array_equal(ta, tb): tempo.append([*k, 'tempos'])
    if ia != ib: df.append(['interpolação', *k])
    e = Ro.from_quat(va).inv() * Ro.from_quat(vb) if k[2] == 'rotation' else None; m = float(np.degrees(e.magnitude()).max()) if e is not None else float(np.abs(va.astype(float) - vb).max())
    if m > (1e-2 if e is not None else 1e-6): c = C[(k[1], k[2])]; c['acoes'].add(k[0]); c['maior_graus'] = max(c['maior_graus'], m)
R['animacoes'] = {'canais comparados': len(set(Aa) | set(Ab)), 'acoes': len({k[0] for k in Aa}), 'canais que mudam': [{'osso': o, 'canal': p, 'acoes': len(c['acoes']), 'maior_diferenca': round(c['maior_graus'], 4)} for (o, p), c in sorted(C.items())], 'nomes das acoes que mudam': sorted({a for c in C.values() for a in c['acoes']}), 'problemas': df, 'numero de chaves diferente': tempo}
json.dump(R, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print(R['fora das animacoes']); print({k: v for k, v in R['animacoes'].items() if k not in ('canais que mudam', 'numero de chaves diferente')}); [print(x) for x in R['animacoes']['canais que mudam']]; print('chaves', len(tempo), tempo[:8])
