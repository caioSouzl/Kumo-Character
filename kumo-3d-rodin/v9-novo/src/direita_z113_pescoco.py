"""Inclinação do pescoço para a direita, região z 1,13 do lado direito (o lado que fecha): vértice a vértice (só leitura).
Para a inclinação de 8, 16 e 24° (cabeça estabilizada), em cada vértice do lado direito com z de repouso entre 1,115 e 1,145:
  espessura  distância ao eixo do neck, em relação ao repouso, %
  desce      mm
  pesos      chest, neck, head e shoulder.R
  e o encolhimento das arestas que saem dele (pior aresta, %)
blender -b <arquivo.blend> --python src/direita_z113_pescoco.py -- <saida.json>"""
import bpy, sys, math, json
import numpy as np
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index('--') + 1:][0]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices)
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    for c in pb.constraints: c.mute = not (pb.name == 'head' and c.type == 'COPY_ROTATION')
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)
def eixo():
    pb = rig.pose.bones['neck']; return np.array(pb.head), np.array(pb.tail)
def dist(C, h, t):
    u = (t - h) / np.linalg.norm(t - h); d = C - h; return np.linalg.norm(d - np.outer(d @ u, u), axis=1)
gi = {g.index: g.name for g in ob.vertex_groups}; W = {n: np.zeros(NV) for n in ('chest', 'neck', 'head', 'shoulder.R')}
for v in me.vertices:
    for g in v.groups:
        if gi[g.group] in W: W[gi[g.group]][v.index] = g.weight
E = np.array([e.vertices[:] for e in me.edges])
zerar(); R0 = deform(); h0, t0 = eixo(); D0 = dist(R0, h0, t0); L0 = np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1)
d = R0[:, :2] - h0[:2]; ang = np.degrees(np.arctan2(d[:, 0], -d[:, 1])) % 360; r = np.linalg.norm(d, axis=1)
sel = np.where((ang >= 225) & (ang < 315) & (R0[:, 2] > 1.115) & (R0[:, 2] < 1.145) & (r < 0.22))[0]
R = {'vertices': {int(i): {'z': round(float(R0[i, 2]), 3), 'angulo': round(float(ang[i]), 0),
                           'pesos': {n: round(float(W[n][i]), 3) for n in W}} for i in sel}, 'poses': {}}
for g in (8, 16, 24):
    zerar(); pb = rig.pose.bones['neck']; hh = pb.head.copy()
    pb.matrix = Matrix.Translation(hh) @ Matrix.Rotation(math.radians(-g), 4, Vector((0, 1, 0))) @ Matrix.Translation(-hh) @ pb.matrix
    bpy.context.view_layer.update(); C = deform(); h, t = eixo(); D = dist(C, h, t)
    L = np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1) / L0 - 1
    pior = np.zeros(NV); np.minimum.at(pior, E[:, 0], L); np.minimum.at(pior, E[:, 1], L)
    R['poses'][f'incl_dir_{g}'] = {
        'media_espessura_%': round(float(np.mean(D[sel] / D0[sel] - 1) * 100), 1),
        'por_vertice': {int(i): {'espessura_%': round(float((D[i] / D0[i] - 1) * 100), 1), 'desce_mm': round(float((R0[i, 2] - C[i, 2]) * 1000), 1),
                                 'pior_aresta_%': round(float(pior[i] * 100), 1)} for i in sel}}
zerar(); json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False); print('Z113_OK', len(sel))
