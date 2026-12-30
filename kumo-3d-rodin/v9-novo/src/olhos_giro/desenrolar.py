"""Acha o centro e o raio de cada globo e desenrola a pintura em volta dele. Só leitura.
  blender -b <kumo.blend> --python src/olhos_giro/desenrolar.py -- <pasta>
  Cada imagem é vista do centro do globo: a distância ao meio da imagem é um ângulo, então girar o olho não deforma nada.
  Sai: disco.npz (olho inteiro, visto pelo eixo da abertura), malha.npz (para pintar) e as três texturas."""
import bpy, sys, os, json, hashlib, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
D = sys.argv[-1]; os.makedirs(D, exist_ok=True); assert hashlib.md5(open(bpy.data.filepath, 'rb').read()).hexdigest() == '2576ec09f8ea9a7f8c27df78012a42f7', 'a base tem de ser o e1e13'
ob = bpy.data.objects['Kumo']; me = ob.data; img = bpy.data.images['texture_diffuse']; N = img.size[0]; T = np.empty(N * N * 4, np.float32); img.pixels.foreach_get(T); T = T.reshape(N, N, 4)[:, :, :3]
pg = {g.index for g in ob.vertex_groups if g.name.startswith('palpebra')}; pv = {v.index for v in me.vertices if any(g.group in pg and g.weight > 0 for g in v.groups)}; fs = [p for p in me.polygons if not pv & set(p.vertices)]
tri = [(p.vertices[0], p.vertices[j], p.vertices[j + 1]) for p in fs for j in range(1, len(p.vertices) - 1)]; cto = [(p.loop_indices[0], p.loop_indices[j], p.loop_indices[j + 1]) for p in fs for j in range(1, len(p.loop_indices) - 1)]; co = np.array([v.co for v in me.vertices]); bv = BVHTree.FromPolygons([Vector(v) for v in co], tri); uv = np.array([l.uv for l in me.uv_layers[0].data]); L_ = 1.15
def eixos(a): a = np.array(a, float); a /= np.linalg.norm(a); r = np.array([-a[1], a[0], 0]); r /= np.linalg.norm(r); return np.array([a, r, np.cross(r, -a) * (1 if np.cross(r, -a)[2] > 0 else -1)])
def olha(c, R, E, n, lim):
    g = np.linspace(-lim, lim, n); X, Y = np.meshgrid(g, -g); A = np.hypot(X, Y); k = np.where(A < 1e-9, 1, np.sin(A) / np.maximum(A, 1e-9)); d = np.cos(A)[..., None] * E[0] + (k * X)[..., None] * E[1] + (k * Y)[..., None] * E[2]; im = np.zeros((n, n, 3)); r = np.full((n, n), np.nan)
    for i in range(n):
        for j in range(n):
            if A[i, j] > lim: continue
            v = Vector(d[i, j]); h = bv.ray_cast(Vector(c) + v * R * .72, v, R * .7)
            if h[0] is None: continue
            q = np.array(h[0]); V = co[list(tri[h[2]])]; w = np.linalg.lstsq(np.vstack([V.T, np.ones(3)]), np.append(q, 1), rcond=None)[0]; u = w @ uv[list(cto[h[2]])]; im[i, j] = T[min(N - 1, max(0, int(u[1] * N))), min(N - 1, max(0, int(u[0] * N)))]; r[i, j] = np.linalg.norm(q - c)
    return im, r, d
def abertura(im, r, R):                                                                         # o olho é o que não é pele verde, ligado ao meio
    m = (im[..., 0] >= im[..., 1] * .995) & np.isfinite(r) & (r < R + .02); n = len(m); v = np.zeros_like(m); p = [(n // 2, n // 2)]; v[n // 2, n // 2] = True
    while p:
        i, j = p.pop()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < n and 0 <= b < n and m[a, b] and not v[a, b]: v[a, b] = True; p.append((a, b))
    return v
S, M = {}, {}
for sd, c, R, ax in (('L', (.0474, -.0741, 1.4538), .2709, (.596, -.774, .214)), ('R', (-.2585, -.0319, 1.4491), .262, (-.828, -.542, .146))):
    c = np.array(c); E = eixos(ax)
    for _ in range(3):
        im, r, d = olha(c, R, E, 120, L_); m = abertura(im, r, R); e = m.copy(); e[1:-1, 1:-1] &= m[2:, 1:-1] & m[:-2, 1:-1] & m[1:-1, 2:] & m[1:-1, :-2]; P = c + d[e] * r[e][:, None]; s = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; c = s[:3]; R = float(np.sqrt(s[3] + c @ c)); E = eixos(d[m].mean(0))
    im, r, d = olha(c, R, E, 700, L_); m = abertura(im, r, R); f = (r[m] - R) * 1000; b = me and bpy.data.objects['Kumo_Rig'].data.bones; pal = np.array(b['palpebra_inf.' + sd].head_local)
    M[sd] = {'centro do globo (m)': [round(float(x), 4) for x in c], 'raio (mm)': round(R * 1000, 1), 'erro da esfera [médio, 95% até, pior] (mm)': [round(float(x), 1) for x in (abs(f).mean(), np.percentile(abs(f), 95), abs(f).max())], 'mais alto que a esfera, 99% até (mm)': round(float(np.percentile(f, 99)), 1), 'abertura [largura, altura] (graus)': [round(float(np.degrees(np.ptp(np.where(m.any(k))[0]) * 2 * L_ / 699)), 1) for k in (0, 1)], 'osso olho até o centro (mm)': round(float(np.linalg.norm(np.array(b['olho.' + sd].head_local) - c)) * 1000, 1), 'osso da pálpebra até o centro (mm)': round(float(np.linalg.norm(pal - c)) * 1000, 1)}
    S.update({sd + '_im': im, sd + '_r': r, sd + '_m': m, sd + '_E': E, sd + '_c': c, sd + '_R': R})
np.savez(D + '/disco.npz', lim=L_, **S); np.savez(D + '/malha.npz', co=co, uv=uv, tri=tri, cto=cto); json.dump(M, open(D + '/globos.json', 'w'), indent=1, ensure_ascii=False)
for n in ('texture_diffuse', 'texture_metallic-texture_roughness', 'texture_normal'): open(f'{D}/{n}.png', 'wb').write(bpy.data.images[n].packed_file.data)
print('DESENROLAR_OK', json.dumps(M, ensure_ascii=False))
