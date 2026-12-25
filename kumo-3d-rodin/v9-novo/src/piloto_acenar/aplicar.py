"""Piloto de O_Acenar: gira upper_arm.R, forearm.R e hand.R por um valor constante, SÓ nesta ação, numa cópia da variante corrigida.
  blender -b <corrigida.blend> --python src/piloto_acenar/aplicar.py -- <pose.json> <saida.blend> <registro.json>
Chave nova = antes · chave antiga · depois, com os mesmos dois giros em todas as chaves do osso ('depois' só existe no antebraço: é a pronação, que vira a palma): os tempos, o balanço do aceno e o fechamento do ciclo não mudam. As alças das curvas acompanham os valores.
Travas: para sem entregar nada se a pose citar outro osso, se a saída ou o registro já existirem, se alguma curva fora das 12 autorizadas mudar, ou se o arquivo aberto mudar no disco. Teste: testar_travas.py.
Os caminhos são resolvidos antes de verificar (atalhos, '..' e barras repetidas). O Blender só grava num arquivo provisório de nome único; a saída e o registro são criados em modo 'x', em que o sistema recusa qualquer arquivo que já exista, mesmo que uma verificação falhe."""
import bpy, sys, json, math, os, uuid, hashlib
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
def real(p, e):   # o caminho de verdade; para se já houver alguma coisa nele
    q = '/' + os.path.realpath(p).lstrip('/') if os.name == 'posix' else os.path.realpath(p)
    if not q.endswith(e): para(f'{p} precisa terminar em {e}')
    if os.path.lexists(p) or os.path.lexists(q): para(f'{p} já existe; este script nunca grava por cima')
    if not os.path.isdir(os.path.dirname(q)): para(f'a pasta de {p} não existe')
    return q
SAIDA, REG = real(SAIDA, '.blend'), real(REG, '.json')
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
R['curvas_comparadas'] = len(antes); R['curvas_alteradas'] = len(mud); R['md5_base'] = md5_base; prov = os.path.join(os.path.dirname(SAIDA), f'.provisorio-{uuid.uuid4().hex}.blend')
try:
    bpy.ops.wm.save_as_mainfile(filepath=prov, copy=True, compress=True)
    if md5(BASE) != md5_base: para('o arquivo de base mudou no disco')
    with open(prov, 'rb') as a, open(SAIDA, 'xb') as b: b.write(a.read())
    with open(REG, 'x') as f: json.dump(R, f, ensure_ascii=False, separators=(',', ':'))
except FileExistsError as e: para(f'{e.filename} já existe; este script nunca grava por cima')
finally:
    if os.path.exists(prov): os.unlink(prov)
print('PILOTO_OK', R['total_de_chaves'])
