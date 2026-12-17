"""Teste Rigify no V9-O (cópia): encaixa o meta-rig humano nas articulações do Kumo e gera o rig.

  blender -b V9-O/kumo_v9_O.blend --python src/rigify_gerar.py -- <saida.blend>

Etapa 1 só do corpo (coluna, cabeça, ombros, braços, pernas, pés). Cauda, olhos, língua, pálpebras ficam para depois.
Não altera o V9-O: salva em outro arquivo.
"""
import bpy, sys, addon_utils
from mathutils import Vector
SAIDA = sys.argv[sys.argv.index('--') + 1]
bpy.ops.preferences.addon_enable(module='rigify')
K = bpy.data.objects['Kumo_Rig']; KB = K.data.bones
def H(n): return Vector(KB[n].head_local)
def T(n): return Vector(KB[n].tail_local)
bpy.ops.object.armature_human_metarig_add()
M = bpy.context.object; M.name = 'metarig'
bpy.ops.object.mode_set(mode='EDIT'); E = M.data.edit_bones
# direção do eixo Z de cada osso no meta-rig padrão, para reaproveitar a mesma orientação de dobra
ZDIR = {b.name: b.z_axis.copy() for b in E}
MANTER = ['spine', 'spine.001', 'spine.002', 'spine.003', 'spine.004', 'spine.005', 'spine.006']
for s in 'LR': MANTER += [f'{n}.{s}' for n in ('shoulder', 'upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot', 'toe', 'heel.02')]
for b in list(E):
    if b.name not in MANTER: E.remove(b)
def poe(n, h, t, zref=None):
    b = E[n]; b.head = h; b.tail = t
    z = ZDIR.get(n); 
    if z is not None: b.align_roll(z)
# coluna e cabeça
c = H('hips')
pontos = {'spine': (H('hips'), T('hips')), 'spine.001': (H('spine'), T('spine')),
          'spine.002': (H('chest'), H('chest').lerp(T('chest'), .5)), 'spine.003': (H('chest').lerp(T('chest'), .5), T('chest')),
          'spine.004': (H('neck'), H('neck').lerp(T('neck'), .5)), 'spine.005': (H('neck').lerp(T('neck'), .5), T('neck')),
          'spine.006': (H('head'), T('head'))}
for n, (h, t) in pontos.items(): E[n].use_connect = False; E[n].head = h; E[n].tail = t
for n, (h, t) in pontos.items(): E[n].align_roll(Vector((0, 1, 0)) if False else ZDIR[n])
for s in 'LR':
    E[f'shoulder.{s}'].head = H(f'shoulder.{s}'); E[f'shoulder.{s}'].tail = T(f'shoulder.{s}')
    for n in ('upper_arm', 'forearm', 'hand'):
        E[f'{n}.{s}'].use_connect = False
    E[f'upper_arm.{s}'].head = H(f'upper_arm.{s}'); E[f'upper_arm.{s}'].tail = T(f'upper_arm.{s}')
    E[f'forearm.{s}'].head = H(f'forearm.{s}'); E[f'forearm.{s}'].tail = T(f'forearm.{s}')
    E[f'hand.{s}'].head = H(f'hand.{s}'); E[f'hand.{s}'].tail = T(f'hand.{s}')
    for n in ('thigh', 'shin', 'foot', 'toe'): E[f'{n}.{s}'].use_connect = False
    E[f'thigh.{s}'].head = H(f'thigh.{s}'); E[f'thigh.{s}'].tail = T(f'thigh.{s}')
    E[f'shin.{s}'].head = H(f'shin.{s}'); E[f'shin.{s}'].tail = T(f'shin.{s}')
    a = H(f'foot.{s}'); ponta = T(f'foot.{s}'); bola = a.lerp(ponta, .55); bola.z = ponta.z + (a.z - ponta.z) * .45
    E[f'foot.{s}'].head = a; E[f'foot.{s}'].tail = bola
    E[f'toe.{s}'].head = bola; E[f'toe.{s}'].tail = ponta
    E[f'heel.02.{s}'].head = Vector((a.x - .04, a.y + .07, 0)); E[f'heel.02.{s}'].tail = Vector((a.x + .04, a.y + .07, 0))
    for n in ('upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot', 'toe'): E[f'{n}.{s}'].align_roll(ZDIR[f'{n}.{s}'])
    E[f'heel.02.{s}'].align_roll(ZDIR[f'heel.02.{s}'])
CADEIAS = [('spine', 'spine.001'), ('spine.001', 'spine.002'), ('spine.002', 'spine.003'), ('spine.004', 'spine.005'), ('spine.005', 'spine.006')]
for s in 'LR': CADEIAS += [(f'upper_arm.{s}', f'forearm.{s}'), (f'forearm.{s}', f'hand.{s}'), (f'thigh.{s}', f'shin.{s}'), (f'shin.{s}', f'foot.{s}'), (f'foot.{s}', f'toe.{s}')]
for pai, filho in CADEIAS:
    E[filho].parent = E[pai]; E[filho].use_connect = True
print('RIGIFY cadeia ok', [(pai, round((E[pai].tail - E[filho].head).length, 4)) for pai, filho in CADEIAS][:3])
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.objects.active = M
for n in ('spine', 'spine.001', 'spine.002', 'spine.003'):   # coluna do Kumo: 3 ossos, um controle FK por osso (sem a interpolação hips/chest do Rigify)
    M.pose.bones[n].rigify_type = 'basic.super_copy'
M.pose.bones['spine.004'].rigify_parameters.connect_chain = False
for s in 'LR':   # membros curtos: 1 segmento por osso, sem B-bones, para deformar como o rig antigo (sem torção distribuída)
    for n in (f'upper_arm.{s}', f'thigh.{s}'):
        pr = M.pose.bones[n].rigify_parameters; pr.segments = 1; pr.bbones = 1
B = M.data.bones
print('RIGIFY dist', [(a, round((B[a].tail_local - B[b].head_local).length, 7), B[b].use_connect, B[b].parent.name if B[b].parent else None) for a, b in CADEIAS[:6]])
print('RIGIFY tipos', [(pb.name, pb.rigify_type) for pb in M.pose.bones if pb.rigify_type])
try: bpy.ops.pose.rigify_generate()
except Exception as e: print('RIGIFY erro', e); raise
R = bpy.data.objects.get('rig'); print('RIGIFY gerado', R, len(R.data.bones) if R else None)
print('RIGIFY DEF', [(b.name, [round(x, 3) for x in b.head_local], round(b.bbone_segments)) for b in R.data.bones if b.name.startswith('DEF-')])
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
