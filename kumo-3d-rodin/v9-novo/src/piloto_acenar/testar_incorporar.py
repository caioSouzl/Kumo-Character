"""Testa as travas do incorporar.py em cópias temporárias; o oficial só é lido.
  python3 src/piloto_acenar/testar_incorporar.py <oficial.blend> <curvas.json> <pasta temporária nova> <saida.json>"""
import sys, os, json, shutil, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor
BASE, CURVAS, TMP, OUT = sys.argv[1:5]; TMP = os.path.realpath(TMP); os.makedirs(TMP); md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); m0 = md5(BASE)
def acha(K, osso): return next(n for n in K['curvas'] if f'"{osso}"].rotation' in n)
def coluna(K): K['curvas'][acha(K, 'spine')][3][1] += .01
def tempo(K): K['curvas'][acha(K, 'hand.R')][3][0] += 1
def falta(K): K['curvas'].popitem()
def repouso(K): K['repouso']['hand.R'][0][3] += .001
C = {'uso_normal': (None, 'n.blend', 'n.json', None), 'saida_e_o_oficial': ('já existe', 'base.blend', 'n.json', None), 'saida_desvia_para_o_oficial': ('já existe', 'nada/../base.blend', 'n.json', None), 'registro_ja_existe': ('já existe', 'n.blend', 'existe.json', None),
     'muda_a_coluna': ('passa dos ossos dos braços', 'n.blend', 'n.json', coluna), 'muda_o_tempo': ('tempos ou tipo', 'n.blend', 'n.json', tempo), 'falta_uma_curva': ('mesmas curvas', 'n.blend', 'n.json', falta), 'outro_repouso': ('repouso dos ossos', 'n.blend', 'n.json', repouso)}
def caso(n):
    msg, s, r, muda = C[n]; d = f'{TMP}/{n}'; os.makedirs(d); shutil.copyfile(BASE, f'{d}/base.blend'); open(f'{d}/existe.json', 'w').write('{}'); K = json.load(open(CURVAS)); muda and muda(K); json.dump(K, open(f'{d}/curvas.json', 'w')); foto = lambda: {x: md5(f'{d}/{x}') for x in os.listdir(d)}; a = foto()
    p = subprocess.run(['blender', '-b', f'{d}/base.blend', '--python', 'src/piloto_acenar/incorporar.py', '--', 'aplicar', f'{d}/curvas.json', f'{d}/{s}', f'{d}/{r}'], capture_output=True, text=True); L = [l for l in p.stdout.splitlines() if l.startswith(('PARADO', 'INCORPORAR_OK'))]; b = foto(); mudou = sorted(k for k in a | b if a.get(k) != b.get(k))
    return n, {'esperado': 'para' if msg else 'grava', 'passou': len(L) == 1 and mudou == ([] if msg else [r_ for r_ in sorted((s, r))]) and (p.returncode == 3 and L[0].startswith('PARADO') and msg in L[0] if msg else p.returncode == 0 and L[0].startswith('INCORPORAR_OK')), 'mensagem': (L or ['nenhuma'])[0].replace(d + '/', '')[:200]}
with ThreadPoolExecutor(3) as ex: R = dict(ex.map(caso, C))
F = [n for n in R if not R[n]['passou']]; ok = md5(BASE) == m0; json.dump({'casos': R, 'passaram': len(R) - len(F), 'total': len(R), 'oficial intacto': ok}, open(OUT, 'w'), ensure_ascii=False, indent=1)
for n, v in R.items(): print('ok   ' if v['passou'] else 'FALHA', n, '|', v['mensagem'][:120])
print('TRAVAS_OK' if not F and ok else f'TRAVAS_FALHOU {F}', len(R) - len(F), 'de', len(R)); sys.exit(bool(F) or not ok)
