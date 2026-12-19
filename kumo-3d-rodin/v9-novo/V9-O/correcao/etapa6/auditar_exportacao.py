"""Auditoria da etapa 6 (export_morph=True no exportador oficial).
python3 auditar_exportacao.py <novo.glb> <antigo.glb> <ref_blender.npz> <saida.json>
novo/antigo: o mesmo arquivo (cópia do e1e5) exportado pelo exportador novo e pelo anterior.
ref_blender.npz: valores das 6 shape keys por quadro no Blender (godot/validacao/referencia_blender.py, modo on)."""
import json, struct, sys, hashlib, numpy as np
NOVO, ANT, REF, SAIDA = sys.argv[1:5]
def ler(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); b0 = 20 + n + 8
    def bruto(bvi, off, cnt, k, ct):
        bv = J['bufferViews'][bvi]; it = np.dtype(ct).itemsize; o = b0 + bv.get('byteOffset', 0) + off
        return np.frombuffer(b[o:o + cnt * k * it], ct).reshape(cnt, k)
    def acc(i):
        a = J['accessors'][i]
        if 'bufferView' not in a:   # acessor esparso (alvos de shape key): zeros + valores nos índices listados
            k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; out = np.zeros((a['count'], k), np.float32); sp = a.get('sparse')
            if sp:
                ict = {5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[sp['indices']['componentType']]
                ix = bruto(sp['indices']['bufferView'], sp['indices'].get('byteOffset', 0), sp['count'], 1, ict)[:, 0]
                out[ix] = bruto(sp['values']['bufferView'], sp['values'].get('byteOffset', 0), sp['count'], k, np.float32)
            return out
        bv = J['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        ct = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}[a['componentType']]; it = np.dtype(ct).itemsize
        o = b0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride')
        if st and st != k * it: return np.array([np.frombuffer(b[o + i * st:o + i * st + k * it], ct) for i in range(a['count'])])
        return np.frombuffer(b[o:o + a['count'] * k * it], ct).reshape(a['count'], k)
    return J, acc, hashlib.sha256(b).hexdigest()
A, a, ha = ler(NOVO); B, b, hb = ler(ANT); R = {'sha256_novo': ha, 'sha256_antigo': hb}
R['nos_iguais'] = [n['name'] for n in A['nodes']] == [n['name'] for n in B['nodes']]
R['repouso_igual'] = all({k: v for k, v in x.items() if k in ('translation', 'rotation', 'scale', 'children')} == {k: v for k, v in y.items() if k in ('translation', 'rotation', 'scale', 'children')} for x, y in zip(A['nodes'], B['nodes']))
R['ossos'] = len(A['skins'][0]['joints']); R['inverse_bind_igual'] = bool(np.array_equal(a(A['skins'][0]['inverseBindMatrices']), b(B['skins'][0]['inverseBindMatrices'])))
pa, pb = A['meshes'][0]['primitives'], B['meshes'][0]['primitives']
R['shape_keys'] = A['meshes'][0].get('extras', {}).get('targetNames'); R['alvos_por_primitiva'] = [len(p.get('targets', [])) for p in pa]
R['pesos_iniciais'] = A['meshes'][0].get('weights')
for k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0'):
    R[k + '_igual'] = all(np.array_equal(a(x['attributes'][k]), b(y['attributes'][k])) for x, y in zip(pa, pb))
R['triangulos_iguais'] = all(np.array_equal(a(x['indices']), b(y['indices'])) for x, y in zip(pa, pb))
R['materiais_iguais'] = A.get('materials') == B.get('materials') and A.get('textures') == B.get('textures')
desl = [float(np.linalg.norm(a(t['POSITION']), axis=1).max() * 1000) for t in pa[0]['targets']]
R['deslocamento_max_mm_por_shape_key'] = dict(zip(R['shape_keys'], [round(d, 2) for d in desl]))
anA = {x['name']: x for x in A['animations']}; anB = {x['name']: x for x in B['animations']}
R['animacoes'] = len(anA); R['mesmas_animacoes'] = sorted(anA) == sorted(anB)
dif = canais = 0; Z = np.load(REF); e_trilha = 0.0; pior = None; trilhas = 0
for nm in anA:
    ca = {(c['target'].get('node'), c['target']['path']): c for c in anA[nm]['channels']}
    cb = {(c['target'].get('node'), c['target']['path']): c for c in anB[nm]['channels']}
    assert set(ca) - set(cb) == {k for k in ca if k[1] == 'weights'}
    for k, c in cb.items():
        canais += 1; sx = anA[nm]['samplers'][ca[k]['sampler']]; sy = anB[nm]['samplers'][c['sampler']]
        if not (np.array_equal(a(sx['input']), b(sy['input'])) and np.array_equal(a(sx['output']), b(sy['output'])) and sx.get('interpolation') == sy.get('interpolation')): dif += 1
    w = [ca[k] for k in ca if k[1] == 'weights']; trilhas += len(w)
    s = anA[nm]['samplers'][w[0]['sampler']]; t = a(s['input'])[:, 0]; v = a(s['output']).reshape(len(t), 6)
    V = Z[nm + '__val']; tt = t[0] + np.arange(len(V)) / 24.0
    vi = np.stack([np.interp(tt, t, v[:, c]) for c in range(6)], 1)   # trilha constante vem com 2 chaves
    e = float(np.abs(vi - V).max())
    if e > e_trilha: e_trilha, pior = e, nm
R['canais_de_ossos_comparados'] = canais; R['canais_de_ossos_diferentes'] = dif
R['trilhas_de_shape_keys'] = trilhas; R['trilhas_x_blender_erro_max'] = e_trilha; R['trilhas_pior'] = pior
json.dump(R, open(SAIDA, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=1))
