"""Até onde cada olho pode olhar, medido com os ossos da cópia. Só leitura.
  blender -b <copia.blend> --python src/olhos_giro/alcance.py -- <pasta com pecas.npz, ou o v2.npz> <saida.json>
  Move controle_olhar, lê a rotação de olho.L/R e conta quanto da pupila fica à mostra: um ponto está escondido se há pele por cima dele, na linha que sai do centro do globo."""
import bpy, sys, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D, OUT = sys.argv[sys.argv.index('--') + 1:]; z = np.load(D if D.endswith('.npz') else D + '/pecas.npz'); r = bpy.data.objects['Kumo_Rig']; k = bpy.data.objects['Kumo']; SOBE = .0013
if r.animation_data: r.animation_data.action = None
for b in r.pose.bones: b.matrix_basis.identity()
for s in 'LR':                                                                                      # mede sem o freio da segunda versão
    if 'controle_olho.' + s in r.pose.bones: r.pose.bones['controle_olho.' + s]['sem_limite'] = 1.
r.update_tag(); bpy.context.view_layer.update(); e = k.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bv = BVHTree.FromPolygons([v.co.copy() for v in e.vertices], [tuple(p.vertices) for p in e.polygons])
t = np.radians(np.arange(0, 360, 6)); P = {}
for s in 'LR':                                                                                      # pontos espalhados por igual na pupila, em repouso
    I = z[s + '_I']; rp = z[s + '_rp'][np.arange(0, 360, 6)]; a = (np.sqrt((np.arange(12) + .5) / 12)[:, None] * rp).ravel(); f = np.tile(t, 12); peso = np.tile(rp ** 2, 12); P[s] = (np.cos(a)[:, None] * I[0] + (np.sin(a) * np.cos(f))[:, None] * I[1] + (np.sin(a) * np.sin(f))[:, None] * I[2], peso / peso.sum())
LADO = {}
def livre(p, d):                                                                                     # coberto = pele logo acima, ou saída de dentro da cabeça (face vista pelas costas)
    h = bv.ray_cast(p, d); return h[0] is None or (h[3] > .15 and h[1].dot(d) < 0)
def ver(x, y):
    r.pose.bones['controle_olhar'].location = (x, y, 0); bpy.context.view_layer.update(); o = {}
    for s in 'LR':
        b = r.pose.bones['olho.' + s]; q = np.array((b.matrix @ b.bone.matrix_local.inverted()).to_3x3()); c = z[s + '_c']; d = P[s][0] @ q.T; R = float(z[s + '_R']) + SOBE; viu = np.array([livre(Vector(c + v * R), Vector(v)) for v in d]); LADO[s] = (q @ z[s + '_I'][0])[0] - z[s + '_I'][0][0]; o[s] = (float((viu * P[s][1]).sum()), float(np.degrees(np.arccos(np.clip((np.trace(q) - 1) / 2, -1, 1)))))
    return o
ver(1, 0); assert LADO['L'] < 0 and LADO['R'] < 0                                                    # x positivo leva o olhar para -x, a direita do Kumo
DIR = {'direita': (1, 0), 'direita e cima': (.7071, .7071), 'cima': (0, 1), 'esquerda e cima': (-.7071, .7071), 'esquerda': (-1, 0), 'esquerda e baixo': (-.7071, -.7071), 'baixo': (0, -1), 'direita e baixo': (.7071, -.7071)}
o = ver(0, 0); R = {'à mostra em repouso (%)': {s: round(o[s][0] * 100, 1) for s in 'LR'}, 'limites [controle, graus que o olho gira]': {s: {} for s in 'LR'}, 'leitura': 'esquerda e direita são as do Kumo; x positivo do controle = direita; o controle vai até 5'}; curva = {}
for n, (x, y) in DIR.items():
    c = [ver(x * q, y * q) for q in np.arange(0, 5.01, .1)]; g = np.arange(0, 5.01, .1)
    for s in 'LR':
        v = np.array([i[s][0] for i in c]); gi = [i[s][1] for i in c]; l = {}
        for nome, corte in (('90% da pupila à mostra', .9), ('60%', .6), ('30%', .3)): m = np.where(v < corte)[0]; j = (m[0] - 1) if len(m) else len(v) - 1; l[nome] = [round(float(g[max(j, 0)]), 1), round(gi[max(j, 0)], 1)] if j >= 0 else [0, 0]
        R['limites [controle, graus que o olho gira]'][s][n] = l
json.dump(R, open(OUT, 'w'), indent=1, ensure_ascii=False); print('ALCANCE_OK', R['à mostra em repouso (%)'])
for s in 'LR':
    for n, l in R['limites [controle, graus que o olho gira]'][s].items(): print('ALC', s, n, l)
