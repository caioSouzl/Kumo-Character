"""Testa as travas do trocar_pele.py em cópias temporárias; o oficial, o anterior e a G25 só são lidos.
  python3 src/pele_oficial/testar_trocar_pele.py <oficial.blend> <anterior e1e6.blend> <pele.json> <pasta temporária nova> <saida.json>
Cada caso diz o que devia acontecer. Só passa se a mensagem for a esperada e se nenhum arquivo a mais ou a menos mudar na pasta."""
import sys, os, json, shutil, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor
OF, ANT, PELE, TMP, OUT = sys.argv[1:6]; TMP = os.path.realpath(TMP); os.makedirs(TMP); md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); m0 = [md5(x) for x in (OF, ANT, PELE)]
K0 = json.load(open(PELE)); T15 = [1629, 1630, 1631]; livre = next(i for i, v in enumerate(K0['pesos']) if [g for g, _ in v] == ['head']); cauda = next(i for i, v in enumerate(K0['pesos']) if v[0][0].startswith('tail') and i not in T15)
def soma(i, g, w=.01):   # acrescenta um peso pequeno do osso g ao vértice i
    def f(K): K['pesos'][i].append([g, w])
    return f
def troca(k, v):
    def f(K): K[k] = v
    return f
def repouso(K): K['repouso']['upper_arm.R'][0][3] += .001
def grupos(K): K['grupos'][0], K['grupos'][1] = K['grupos'][1], K['grupos'][0]
# nome: (parte da mensagem, ou None se deve gravar; saída; registro; o que estraga no json; base)
C = {'uso_normal': (None, 'n.blend', 'n.json', None, OF), 'saida_e_o_oficial': ('já existe', 'base.blend', 'n.json', None, OF), 'saida_desvia_para_o_oficial': ('já existe', 'nada/../base.blend', 'n.json', None, OF), 'saida_e_um_atalho_para_o_oficial': ('já existe', 'atalho.blend', 'n.json', None, OF), 'registro_ja_existe': ('já existe', 'n.blend', 'existe.json', None, OF), 'registro_nao_da_para_gravar': ('nada foi entregue', 'n.blend', 'n' * 300 + '.json', None, OF), 'saida_sem_blend': ('precisa terminar em', 'n.txt', 'n.json', None, OF),
     'base_e_o_oficial_anterior': ('não é o oficial e1e7', 'n.blend', 'n.json', None, ANT), 'pesos_de_outra_versao': ('não vieram da G25', 'n.blend', 'n.json', troca('md5', '0' * 32), OF), 'outra_malha': ('malha não é igual', 'n.blend', 'n.json', troca('malha', 'x'), OF), 'outros_grupos': ('grupos de vértices', 'n.blend', 'n.json', grupos, OF), 'outro_repouso': ('repouso dos ossos', 'n.blend', 'n.json', repouso, OF),
     'mexe_na_cabeca': ('passa dos grupos autorizados', 'n.blend', 'n.json', soma(livre, 'neck'), OF), 'mexe_nos_15_travados': ('vértice travado', 'n.blend', 'n.json', soma(T15[0], 'spine'), OF), 'mexe_na_cauda': ('vértice travado', 'n.blend', 'n.json', soma(cauda, 'spine'), OF), 'um_vertice_a_mais': ('mudariam 106', 'n.blend', 'n.json', soma(livre, 'chest'), OF)}
def caso(n):
    msg, s, r, estraga, base = C[n]; d = f'{TMP}/{n}'; os.makedirs(d); shutil.copyfile(base, f'{d}/base.blend'); os.symlink('base.blend', f'{d}/atalho.blend'); open(f'{d}/existe.json', 'w').write('{}'); K = json.load(open(PELE)); estraga and estraga(K); json.dump(K, open(f'{d}/pele.json', 'w')); foto = lambda: {x: md5(f'{d}/{x}') for x in os.listdir(d)}; a = foto()
    p = subprocess.run(['blender', '-b', f'{d}/base.blend', '--python', 'src/pele_oficial/trocar_pele.py', '--', 'aplicar', f'{d}/pele.json', f'{d}/{s}', f'{d}/{r}'], capture_output=True, text=True); L = [l for l in p.stdout.splitlines() if l.startswith(('PARADO', 'TROCAR_OK'))]; b = foto(); mudou = sorted(k for k in a | b if a.get(k) != b.get(k))
    return n, {'esperado': 'para' if msg else 'grava', 'passou': len(L) == 1 and mudou == ([] if msg else sorted((s, r))) and (p.returncode == 3 and L[0].startswith('PARADO') and msg in L[0] if msg else p.returncode == 0 and L[0].startswith('TROCAR_OK')), 'mensagem': (L or ['nenhuma: ' + p.stderr[-150:]])[0].replace(d + '/', '')[:200]}
with ThreadPoolExecutor(4) as ex: R = dict(ex.map(caso, C))
p = subprocess.run(['blender', '-b', OF, '--python', 'src/pele_oficial/trocar_pele.py', '--', 'extrair', f'{TMP}/x.json'], capture_output=True, text=True); L = [l for l in p.stdout.splitlines() if l.startswith('PARADO')]; R['extrair_de_outro_arquivo'] = {'esperado': 'para', 'passou': p.returncode == 3 and len(L) == 1 and 'não é a G25' in L[0] and not os.path.exists(f'{TMP}/x.json'), 'mensagem': (L or ['nenhuma'])[0]}
F = [n for n in R if not R[n]['passou']]; ok = [md5(x) for x in (OF, ANT, PELE)] == m0; json.dump({'casos': R, 'passaram': len(R) - len(F), 'total': len(R), 'arquivos lidos intactos': ok}, open(OUT, 'w'), ensure_ascii=False, indent=1)
for n, v in R.items(): print('ok   ' if v['passou'] else 'FALHA', n, '|', v['mensagem'][:120])
print('TRAVAS_OK' if not F and ok else f'TRAVAS_FALHOU {F}', len(R) - len(F), 'de', len(R)); sys.exit(bool(F) or not ok)
