import bpy, sys, json, numpy as np
from mathutils import Vector
GLB = '/home/user/Kumo-Character/referencia de modelo/externas/rodin-pecas/boca_aberta/base_basic_pbr.glb'
rig = bpy.data.objects['Kumo_Rig']; kumo = bpy.data.objects['Kumo']
dg = bpy.context.evaluated_depsgraph_get()
def malha(o):
    e = o.evaluated_get(dg); me = e.to_mesh()
    P = np.array([o.matrix_world @ v.co for v in me.vertices])
    T = []
    for p in me.polygons:
        vs = list(p.vertices)
        for k in range(1, len(vs) - 1): T.append((vs[0], vs[k], vs[k + 1]))
    # cor por vértice
    col = None
    try:
        img = [n.image for n in o.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and 'diffuse' in n.image.name.lower() or (n.type=='TEX_IMAGE' and n.outputs[0].links and n.outputs[0].links[0].to_socket.name=='Base Color')][0]
        W, H = img.size; px = np.array(img.pixels[:]).reshape(H, W, 4)
        uv = me.uv_layers.active.data; col = np.zeros((len(P), 3)); n = np.zeros(len(P))
        for l in me.loops:
            u, v = uv[l.index].uv; col[l.vertex_index] += px[int(v % 1 * (H - 1)), int(u % 1 * (W - 1)), :3]; n[l.vertex_index] += 1
        col /= np.maximum(n, 1)[:, None]
    except Exception as ex: print('sem cor', ex)
    return P, np.array(T), col
Pk, Tk, Ck = malha(kumo)
zc = (rig.matrix_world @ rig.data.bones['head'].head_local).z
cab = Pk[Pk[:, 2] > zc + 0.05]
antes = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
peca = [o for o in bpy.data.objects if o not in antes and o.type == 'MESH'][0]
Pp, Tp, Cp = malha(peca)
# alinhar: altura da peça = Z (gltf já vem Z-up); acha a mesma faixa da cabeça
def faixa(P, ztop, frac):  # largura x na altura ztop - frac*altura
    return P
ztop_k = cab[:, 2].max(); ztop_p = Pp[:, 2].max()
# escala pela largura máxima em x da cabeça (metade de cima de cada uma)
def larg(P, ztop, h):
    s = P[(P[:, 2] > ztop - h) ]; return s[:, 0].max() - s[:, 0].min(), s
hk = ztop_k - (zc + 0.05)
wk, sk = larg(Pk, ztop_k, hk * 0.8)
# para a peça, procura h tal que a razão de altura bata: itera
s = 0.573
for _ in range(20):
    wp, sp = larg(Pp, ztop_p, hk * 0.8 / s); s = wk / wp
sp = Pp[Pp[:, 2] > ztop_p - hk * 0.8 / s]
t = np.array([(sk[:, 0].max() + sk[:, 0].min()) / 2 - s * (sp[:, 0].max() + sp[:, 0].min()) / 2,
              np.median(sk[:, 1]) - s * np.median(sp[:, 1]), ztop_k - s * ztop_p])
Pa = Pp * s + t
print('ESCALA', round(s, 4), 'T', t.round(4))
np.save('kumo_P.npy', Pk); np.save('kumo_T.npy', Tk); np.save('kumo_C.npy', Ck); np.save('kumo_N.npy', np.array([v.normal[:] for v in kumo.data.vertices]))
np.save('peca_P.npy', Pa); np.save('peca_T.npy', Tp); np.save('peca_C.npy', Cp if Cp is not None else np.zeros((len(Pa), 3)))
