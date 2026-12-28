"""A malha da pose com a luz do jogo na pálpebra (usado por quadros.py e poses.py). Sem isto, o Blender refaz a direção da luz e cria manchas escuras que não existem no jogo (v9-novo/LEIAME.md, "Pálpebra lisa")."""
import bpy; from mathutils import Matrix


def fabrica(ob, rig):
    PB = rig.pose.bones; me = ob.data; gn = {g.index: g.name for g in ob.vertex_groups}; pesos = lambda v: [(gn[g.group], g.weight) for g in v.groups if gn[g.group] in PB and g.weight > 0]
    PES = {v.index: pesos(v) for v in me.vertices if any(gn[g.group].startswith('palpebra') for g in v.groups)}; menor = min(PES)
    CANTOS = [(l, me.loops[l].vertex_index) for p in me.polygons if min(p.vertices) >= menor and any(v in PES for v in p.vertices) for l in p.loop_indices]; REP = {l: me.corner_normals[l].vector.copy() for l, _ in CANTOS}   # direção da luz guardada, em repouso
    for v in {v for _, v in CANTOS} - set(PES): PES[v] = pesos(me.vertices[v])
    JG = bpy.data.objects.new('_jogo', bpy.data.meshes.new('_vazia')); bpy.context.scene.collection.objects.link(JG); JG.matrix_world = ob.matrix_world.copy(); ob.hide_render = True

    def jogo():   # a malha do quadro, com a luz da pálpebra girada pelo osso, como no jogo
        dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg); n = [c.vector.copy() for c in m.corner_normals]; G = {}
        for l, v in CANTOS:
            if v not in G: G[v] = sum(((PB[b].matrix @ PB[b].bone.matrix_local.inverted()).to_3x3() * w for b, w in PES[v]), Matrix.Diagonal((0, 0, 0)))
            n[l] = (G[v] @ REP[l]).normalized()
        m.normals_split_custom_set(n); velha = JG.data; JG.data = m; bpy.data.meshes.remove(velha)
    return jogo
