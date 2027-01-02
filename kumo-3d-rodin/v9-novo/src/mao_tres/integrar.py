"""Mão de 3 dedos + polegar igual nos dois braços, numa cópia nova do e1e11.
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e11.blend --python src/mao_tres/integrar.py -- <saida.blend> <medidas.json>
  A mão direita não muda: ela já tem 3 dedos + polegar. A esquerda (dois dedos juntados em 17/12, um deles sem osso) sai e entra a direita, espelhada e costurada no antebraço.
  Nenhum osso novo: os dos dedos da esquerda passam a ser o espelho dos da direita. Nenhuma curva de animação muda. Recusa saída que já existe."""
import bpy, bmesh, sys, os, json, hashlib, numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, 'src/mao_integrada'); from costura import *
SAI, REL = sys.argv[sys.argv.index('--') + 1:]; md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
assert md5(bpy.data.filepath) == '227e64d64007f1b7341c12524e50d42b', 'a base tem de ser o e1e11'; assert not os.path.exists(SAI) and 'experimental' in SAI
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV0 = len(me.vertices)
def vet(d, a, k, t=np.float64): v = np.empty(len(d) * k, t); d.foreach_get(a, v); return v.reshape(-1, k)
# ------------------------------------------------ contas
gn = [g.name for g in ob.vertex_groups]; F = [list(p.vertices) for p in me.polygons]; W = np.zeros((NV0, len(gn))); KB = me.shape_keys.key_blocks; hoje = vet(KB[0].data, 'co', 3); B = {b.name: np.array(b.matrix_local) for b in rig.data.bones}
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
k3 = Kumo(hoje, F, W, gn, B); assert len(k3.mao('R').pontas) == 4
uvl = me.uv_layers[0]; uv = vet(uvl.data, 'uv', 2); uvc = [uv[p.loop_start:p.loop_start + p.loop_total] for p in me.polygons]
def ilhas():
    pai = list(range(len(F))); q = {}
    def r(x):
        while pai[x] != x: pai[x] = pai[pai[x]]; x = pai[x]
        return x
    for n, f in enumerate(F):
        c = [(v, *np.round(u, 5)) for v, u in zip(f, uvc[n])]
        for a, b in zip(c, c[1:] + c[:1]): pai[r(n)] = r(q.setdefault(tuple(sorted((a, b))), n))
    return [r(n) for n in range(len(F))]
img = bpy.data.images['texture_diffuse']; lx, ly = img.size; px = np.empty(lx * ly * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(ly, lx, 4)[:, :, :3]; cor = lambda u: px[int(np.clip(u[1] * ly, 0, ly - 1)), int(np.clip(u[0] * lx, 0, lx - 1))]
luz = vet(me.vertices, 'normal', 3)                              # direção da luz guardada em cada ponto: não é a que o Blender calcula, foi alisada à mão
D = direita(k3, k3, W, uvc, ilhas(), cor, 'R', 'L'); idx = D['idx']; org = D['origem'] + [D['origem'][0]] * 0
for x, y in D['meios']: org.append(org[x])
# ------------------------------------------------ malha: os índices de fora da mão esquerda não mudam
forma0 = {k.name: vet(k.data, 'co', 3) - hoje for k in KB}; mexidos = sorted(set(idx) | set(org)); assert all(np.abs(forma0[n][[i for i in mexidos if i < NV0]]).max() < 1e-7 for n in forma0), 'alguma forma mexe na mão'
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); mat = bm.faces[next(iter(D['tira']))].material_index; soltas = {x for x in bm.edges if not x.link_faces}; [bm.faces.remove(f) for f in [bm.faces[i] for i in D['tira']]]; [bm.edges.remove(x) for x in [x for x in bm.edges if not x.link_faces and x not in soltas]]
for s in range(len(D['co']) - NV0): bm.verts.new((0, 0, 0))
bm.verts.ensure_lookup_table(); bm.verts.index_update(); formas = [bm.verts.layers.shape[k] for k in bm.verts.layers.shape.keys()]; dl = bm.verts.layers.deform.verify(); ints = [bm.verts.layers.int[n] for n in bm.verts.layers.int.keys()]; fl = [bm.verts.layers.float[n] for n in bm.verts.layers.float.keys()]; copia = [([bm.verts[o][x] for x in ints], [bm.verts[o][x] for x in fl]) for o in org]
for i, w, (ci, cf) in zip(idx, D['W'], copia):
    v = bm.verts[i]; v.co = D['co'][i]; v[dl].clear()
    for l in formas: v[l] = Vector(D['co'][i])
    for g in np.where(w > 0)[0]: v[dl][int(g)] = float(w[g])
    for x, c in zip(ints, ci): v[x] = c
    for x, c in zip(fl, cf): v[x] = c
