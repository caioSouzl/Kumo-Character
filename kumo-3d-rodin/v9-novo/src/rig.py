"""v9: traz o esqueleto do v8 (mesmos nomes, restrições e ações) e encaixa no corpo novo.

  blender -b v9_base.blend --python rig.py -- <v8.blend> <juntas.json> <saida.blend>

- Ossos principais vão para as juntas medidas no corpo novo (juntas.json).
- Os outros (dedos, rosto, corretivos, MCH, controles) seguem o segmento do osso principal
  ao qual pertencem (semelhança: translação + giro + escala do segmento v8 -> v9).
- O rolo de cada osso é refeito para manter o eixo Z próximo do eixo Z do v8 transformado.
- A cauda é refeita depois (cauda.py); aqui os ossos tail_* só seguem o quadril.
"""
import bpy, sys, json
from mathutils import Vector, Matrix, Quaternion

a = sys.argv[sys.argv.index('--') + 1:]
V8, JUNTAS, SAIDA = a[0], a[1], a[2]
J = {k: Vector(v) for k, v in json.load(open(JUNTAS)).items()}

with bpy.data.libraries.load(V8, link=False) as (src, dst):
    dst.objects = ['Kumo_Rig']
    dst.actions = list(src.actions)
rig = dst.objects[0]
for ac in dst.actions: ac.use_fake_user = True
bpy.context.scene.collection.objects.link(rig)
corpo = bpy.data.objects['Kumo']
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones

def H(n): return eb[n].head.copy()
def T(n): return eb[n].tail.copy()
# juntas do v8, mesmos nomes
J8 = {'hips': H('hips'), 'spine': H('spine'), 'chest': H('chest'), 'neck': H('neck'), 'head': H('head'),
      'head_top': T('head')}
for s in 'LR':
    J8.update({f'shoulder.{s}': H(f'shoulder.{s}'), f'upper_arm.{s}': H(f'upper_arm.{s}'),
               f'forearm.{s}': H(f'forearm.{s}'), f'hand.{s}': H(f'hand.{s}'), f'hand_tip.{s}': T(f'dedo3_2.{s}'),
               f'thigh.{s}': H(f'thigh.{s}'), f'shin.{s}': H(f'shin.{s}'), f'foot.{s}': H(f'foot.{s}'),
               f'toe.{s}': T(f'foot.{s}')})
J8['head_top'] = H('head') + (T('head') - H('head')).normalized() * (J8['head'] - Vector((0, 0, 1.96))).length * 0.9

def sim(A8, B8, A9, B9):
    d8, d9 = B8 - A8, B9 - A9
    q = d8.rotation_difference(d9); s = d9.length / d8.length
    M = Matrix.Translation(A9) @ q.to_matrix().to_4x4() @ Matrix.Scale(s, 4) @ Matrix.Translation(-A8)
    return M, q

SEG = {}
def seg_for(name):
    s = name[-1] if name[-2:] in ('.L', '.R') else None
    if s and any(name.startswith(p) for p in ('dedo', 'polegar', 'metacarpo', 'hand')): return (f'hand.{s}', f'hand_tip.{s}')
    if s and name.startswith('corr_trapezio'): return (f'shoulder.{s}', f'upper_arm.{s}')
    if s and name.startswith('upper_arm'): return (f'upper_arm.{s}', f'forearm.{s}')
    if s and name.startswith('forearm'): return (f'forearm.{s}', f'hand.{s}')
    if s and name.startswith('shoulder'): return (f'shoulder.{s}', f'upper_arm.{s}')
    if s and name.startswith('thigh'): return (f'thigh.{s}', f'shin.{s}')
    if s and (name.startswith('shin') or name.startswith('joelho')): return (f'shin.{s}', f'foot.{s}')
    if s and (name.startswith('foot') or name.startswith('pe_ik')): return (f'foot.{s}', f'toe.{s}')
    if name in ('MCH_cabeca_rel', 'corr_nuca', 'corr_garganta', 'neck'): return ('neck', 'head')
    if name in ('MCH_peito_rel', 'corr_lombar', 'spine'): return ('spine', 'chest')
    if name == 'chest': return ('chest', 'neck')
    if name in ('hips', 'root') or name.startswith('tail_'): return ('hips', 'spine')
    return ('head', 'head_top')            # cabeça, rosto, olhos, língua, controles

old = {b.name: (b.head.copy(), b.tail.copy(), b.z_axis.copy()) for b in eb}
for b in eb:
    A, B = seg_for(b.name)
    M, q = sim(J8[A], J8[B], J[A], J[B])
    h, t, z = old[b.name]
    b.head, b.tail = M @ h, M @ t
    b.align_roll(q @ z)
# ossos principais exatamente nas juntas
PRINC = [('hips', 'hips', 'spine'), ('spine', 'spine', 'chest'), ('chest', 'chest', 'neck'), ('neck', 'neck', 'head'),
         ('head', 'head', 'head_top')]
for s in 'LR':
    PRINC += [(f'shoulder.{s}', f'shoulder.{s}', f'upper_arm.{s}'), (f'upper_arm.{s}', f'upper_arm.{s}', f'forearm.{s}'),
              (f'forearm.{s}', f'forearm.{s}', f'hand.{s}'), (f'thigh.{s}', f'thigh.{s}', f'shin.{s}'),
              (f'shin.{s}', f'shin.{s}', f'foot.{s}'), (f'foot.{s}', f'foot.{s}', f'toe.{s}')]
for n, a_, b_ in PRINC:
    z = eb[n].z_axis.copy(); eb[n].head = J[a_]; eb[n].tail = J[b_]; eb[n].align_roll(z)
eb['hand.L'].head = J['hand.L']; eb['hand.R'].head = J['hand.R']
for s in 'LR':
    eb[f'pe_ik.{s}'].head = J[f'foot.{s}']; eb[f'pe_ik.{s}'].tail = J[f'foot.{s}'] + (eb[f'pe_ik.{s}'].tail - eb[f'pe_ik.{s}'].head)
    k = J[f'shin.{s}'] + Vector((0, -0.4, 0)); eb[f'joelho.{s}'].tail = k + (eb[f'joelho.{s}'].tail - eb[f'joelho.{s}'].head); eb[f'joelho.{s}'].head = k
mc = eb['MCH_cabeca_mundo']; d = mc.tail - mc.head; mc.head = J['head']; mc.tail = J['head'] + d
r = eb['root']; d = r.tail - r.head; r.head = Vector((J['hips'].x, J['hips'].y, 0)); r.tail = r.head + d
bpy.ops.object.mode_set(mode='OBJECT')
rig.name = 'Kumo_Rig'
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
print('ok ossos', len(rig.data.bones), 'acoes', len(bpy.data.actions))
