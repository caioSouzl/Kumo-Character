"""Piloto de O_Acenar: gira upper_arm.R, forearm.R e hand.R por um valor constante, SÓ nesta ação, numa cópia da variante corrigida.
  blender -b <corrigida.blend> --python src/piloto_acenar/aplicar.py -- <pose.json> <saida.blend> <registro.json>
Chave nova = antes · chave antiga · depois, com os mesmos dois giros em todas as chaves do osso ('depois' só existe no antebraço: é a pronação, que vira a palma): os tempos, o balanço do aceno e o fechamento do ciclo não mudam. As alças das curvas acompanham os valores."""
import bpy, sys, json, math, os
from mathutils import Quaternion, Vector
from bpy_extras import anim_utils
POSE, SAIDA, REG = sys.argv[sys.argv.index('--') + 1:]; J = json.load(open(POSE)); A = J['antes']; ac = bpy.data.actions['O_Acenar']; cb = anim_utils.action_get_channelbag_for_slot(ac, ac.slots[0]); R = {'acao': ac.name, 'antes_graus': A, 'depois_graus': J['depois'], 'chaves': {}}
def giro(v): a = Vector(v); return Quaternion(a.normalized(), math.radians(a.length)) if a.length else Quaternion()
def vezes(a, b): return [a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3], a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2], a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1], a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]]
for n, v in A.items():
    F = [cb.fcurves.find(f'pose.bones["{n}"].rotation_quaternion', index=i) for i in range(4)]; assert all(F); P = [f.keyframe_points for f in F]; assert len({tuple(k.co[0] for k in p) for p in P}) == 1; G = giro(v); H = giro(J['depois'].get(n, (0, 0, 0))); reg = []
    for j in range(len(P[0])):
        a = [p[j].co[1] for p in P]
        he = [p[j].handle_left[1] for p in P]; hd = [p[j].handle_right[1] for p in P]; mult = lambda q: vezes(vezes(G, q), H)
        d, e_, d_ = mult(a), mult(he), mult(hd)
        for i in range(4): k = P[i][j]; k.co[1] = d[i]; k.handle_left[1] = e_[i]; k.handle_right[1] = d_[i]
        reg.append([P[0][j].co[0], [round(x, 5) for x in a], [round(x, 5) for x in d]])
    for f in F: f.update()
    R['chaves'][n] = reg
R['total_de_chaves'] = sum(len(x) for x in R['chaves'].values()); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAIDA), copy=True, compress=True); json.dump(R, open(REG, 'w'), ensure_ascii=False, separators=(',', ':')); print('PILOTO_OK', R['total_de_chaves'])
