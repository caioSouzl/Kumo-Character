"""Leva SÓ a pele da G25 (pesos de 105 vértices das axilas e dos ombros) para uma CÓPIA do oficial e1e7. Nem o oficial nem a G25 são gravados.
  blender -b <G25.blend>     --python src/pele_oficial/trocar_pele.py -- extrair <pele.json>
  blender -b <oficial.blend> --python src/pele_oficial/trocar_pele.py -- aplicar <pele.json> <copia.blend> <registro.json>
Copia os pesos vértice por vértice, na ordem da G25, sem conta nenhuma. Para sem entregar nada se:
  a fonte não for a G25 ou a base não for o e1e7 (md5); a malha, os grupos ou o repouso dos ossos forem diferentes;
  a diferença passar dos 6 grupos autorizados ou não der 105 vértices; ela tocar a cauda ou um dos 15 vértices travados de thigh.L;
  a releitura não der os pesos da G25, bit a bit; a saída já existir; ou a base mudar no disco."""
import bpy, sys, os, json, uuid, hashlib
G25, E1E7 = 'ef2085e72428a078dbb2b30ddf81e57c', '6eb22982257fb59bd491c80fd5915682'   # AGENTS.md, "O que está congelado"
AUT = {'chest', 'spine', 'shoulder.L', 'shoulder.R', 'upper_arm.L', 'upper_arm.R'}; QUANTOS = 105
T15 = [1629, 1630, 1631, 1632, 1633, 1634, 1635, 1852, 1854, 1932, 1936, 1937, 1943, 1948, 2142]
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
def malha(me): return hashlib.sha256(repr([[tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]]).encode()).hexdigest()
def repouso(): return {b.name: [list(r) for r in b.matrix_local] for o in bpy.data.objects if o.type == 'ARMATURE' for b in o.data.bones}
def pesos(o): n = [g.name for g in o.vertex_groups]; return [[[n[g.group], g.weight] for g in v.groups] for v in o.data.vertices]
def real(p, e):
    q = '/' + os.path.realpath(p).lstrip('/') if os.name == 'posix' else os.path.realpath(p)
    if not q.endswith(e): para(f'{p} precisa terminar em {e}')
    if os.path.lexists(p) or os.path.lexists(q): para(f'{p} já existe; este script nunca grava por cima')
    if not os.path.isdir(os.path.dirname(q)): para(f'a pasta de {p} não existe')
    return q
modo, *a = sys.argv[sys.argv.index('--') + 1:]; BASE = bpy.data.filepath; m0 = md5(BASE); ob = bpy.data.objects['Kumo']; NG = [g.name for g in ob.vertex_groups]
if modo == 'extrair':
    if m0 != G25: para('a fonte aberta não é a G25')
    with open(real(a[0], '.json'), 'x') as f: json.dump({'de': os.path.basename(BASE), 'md5': m0, 'malha': malha(ob.data), 'grupos': NG, 'repouso': repouso(), 'pesos': pesos(ob)}, f, separators=(',', ':'))
    print('EXTRAIR_OK', len(ob.data.vertices), 'vértices')
else:
    if m0 != E1E7: para('a base aberta não é o oficial e1e7')
    J = json.load(open(a[0])); SAIDA, REG = real(a[1], '.blend'), real(a[2], '.json'); N = J['pesos']; antes = pesos(ob)
    if J['md5'] != G25: para('os pesos não vieram da G25')
    if malha(ob.data) != J['malha'] or len(N) != len(antes): para('a malha não é igual nos dois arquivos')
    if NG != J['grupos']: para('os grupos de vértices não são os mesmos nos dois arquivos')
    if repouso() != J['repouso']: para('o repouso dos ossos não é igual nos dois arquivos')
    muda = [i for i in range(len(N)) if antes[i] != N[i]]; dif = {i: sorted(g for g in {*dict(antes[i]), *dict(N[i])} if dict(antes[i]).get(g) != dict(N[i]).get(g)) for i in muda}
    if fora := sorted({g for d in dif.values() for g in d} - AUT): para(f'a diferença passa dos grupos autorizados: {fora}')
    if tr := [i for i in muda if i in T15 or any(g.startswith('tail') for g in dict(antes[i]) | dict(N[i]))]: para(f'vértice travado mudaria: {tr[:5]}')
    if len(muda) != QUANTOS: para(f'mudariam {len(muda)} vértices, e o autorizado são {QUANTOS}')
    for i in muda:   # tira e põe de novo, na ordem da G25
        for g, _ in antes[i]: ob.vertex_groups[g].remove([i])
        for g, w in N[i]: ob.vertex_groups[g].add([i], w, 'REPLACE')
    if pesos(ob) != N: para('a releitura não deu os pesos da G25')
    prov = os.path.join(os.path.dirname(SAIDA), f'.provisorio-{uuid.uuid4().hex}.blend'); z = [ob.data.vertices[i].co.z for i in muda]; feitos = []
    try:
        bpy.ops.wm.save_as_mainfile(filepath=prov, copy=True, compress=True)
        if md5(BASE) != m0: para('o oficial mudou no disco')
        with open(prov, 'rb') as x, open(SAIDA, 'xb') as y: feitos.append(SAIDA); y.write(x.read())
        maior = {g: [sum(g in d for d in dif.values()), round(max(abs(dict(antes[i]).get(g, 0) - dict(N[i]).get(g, 0)) for i in muda), 3)] for g in sorted(AUT)}
        with open(REG, 'x') as f: feitos.append(REG); json.dump({'base': os.path.basename(BASE), 'md5 da base': m0, 'pele de': J['de'], 'md5 da G25': J['md5'], 'vértices do corpo': len(N), 'vértices alterados': len(muda), 'altura deles (m)': [round(min(z), 3), round(max(z), 3)], 'grupos alterados [vértices, maior mudança]': maior, 'lista': muda, 'saída': os.path.basename(SAIDA), 'md5 da saída': md5(SAIDA), 'sha256 da saída': hashlib.sha256(open(SAIDA, 'rb').read()).hexdigest()}, f, ensure_ascii=False, indent=1)
    except BaseException as e:   # não deixa cópia sem registro nem registro sem cópia: apaga só o que esta execução criou
        for p in feitos: os.unlink(p)
        if isinstance(e, SystemExit): raise
        para(f'{e.filename} já existe; este script nunca grava por cima' if isinstance(e, FileExistsError) else f'não deu para gravar, nada foi entregue: {e}')
    finally:
        if os.path.exists(prov): os.unlink(prov)
    print('TROCAR_OK', len(muda), 'vértices', md5(SAIDA))
