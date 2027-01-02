"""Agachar provisório, só para testar a forma da virilha no Godot. Grava um .blend temporário, nunca no repositório.
  blender -b <copia.blend> --python src/virilha/agachar_provisorio.py -- <ossos.json (agachar/poses.py)> <saida.blend fora do repositório>
  Ação TESTE_Agachar, a 24 quadros por segundo: desce em 16 quadros, fica 12, sobe em 16. Movimento reto entre as duas poses: não é proposta de animação."""
import bpy, sys, os, json; from mathutils import Vector, Quaternion, Matrix
CFG, OUT = sys.argv[sys.argv.index('--') + 1:]; OUT = os.path.realpath(OUT)
if '/scratchpad/' not in OUT or os.path.lexists(OUT): print('PARADO: a saída precisa ser nova e temporária'); sys.exit(3)
rig = bpy.data.objects['Kumo_Rig']; PB = rig.pose.bones; a = bpy.data.actions['Parado']; up = lambda: bpy.context.view_layer.update(); F = json.load(open(CFG))['Agachado']; rig.animation_data.action = None
for b in PB: b.matrix_basis = Matrix()
rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(0); up(); B0 = {b.name: b.matrix_basis.copy() for b in PB}
n = bpy.data.actions.new('TESTE_Agachar'); n.use_fake_user = True; rig.animation_data.action = n; s3 = lambda x: x * x * (3 - 2 * x)
for q in range(45):
    t = s3(q / 16) if q < 16 else 1 if q <= 28 else s3((44 - q) / 16)
    for b in PB:
        m = B0[b.name]; l, r, e = m.decompose()
        if b.name in F: r2 = Quaternion(F[b.name][1]); l, r = l.lerp(Vector(F[b.name][0]), t), r.slerp(r2 if r.dot(r2) >= 0 else -r2, t)
        b.rotation_mode, b.location, b.rotation_quaternion, b.scale = 'QUATERNION', l, r, e
        for p in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(p, frame=q)
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True); print('PROVISORIO_OK')
