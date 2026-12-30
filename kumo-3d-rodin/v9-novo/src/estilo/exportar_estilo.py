"""Dados da troca de cor e do contorno para a página do estúdio.
  blender -b V9-O/correcao/experimental/kumo_v9_O_exp_e1e14_estilo.blend --python src/estilo/exportar_estilo.py -- <saida.json>
Coordenadas como no GLB (x, z, -y). v: por vértice [x, y, z, distância, ruído, peso do contorno]; t: por triângulo [centro x, y, z, chegada, sorteio, olho]."""
import bpy, sys, json
o = bpy.data.objects['Kumo']; me = o.data; iris = bpy.data.objects['Kumo_Iris'].data; g = o.vertex_groups['contorno_peso'].index
def lista(m, nome):
    a = m.attributes[nome].data; v = [0.0] * len(a); a.foreach_get('value', v); return v
d, n = lista(me, 'cs_dist'), lista(me, 'cs_noise'); ft, fr, fo = lista(me, 'cs_facet_t'), lista(me, 'cs_facet_rand'), lista(me, 'cs_olho')
r = lambda x: round(x, 4); xyz = lambda p: [r(p.x), r(p.z), r(-p.y)]
V = []
for v in me.vertices:
    peso = next((x.weight for x in v.groups if x.group == g), 1.0); V += xyz(v.co) + [r(d[v.index]), r(n[v.index]), r(peso)]
me.calc_loop_triangles(); Tri = []
for t in me.loop_triangles:
    c = (me.vertices[t.vertices[0]].co + me.vertices[t.vertices[1]].co + me.vertices[t.vertices[2]].co) / 3; p = t.polygon_index; Tri += xyz(c) + [r(ft[p]), r(fr[p]), int(fo[p])]
json.dump({'v': V, 't': Tri, 'iris': r(lista(iris, 'cs_dist')[0])}, open(sys.argv[-1], 'w'), separators=(',', ':'))
print('EXPORTADO', len(V) // 6, 'vértices', len(Tri) // 6, 'triângulos', 'matriz', o.matrix_world.is_identity)
