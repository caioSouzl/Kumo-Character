"""Fotos rápidas das pernas (Workbench) em quadros de animação. Só leitura: nada é salvo no .blend.
blender -b <arquivo.blend> --python src/pernas/fotos_pernas.py -- <pasta> <rotulo> [semfk] [pesos=<pesos.npz>] vis=ladoD,ladoE,... <Animacao:k> ...
  k conta a partir do primeiro quadro da ação; a pose é zerada antes de cada ação. 'semfk': simula, só na memória, a ação sem as
  chaves de coxa e canela (o IK resolve a perna a partir do repouso). 'pesos=': troca os pesos só na memória, para mostrar uma simulação.
  Cada foto sai em argila e em mapa de esticamento
  (vermelho cheio = +100%, azul cheio = -60%)."""
import bpy, sys, os
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; SF = 'semfk' in a; V = next(x[4:].split(',') for x in a if x.startswith('vis='))
PES = next((x[6:] for x in a if x.startswith('pesos=')), None); a = [x for x in a if x != 'semfk' and not x.startswith(('vis=', 'pesos='))]; PASTA, ROT, POSES = a[0], a[1], a[2:]; os.makedirs(PASTA, exist_ok=True)
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; sc = bpy.context.scene; NV = len(me.vertices); rig.animation_data_create()

if PES:
    q = np.load(PES); Wn = q['W']; gw = [str(x) for x in q['gnomes']]; W0 = np.zeros_like(Wn); vg = [ob.vertex_groups[n] for n in gw]; ix = {g.index: k for k, g in enumerate(vg)}
    for v in me.vertices:
        for e in v.groups:
            if e.group in ix: W0[v.index, ix[e.group]] = e.weight
    for i, k in np.argwhere(np.abs(Wn - W0) > 1e-5): vg[k].add([int(i)], float(Wn[i, k]), 'REPLACE')


def curvas(ac): return [f for l in ac.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]


def pose(p):
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    if p == 'repouso': return
    n, k = p.split(':'); ac = bpy.data.actions[n]
    if SF:
        for f in curvas(ac):
            if any(f'"{b}.{s}"' in f.data_path for b in ('thigh', 'shin') for s in 'LR'): f.mute = True
    rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; sc.frame_set(int(ac.frame_range[0]) + int(k))


def deform():
    eo = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = eo.to_mesh(); c = np.empty(NV * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)


pose('repouso'); C0 = deform(); E = np.array([e.vertices[:] for e in me.edges]); L0 = np.linalg.norm(C0[E[:, 0]] - C0[E[:, 1]], axis=1); OK = L0 >= 0.005
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.show_shadows = False; sh.color_type = 'VERTEX'
sc.render.resolution_x = sc.render.resolution_y = 480; sc.view_settings.view_transform = 'Standard'; sc.display.render_aa = '8'
ca = me.color_attributes.new('mk', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = ca
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
VIS = {'ladoD': ((-1, -.15, .05), 'm', .85), 'ladoE': ((1, -.15, .05), 'm', .85), 'frente': ((0, -1, .1), 'm', .85), 'tras': ((0, 1, .15), 'm', .85),
       'corpoD': ((-1, -.25, .05), 'c', 1.75), 'corpoE': ((1, -.25, .05), 'c', 1.75), 'corpoF': ((0, -1, .05), 'c', 1.75),
       'peD': ((-.9, -.7, .35), 'foot.R', .48), 'peD_dentro': ((.9, -.6, .3), 'foot.R', .48), 'peD_tras': ((-.6, 1, .3), 'foot.R', .48),
       'peE': ((.9, -.7, .35), 'foot.L', .48), 'peE_dentro': ((-.9, -.6, .3), 'foot.L', .48), 'peE_tras': ((.6, 1, .3), 'foot.L', .48),
       'joelhoD': ((-1, .2, .05), 'shin.R', .48), 'joelhoE': ((1, .2, .05), 'shin.L', .48), 'joelhoD_tras': ((-.3, 1, .1), 'shin.R', .48), 'joelhoE_tras': ((.3, 1, .1), 'shin.L', .48),
       'quadrilD': ((-1, -.5, .1), 'thigh.R', .55), 'quadrilE': ((1, -.5, .1), 'thigh.L', .55), 'quadrilD_tras': ((-.8, 1, .15), 'thigh.R', .6), 'quadrilE_tras': ((.8, 1, .15), 'thigh.L', .6)}
for p in POSES:
    pose(p); C = deform(); l = np.where(OK, np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1) / np.maximum(L0, 1e-9) - 1, 0)
    mx = np.zeros(NV); mn = np.zeros(NV)
    for k in (0, 1): np.maximum.at(mx, E[:, k], l); np.minimum.at(mn, E[:, k], l)
    t = np.where(mx > -mn, np.clip(mx, 0, 1), -np.clip(-mn / .6, 0, 1)); mapa = np.ones((NV, 4)); mapa[:, :3] = .8
    r = t > .05; mapa[r, :3] = np.stack([.8 + .2 * t[r], .8 * (1 - t[r]), .8 * (1 - t[r])], 1); b = t < -.05; mapa[b, :3] = np.stack([.8 * (1 + t[b]), .8 * (1 + t[b] * .8), .8 - .1 * t[b]], 1)
    arg = np.ones((NV, 4)); arg[:, :3] = (.52, .47, .43); PB = rig.pose.bones
    for v in V:
        d, al, s = VIS[v]; d = Vector(d).normalized()
        if al == 'm': q = PB['hips'].head; al = Vector((q.x, q.y, min(q.z - .13, .32)))
        elif al == 'c': q = PB['hips'].head; al = Vector((q.x, q.y, q.z + .30))
        else: al = PB[al].head.copy()
        cam.data.ortho_scale = s; cam.location = al + d * 4; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        for nome, col in (('', arg), ('_mapa', mapa)):
            if nome and v.startswith('corpo'): continue
            ca.data.foreach_set('color', col.astype(np.float32).ravel()); me.update()
            sc.render.filepath = f"{PASTA}/{ROT}_{p.replace(':', '_')}_{v}{nome}.png"; bpy.ops.render.render(write_still=True)
print('FOTOS_PERNAS_OK')
