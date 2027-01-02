"""Borda do olho lisa. Corta a malha na linha lisa da borda pintada e acerta a altura só em volta dela. Usado por montar.py.
  O corte não muda a forma: os pontos novos nascem em cima das faces. Depois, dentro da linha o globo desce até a esfera; fora, a pele sobe logo.
  A direção da luz (normais) é copiada do e1e13, ponto a ponto, para o Kumo parado receber a mesma luz."""
import bpy, bmesh, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc


def plano(E, d): a = np.arccos(np.clip(d @ E[0], -1, 1)); k = a / np.maximum(np.sin(a), 1e-9); return d @ E[1] * k, d @ E[2] * k


def alisa(ob, z, h0=.0013, passo=.018, subida=.6):
    me = ob.data; pal = {g.index for g in ob.vertex_groups if g.name.startswith('palpebra')}; velho = me.copy(); nv = [c.vector.copy() for c in velho.corner_normals]; n0 = len(me.vertices); rel = {}
    faces = [p for p in velho.polygons if not any(g.group in pal and g.weight > 0 for v in p.vertices for g in velho.vertices[v].groups)]; bv = BVHTree.FromPolygons([v.co for v in velho.vertices], [tuple(p.vertices) for p in faces])
    def s_de(q, s):                                                                                # distância (m) até a linha: negativa dentro do olho
        d = np.asarray(q) - z[s + '_c']; r = np.linalg.norm(d, axis=-1); X, Y = plano(z[s + '_E'], d / r[..., None]); t = np.degrees(np.arctan2(Y, X)) % 360; rm = z[s + '_rm']; return (np.hypot(X, Y) - np.interp(t, np.arange(361), np.append(rm, rm[0]))) * float(z[s + '_R']), r - float(z[s + '_R'])
    bm = bmesh.new(); bm.from_mesh(me); df = bm.verts.layers.deform.active; ok = lambda v, s: (Vector(z[s + '_c']) - v.co).length < float(z[s + '_R']) + .10 and not any(g in pal and w > 0 for g, w in v[df].items()) and (v.co - Vector(z[s + '_c'])).dot(Vector(z[s + '_E'][0])) > .02
    for s in 'LR':
        for _ in range(4):
            bm.edges.ensure_lookup_table(); es = []
            for e in bm.edges:
                if e.calc_length() > passo and ok(e.verts[0], s) and ok(e.verts[1], s):
                    a, b = e.verts[0].co, e.verts[1].co; q = np.array([a.lerp(b, t) for t in np.linspace(0, 1, 9)]); k, r = s_de(q, s)
                    if (abs(k).min() < .002 or k.min() * k.max() < 0) and r.min() > -.03: es.append(e)
            if not es: break
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='BEAUTY')
        corte = []
        for e in list(bm.edges):
            if not (ok(e.verts[0], s) and ok(e.verts[1], s)): continue
            a, b = e.verts[0].co.copy(), e.verts[1].co.copy(); (ka, kb), _ = s_de(np.array([a, b]), s)
            if ka * kb >= 0 or min(abs(ka), abs(kb)) < .0004: continue
            lo, hi = 0., 1.
            for _ in range(18):
                m = (lo + hi) / 2; km = s_de(np.array([a.lerp(b, m)]), s)[0][0]; lo, hi = (m, hi) if km * ka > 0 else (lo, m)
            corte.append(bmesh.utils.edge_split(e, e.verts[0], lo)[1])
        na = corte + [v for v in bm.verts if ok(v, s) and abs(s_de(np.array([v.co]), s)[0][0]) < .0004]; bmesh.ops.connect_verts(bm, verts=list(set(na))); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me); bm.free(); me.update(); KB = me.shape_keys.key_blocks; pele = np.array([not any(g.group in pal and g.weight > 0 for g in v.groups) for v in me.vertices]); co = np.array([v.co for v in me.vertices]); assert np.allclose(co, np.array([d.co for d in KB[0].data]), atol=1e-6)
    muda = np.zeros(len(co), bool)
    for s in 'LR':
        c, R, E = z[s + '_c'], float(z[s + '_R']), z[s + '_E']; k, r = s_de(co, s); perto = pele & (abs(r) < .08) & (np.linalg.norm(co - c, axis=1) > 0) & ((co - c) @ E[0] > .02); dentro = perto & (k <= .0004) & (k > -.5) & (r < .035)
        alvo = r.copy(); alvo[dentro] = np.minimum(r[dentro], np.interp(k[dentro], [-.004, 0], [0, h0])); linha = perto & (abs(k) < .0004); alvo[linha] = h0; fora = perto & (k > .0004) & (k < .03); alvo[fora] = np.maximum(r[fora], h0 + subida * k[fora] * np.clip((.03 - k[fora]) / .015, 0, 1)); dv = alvo - r; dv[dv < -.010] = 0                                             # ponto lá em cima da parede não desce
        i = np.where(abs(dv) > 1e-6)[0]; muda[i] = True; u = (co[i] - c) / np.linalg.norm(co[i] - c, axis=1)[:, None]
        rel[s] = {'pontos do globo ajustados': int((dentro & (abs(dv) > 1e-6)).sum()), 'globo: quanto desce no pior ponto (mm)': round(float(-dv[dentro].min()) * 1000, 1), 'pele em volta: pontos ajustados': int((fora & (abs(dv) > 1e-6)).sum()), 'pele em volta: quanto sobe no pior ponto (mm)': round(float(dv[fora].max()) * 1000, 1), 'até onde vai o ajuste, fora do olho (mm)': round(float(k[fora & (abs(dv) > 1e-6)].max(initial=0)) * 1000, 1)}
        for b in KB:
            for j, w in zip(i, u * dv[i][:, None]): b.data[int(j)].co += Vector(w)
        for j, w in zip(i, u * dv[i][:, None]): me.vertices[int(j)].co += Vector(w)
    co2 = np.array([v.co for v in me.vertices]); area = lambda q, p: np.cross(q[p[1]] - q[p[0]], q[p[2]] - q[p[0]]); viradas = [p.index for p in me.polygons if muda[list(p.vertices)].any() and np.dot(area(co, p.vertices), area(co2, p.vertices)) < 0]; rel['faces viradas pelo ajuste'] = len(viradas)
    # luz do e1e13: canto antigo intocado = igual; o resto lê a face antiga no mesmo lugar
    ant = {(p_, v): nv[l] for p_, pp in enumerate(velho.polygons) for v, l in zip(pp.vertices, pp.loop_indices)}; mapa = {tuple(sorted(p.vertices)): p.index for p in velho.polygons}; N = [None] * len(me.loops); novos = 0
    for p in me.polygons:
        q = mapa.get(tuple(sorted(p.vertices))) if max(p.vertices) < n0 else None
        if q is not None:
            for v, l in zip(p.vertices, p.loop_indices): N[l] = ant[(q, v)]
            continue
        novos += 1; mid = Vector(np.mean([co[v] for v in p.vertices], 0)); f = faces[bv.find_nearest(mid)[2]]; cs = [velho.vertices[v].co for v in f.vertices]   # face antiga de onde esta saiu
        for v, l in zip(p.vertices, p.loop_indices): w = poly_3d_calc(cs, Vector(co[v])); N[l] = sum((nv[x] * y for x, y in zip(f.loop_indices, w)), Vector()).normalized()
    me.normals_split_custom_set(N); bpy.data.meshes.remove(velho); rel['pontos a mais na malha'] = len(me.vertices) - n0; rel['faces novas'] = novos; return rel
