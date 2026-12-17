"""Cópia do V9-O com nomes humanoides padrão (estilo Mixamo, sem prefixo: Hips, LeftArm, LeftUpLeg...).

  blender -b <entrada.blend> --python src/renomear_humanoide.py -- <saida.blend> <mapa.json>

Renomeia só os 21 ossos humanoides (+ dedos). Cauda, olhos, língua, pálpebras, controles (pe_ik, joelho, MCH_*) e
correções (corr_*) ficam com o nome atual. Os grupos de vértices e as curvas de TODAS as ações acompanham o osso.
Não mexe em nenhum valor de chave, osso, peso ou malha: só nomes.
"""
import bpy, sys, json, re
A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, MAPA = A[0], A[1]
rig = bpy.data.objects['Kumo_Rig']; corpo = bpy.data.objects['Kumo']
BASE = {'hips': 'Hips', 'spine': 'Spine', 'chest': 'Chest', 'neck': 'Neck', 'head': 'Head'}
LADO = {'shoulder': 'Shoulder', 'upper_arm': 'Arm', 'forearm': 'ForeArm', 'hand': 'Hand', 'thigh': 'UpLeg', 'shin': 'Leg', 'foot': 'Foot',
        'polegar_1': 'HandThumb1', 'polegar_2': 'HandThumb2',
        'dedo1_1': 'HandIndex1', 'dedo1_2': 'HandIndex2', 'dedo2_1': 'HandMiddle1', 'dedo2_2': 'HandMiddle2',
        'dedo3_1': 'HandRing1', 'dedo3_2': 'HandRing2'}
mapa = {}
for b in rig.data.bones:
    n = b.name
    if n in BASE: mapa[n] = BASE[n]; continue
    m = re.fullmatch(r'(.+)\.([LR])', n)
    if m and m.group(1) in LADO:
        lado = 'Left' if m.group(2) == 'L' else 'Right'; mapa[n] = lado + LADO[m.group(1)]
assert len(set(mapa.values())) == len(mapa)
# antes: guarda a malha avaliada de cada ação para provar que nada mudou
import numpy as np
sc = bpy.context.scene
def amostra():
    out = {}
    for ac in bpy.data.actions:
        if not ac.slots: continue
        rig.animation_data.action = None
        for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)   # ações parciais herdam a pose da anterior
        rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]
        f0, f1 = (int(round(x)) for x in ac.frame_range); r = []
        for f in sorted({f0, (f0 + f1) // 2, f1}):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = corpo.evaluated_get(dg).to_mesh()
            r.append(np.array([v.co[:] for v in m.vertices])); corpo.evaluated_get(dg).to_mesh_clear()
        out[ac.name] = r
    return out
ANTES = amostra()
# ações: troca o nome nos caminhos das curvas (o Blender só corrige a ação ativa)
def curvas(ac):
    for l in ac.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves: yield fc
for ac in bpy.data.actions:
    for fc in curvas(ac):
        for v, novo in mapa.items():
            fc.data_path = fc.data_path.replace(f'pose.bones["{v}"]', f'pose.bones["{novo}"]')
            if fc.group and fc.group.name == v: pass
rig.animation_data.action = None
for v, novo in mapa.items(): rig.data.bones[v].name = novo     # o Blender atualiza grupos de vértices, restrições e drivers
for ac in bpy.data.actions:                                    # grupos das curvas, só para ficarem legíveis
    for l in ac.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for g in cb.groups:
                    if g.name in mapa: g.name = mapa[g.name]
DEPOIS = amostra()
pior = 0.0; POR = {}
for k in ANTES:
    for a, d in zip(ANTES[k], DEPOIS[k]): POR[k] = max(POR.get(k, 0), float(np.abs(a - d).max())); pior = max(pior, POR[k])
print('RUIM', {k: round(v * 1000, 2) for k, v in POR.items() if v > 1e-5})
faltam = [g.name for g in corpo.vertex_groups if g.name in mapa]
print('HUMANOIDE ossos renomeados', len(mapa), 'acoes', len(ANTES), 'diferenca maxima da malha (mm)', round(pior * 1000, 4), 'grupos com nome antigo', faltam)
assert pior < 1e-5 and not faltam
rig.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(mapa, open(MAPA, 'w'), indent=1, ensure_ascii=False)
