"""Chão: levanta o alvo do IK (pe_ik) nos quadros em que um pé entra no chão, e o quadril (hips) quando coxa, joelho
ou tronco entram. Rode ANTES de cauda_secundaria.py (a mola da cauda lê o quadril).

  blender -b <arquivo.blend> --python src/chao_pes.py -- <saida.blend> <relatorio.json> Acao1,Acao2,...

Por que existe: os clipes humanos giram o pé até 70 graus no fim do passo. O pé do Kumo é comprido para o
tornozelo baixo (tornozelo a 0,09 m), então a ponta passa do chão (70 a 116 mm em clipes da Quaternius).
Em cada quadro mede-se o ponto mais baixo da malha do pé (vértices com peso no osso do pé) na pose avaliada,
com IK e limites; se estiver abaixo de 0, o pe_ik daquele pé sobe a diferença. Um pé que já está acima do chão
não é tocado, e a rotação do pé não muda. A cauda, os braços e o resto do corpo não são tocados.
"""
import bpy, sys, json
import numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]; ACOES = A[2].split(',')
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; B = rig.data.bones
corpo = bpy.data.objects['Kumo']; gn = {g.index: g.name for g in corpo.vertex_groups}
PES = {s: [v.index for v in corpo.data.vertices if any(gn[g.group] == f'foot.{s}' and g.weight > 0.3 for g in v.groups)] for s in 'LR'}
TRONCO_IDX = [v.index for v in corpo.data.vertices if not any(gn[g.group].startswith('tail_') or gn[g.group].startswith('foot.') for g in v.groups if g.weight > 0.3)]
def loc_mundo(n, v): return B[n].matrix_local.to_3x3().inverted() @ Vector(v)
REP = {}
for nome in ACOES:
    ac = bpy.data.actions[nome]; rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]
    f0, f1 = (int(round(x)) for x in ac.frame_range); antes = {'L': 0.0, 'R': 0.0}; subiu = {'L': 0.0, 'R': 0.0}; corr = set(); quadril = [0.0]
    for passada in range(4):       # corpo (coxa, joelho, quadril): se entra no chão, o quadril sobe a diferença
        plano = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = corpo.evaluated_get(dg).to_mesh()
            z = np.array([v.co.z for v in m.vertices]); corpo.evaluated_get(dg).to_mesh_clear()
            baixo = float(z[TRONCO_IDX].min())
            if baixo < -2e-4: plano.append((f, -baixo))
        if not plano: break
        for f, dz in plano:
            sc.frame_set(f); p = pb['hips']
            p.location = p.location + loc_mundo('hips', (0, 0, dz)); p.keyframe_insert('location', frame=f, group='hips')
            quadril[0] += dz
    for passada in range(8):       # a perna acompanha o alvo só em parte: repete até o pé parar de entrar (< 0,2 mm)
        plano = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = corpo.evaluated_get(dg).to_mesh()
            z = np.array([v.co.z for v in m.vertices]); corpo.evaluated_get(dg).to_mesh_clear()
            for s in 'LR':
                baixo = float(z[PES[s]].min())
                if baixo < -2e-4:
                    if passada == 0: antes[s] = min(antes[s], baixo)
                    plano.append((f, s, -baixo))
        if not plano: break
        for f, s, dz in plano:     # grava depois de medir tudo: o valor lido em cada quadro é o do clipe
            sc.frame_set(f); n = f'pe_ik.{s}'; p = pb[n]
            p.location = p.location + loc_mundo(n, (0, 0, dz)); p.keyframe_insert('location', frame=f, group=n)
            subiu[s] += dz; corr.add((f, s))
    plano = list(corr)
    # confere
    resto = 0.0
    for f in range(f0, f1 + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = corpo.evaluated_get(dg).to_mesh()
        z = np.array([v.co.z for v in m.vertices]); corpo.evaluated_get(dg).to_mesh_clear()
        resto = min(resto, float(min(z[PES['L']].min(), z[PES['R']].min())))
    REP[nome] = dict(quadros_corrigidos=len(plano), entrava_mm={s: round(-antes[s] * 1000, 1) for s in 'LR'},
                     subiu_total_mm={s: round(subiu[s] * 1000, 1) for s in 'LR'}, depois_mm=round(resto * 1000, 2), quadril_subiu_total_mm=round(quadril[0] * 1000, 1))
    print('CHAO', nome, REP[nome])
rig.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False)
