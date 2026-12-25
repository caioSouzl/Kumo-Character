"""Kumo v9 → FBX para o Roblox, com conferência por reimportação.

  blender -b <arquivo_com_acoes.blend> --python src/exportar_roblox.py -- <pasta_saida> [acao1,acao2,...]

Saída:
  kumo_v9_roblox.fbx        malha + esqueleto, sem animação (para importar o personagem)
  anim/Kumo_<Acao>.fbx      um arquivo por animação (malha + esqueleto + chaves, sem textura), para o importador de animação;
                            as Cauda_* só têm chaves nos 26 ossos da cauda (tocam por cima das animações do corpo)
  roblox.json               relatório: triângulos, ossos por vértice, ossos, quadros e erro da reimportação

Só ossos e chaves vão para o arquivo. O exportador FBX grava a pose avaliada em cada quadro, então o IK das
pernas, a cabeça estável e os corretivos saem "assados" nos ossos deformadores (use_armature_deform_only).
A conferência reimporta cada FBX numa cena vazia e mede quanto cada vértice se afasta do original
no quadro do meio da animação.
"""
import bpy, sys, os, json
import numpy as np
from mathutils.kdtree import KDTree

A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]
ACOES = A[1].split(',') if len(A) > 1 else ['Parado', 'Acenar', 'Comemorar', 'Apontar', 'Cair', 'Caminhar', 'Correr', 'Pular', 'Piscar', 'Boca_Abrir']
ACOES += [a.name for a in bpy.data.actions if a.name.startswith('Cauda_') and a.name not in ACOES and len(A) <= 1 and a.get('loop') is not None]   # biblioteca da cauda (só ossos da cauda)
ACOES += [a.name for a in bpy.data.actions if a.name.startswith('KQ_') and a.name not in ACOES and len(A) <= 1]   # biblioteca KinemIQ (CC0) passada para o Kumo
os.makedirs(os.path.join(OUT, 'anim'), exist_ok=True)
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']; kumo = bpy.data.objects['Kumo']
if sc.get('versao') == 'V9-O':   # a versão oficial (mídia social) não segue os limites do jogo
    raise SystemExit('exportar_roblox: este arquivo é o V9-O; exporte a partir de V9-R/kumo_v9_R.blend')
REP = {'acoes': {}}

# ---------------------------------------------------------------- limites do personagem
dg = bpy.context.evaluated_depsgraph_get()
REP['triangulos'] = sum(len(p.vertices) - 2 for p in kumo.data.polygons)
deform = {b.name for b in rig.data.bones if b.use_deform}
idx = {g.index for g in kumo.vertex_groups if g.name in deform}
REP['ossos_por_vertice_max'] = max(sum(1 for e in v.groups if e.group in idx and e.weight > 0) for v in kumo.data.vertices)
REP['ossos_deformadores'] = len(deform)

def pos(obj, M=None):
    d = bpy.context.evaluated_depsgraph_get(); ev = obj.evaluated_get(d); m = ev.to_mesh()
    P = np.array([tuple(ev.matrix_world @ v.co) for v in m.vertices]); ev.to_mesh_clear(); return P

def zerar():
    for b in rig.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0); b.rotation_euler = (0, 0, 0); b.scale = (1, 1, 1)

def selecionar():
    for o in bpy.context.selected_objects: o.select_set(False)
    kumo.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig

OPC = dict(use_selection=True, add_leaf_bones=False, use_armature_deform_only=True, apply_scale_options='FBX_SCALE_ALL',
           axis_forward='-Z', axis_up='Y', use_mesh_modifiers=False, path_mode='COPY', embed_textures=True, mesh_smooth_type='FACE')

# ---------------------------------------------------------------- personagem em repouso
rig.animation_data_create(); rig.animation_data.action = None; zerar(); sc.frame_set(0)
REF = {'repouso': pos(kumo)}
selecionar()
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'kumo_v9_roblox.fbx'), bake_anim=False, **OPC)

# ---------------------------------------------------------------- uma animação por arquivo
for nome in ACOES:
    ac = bpy.data.actions[nome]; ini, fim = (int(round(x)) for x in ac.frame_range)
    zerar(); rig.animation_data.action = ac
    if ac.slots: rig.animation_data.action_slot = ac.slots[0]
    sc.frame_start, sc.frame_end = ini, fim
    meio = (ini + fim) // 2; sc.frame_set(meio); REF[nome] = (meio, pos(kumo))
    selecionar()
    fn = os.path.join(OUT, 'anim', f'Kumo_{nome}.fbx')
    bpy.ops.export_scene.fbx(filepath=fn, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_step=1.0, **(OPC | dict(embed_textures=False, path_mode='STRIP')),
                             # ação só de cauda: o simplificador tira as curvas paradas, então só os ossos da cauda
                             # ficam com chaves e a animação toca por cima das do corpo (camadas no Roblox)
                             **(dict(bake_anim_force_startend_keying=False, bake_anim_simplify_factor=1.0) if nome.startswith('Cauda_')
                                else dict(bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0)))
    REP['acoes'][nome] = dict(quadros=[ini, fim], kb=os.path.getsize(fn) // 1024)

# ---------------------------------------------------------------- reimportação
def reimportar(fn):
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fn)
    m = next(o for o in bpy.data.objects if o.type == 'MESH'); a = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    return m, a

m, a = reimportar(os.path.join(OUT, 'kumo_v9_roblox.fbx'))
P0 = pos(m); esc = np.ptp(REF['repouso'][:, 2]) / np.ptp(P0[:, 2])   # mesma altura, qualquer que seja a unidade
P0 = P0 * esc; desl = REF['repouso'].mean(0) - P0.mean(0); P0 += desl
# a ordem dos vértices se mantém no FBX; o KDTree só entra se ela mudar (vértices que coincidem em repouso,
# como os lábios fechados, seriam trocados entre si pelo vizinho mais próximo)
if len(P0) == len(REF['repouso']) and np.linalg.norm(P0 - REF['repouso'], axis=1).max() < 1e-4: mapa = np.arange(len(P0))
else:
    kd = KDTree(len(P0)); [kd.insert(p, i) for i, p in enumerate(P0)]; kd.balance()
    mapa = np.array([kd.find(p)[1] for p in REF['repouso']])
REP['repouso'] = dict(vertices=len(P0), ossos=len(a.data.bones), escala_lida=round(1 / esc, 4),
                      erro_mm=round(float(np.linalg.norm(P0[mapa] - REF['repouso'], axis=1).max() * 1000), 2))
for nome in ACOES:
    m, a = reimportar(os.path.join(OUT, 'anim', f'Kumo_{nome}.fbx'))
    act = a.animation_data.action if a.animation_data else None
    meio, ref = REF[nome]; r = REP['acoes'][nome]
    if act is None: r['erro'] = 'sem animação'; continue
    i0 = int(round(act.frame_range[0])); bpy.context.scene.frame_set(i0 + meio - r['quadros'][0])
    P = pos(m) * esc + desl
    animados = {fc.data_path.split('"')[1] for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves if '"' in fc.data_path}
    r.update(ossos=len(a.data.bones), ossos_com_chaves=len(animados), quadros_lidos=[int(round(x)) for x in act.frame_range],
             erro_mm=round(float(np.linalg.norm(P[mapa] - ref, axis=1).max() * 1000), 2))

json.dump(REP, open(os.path.join(OUT, 'roblox.json'), 'w'), indent=1, ensure_ascii=False)
print('ROBLOX', json.dumps(REP, ensure_ascii=False))
