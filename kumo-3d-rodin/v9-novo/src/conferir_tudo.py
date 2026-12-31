"""Todas as conferências do Kumo num comando só. Não muda nenhum .blend nem o estúdio.
  cd kumo-3d-rodin/v9-novo && python3 src/conferir_tudo.py <pasta de trabalho> [congelados,acoes,trocas,estudio] [--gravar-base]
  Sem lista, roda as quatro (uns 5 minutos em 4 núcleos). Precisa de blender, godot 4.4 (GODOT=caminho), gcc, node com playwright e, para o estúdio, npm na primeira vez.
  congelados  md5 de todos os .blend e os 27 arquivos antigos
  acoes       src/conferir_animacao.py nas 29 ações de corpo, e se cada uma está no grupo certo de V9-O/animacoes.json
  trocas      entradas e saídas do Comemorar e do Cair no Godot, e a área do braço que entra no corpo em cada ação
  estudio     o arquivo do estúdio é igual ao exportado do oficial agora; a página abre no computador e no celular sem erro
  Compara com src/conferencia/base.json e termina com erro se algo piorou. --gravar-base troca a base: só depois de o Caio aprovar a mudança."""
import sys, os, json, glob, shutil, hashlib, subprocess as sp, time; from concurrent.futures import ThreadPoolExecutor
A = [a for a in sys.argv[1:] if not a.startswith('--')]; W = os.path.abspath(A[0]); PARTES = A[1].split(',') if len(A) > 1 else ['congelados', 'acoes', 'trocas', 'estudio']; GRAVAR = '--gravar-base' in sys.argv
assert os.path.exists('src/conferir_tudo.py'), 'rode de dentro de kumo-3d-rodin/v9-novo'; os.makedirs(W, exist_ok=True); assert not W.startswith(os.path.abspath('../..')), 'a pasta de trabalho fica fora do repositório'
LISTA = json.load(open('V9-O/animacoes.json')); OF = 'V9-O/correcao/' + LISTA['modelo']; ID = LISTA['modelo'].split('_')[-1][:-6]; GLB = f'../v6-dev/kumo-central/kumo_v9_O_{ID}.wasm'; BASE = 'src/conferencia/base.json'; GODOT = os.environ.get('GODOT') or shutil.which('godot4') or shutil.which('godot')
G = {a: g['id'] for g in LISTA['grupos'] for a in g['acoes']}; R, FALHA = {}, []; t0 = time.time(); CORTE = 100   # cm² do braço dentro do corpo a partir dos quais aparece na foto (nossa escolha)
def roda(nome, *c, env=None):
    p = sp.run([str(x) for x in c], capture_output=True, text=True, env={**os.environ, **(env or {})}); open(f'{W}/{nome}.log', 'w').write(p.stdout + p.stderr)
    if p.returncode: raise SystemExit(f'PAROU em {nome} (código {p.returncode}); veja {W}/{nome}.log')
    return p.stdout
def blender(nome, arq, script, *a): return roda(nome, 'blender', '-t', '1', '-b', arq, '--python-exit-code', '1', '--python', script, '--', *a)
def junto(*f):
    with ThreadPoolExecutor(4) as ex: return [x.result() for x in [ex.submit(g) for g in f]]
def diga(parte, ok, texto): print(('PASSOU ' if ok else 'FALHOU ') + f'{parte}: {texto} ({time.time() - t0:.0f} s)', flush=True); FALHA.extend([] if ok else [parte])
md5 = lambda f: hashlib.md5(open(f, 'rb').read()).hexdigest(); base = json.load(open(BASE)) if os.path.exists(BASE) else {}

if 'congelados' in PARTES:
    C = json.load(open('src/conferencia/congelados.json'))['arquivos']; mudou = [f for f, m in C.items() if not os.path.exists(f) or md5(f) != m]; novos = [f for f in glob.glob('V9-O/**/*.blend', recursive=True) if f not in C]
    s = sp.run(['sha256sum', '-c', 'kumo-3d-rodin/auditoria/hashes-antes.sha256'], cwd='../..', capture_output=True, text=True); n = s.stdout.count(': OK')
    diga('congelados', not mudou and not novos and n == 27 and s.returncode == 0, f'{len(C) - len(mudou)} de {len(C)} .blend e {n} de 27 antigos iguais' + (f'; mudaram {mudou}' if mudou else '') + (f'; fora da lista {novos}' if novos else ''))

if 'acoes' in PARTES:
    L = sorted(G, key=lambda a: a.startswith('KQ_')); J = [f'{W}/conf{k}.json' for k in range(4)]; junto(*[lambda k=k: blender(f'conf{k}', OF, 'src/conferir_animacao.py', J[k], ','.join(L[k::4])) for k in range(4)])
    X = {}; [X.update(json.load(open(j))['acoes']) for j in J]; assert all(isinstance(v, dict) for v in X.values()), 'ação da lista não existe no arquivo'
    R['acoes'] = {a: {'alertas': X[a]['alertas'], 'avisos': X[a]['avisos']} for a in sorted(X)}; pior = {a: sorted(set(v['alertas'] + v['avisos']) - set(sum(base.get('acoes', {}).get(a, {}).values(), []))) for a, v in R['acoes'].items()}; pior = {a: v for a, v in pior.items() if v}
    grupo = [a for a in X if bool(X[a]['alertas']) and G[a] in ('aprovadas', 'limpas', 'ressalva')] + [a for a in X if not X[a]['alertas'] and G[a] == 'defeito']
    diga('acoes', not grupo and (not pior or not base or GRAVAR), f"{sum(bool(v['alertas']) for v in X.values())} de {len(X)} com alerta, {sum(bool(v['avisos']) for v in X.values())} com aviso" + (f'; novos {pior}' if pior and base else '') + (f'; no grupo errado {grupo}' if grupo else ''))

