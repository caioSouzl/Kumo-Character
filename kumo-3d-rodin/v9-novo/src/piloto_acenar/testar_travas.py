"""Testa as travas do aplicar.py em cópias temporárias; a base de verdade só é lida. python3 src/piloto_acenar/testar_travas.py <base.blend> <pose.json> <pasta temporária nova> <saida.json>"""
import sys, os, json, shutil, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor
BASE, POSE, TMP, OUT = sys.argv[1:5]; os.makedirs(TMP); md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); J = json.load(open(POSE)); m0 = md5(BASE)
def pose(n, **k): p = f'{TMP}/{n}.pose.json'; json.dump({'antes': J['antes'] | k.get('antes', {}), 'depois': J['depois'] | k.get('depois', {})}, open(p, 'w')); return p
def caso(c):
    n, espera, po, alvo = c; b = f'{TMP}/{n}.base.blend'; shutil.copyfile(BASE, b); outro = f'{TMP}/{n}.outro.blend'; shutil.copyfile(BASE, outro); novo = f'{TMP}/{n}.novo.blend'; os.symlink(b, f'{TMP}/{n}.atalho.blend')
    sai, reg = {'novo': (novo, f'{TMP}/{n}.reg.json'), 'base': (b, f'{TMP}/{n}.reg.json'), 'outro': (outro, f'{TMP}/{n}.reg.json'), 'atalho': (f'{TMP}/{n}.atalho.blend', f'{TMP}/{n}.reg.json'), 'registro': (novo, outro)}[alvo]
    r = subprocess.run(['blender', '-b', b, '--python', 'src/piloto_acenar/aplicar.py', '--', po, sai, reg], capture_output=True, text=True); L = [l for l in r.stdout.splitlines() if l.startswith(('PARADO', 'PILOTO_OK'))]
    intactos = md5(b) == m0 and md5(outro) == m0; gravou = os.path.exists(novo); ok = intactos and (gravou and r.returncode == 0 if espera == 'grava' else not gravou and r.returncode == 3 and L[:1] and L[0].startswith('PARADO'))
    return n, {'esperado': espera, 'passou': bool(ok), 'mensagem': (L or ['?'])[0].replace(TMP + '/', ''), 'base e vizinho intactos': intactos, 'gravou arquivo novo': gravou}
C = [('uso_normal', 'grava', pose('uso_normal'), 'novo'), ('saida_e_a_base', 'para', pose('a'), 'base'), ('saida_ja_existe', 'para', pose('b'), 'outro'), ('saida_e_atalho_da_base', 'para', pose('c'), 'atalho'), ('registro_e_um_blend', 'para', pose('d'), 'registro'), ('osso_extra_em_antes', 'para', pose('e', antes={'upper_arm.L': [0, 0, 5]}), 'novo'), ('osso_extra_em_depois', 'para', pose('f', depois={'head': [0, 0, 5]}), 'novo')]
with ThreadPoolExecutor(3) as ex: R = dict(ex.map(caso, C))
R['base de verdade intacta'] = md5(BASE) == m0; json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); [print(k, v) for k, v in R.items()]; print('TRAVAS_OK' if all(v['passou'] for k, v in R.items() if isinstance(v, dict)) and R['base de verdade intacta'] else 'TRAVAS_FALHOU')
