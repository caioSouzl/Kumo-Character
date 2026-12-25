"""Etapa C: refaz no rig do Rigify as ações do rig antigo (O_*, UAL_*, Cauda_*) e mede a diferença da malha.

  blender -b <rig3.blend> --python src/rigify_animacoes.py -- <saida.blend> <relatorio.json> [Acao1,Acao2]

Corpo: a cada quadro, os controles FK do Rigify (torso, hips, chest, neck, head, ombros, braços, pernas) recebem a mesma
transformação de mundo que o osso equivalente do rig antigo teve (já com IK dos pés, limites e estabilização da cabeça).
Demais ossos (cauda, olhos, língua, mandíbula, pálpebras, dedos, correções): as mesmas chaves, copiadas quadro a quadro.
Mede, por quadro, a distância entre a malha do rig antigo (Kumo_ref) e a do rig novo (Kumo).
"""
import bpy, sys, re, json, numpy as np
from mathutils import Matrix
A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]; SO = A[2].split(',') if len(A) > 2 else None
sc = bpy.context.scene; K = bpy.data.objects['Kumo_Rig']; R = bpy.data.objects['rig']; corpo = bpy.data.objects['Kumo']; ref = bpy.data.objects['Kumo_ref']
ref.hide_set(False); K.hide_set(False)
import os
if os.environ.get('KUMO_BB1') == '1':
    for b in R.data.bones:
        if b.name.startswith('DEF-'): b.bbone_segments = 1
COPIADOS = {b.name for b in R.data.bones if 'Kumo_extras' in [c.name for c in b.collections]}
PARES = [('root', 'root'), ('spine', 'hips'), ('spine.001', 'spine'), ('spine.002', 'chest'), ('spine.003', 'chest'), ('neck', 'neck'), ('head', 'head')]
for s in 'LR':
    PARES += [(f'shoulder.{s}', f'shoulder.{s}'), (f'upper_arm_fk.{s}', f'upper_arm.{s}'), (f'forearm_fk.{s}', f'forearm.{s}'), (f'hand_fk.{s}', f'hand.{s}'),
              (f'thigh_fk.{s}', f'thigh.{s}'), (f'shin_fk.{s}', f'shin.{s}'), (f'foot_fk.{s}', f'foot.{s}')]
FK = [f'upper_arm_parent.{s}' for s in 'LR'] + [f'thigh_parent.{s}' for s in 'LR']
def zera(rig):
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
def malha(ob):
    dg = bpy.context.evaluated_depsgraph_get(); m = ob.evaluated_get(dg).to_mesh(); a = np.array([v.co[:] for v in m.vertices]); ob.evaluated_get(dg).to_mesh_clear(); return a
def caminho(rig, path):
    try: return rig.path_resolve(path)
    except Exception: return None
def dono(rig, path):
    m = re.match(r'^(.*?)(?:\.(\w+)|\["([^"]+)"\])$', path); return rig.path_resolve(m.group(1)) if m.group(1) else rig, (m.group(2) or m.group(3)), bool(m.group(3))
def le(rig, path, idx):
    o, a, custom = dono(rig, path); v = o[a] if custom else getattr(o, a)
    return (v[idx], True) if hasattr(v, '__len__') and not isinstance(v, str) else (v, False)
def escreve(rig, path, idx, val, seq):
    o, a, custom = dono(rig, path)
    if seq:
        v = list(o[a] if custom else getattr(o, a)); v[idx] = val
        if custom: o[a] = v
        else: setattr(o, a, v)
    elif custom: o[a] = val
    else: setattr(o, a, val)
