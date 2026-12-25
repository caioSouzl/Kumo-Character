"""Espessura do pescoço seguindo a própria pele na inclinação lateral (só leitura; não salva o .blend).
Um corte em altura fixa mede outra fatia da pele quando o lado que fecha desce, e o pescoço afina para cima: parte da
"redução de perímetro" pode ser só a pele mais fina chegando àquela altura. Aqui cada vértice é seguido:
  espessura  distância do vértice ao eixo do neck (a linha do osso, no repouso e posado), em relação ao repouso, %
  desce      quanto o vértice desce, mm
por lado (esquerdo, direito, frente, trás) e faixa de altura de repouso (1,05 a 1,13).
blender -b <arquivo.blend> --python src/espessura_inclinacao_pescoco.py -- <saida.json>"""
import bpy, sys, math, json
import numpy as np
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index('--') + 1:][0]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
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
zerar(); R0 = deform(); h0, t0 = eixo(); D0 = dist(R0, h0, t0)
d = R0[:, :2] - h0[:2]; ang = np.degrees(np.arctan2(d[:, 0], -d[:, 1])) % 360   # 0 = frente, 90 = esquerda do Kumo (+x)
r = np.linalg.norm(d, axis=1)
LADOS = {'esquerdo': (60, 120), 'direito': (240, 300), 'frente': (330, 30), 'tras': (150, 210)}
def no_lado(a0, a1): return ((ang >= a0) | (ang < a1)) if a0 > a1 else ((ang >= a0) & (ang < a1))
R = {}
for nome, g in (('incl_esq_24', 24), ('incl_dir_24', -24)):
    zerar(); pb = rig.pose.bones['neck']; hh = pb.head.copy()
    pb.matrix = Matrix.Translation(hh) @ Matrix.Rotation(math.radians(g), 4, Vector((0, 1, 0))) @ Matrix.Translation(-hh) @ pb.matrix
    bpy.context.view_layer.update(); C = deform(); h, t = eixo(); D = dist(C, h, t)
    R[nome] = {}
    for lado, (a0, a1) in LADOS.items():
        R[nome][lado] = {}
        for z in (1.05, 1.07, 1.09, 1.11, 1.13):
            s = no_lado(a0, a1) & (np.abs(R0[:, 2] - z) < 0.01) & (r < 0.22)
            if s.sum() < 2: continue
            R[nome][lado][f'{z:.2f}'] = {'vertices': int(s.sum()), 'espessura_%': round(float(np.mean(D[s] / D0[s] - 1) * 100), 1),
                                         'espessura_min_%': round(float(np.min(D[s] / D0[s] - 1) * 100), 1),
                                         'desce_mm': round(float(np.mean(R0[s, 2] - C[s, 2]) * 1000), 1)}
zerar(); json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False); print('ESP_OK')
