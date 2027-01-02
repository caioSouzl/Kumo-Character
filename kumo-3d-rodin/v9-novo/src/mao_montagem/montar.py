"""Montagem visual da mão de cinco dedos, numa cópia nova do e1e11.
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e11.blend --python src/mao_montagem/montar.py -- <kumo_v9.blend> <saida.blend> <medidas.json>
  Só acrescenta quatro objetos soltos na coleção Montagem_mao_5: a mão esquerda original (4 dedos + polegar, do kumo_v9.blend) e o espelho dela no pulso direito, na pose de repouso e abertas. O Kumo, os ossos, os pesos, as formas e as ações não mudam. Recusa saída que já existe."""
import bpy, bmesh, sys, os, json, hashlib, numpy as np
sys.path.insert(0, 'src/mao_montagem'); from mao5 import Kumo, alinha
V9, SAI, REL = sys.argv[sys.argv.index('--') + 1:]; md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
assert md5(bpy.data.filepath) == '227e64d64007f1b7341c12524e50d42b', 'a base tem de ser o e1e11'; assert md5(V9) == 'e6b74eaa55d38d4058639ba4adcfa149', 'kumo_v9.blend diferente'; assert not os.path.exists(SAI) and 'experimental' in SAI
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
def coords(d): c = np.empty(len(d) * 3); d.foreach_get('co', c); return c.reshape(-1, 3)
TIPOS = ('objects', 'meshes', 'materials', 'images', 'textures', 'node_groups', 'shape_keys', 'actions', 'armatures', 'collections', 'worlds', 'texts'); havia = {t: set(getattr(bpy.data, t)) for t in TIPOS}
with bpy.data.libraries.load(V9, link=False) as (de, pa): pa.meshes = [o for o in de.meshes]
velha = [m for m in pa.meshes if len(m.vertices) == len(me.vertices)]; assert len(velha) == 1, [len(m.vertices) for m in pa.meshes]; antiga = coords(velha[0].vertices)
bpy.data.batch_remove([x for t in TIPOS for x in getattr(bpy.data, t) if x not in havia[t]])   # do arquivo antigo só interessam as posições
hoje = coords(me.shape_keys.key_blocks[0].data); muda = np.where(np.linalg.norm(antiga - hoje, axis=1) > 5e-4)[0]; W = np.zeros((len(hoje), len(ob.vertex_groups)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
F = [list(p.vertices) for p in me.polygons]; gn = [g.name for g in ob.vertex_groups]; B = {b.name: np.array(b.matrix_local) for b in rig.data.bones}; cinco = hoje.copy(); cinco[muda] = antiga[muda]
k5, k3 = Kumo(cinco, F, W, gn, B), Kumo(hoje, F, W, gn, B); e, eh, d = k5.mao('L'), k3.mao('L'), k3.mao('R'); assert set(muda) <= set(e.R); A, b, res = alinha(e, d)
col = bpy.data.collections.new('Montagem_mao_5'); bpy.context.scene.collection.children.link(col)
def objeto(nome, m, xyz, vira):
    n = me.copy(); n.name = nome; o = bpy.data.objects.new(nome, n); col.objects.link(o)
    if n.shape_keys: o.shape_key_clear()
    o.animation_data_clear(); n.animation_data_clear()
    c = hoje.copy(); c[m.R] = xyz; n.vertices.foreach_set('co', c.ravel()); bm = bmesh.new(); bm.from_mesh(n); bm.verts.ensure_lookup_table(); fica = set(m.R); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in fica], context='VERTS')
    if vira: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(n); bm.free(); n.update(); o['origem'] = 'mao esquerda do kumo_v9.blend' + (', espelhada' if vira else ''); return o
mundo = lambda m, Z: Z @ m.M + m.o
ab = mundo(e, e.abre()); O = [objeto('Mao5_esquerda', e, cinco[e.R], 0), objeto('Mao5_direita', e, cinco[e.R] @ A.T + b, 1), objeto('Mao5_esquerda_aberta', e, ab, 0), objeto('Mao5_direita_aberta', e, ab @ A.T + b, 1)]
for o in O[2:]: o.hide_render = o.hide_viewport = True
def pesos(m):
    out = []
    for j, p in enumerate(m.pontas):
        i = [r for r, x, w in zip(m.R, m.D[:, j], m.dono) if w == j and x < .045]; w = W[i].sum(0); w /= w.sum(); out.append({gn[x]: round(float(w[x]), 2) for x in np.argsort(-w)[:3] if w[x] > .02})
    return out
def volta(m, h):
    c = m.k.co[m.R][np.abs(m.t + h) < .02]; ax = m.k.eixo('forearm.' + m.l); q = c - c.mean(0); q -= np.outer(q @ ax, ax); return round(float(np.linalg.norm(q, axis=1).mean() * 2000), 1)
def dist(m): c = m.k.co[m.pontas[1:]]; return [round(float(np.linalg.norm(x - y) * 1000), 1) for x, y in zip(c[1:], c[:-1])]
ossos = lambda l: sorted({n.split('_')[0] for n in B if n.endswith('.' + l) and n.startswith(('dedo', 'polegar'))})
M = {'mm entre pontas vizinhas (sem o polegar)': {}, 'pontas na malha (com o polegar)': {}, 'osso que move cada ponta (polegar primeiro)': {}, 'punho ate a ponta, pela pele (mm)': {}}
for n, m in (('esquerda original', e), ('esquerda hoje', eh), ('direita hoje', d)):
    for ch, v in zip(M, (dist(m), len(m.pontas), pesos(m), [round(m.dw[p] * 1000) for p in m.pontas])): M[ch][n] = v
M.update({'dedos com ossos proprios': {'esquerda': ossos('L'), 'direita': ossos('R')}, 'pontos que a juncao de 17/12 moveu': len(muda), 'alinhamento: distancia que sobra (mm) [pulso, 3 cm acima, 6 cm acima, polegar, primeiro dedo, ultimo dedo]': res.round(1).tolist(), 'largura media no pulso (mm)': {'copia': volta(e, 0), 'direita hoje': volta(d, 0)}, 'largura media 6 cm acima (mm)': {'copia': volta(e, .06), 'direita hoje': volta(d, .06)}, 'pontos da copia': len(e.R), 'pontos da mao direita hoje': len(d.R)})
json.dump(M, open(REL, 'w'), indent=1, ensure_ascii=False); bpy.ops.wm.save_as_mainfile(filepath=SAI, copy=True, compress=True); print('MONTAR_OK', json.dumps(M, ensure_ascii=False))
