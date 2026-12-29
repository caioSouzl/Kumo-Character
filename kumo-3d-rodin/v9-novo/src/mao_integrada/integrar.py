"""Integra a mão de cinco dedos (4 dedos + polegar) nos dois braços, numa cópia nova do e1e11.
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e11.blend --python src/mao_integrada/integrar.py -- <kumo_v9.blend> <saida.blend> <medidas.json>
  Esquerda: os pontos que a junção de 17/12 moveu voltam ao lugar. Direita: a mesma mão, espelhada e costurada no antebraço.
  Ossos: entra dedo4 (duas falanges por mão), entre dedo2 e dedo3. Ele ganha chaves iguais às do dedo2 nas ações que mexem os dedos. As curvas que já existiam não mudam. Recusa saída que já existe."""
import bpy, bmesh, sys, os, json, hashlib, numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, 'src/mao_integrada'); from costura import *
V9, SAI, REL = sys.argv[sys.argv.index('--') + 1:]; md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
assert md5(bpy.data.filepath) == '227e64d64007f1b7341c12524e50d42b', 'a base tem de ser o e1e11'; assert md5(V9) == 'e6b74eaa55d38d4058639ba4adcfa149', 'kumo_v9.blend diferente'; assert not os.path.exists(SAI) and 'experimental' in SAI
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV0 = len(me.vertices)
def vet(d, a, k, t=np.float64): v = np.empty(len(d) * k, t); d.foreach_get(a, v); return v.reshape(-1, k)
TIPOS = ('objects', 'meshes', 'materials', 'images', 'textures', 'node_groups', 'shape_keys', 'actions', 'armatures', 'collections', 'worlds', 'texts'); havia = {t: set(getattr(bpy.data, t)) for t in TIPOS}
with bpy.data.libraries.load(V9, link=False) as (de, pa): pa.meshes = [o for o in de.meshes]
velha = [m for m in pa.meshes if len(m.vertices) == NV0]; assert len(velha) == 1; antiga = vet(velha[0].vertices, 'co', 3); luz_v9 = vet(velha[0].vertices, 'normal', 3); bpy.data.batch_remove([x for t in TIPOS for x in getattr(bpy.data, t) if x not in havia[t]])
# ------------------------------------------------ contas
for s in 'LR':
    for f in '12': ob.vertex_groups.new(name=f'{NOVO}_{f}.{s}')
gn = [g.name for g in ob.vertex_groups]; F = [list(p.vertices) for p in me.polygons]; W = np.zeros((NV0, len(gn))); KB = me.shape_keys.key_blocks; hoje = vet(KB[0].data, 'co', 3); B = {b.name: np.array(b.matrix_local) for b in rig.data.bones}
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
muda = np.where(np.linalg.norm(antiga - hoje, axis=1) > 5e-4)[0]; cinco = hoje.copy(); cinco[muda] = antiga[muda]; k5, k3 = Kumo(cinco, F, W, gn, B), Kumo(hoje, F, W, gn, B); e = k5.mao('L'); assert set(muda) <= set(e.R) and len(e.pontas) == 5
W5 = pesos_do_dedo(e, W, gn, {2: 'dedo2', 3: NOVO}); muda_peso = np.where(np.abs(W5 - W).max(1) > 1e-6)[0]; assert set(muda_peso) <= set(e.R)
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
D = direita(k5, k3, W5, uvc, ilhas(), cor); idx = D['idx']; novos = set(idx)
# ------------------------------------------------ malha: os índices de fora da mão direita não mudam
forma0 = {k.name: vet(k.data, 'co', 3) - hoje for k in KB}; mexidos = sorted(set(idx) | set(muda.tolist())); assert all(np.abs(forma0[n][[i for i in mexidos if i < NV0]]).max() < 1e-7 for n in forma0), 'alguma forma mexe na mão'
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); mat = bm.faces[next(iter(D['tira']))].material_index; soltas = {x for x in bm.edges if not x.link_faces}; [bm.faces.remove(f) for f in [bm.faces[i] for i in D['tira']]]; [bm.edges.remove(x) for x in [x for x in bm.edges if not x.link_faces and x not in soltas]]
for s in range(len(D['co']) - NV0): bm.verts.new((0, 0, 0))
bm.verts.ensure_lookup_table(); bm.verts.index_update(); formas = [bm.verts.layers.shape[k] for k in bm.verts.layers.shape.keys()]; dl = bm.verts.layers.deform.verify(); ints = [bm.verts.layers.int[n] for n in bm.verts.layers.int.keys()]; fl = [bm.verts.layers.float[n] for n in bm.verts.layers.float.keys()]; copia = [([bm.verts[o][x] for x in ints], [bm.verts[o][x] for x in fl]) for o in D['origem']]
for i in muda.tolist():
    bm.verts[i].co = cinco[i]
    for l in formas: bm.verts[i][l] = Vector(cinco[i])
