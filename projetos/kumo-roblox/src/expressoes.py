"""Etapa 4: expressões (uma por quadro, quadro 0 = Neutral) com os nomes do Roblox, e exportação em FBX.
   blender -b <texturizado.blend> --python expressoes.py -- <olho.npz> <pasta de saida>"""
import bpy, sys, math, numpy as np
from mathutils import Matrix, Vector
olh, OUT = sys.argv[-2:]; E = np.load(olh); rig = bpy.data.objects['Joints']; o = bpy.data.objects['Body_Geo']; sc = bpy.context.scene; M = Matrix.Diagonal((-1, 1, 1))
para_osso = lambda v: Vector((v[0], v[2], -v[1]))   # do mundo para os ossos (Y para cima, Z para a frente)
def gira(eixo, rd, lado): R = Matrix.Rotation(rd, 3, para_osso(eixo)); return (M @ R @ M if lado == 'Right' else R).to_quaternion()
def move(osso, x=0, y=0, z=0):   # x para fora, y para cima, z para a frente, em studs
    l, n = ('Left', osso[4:]) if osso.startswith('Left') else ('Right', osso[5:]) if osso.startswith('Right') else ('', osso); return {osso: (Vector((-x if l == 'Right' else x, y, z)), None)}
def palpebras(l, sup, inf): return {**{f'{l}UpperLid{i + 1}': (None, gira(-E['LADO'], a * sup, l)) for i, a in enumerate(E['BC'])}, **{f'{l}LowerLid{i + 1}': (None, gira(-E['LADO'], a * inf, l)) for i, a in enumerate(E['BB'])}}
def olhos(eixo, g): q = Matrix.Rotation(math.radians(g), 3, eixo).to_quaternion(); return {'LeftEye': (None, q), 'RightEye': (None, q)}
POSES = [('Neutral', {}), ('EyesLookDown', olhos('X', 17)), ('EyesLookUp', olhos('X', -15)), ('EyesLookLeft', olhos('Y', 17)), ('EyesLookRight', olhos('Y', -17)),
    ('JawDrop', {'Jaw': (None, Matrix.Rotation(math.radians(24), 3, 'X').to_quaternion())}),
    ('Pucker', {**{k: v for l in ('Left', 'Right') for d in (move(l + 'LipCorner', -.13, 0, .10), move(l + 'UpperLip', -.02, .015, .05), move(l + 'LowerLip', -.02, -.01, .05)) for k, v in d.items()}}),
    ('ChinRaiser', {**move('Chin', 0, .09, .05), **move('LeftLowerLip', 0, .02, .02), **move('RightLowerLip', 0, .02, .02)}), ('ChinRaiserUpperLip', {**move('LeftUpperLip', 0, .05, .015), **move('RightUpperLip', 0, .05, .015)})]
for l in ('Left', 'Right'):
    POSES += [(l + 'EyeClosed', palpebras(l, 1, 1)), (l + 'LipCornerPuller', {**move(l + 'LipCorner', .05, .17, -.02), **move(l + 'Cheek', .02, .06, .02)}), (l + 'LipCornerDown', {**move(l + 'LipCorner', .02, -.15, 0), **move(l + 'Cheek', 0, -.03, 0)}),
              (l + 'CheekRaiser', {**move(l + 'Cheek', .01, .10, .03), **{k: v for k, v in palpebras(l, 0, .3).items() if 'Lower' in k}}), (l + 'InnerBrowRaiser', move(l + 'InnerBrow', 0, .15, .03)), (l + 'LowerLipDepressor', move(l + 'LowerLip', .01, -.06, .01))]
rosto = [b for b in rig.pose.bones if any(p.name == 'DynamicHead' for p in b.parent_recursive)]
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
def por(d):
    for b in rosto: b.matrix_basis = Matrix.Identity(4)
    for n, (v, q) in d.items():
        b = rig.pose.bones[n]
        if v is not None: b.location = v
        if q is not None: b.rotation_quaternion = q
sc.render.fps = 30; sc.frame_start, sc.frame_end = 0, len(POSES) - 1; rig.animation_data_create(); ac = bpy.data.actions.new('Expressoes'); rig.animation_data.action = ac
for f, (n, d) in enumerate(POSES):
    por(d)
    for b in rosto: b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_quaternion', frame=f)
    o[f'Frame{f}'] = n
o['RootFaceJoint'] = 'DynamicHead'
for l in ac.layers:
    for s in l.strips:
        for cb in s.channelbags:
            for fc in cb.fcurves:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
sc.frame_set(0); bpy.context.view_layer.update(); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/Kumo_Roblox.blend')
# A pálpebra guardada fica virada para o olho e só mostra a outra face quando fecha: no arquivo do jogo a normal já vai apontando para fora do olho.
me = o.data; nm = [v.normal.copy() for v in me.vertices]; tn = [d.value for d in me.attributes['tinta'].data]; c = (Vector(E['C']) - Vector(E['LT'])) * float(E['ESC'])
for p in me.polygons:
    if tn[p.index] in (4, 5):
        for i in p.vertices: nm[i] = (me.vertices[i].co - Vector((c.x if tn[p.index] == 4 else -c.x, c.y, c.z))).normalized()
me.normals_split_custom_set_from_vertices(nm)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(filepath=f'{OUT}/Kumo_Roblox.fbx', use_selection=True, apply_scale_options='FBX_SCALE_UNITS', object_types={'ARMATURE', 'MESH'}, mesh_smooth_type='FACE', use_tspace=False, use_custom_props=True, add_leaf_bones=False, use_armature_deform_only=False, bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0, path_mode='COPY', embed_textures=True)
print('EXP_OK', len(POSES), 'poses:', ', '.join(n for n, _ in POSES))