ul = bm.loops.layers.uv.active
for f, u in zip(D['faces'], D['uv']):
    n = bm.faces.new([bm.verts[i] for i in f]); n.material_index = mat; n.smooth = True
    for l, c in zip(n.loops, u): l[ul].uv = c
bm.to_mesh(me); bm.free(); me.update()
co = D['co'].copy(); mexidos = sorted(idx)
for k in KB:                                                     # as formas ficam com o mesmo deslocamento de antes, exato
    c = co.copy(); c[:NV0] += np.where(np.isin(np.arange(NV0), mexidos)[:, None], 0, forma0[k.name]); k.data.foreach_set('co', c.astype(np.float32).ravel())
me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.update()
if me.attributes.get('custom_normal'): me.attributes.remove(me.attributes['custom_normal'])
me.update(); n = vet(me.vertices, 'normal', 3); calc = n.copy(); n[:NV0] = luz      # fora das mãos, a luz fica como estava
no = len(D['origem']); m = np.clip(D['anda'] / .01, 0, 1)[:, None]; q = (1 - m) * (luz[D['origem']] @ D['A'].T) + m * calc[idx[:no]]; q = [v / np.linalg.norm(v) for v in q]
for x, y in D['meios']: v = q[x] + q[y]; q.append(v / np.linalg.norm(v))
n[idx] = np.array(q)
me.normals_split_custom_set_from_vertices(n.tolist())
# ------------------------------------------------ ossos
bpy.context.view_layer.objects.active = rig; rig.hide_set(False); bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
A, b = Matrix(D['A'].tolist()), Vector(D['b'].tolist())
for x in [x for x in eb if x.name.endswith('.R') and x.name.startswith(('dedo', 'polegar'))]:
    r = eb[x.name[:-1] + 'L']; r.use_connect = False
for x in [x for x in eb if x.name.endswith('.R') and x.name.startswith(('dedo', 'polegar'))]:
    r = eb[x.name[:-1] + 'L']; r.head, r.tail = A @ x.head + b, A @ x.tail + b; r.align_roll(A @ x.z_axis)
for n in ('dedo1', 'dedo2', 'dedo3', 'polegar'): eb[f'{n}_2.L'].use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')
R = {'pontos': [NV0, len(me.vertices)], 'faces': [len(F), len(me.polygons)], 'pontos da mao esquerda [antes, copiados da direita, no meio de arestas]': [D['solta'], no, len(D['meios'])], 'triangulos da costura': D['vao'], 'faces da mao nova com a pintura antiga do braco [quantas, de]': D['pintura'], 'moldagem da borda: quanto a pele andou, no maximo (mm)': round(float(D['anda'].max() * 1000), 1), 'corte (mm acima do pulso) [braco, mao]': [CORTE_BRACO * 1000, CORTE_MAO * 1000], 'pontas da mao esquerda nova': len(Kumo(co, [list(p.vertices) for p in me.polygons], np.array([[dict((g.group, g.weight) for g in v.groups).get(i, 0) for i in range(len(gn))] for v in me.vertices]), gn, {b.name: np.array(b.matrix_local) for b in rig.data.bones}).mao('L').pontas), 'indices da mao trocada': sorted(idx), 'borda do braco': [int(i) for i in D['bordaA']]}
json.dump(R, open(REL, 'w'), indent=1, ensure_ascii=False); bpy.ops.wm.save_as_mainfile(filepath=SAI, copy=True, compress=True); print('TRES_OK', json.dumps({k: v for k, v in R.items() if 'indices' not in k and 'borda ' not in k}, ensure_ascii=False))
