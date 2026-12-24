"""Leva SÓ a ação O_Acenar aprovada (piloto) para uma versão nova do oficial. O oficial aberto não é alterado.
  blender -b <piloto.blend>  --python src/piloto_acenar/incorporar.py -- extrair <curvas.json>
  blender -b <oficial.blend> --python src/piloto_acenar/incorporar.py -- aplicar <curvas.json> <saida.blend> <registro.json>
Copia os valores das chaves e das alças, sem conta nenhuma. Para sem entregar nada se as curvas ou os tempos das chaves não forem os mesmos nos dois arquivos, se algum repouso dos ossos animados for diferente, se mudar curva de outra ação ou de osso fora dos 8 dos braços, se a saída já existir ou se o oficial mudar no disco."""
import bpy, sys, os, json, uuid, hashlib
from bpy_extras import anim_utils
ACAO = 'O_Acenar'; OSSOS = [f'{b}.{l}' for b in ('shoulder', 'upper_arm', 'forearm', 'hand') for l in 'LR']; AUT = {f'pose.bones["{b}"].rotation_quaternion' for b in OSSOS}
def para(m): print('PARADO:', m); sys.stdout.flush(); sys.exit(3)
def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
def fcs(a): return {f'{f.data_path}|{f.array_index}': f for s in a.slots for c in [anim_utils.action_get_channelbag_for_slot(a, s)] if c for f in c.fcurves}
def val(f): return [[*k.co, *k.handle_left, *k.handle_right, k.interpolation, k.handle_left_type, k.handle_right_type] for k in f.keyframe_points]
def tudo(): return {(a.name, n): val(f) for a in bpy.data.actions for n, f in fcs(a).items()}
def repouso(): return {b.name: [list(r) for r in b.matrix_local] for o in bpy.data.objects if o.type == 'ARMATURE' for b in o.data.bones}
def real(p, e):
    q = '/' + os.path.realpath(p).lstrip('/') if os.name == 'posix' else os.path.realpath(p)
    if not q.endswith(e): para(f'{p} precisa terminar em {e}')
    if os.path.lexists(p) or os.path.lexists(q): para(f'{p} já existe; este script nunca grava por cima')
    if not os.path.isdir(os.path.dirname(q)): para(f'a pasta de {p} não existe')
    return q
modo, *a = sys.argv[sys.argv.index('--') + 1:]; BASE = bpy.data.filepath; m0 = md5(BASE); ac = bpy.data.actions[ACAO]
if modo == 'extrair':
    with open(real(a[0], '.json'), 'x') as f: json.dump({'de': os.path.basename(BASE), 'md5': m0, 'acao': ACAO, 'curvas': {n: val(x) for n, x in fcs(ac).items()}, 'repouso': repouso()}, f, separators=(',', ':'))
    print('EXTRAIR_OK', len(fcs(ac)))
else:
    J = json.load(open(a[0])); SAIDA, REG = real(a[1], '.blend'), real(a[2], '.json'); antes = tudo(); F = fcs(ac); N = J['curvas']
    if F.keys() != N.keys(): para('a ação não tem as mesmas curvas nos dois arquivos')
    if repouso() != J['repouso']: para('o repouso dos ossos não é igual nos dois arquivos')
    muda = [n for n in F if val(F[n]) != N[n]]; fora = [n for n in muda if n.split('|')[0] not in AUT]
    if fora: para(f'a diferença passa dos ossos dos braços: {fora[:5]}')
    for n in muda:
        v = val(F[n])
        if [k[0] for k in v] != [k[0] for k in N[n]] or [k[6:] for k in v] != [k[6:] for k in N[n]]: para(f'tempos ou tipo das chaves diferentes em {n}')
        for k, x in zip(F[n].keyframe_points, N[n]): k.co = x[:2]; k.handle_left = x[2:4]; k.handle_right = x[4:6]
    dep = tudo(); mud = {k for k in antes.keys() | dep.keys() if antes.get(k) != dep.get(k)}
    if mud != {(ACAO, n) for n in muda}: para('mudou curva fora do autorizado')
    if {n: val(f) for n, f in fcs(ac).items()} != N: para('a ação não ficou igual à do piloto')
    prov = os.path.join(os.path.dirname(SAIDA), f'.provisorio-{uuid.uuid4().hex}.blend')
    try:
        bpy.ops.wm.save_as_mainfile(filepath=prov, copy=True, compress=True)
        if md5(BASE) != m0: para('o oficial mudou no disco')
        with open(prov, 'rb') as x, open(SAIDA, 'xb') as y: y.write(x.read())
        with open(REG, 'x') as f: json.dump({'oficial anterior': os.path.basename(BASE), 'md5 do anterior': m0, 'ação': ACAO, 'veio de': J['de'], 'md5 do piloto': J['md5'], 'curvas comparadas': len(antes), 'curvas alteradas': sorted(muda), 'saída': os.path.basename(SAIDA), 'md5 da saída': md5(SAIDA)}, f, ensure_ascii=False, indent=1)
    except FileExistsError as e: para(f'{e.filename} já existe; este script nunca grava por cima')
    finally:
        if os.path.exists(prov): os.unlink(prov)
    print('INCORPORAR_OK', len(muda), 'curvas', md5(SAIDA))
