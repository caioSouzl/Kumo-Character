"""Malha de repouso, faces e pesos de uma versão (só leitura). blender -b <arq.blend> --python src/auditoria_corpo/extrair.py -- <saida.npz>"""
import bpy, sys
import numpy as np
ob = bpy.data.objects['Kumo']; me = ob.data; rig = bpy.data.objects['Kumo_Rig']; g = [x.name for x in ob.vertex_groups]; W = np.zeros((len(me.vertices), len(g)))
for v in me.vertices:
    for e in v.groups: W[v.index, e.group] = e.weight
B = rig.data.bones
np.savez_compressed(sys.argv[-1], co=np.array([v.co[:] for v in me.vertices]), W=W, gnomes=np.array(g), edges=np.array([e.vertices[:] for e in me.edges]), flat=np.array([i for p in me.polygons for i in p.vertices]), n=np.array([len(p.vertices) for p in me.polygons]),
                    ossos=np.array([b.name for b in B]), pai=np.array([b.parent.name if b.parent else '' for b in B]), cab=np.array([b.head_local[:] for b in B]), pon=np.array([b.tail_local[:] for b in B]), sel=np.ones(len(me.vertices), bool))
print('EXTRAIR_OK')