if 'trocas' in PARTES or 'estudio' in PARTES:
    f = [lambda: blender('glb', OF, 'central/exportar_central.py', f'{W}/t.glb')]
    if 'trocas' in PARTES: f += [lambda: blender('c', OF, 'src/auditoria_corpo/extrair.py', f'{W}/c.npz'), lambda: blender('m', OF, 'src/pernas/matrizes_limpas.py', f'{W}/m.npz'), lambda: roda('gcc', 'gcc', '-O3', '-shared', '-fPIC', '-o', f'{W}/enterrado.so', 'src/auditoria_corpo/enterrado.c', '-lm')]
    junto(*f)

if 'trocas' in PARTES:
    assert GODOT, 'diga onde está o Godot 4.4: GODOT=/caminho'; D = f'{W}/gd'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D); shutil.copy(f'{W}/t.glb', D); shutil.copy('src/trocas/trocas.gd', D); shutil.copy('src/conferencia/godot/project.godot', D); shutil.copy('src/conferencia/godot/t.glb.import', D)
    roda('importa', GODOT, '--headless', '--path', D, '--import'); assert 'TROCAS_OK' in roda('grava', GODOT, '--headless', '--path', D, '--script', 'trocas.gd', '--', 'res://t.glb', f'{W}/tr', 'Comemorar,Cair')
    roda('mede', sys.executable, 'src/trocas/trocas.py', f'{W}/tr', f'{W}/c.npz', f'{W}/m.npz', f'{W}/trocas.json', env={'ENTERRADO_SO': f'{W}/enterrado.so'}); T = json.load(open(f'{W}/trocas.json'))
    corpo = {a: max(v['esquerdo']['cm2'], v['direito']['cm2']) for a, v in T['acoes'].items()}; boas = [q for q in T['trocas'] if not (q['de'] + q['para']).count('KQ_')]; ruim = [q for q in boas if q['meio_cm2'] > CORTE and q['piora_cm2'] > 25]
    R['trocas'] = {'braço no corpo (cm²), pior quadro': corpo, 'trocas sem KQ': len(boas) // 2, 'trocas em que a mistura enterra o braço': sorted({f"{q['de']} → {q['para']}" for q in ruim}), 'pior mistura (cm²)': max(q['meio_cm2'] for q in boas)}
    b = base.get('trocas', {}); pior = [a for a, v in corpo.items() if b and v > b['braço no corpo (cm²), pior quadro'][a] + 5] + [x for x in R['trocas']['trocas em que a mistura enterra o braço'] if b and x not in b['trocas em que a mistura enterra o braço']]
    grupo = [a for a, v in corpo.items() if v > CORTE and G[a] in ('aprovadas', 'limpas')] + [a for a, v in corpo.items() if v <= CORTE and G[a] == 'ressalva']
    diga('trocas', not grupo and (not pior or GRAVAR), f"{len(boas) // 2} trocas sem KQ; a mistura enterra o braço em {len(R['trocas']['trocas em que a mistura enterra o braço'])} pares" + (f'; pioraram {pior}' if pior else '') + (f'; no grupo errado {grupo}' if grupo else ''))

if 'estudio' in PARTES:
    igual = md5(f'{W}/t.glb') == md5(GLB); T3 = f'{W}/three'
    if not os.path.exists(f'{T3}/package/build'): os.makedirs(T3, exist_ok=True); sp.run(['npm', 'pack', 'three@0.147.0', '--silent'], cwd=T3, check=True, capture_output=True); sp.run(['tar', 'xf', 'three-0.147.0.tgz'], cwd=T3, check=True)
    roda('estudio', 'node', 'src/conferencia/estudio.js', f'{T3}/package', 'V9-O/animacoes.json', f'{W}/estudio.json'); E = json.load(open(f'{W}/estudio.json')); R['estudio'] = {'arquivo igual ao oficial exportado agora': igual, **E}
    diga('estudio', igual and all(not v['erros'] and v['animacoes'] == 44 and len(v['tocadas']) == 4 and v['grupos iguais ao animacoes.json'] and not v['passa da largura (px)'] for v in E.values()), f'arquivo {"igual ao" if igual else "DIFERENTE do"} oficial; ' + '; '.join(f"{k}: {v['animacoes']} animações, {len(v['erros'])} erros" for k, v in E.items()))

if GRAVAR: json.dump({**base, **R}, open(BASE, 'w'), ensure_ascii=False, indent=1); print('base gravada')
json.dump(R, open(f'{W}/resultado.json', 'w'), ensure_ascii=False, indent=1); print('CONFERENCIA_OK' if not FALHA else f'CONFERENCIA_FALHOU em {FALHA}', f'{time.time() - t0:.0f} s'); sys.exit(bool(FALHA))