for i, w, (ci, cf) in zip(idx, D['W'], copia):
    v = bm.verts[i]; v.co = D['co'][i]; v[dl].clear()
    for l in formas: v[l] = Vector(D['co'][i])
    for g in np.where(w > 0)[0]: v[dl][int(g)] = float(w[g])
    for x, c in zip(ints, ci): v[x] = c
    for x, c in zip(fl, cf): v[x] = c
for i in muda_peso.tolist():
    d = bm.verts[i][dl]; d.clear()
    for g in np.where(W5[i] > 0)[0]: d[int(g)] = float(W5[i, g])
ul = bm.loops.layers.uv.active
for f, u in zip(D['faces'], D['uv']):
    n = bm.faces.new([bm.verts[i] for i in f]); n.material_index = mat; n.smooth = True
    for l, c in zip(n.loops, u): l[ul].uv = c
bm.to_mesh(me); bm.free(); me.update()
co = D['co'].copy(); co[muda] = cinco[muda]
for k in KB:                                                     # as formas ficam com o mesmo deslocamento de antes, exato
    c = co.copy(); c[:NV0] += np.where(np.isin(np.arange(NV0), mexidos)[:, None], 0, forma0[k.name]); k.data.foreach_set('co', c.astype(np.float32).ravel())
me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.update()
if me.attributes.get('custom_normal'): me.attributes.remove(me.attributes['custom_normal'])
me.update(); n = vet(me.vertices, 'normal', 3); calc = n.copy(); n[:NV0] = luz      # fora das mãos, a luz fica como estava
perto = set(muda.tolist()) | {j for i in muda.tolist() for j in k5.viz[i]}; difv9 = np.degrees(np.arccos(np.clip((luz_v9 * luz).sum(1), -1, 1)))[[i for i in e.R if i not in perto]]
esq = luz.copy(); esq[sorted(perto)] = luz_v9[sorted(perto)]; n[sorted(perto)] = luz_v9[sorted(perto)]   # os dedos que voltaram ao lugar voltam com a luz deles
m = np.clip(D['anda'] / .01, 0, 1)[:, None]; q = (1 - m) * (esq[D['origem']] @ D['A'].T) + m * calc[idx]; n[idx] = q / np.linalg.norm(q, axis=1)[:, None]
me.normals_split_custom_set_from_vertices(n.tolist())
# ------------------------------------------------ ossos
bases = {'dedo2': ossos_do_dedo(e, 2), NOVO: ossos_do_dedo(e, 3)}; bpy.context.view_layer.objects.active = rig; rig.hide_set(False); bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for n, (b0, b1, b2) in bases.items():
    for f, h, t in (('1', b0, b1), ('2', b1, b2)):
        x = eb.get(f'{n}_{f}.L') or eb.new(f'{n}_{f}.L'); x.use_connect = False; x.head, x.tail = Vector(h), Vector(t); y = (x.tail - x.head).normalized(); z = Vector((-1, 0, 0)); x.align_roll((z - y * z.dot(y)).normalized())
for s in 'LR':
    for f in '12':
        x, m = eb.get(f'{NOVO}_{f}.{s}') or eb.new(f'{NOVO}_{f}.{s}'), eb[f'dedo2_{f}.{s}']; x.parent = m.parent if f == '1' else eb[f'{NOVO}_1.{s}']
        for a in ('use_deform', 'inherit_scale', 'use_inherit_rotation', 'use_local_location', 'envelope_distance', 'head_radius', 'tail_radius', 'bbone_x', 'bbone_z', 'bbone_segments'): setattr(x, a, getattr(m, a))
