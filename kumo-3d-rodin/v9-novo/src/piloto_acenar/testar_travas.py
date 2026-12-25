"""Testa as travas do aplicar.py em cópias temporárias; a base de verdade só é lida.
  python3 src/piloto_acenar/testar_travas.py <base.blend> <pose.json> <pasta temporária nova> <saida.json> [outro aplicar.py]
Cada caso tem pasta própria com base.blend, vizinho.blend e registro.json. Passa quem termina com o código certo, dá a mensagem esperada e deixa a pasta como estava (fora a saída nova, no uso normal)."""
import sys, os, json, shutil, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor
BASE, POSE, TMP, OUT = sys.argv[1:5]; SCRIPT = os.path.abspath(sys.argv[5] if len(sys.argv) > 5 else 'src/piloto_acenar/aplicar.py'); TMP = os.path.realpath(TMP); os.makedirs(TMP); md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); J = json.load(open(POSE)); m0 = md5(BASE)
EX, EXT, OS = 'já existe', 'precisa terminar', 'osso não autorizado'; N, G = 'nova.blend', 'novo.json'
# sabotagens, para as duas travas que nenhum argumento alcança: rodam no Blender antes do aplicar.py
CURVA = """import bpy
from bpy_extras import anim_utils as u
f0 = u.action_get_channelbag_for_slot; n = [0]
def f(a, s):
    if a.name == 'O_Acenar':
        n[0] += 1
        if n[0] == 2: x = bpy.data.actions['Parado']; f0(x, x.slots[0]).fcurves[0].keyframe_points[0].co[1] += .01
    return f0(a, s)
u.action_get_channelbag_for_slot = f"""
DISCO = """import bpy
def f(*a): open(bpy.data.filepath, 'ab').write(b'x')
bpy.app.handlers.save_post.append(f)"""
CORRIDA = """import bpy, os
def f(*a): open(os.path.join(os.path.dirname(bpy.data.filepath), 'nova.blend'), 'x').write('de outro programa')
bpy.app.handlers.save_post.append(f)"""
# nome: (mensagem esperada ou None = grava, saída, registro, osso a mais, sabotagem). {d} = pasta do caso
C = {'uso_normal': (None, N, G), 'uso_normal_com_desvio': (None, 'nada/../nova.blend', 'nada/../novo.json'),
     'saida_e_a_base': (EX, 'base.blend', G), 'saida_ja_existe': (EX, 'vizinho.blend', G), 'saida_e_atalho_da_base': (EX, 'atalho.blend', G), 'saida_e_atalho_quebrado': (EX, 'quebrado.blend', G),
     'saida_desvia_por_pasta_que_nao_existe': (EX, 'nada/../base.blend', G), 'saida_desvia_por_pasta_com_atalho': (EX, 'pasta_atalho/base.blend', G), 'saida_com_barra_dupla': (EX, '//{d}/base.blend', G), 'saida_em_pasta_que_nao_existe': ('não existe', 'nada/nova.blend', G),
     'registro_json_ja_existe': (EX, N, 'registro.json'), 'registro_desvia_para_json_que_existe': (EX, N, 'nada/../registro.json'), 'registro_e_um_blend': (EXT, N, 'vizinho.blend'),
     'osso_extra_em_antes': (OS, N, G, ('antes', 'upper_arm.L')), 'osso_extra_em_depois': (OS, N, G, ('depois', 'head')),
     'curva_de_outra_acao_muda': ('curva fora do autorizado', N, G, None, CURVA), 'base_muda_no_disco': ('base mudou no disco', N, G, None, DISCO), 'saida_aparece_no_meio': (EX, N, G, None, CORRIDA)}
def caso(n):
    msg, sai, reg, osso, sab = (*C[n], None, None)[:5]; d = f'{TMP}/{n}'; os.makedirs(d); [shutil.copyfile(BASE, f'{d}/{x}.blend') for x in ('base', 'vizinho')]; open(f'{d}/registro.json', 'w').write('{"nao": "apagar"}'); os.symlink('base.blend', f'{d}/atalho.blend'); os.symlink('sumiu.blend', f'{d}/quebrado.blend'); os.symlink('.', f'{d}/pasta_atalho')
    P = json.load(open(POSE)); P = {k: dict(P[k]) for k in ('antes', 'depois')}
    if osso: P[osso[0]][osso[1]] = [0, 0, 5]
    json.dump(P, open(f'{d}/pose.json', 'w')); extra = []
    if sab: open(f'{d}/sabotagem.py', 'w').write(sab); extra = ['--python', f'{d}/sabotagem.py']
    cam = lambda x: x.format(d=d.lstrip('/')) if x.startswith('//') else f'{d}/{x}'; foto = lambda: {x: os.readlink(f'{d}/{x}') if os.path.islink(f'{d}/{x}') else md5(f'{d}/{x}') for x in sorted(os.listdir(d))}; a = foto()
    r = subprocess.run(['blender', '-b', f'{d}/base.blend', *extra, '--python', SCRIPT, '--', f'{d}/pose.json', cam(sai), cam(reg)], capture_output=True, text=True); L = [l for l in r.stdout.splitlines() if l.startswith(('PARADO', 'PILOTO_OK'))]; b = foto(); mudou = sorted(k for k in a | b if a.get(k) != b.get(k))
    esperado = [N, G] if msg is None else ['base.blend'] if sab is DISCO else [N] if sab is CORRIDA else []   # nas duas últimas, quem mexe é a sabotagem
    ok = mudou == sorted(esperado) and len(L) == 1 and (r.returncode == 0 and L[0].startswith('PILOTO_OK') if msg is None else r.returncode == 3 and L[0].startswith('PARADO') and msg in L[0]) and (sab is not CORRIDA or open(f'{d}/{N}').read() == 'de outro programa')
    return n, {'esperado': 'grava' if msg is None else 'para', 'passou': bool(ok), 'mensagem': (L or ['nenhuma'])[0].replace(d + '/', '').replace(d, ''), 'o que mudou na pasta': mudou}
with ThreadPoolExecutor(3) as ex: R = dict(ex.map(caso, C))
base = md5(BASE) == m0; F = [n for n in R if not R[n]['passou']]; json.dump({'casos': R, 'passaram': len(R) - len(F), 'total': len(R), 'base de verdade intacta': base}, open(OUT, 'w'), ensure_ascii=False, indent=1)
for n, v in R.items(): print('ok   ' if v['passou'] else 'FALHA', n, '|', v['mensagem'], '|', v['o que mudou na pasta'])
print('TRAVAS_OK' if not F and base else f'TRAVAS_FALHOU {F}', len(R) - len(F), 'de', len(R)); sys.exit(bool(F) or not base)
