"""Piloto de O_Acenar: gira upper_arm.R, forearm.R e hand.R por um valor constante, SÓ nesta ação, numa cópia da variante corrigida.
  blender -b <corrigida.blend> --python src/piloto_acenar/aplicar.py -- <pose.json> <saida.blend> <registro.json>
Chave nova = antes · chave antiga · depois, com os mesmos dois giros em todas as chaves do osso ('depois' só existe no antebraço: é a pronação, que vira a palma): os tempos, o balanço do aceno e o fechamento do ciclo não mudam. As alças das curvas acompanham os valores.
Travas: para sem gravar nada se a pose citar outro osso, se a saída ou o registro já existirem, se alguma curva fora das 12 autorizadas mudar, ou se o arquivo aberto mudar no disco. Teste: testar_travas.py."""
import bpy, sys, json, math, os, hashlib
from mathutils import Quaternion, Vector
from bpy_extras import anim_utils
AUTORIZADOS = ('upper_arm.R', 'forearm.R', 'hand.R'); ACAO = 'O_Acenar'
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
def curvas():   # todas as curvas de todas as ações: chaves e alças
    r = {}
    for a in bpy.data.actions:
        for s in a.slots:
            c = anim_utils.action_get_channelbag_for_slot(a, s)
            for f in (c.fcurves if c else []): r[a.name, s.identifier, f.data_path, f.array_index] = [tuple(x) for k in f.keyframe_points for x in (k.co, k.handle_left, k.handle_right)]
    return r
POSE, SAIDA, REG = sys.argv[sys.argv.index('--') + 1:]; J = json.load(open(POSE)); A = J['antes']; BASE = bpy.data.filepath; md5_base = md5(BASE)
fora = sorted((set(A) | set(J['depois'])) - set(AUTORIZADOS))
if fora: para(f'osso não autorizado na pose: {fora}')
if set(J['depois']) - set(A): para("todo osso de 'depois' precisa estar em 'antes'")
if not all(len(v) == 3 and all(math.isfinite(x) for x in v) for v in [*A.values(), *J['depois'].values()]): para('giro inválido na pose')
for p, e in ((SAIDA, '.blend'), (REG, '.json')):
    if not p.endswith(e): para(f'{p} precisa terminar em {e}')
    if os.path.lexists(p): para(f'{p} já existe; este script nunca grava por cima')
antes = curvas()
ac = bpy.data.actions[ACAO]; cb = anim_utils.action_get_channelbag_for_slot(ac, ac.slots[0]); R = {'acao': ac.name, 'antes_graus': A, 'depois_graus': J['depois'], 'chaves': {}}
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
R['total_de_chaves'] = sum(len(x) for x in R['chaves'].values()); depois = curvas(); mud = {k for k in antes.keys() | depois.keys() if antes.get(k) != depois.get(k)}; aut = {(ACAO, ac.slots[0].identifier, f'pose.bones["{n}"].rotation_quaternion', i) for n in A for i in range(4)}
if mud - aut: para(f'mudou curva fora do autorizado: {sorted(mud - aut)[:5]}')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAIDA), copy=True, compress=True)
if md5(BASE) != md5_base: para('o arquivo de base mudou no disco')
R['curvas_comparadas'] = len(antes); R['curvas_alteradas'] = len(mud); R['md5_base'] = md5_base; json.dump(R, open(REG, 'w'), ensure_ascii=False, separators=(',', ':')); print('PILOTO_OK', R['total_de_chaves'])