A, b = Matrix(D['A'].tolist()), Vector(D['b'].tolist())
for x in [x for x in eb if x.name.endswith('.L') and x.name.startswith(('dedo', 'polegar'))]:
    r = eb[x.name[:-1] + 'R']; r.use_connect = False
for x in [x for x in eb if x.name.endswith('.L') and x.name.startswith(('dedo', 'polegar'))]:
    r = eb[x.name[:-1] + 'R']; r.head, r.tail = A @ x.head + b, A @ x.tail + b; r.align_roll(A @ x.z_axis)
for s in 'LR':
    for n in ('dedo1', 'dedo2', 'dedo3', NOVO, 'polegar'): eb[f'{n}_2.{s}'].use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')
for s in 'LR':
    for f in '12':
        a, p = rig.pose.bones[f'dedo2_{f}.{s}'], rig.pose.bones[f'{NOVO}_{f}.{s}']; p.rotation_mode = a.rotation_mode; p.color.palette = a.color.palette; rig.data.bones[p.name].color.palette = rig.data.bones[a.name].color.palette
        for c in a.constraints:
            q = p.constraints.new(c.type); q.name = c.name
            for r in c.bl_rna.properties:
                if not r.is_readonly and r.identifier not in ('name', 'type'): setattr(q, r.identifier, getattr(c, r.identifier))
# ------------------------------------------------ chaves: o dedo novo dobra junto com o do meio, em curvas dele
chaves = {}
for ac in bpy.data.actions:
    for l in ac.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for f in [f for f in cb.fcurves if 'pose.bones["dedo2_' in f.data_path]:
                    g = cb.fcurves.new(f.data_path.replace('dedo2_', NOVO + '_'), index=f.array_index); g.extrapolation = f.extrapolation; g.color_mode = f.color_mode; g.keyframe_points.add(len(f.keyframe_points))
                    for a, c in zip(f.keyframe_points, g.keyframe_points):
                        for r in ('co', 'interpolation', 'easing', 'handle_left_type', 'handle_right_type', 'handle_left', 'handle_right', 'type', 'amplitude', 'back', 'period'): setattr(c, r, getattr(a, r))
                    if f.group: g.group = cb.groups.get(f.group.name.replace('dedo2_', NOVO + '_')) or cb.groups.new(f.group.name.replace('dedo2_', NOVO + '_'))
                    chaves[ac.name] = chaves.get(ac.name, 0) + 1
R = {'luz da mao esquerda: v9 x hoje, fora dos dedos que voltaram (graus) [media, pior]': [round(float(difv9.mean()), 2), round(float(difv9.max()), 2)], 'pontos': [NV0, len(me.vertices)], 'faces': [len(F), len(me.polygons)], 'pontos da esquerda que voltaram ao lugar': len(muda), 'pontos da esquerda com peso refeito': len(muda_peso), 'pontos da mao direita': [D['solta'], len(idx)], 'triangulos da costura': D['vao'], 'faces da mao nova com a pintura antiga do braco [quantas, de]': D['pintura'], 'moldagem da borda: quanto a pele andou, no maximo (mm)': round(float(D['anda'].max() * 1000), 1), 'corte (mm acima do pulso) [braco, mao]': [CORTE_BRACO * 1000, CORTE_MAO * 1000], 'mais ossos por ponto': max(sum(g.weight > 0 for g in v.groups) for v in me.vertices), 'acoes com chaves do dedo novo': chaves, 'indices da mao direita': sorted(idx), 'indices da esquerda que mudaram': sorted(set(muda.tolist()) | set(muda_peso.tolist())), 'borda do braco': [int(i) for i in D['bordaA']], 'borda da mao': [int(i) for i in D['bordaB']]}
json.dump(R, open(REL, 'w'), indent=1, ensure_ascii=False); bpy.ops.wm.save_as_mainfile(filepath=SAI, copy=True, compress=True); print('INTEGRAR_OK', json.dumps({k: v for k, v in R.items() if 'indices' not in k and 'borda ' not in k}, ensure_ascii=False))
