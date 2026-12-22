"""Desfaz o giro extra que a etapa 1 (pivôs) deixou na pele dos braços. Só valores das chaves de rotação de 8 ossos.
  blender -b <G25.blend> --python src/giro_bracos/corrigir.py -- <V9-O original.blend> <saida.blend> <registro.json>
A etapa 1 guardou a direção do OSSO (P), mas mudou o repouso (Ra → Rn). A pele recebe P·Rn⁻¹ em vez de P·Ra⁻¹: um giro constante.
Conta exata, sem reassar nem aproximar:  C = Ra⁻¹·Rn;  chave nova = (L⁻¹·C_pai⁻¹·L) · chave · C   (L = repouso do osso visto do pai).
É a mesma constante em todas as chaves do osso: o movimento, os tempos e as curvas continuam os mesmos."""
import bpy, sys, json, math
from mathutils import Matrix, Quaternion
from bpy_extras import anim_utils
ORIG, SAIDA, REG = sys.argv[sys.argv.index('--') + 1:]; rig = bpy.data.objects['Kumo_Rig']; ARM = [f'{b}.{s}' for s in 'LR' for b in ('shoulder', 'upper_arm', 'forearm', 'hand')]
rep = lambda a: {b.name: b.matrix_local.to_quaternion() for b in a.bones}; Rn = rep(rig.data)
import subprocess, tempfile, os   # repouso do original lido em outro processo: nada do original entra neste arquivo
t = os.path.join(tempfile.mkdtemp(), 'r.json'); subprocess.run([bpy.app.binary_path, '-b', ORIG, '--python-expr', f"import bpy,json;json.dump({{b.name:list(b.matrix_local.to_quaternion()) for b in bpy.data.objects['Kumo_Rig'].data.bones}},open({t!r},'w'))"], check=True, stdout=subprocess.DEVNULL); Ra = {k: Quaternion(v) for k, v in json.load(open(t)).items()}
C = {n: Ra[n].inverted() @ Rn[n] for n in ARM}; K = {}; graus = lambda q: round(math.degrees(2 * math.acos(min(1, abs(q.w)))), 2)
for n in ARM: p = rig.data.bones[n].parent.name; L = Rn[p].inverted() @ Rn[n]; K[n] = L.inverted() @ C.get(p, Quaternion()).inverted() @ L
R = {'giro_extra_graus': {n: graus(C[n]) for n in ARM}, 'constantes': {n: {'antes_da_chave': list(K[n]), 'depois_da_chave': list(C[n])} for n in ARM}, 'chaves': {}}; tot = 0
for ac in bpy.data.actions:
    cb = anim_utils.action_get_channelbag_for_slot(ac, ac.slots[0])
    for n in ARM:
        F = [cb.fcurves.find(f'pose.bones["{n}"].rotation_quaternion', index=i) for i in range(4)]
        if not all(F): assert not any(F); continue
        P = [f.keyframe_points for f in F]; assert len({tuple(k.co[0] for k in p) for p in P}) == 1; reg = []
        for j in range(len(P[0])):
            a = Quaternion([p[j].co[1] for p in P]); d = K[n] @ a @ C[n]; reg.append([P[0][j].co[0], [round(x, 5) for x in a], [round(x, 5) for x in d]])
            for i in range(4): P[i][j].co[1] = d[i]
        for f in F: f.update()
        R['chaves'].setdefault(ac.name, {})[n] = reg; tot += len(reg)
R['acoes'] = len(R['chaves']); R['chaves_corrigidas'] = tot
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAIDA), copy=True, compress=True); json.dump(R, open(REG, 'w'), ensure_ascii=False, separators=(',', ':'))
print('GIRO_OK', R['acoes'], 'ações', tot, 'chaves', R['giro_extra_graus'])
