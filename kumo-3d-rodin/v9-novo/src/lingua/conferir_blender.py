"""Onde cada osso da língua e a ponta da peça ficam, quadro a quadro (só leitura). blender -b <blend> --python src/lingua/conferir_blender.py -- <saida.json>   Eixos do GLB: (x, z, -y)."""
import bpy, sys, json
rig = bpy.data.objects['Kumo_Rig']; o = bpy.data.objects['Kumo_Lingua']; sc = bpy.context.scene; ad = rig.animation_data; R = {}; g = lambda v: [v[0], v[2], -v[1]]
for t in ad.nla_tracks: t.mute = True
for a in ('Lingua_Lancar', 'Boca_Abrir'):
    ad.action = None
    for b in rig.pose.bones: b.matrix_basis.identity()
    ad.action = bpy.data.actions[a]; ad.action_slot = ad.action.slots[0]; i, e = map(int, ad.action.frame_range); R[a] = []
    for q in range(i, e + 1):
        sc.frame_set(q); dg = bpy.context.evaluated_depsgraph_get(); m = o.evaluated_get(dg).to_mesh(); R[a].append({'ossos': {b.name: g((rig.matrix_world @ b.matrix).translation) for b in rig.pose.bones if b.name.startswith('lingua_') and b.name not in ('lingua_controle', 'lingua_mira')}, 'caixa': [[f(g(v.co)[k] for v in m.vertices) for k in range(3)] for f in (min, max)]}); o.evaluated_get(dg).to_mesh_clear()
json.dump(R, open(sys.argv[-1], 'w')); print('BLENDER_OK')
