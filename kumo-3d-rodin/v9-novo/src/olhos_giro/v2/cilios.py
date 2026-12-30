"""A linha escura da pálpebra fechada usa um pontinho da pupila pintada, que sai do globo. Ela ganha um quadradinho próprio num espaço vazio da textura, com a tinta de hoje. Usado por montar.py."""
import bpy, numpy as np
IM = ('texture_diffuse', 'texture_metallic-texture_roughness', 'texture_normal')


def le(n): im = bpy.data.images[n]; q = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(q); return q.reshape(im.size[1], im.size[0], 4)


def move(ob, antes, lado=16):                                                                      # antes = as três texturas do e1e13; chamar com as novas já dentro do arquivo
    me = ob.data; uv = me.uv_layers[0].data; pg = {g.index for g in ob.vertex_groups if g.name.startswith('palpebra')}; depois = [le(n) for n in IM]; H, W = depois[0].shape[:2]; assert all(q.shape[:2] == (H, W) for q in depois)
    mudou = (np.abs(depois[0] - antes[0]).max(-1) > .02); alvo = []
    for p in me.polygons:
        if not all(any(g.group in pg and g.weight > 0 for g in me.vertices[v].groups) for v in p.vertices): continue
        u = np.array([uv[l].uv for l in p.loop_indices]) * (W, H); x, y = u.mean(0).astype(int)
        if np.ptp(u, 0).max() < 1 and mudou[y, x]: alvo.append((p.index, x, y))
    assert alvo and len({a[1:] for a in alvo}) <= 4, alvo; _, x0, y0 = alvo[0]
    usado = np.zeros((H, W), bool)
    for p in me.polygons:
        u = np.array([uv[l].uv for l in p.loop_indices]) * (W, H); a, b = np.floor(u.min(0)).astype(int), np.ceil(u.max(0)).astype(int); usado[max(a[1], 0):b[1] + 1, max(a[0], 0):b[0] + 1] = True      # retângulo de cada face: sobra, nunca falta
    soma = np.pad(usado.astype(int).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    for folga in (32, 24, 16, 12):                                                                  # meio lado do maior quadrado vazio que couber
        t = 2 * folga; cheio = soma[t:, t:] - soma[:-t, t:] - soma[t:, :-t] + soma[:-t, :-t]
        if (cheio == 0).any(): break
    else: raise SystemExit('sem espaço vazio na textura')
    y, x = np.argwhere(cheio == 0)[0] + folga
    h = lado // 2; caixa = (slice(y - h, y + h), slice(x - h, x + h))
    for n, a, d in zip(IM, antes, depois): d[caixa] = a[y0, x0]; im = bpy.data.images[n]; im.pixels.foreach_set(d.ravel()); im.update(); im.pack()
    for i, *_ in alvo:
        for l in me.polygons[i].loop_indices: uv[l].uv = (x / W, y / H)
    return {'faces da linha da pálpebra': len(alvo), 'quadradinho na textura [x, y, lado]': [int(x - h), int(y - h), lado], 'distância até a parte usada mais perto (pixels)': folga - h}