EXTRAS_NOMES = ('Parado', 'Piscar', 'Lingua_Lancar', 'Boca_Abrir', 'Pose_Apresentacao')   # ações antigas só de rosto/pose que também valem
NOMES = [a.name for a in bpy.data.actions if (a.name.startswith(('O_', 'UAL_', 'Cauda_')) or a.name in EXTRAS_NOMES) and a.slots and (SO is None or a.name in SO)]
REPORT = {}
for nome in NOMES:
    ac = bpy.data.actions[nome]; f0, f1 = (int(round(x)) for x in ac.frame_range); quadros = list(range(f0, f1 + 1))
    # canais extras que a ação antiga chaveia
    canais = set()
    for l in ac.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    m = re.match(r'pose\.bones\["([^"]+)"\]', fc.data_path)
                    if m and m.group(1) in COPIADOS: canais.add((fc.data_path, fc.array_index))
                    elif not m: canais.add((fc.data_path, fc.array_index))
    canais = sorted(canais)
    # fase 1: lê o rig antigo
    zera(K); K.animation_data.action = ac; K.animation_data.action_slot = ac.slots[0]
    MOLD, EXTRA, MREF = {}, {}, {}
    for f in quadros:
        sc.frame_set(f); bpy.context.view_layer.update()
        MOLD[f] = {b: K.pose.bones[b].matrix.copy() for _, b in PARES}
        EXTRA[f] = {c: le(K, c[0], c[1]) for c in canais}
        MREF[f] = malha(ref)
    K.animation_data.action = None
    # fase 2: escreve no rig novo
    zera(R); novo = bpy.data.actions.new('RG_' + nome); R.animation_data_create(); R.animation_data.action = novo
    dev = []; pior = (0, None)
    for f in quadros:
        sc.frame_set(f); zera(R)
        for fkp in FK: R.pose.bones[fkp]['IK_FK'] = 1.0; bpy.context.view_layer.update()   # FK antes de posicionar os controles
        for ctrl, velho in PARES:
            pb = R.pose.bones[ctrl]
            alvo = MOLD[f][velho] @ K.data.bones[velho].matrix_local.inverted() @ R.data.bones[ctrl].matrix_local
            pb.matrix = alvo; bpy.context.view_layer.update()
        for fkp in FK: R.pose.bones[fkp]['IK_FK'] = 1.0
        for (path, idx), (val, seq) in EXTRA[f].items(): escreve(R, path, idx, val, seq)
        bpy.context.view_layer.update()
        # chaves
        for ctrl, _ in PARES:
            pb = R.pose.bones[ctrl]; pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f); pb.keyframe_insert('scale', frame=f)
        for fkp in FK: R.pose.bones[fkp].keyframe_insert('["IK_FK"]', frame=f)
        for (path, idx) in canais:
            if path.startswith('pose.bones'):
                R.keyframe_insert(data_path=path, index=idx if EXTRA[f][(path, idx)][1] else -1, frame=f, group=path.split('"')[1])
        d = np.linalg.norm(malha(corpo) - MREF[f], axis=1); dev.append(d)
        if d.max() > pior[0]: pior = (float(d.max()), f, int(d.argmax()))
    dev = np.array(dev); REPORT[nome] = dict(quadros=len(quadros), media_mm=round(float(dev.mean()) * 1000, 3), p99_mm=round(float(np.percentile(dev, 99)) * 1000, 2), max_mm=round(float(dev.max()) * 1000, 2), pior_quadro=pior[1], pior_grupo=(lambda v: max(v.groups, key=lambda g: g.weight) and corpo.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name)(corpo.data.vertices[pior[2]]), regioes_acima_20mm=sorted({corpo.vertex_groups[max(corpo.data.vertices[i].groups, key=lambda g: g.weight).group].name for i in np.where(dev.max(axis=0) > .02)[0]})[:12], vertices_acima_20mm=int((dev.max(axis=0) > .02).sum()))
    novo.use_fake_user = True; novo.use_frame_range = True; novo.frame_start, novo.frame_end = f0, f1
    for k in ac.keys(): novo[k] = ac[k]
    print('ANIM', nome, REPORT[nome], 'canais extras', len(canais))
    R.animation_data.action = None
json.dump(REPORT, open(REL, 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
