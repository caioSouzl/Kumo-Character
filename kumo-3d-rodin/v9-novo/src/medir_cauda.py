"""Medidas da cauda para o contrato de revisão (método THE LOOP do watch-skill: critérios fixos, checagem determinística).
  blender -b x.blend --python src/medir_cauda.py -- <saida.json>
Mede no repouso (enrolada, quadro 1) e na pose reta (quadro 36 de Cauda_Esticar):
  - afundado: menor razão raio do vértice / mediana do anel, na base do TUBO da cauda (do primeiro anel, propriedade
    'cauda_tubo_ini' do objeto, até 0,45 m); a pele do quadril antes do tubo não entra (aprovado pelo Caio em 12/12);
  - dobras: pares de faces vizinhas da cauda com normais opostas (dot < -0.3), na pose reta;
  - reta: desvio máximo do eixo (cabeças dos ossos tail_05..26) em relação à reta que melhor os ajusta;
  - direção: ângulo da corda tail_05 -> ponta em relação a +Y (vista de cima) e inclinação vertical;
  - chão: altura mínima da superfície da cauda na pose reta;
  - malha: triângulos, arestas não-manifold, ossos por vértice.
"""
import bpy, bmesh, sys, json, math
import numpy as np

OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']; o = bpy.data.objects['Kumo']
TB = [f'tail_{i:02d}' for i in range(1, 27)]
b0 = bmesh.new(); b0.from_mesh(o.data); b0.verts.ensure_lookup_table(); b0.faces.ensure_lookup_table()
lc = b0.verts.layers.int.get('cauda'); ls = b0.verts.layers.float.get('sv')
CAUDA = np.array([bool(v[lc]) for v in b0.verts]); SV = np.array([v[ls] for v in b0.verts])
r = {}
r['triangulos'] = sum(len(f.verts) - 2 for f in b0.faces)
r['nao_manifold'] = sum(1 for e in b0.edges if not e.is_manifold)
r['max_ossos_por_vertice'] = max(sum(1 for g in v.groups if g.weight > 0) for v in o.data.vertices)
FT = [f.index for f in b0.faces if all(CAUDA[v.index] for v in f.verts)]
VIZ = []
for fi in FT:
    for e in b0.faces[fi].edges:
        for g in e.link_faces:
            if g.index > fi and all(CAUDA[v.index] for v in g.verts): VIZ.append((fi, g.index))


def avaliar(acao, fr):
    rig.animation_data_create(); rig.animation_data.action = acao; sc.frame_set(fr); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh()
    co = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])
    me.calc_loop_triangles()
    N = {}
    for p in me.polygons: N[p.index] = np.array((o.matrix_world.to_3x3() @ p.normal)[:])
    H = np.array([(rig.matrix_world @ rig.pose.bones[b].head)[:] for b in TB] + [(rig.matrix_world @ rig.pose.bones[TB[-1]].tail)[:]])
    o.evaluated_get(dg).to_mesh_clear()
    return co, N, H


def dist_eixo(p, H):
    best = 9.0
    for a_, b_ in zip(H[:-1], H[1:]):
        d = b_ - a_; t = np.clip((p - a_) @ d / (d @ d), 0, 1); best = min(best, float(np.linalg.norm(p - a_ - t * d)))
    return best


TUBO0 = float(o.get('cauda_tubo_ini', 0.0))


def afundado(co, H):
    m = CAUDA & (SV >= TUBO0 - 1e-6) & (SV < TUBO0 + 0.45)
    R = np.array([dist_eixo(p, H) for p in co[m]]); s_ = SV[m]; piores = []
    for a in np.arange(TUBO0, TUBO0 + 0.45, 0.03):
        k = (s_ >= a) & (s_ < a + 0.03)
        if k.sum() < 12: continue
        med = np.median(R[k]); piores.append(float(R[k].min() / med))
    return round(min(piores), 3) if piores else None


def afundado_anel(co):   # mesmo critério, mas cada anel medido em volta do próprio centro (não da linha dos ossos)
    piores = []
    for x in sorted(set(np.round(SV[CAUDA & (SV >= TUBO0 - 1e-6) & (SV < TUBO0 + 0.45)], 4))):
        k = np.where(CAUDA & (np.abs(SV - x) < 1e-4))[0]
        if len(k) < 12: continue
        P = co[k]; c = P.mean(0); n = np.linalg.svd(P - c)[2][2]; Q = (P - c) - np.outer((P - c) @ n, n)
        r_ = np.linalg.norm(Q, axis=1); piores.append(float(r_.min() / np.median(r_)))
    return round(min(piores), 3) if piores else None


ac = bpy.data.actions['Cauda_Esticar']
co1, N1, H1 = avaliar(ac, 1)
r['afundado_anel_repouso'] = afundado_anel(co1)
r['tubo_ini_m'] = round(TUBO0, 3)
r['afundado_tubo_repouso'] = afundado(co1, H1)
co, N, H = avaliar(ac, 36)
r['afundado_tubo_reta'] = afundado(co, H)
r['afundado_anel_reta'] = afundado_anel(co)
r['dobras_reta'] = sum(1 for a_, b_ in VIZ if N[a_] @ N[b_] < -0.3)
r['dobras_repouso'] = sum(1 for a_, b_ in VIZ if N1[a_] @ N1[b_] < -0.3)
P = H[4:]; c = P.mean(0); u, s, vt = np.linalg.svd(P - c); d = vt[0]
if d @ (P[-1] - P[0]) < 0: d = -d
r['reta_desvio_max_m'] = round(float(max(np.linalg.norm((p - c) - d * ((p - c) @ d)) for p in P)), 4)
ch = H[-1] - H[4]
r['direcao_graus_de_tras'] = round(abs(math.degrees(math.atan2(ch[0], ch[1]))), 2)
r['inclinacao_graus'] = round(math.degrees(math.atan2(ch[2], math.hypot(ch[0], ch[1]))), 2)
r['chao_min_m'] = round(float(co[CAUDA][:, 2].min()), 3)
json.dump(r, open(OUT, 'w'), indent=1); print('MEDIDAS', r)
