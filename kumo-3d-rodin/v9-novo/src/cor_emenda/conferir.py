"""Confere o que mudou do e1e12 para a cópia da cor. Só leitura.
  blender -b <e1e12.blend> --python src/cor_emenda/conferir.py -- <copia.blend> <pasta das contas> <conf.json de src/mao_integrada/conferir.py> <saida.json>"""
import bpy, sys, json, numpy as np
C, D, G, OUT = sys.argv[sys.argv.index('--') + 1:]; q = np.load(D + '/novo_uv.npz')
def vet(d, a, k): v = np.empty(len(d) * k, np.float32); d.foreach_get(a, v); return v.reshape(-1, k)
def le():
    ob = bpy.data.objects['Kumo']; me = ob.data; IM = {}
    for n in ('texture_diffuse', 'texture_metallic-texture_roughness', 'texture_normal'): i = bpy.data.images[n]; v = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(v); IM[n] = np.round(v.reshape(i.size[1], i.size[0], 4) * 255).astype(int)
    v = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', v)
    return {'pontos': vet(me.vertices, 'co', 3), 'luz (normais)': vet(me.corner_normals, 'vector', 3), 'faces': v, 'pesos': [sorted((g.group, g.weight) for g in x.groups) for x in me.vertices], 'uv': vet(me.uv_layers[0].data, 'uv', 2), 'formas': np.concatenate([vet(k.data, 'co', 3) for k in me.shape_keys.key_blocks])}, IM, [list(p.loop_indices) for p in me.polygons]
a, ia, F = le(); bpy.ops.wm.open_mainfile(filepath=C); b, ib, _ = le(); m = np.zeros(len(a['uv']), bool); m[q['cantos']] = True; N = ia['texture_diffuse'].shape[0]
# pixels que qualquer outra face usa, com 2 de folga
usa = np.zeros((N, N), bool)
for f in F:
    if m[f[0]]: continue
    P = a['uv'][f] * N - .5
    for j in range(1, len(f) - 1):
        t = P[[0, j, j + 1]]; x0, y0 = np.floor(t.min(0)).astype(int) - 2; x1, y1 = np.ceil(t.max(0)).astype(int) + 2; yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; d = np.full(xx.shape, -9.); s = np.sign((t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])) or 1
        for i in range(3): u, w = t[i], t[(i + 1) % 3]; e = w - u; L = np.hypot(*e) + 1e-9; d = np.maximum(d, -s * (e[0] * (yy - u[1]) - e[1] * (xx - u[0])) / L)
        k = d <= 2; usa[np.clip(yy[k], 0, N - 1), np.clip(xx[k], 0, N - 1)] = True
g = json.load(open(G)); R = {'geral (src/mao_integrada/conferir.py)': {'itens comparados': g['itens comparados'], 'mudaram': g['mudaram'], 'sumiram': g['sumiram'], 'novos': g['novos (por tipo)']}, 'corpo inteiro, com a mão, igual': {k: bool((a[k] == b[k]).all()) if k not in ('pesos', 'uv') else a[k] == b[k] for k in a if k != 'uv'}, 'cantos com outro lugar na textura [mudaram, fora da mão esquerda]': [int((a['uv'] != b['uv']).any(1).sum()), int((a['uv'] != b['uv']).any(1)[~m].sum())], 'pixels usados pelo resto do corpo (com 2 de folga)': int(usa.sum()), 'desses, quantos mudaram': {n: int((ia[n] != ib[n]).any(2)[usa].sum()) for n in ia}, 'pixels que mudaram ao todo': {n: int((ia[n] != ib[n]).any(2).sum()) for n in ia}}
ok = all(R['corpo inteiro, com a mão, igual'].values()) and R['cantos com outro lugar na textura [mudaram, fora da mão esquerda]'][1] == 0 and not any(R['desses, quantos mudaram'].values()) and all(x.startswith('imagem ') for x in g['mudaram']) and not g['sumiram'] and not g['novos (por tipo)']
json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False); print('COR_OK' if ok else 'COR_FALHOU', json.dumps(R, ensure_ascii=False))
