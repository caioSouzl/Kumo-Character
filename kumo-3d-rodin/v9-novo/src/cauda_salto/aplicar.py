"""Tira os saltos da cauda em Cauda_Contracao, Cauda_Curva e Cauda_Extensao, numa cópia nova do e1e14.
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e14.blend --python src/cauda_salto/aplicar.py -- <saida.blend> <medidas.json> [previa]
  Só mudam os valores das curvas de giro dos 26 ossos da cauda nessas três ações: mesmos quadros, mesmas pontas. Recusa saída que já existe.
  previa: mostra também como Cauda_Irritada e Cauda_Alegre ficariam (mesmo defeito). Só para vídeo, fora do repositório."""
import bpy, sys, os, json, math, hashlib; sys.path.insert(0, 'src/cauda_salto'); sys.dont_write_bytecode = True; from passagem import *; from mathutils import Matrix
A = sys.argv[sys.argv.index('--') + 1:]; SAI, REL = A[:2]; PREV = 'previa' in A; BASE = bpy.data.filepath; md5 = lambda: hashlib.md5(open(BASE, 'rb').read()).hexdigest(); assert md5() == '5c1208c54dfe2f7e180f1fe8d1bbd63b', 'a base tem de ser o e1e14'; assert not os.path.exists(SAI) and (PREV or 'experimental' in SAI)
rig = bpy.data.objects['Kumo_Rig']; C = [f'tail_{i:02d}' for i in range(1, 27)]; B = rig.data.bones; rep = [0.] + [(B[a].tail_local - B[a].head_local).angle(B[b].tail_local - B[b].head_local) for a, b in zip(C, C[1:])]
curvas = lambda a: bpy.data.actions[a].layers[0].strips[0].channelbags[0].fcurves; fc = lambda a, o: [curvas(a).find(f'pose.bones["{o}"].rotation_quaternion', index=j) for j in range(4)]
def ler(a): return {round(k.co[0]): [vet(Quaternion([f.keyframe_points[n].co[1] for f in fc(a, o)]).normalized()) for o in C] for n, k in enumerate(fc(a, C[0])[0].keyframe_points)}
cu, ex, co = (ler('Cauda_' + n) for n in ('Curva', 'Extensao', 'Contracao')); F0 = {'E': cu[1], 'M': cu[16], 'R': cu[28]}; F = {**F0, 'M': sem_canto(cu[16], rep)}
# confere que a conta refaz a ação de hoje em todos os ossos, menos no que dava a volta
g = lambda a, b: math.degrees(qua(a).rotation_difference(qua(b)).angle); g2 = lambda a, b: min(g(a, b), 360 - g(a, b))
R = {n: max((round(g2(x, y), 3), C[i], q) for q in T for i, (x, y) in enumerate(zip(fn(F0, q), T[q])) if i != 16) for n, T, fn in (('Cauda_Extensao', ex, extensao), ('Cauda_Contracao', co, contracao))}; print('REFAZ', R)
K = {q: cu[q] for q in CURVA}; K[16], K[52] = sem_canto(cu[16], rep), sem_canto(cu[52], rep)
N_ = {'Cauda_Extensao': {q: extensao(F, q) for q in ex}, 'Cauda_Contracao': {q: contracao(F, q) for q in co}, 'Cauda_Curva': {q: curva(K, q) for q in cu}}
if PREV:
    for n, s in (('Cauda_Irritada', 1.7), ('Cauda_Alegre', 1.15)):   # troca só a forma de base; o balanço gravado continua por cima
        v, d = [caminho(F0, s, i) for i in range(N)], [caminho(F, s, i) for i in range(N)]; T = ler(n); w = -(360 - math.degrees((F0['M'][16] - F0['R'][16]).length)) * (s - 1); q0 = qua(F0['M'][16]); v[16] = vet(q0 @ Quaternion((1, 0, 0) if (F0['R'][16].x - F0['M'][16].x) < 0 else (-1, 0, 0), math.radians(-w)))
        N_[n] = {q: [vet(qua(d[i]) @ qua(v[i]).inverted() @ qua(T[q][i])) for i in range(N)] for q in T}
M = {}
for a, T in N_.items():
    ant = ler(a); fim = sorted(T); M[a] = {'maior mudança na primeira e na última pose (graus)': round(max(g2(x, y) for q in (fim[0], fim[-1]) for x, y in zip(T[q], ant[q])), 2)}; salto = lambda Z: max((round(g2(Z[q][i], Z[q + 1][i]), 1), C[i], q + 1) for q in fim[:-1] for i in range(N)); dobra = lambda Z: max((round(math.degrees(abs(rep[i] + Z[q][i].x)), 1), C[i], q) for q in fim for i in range(1, N)); M[a].update({'maior giro de um osso entre dois quadros [antes, depois]': [salto(ant), salto(T)], 'maior dobra numa junta [antes, depois]': [dobra(ant), dobra(T)]})
    for i, o in enumerate(C):
        f = fc(a, o); p = None
        for n, k in enumerate(f[0].keyframe_points):
            q = qua(T[round(k.co[0])][i]); z = Quaternion([c.keyframe_points[n].co[1] for c in f]) if p is None else p; q = q if q.dot(z) >= 0 else -q; p = q
            for j in range(4): f[j].keyframe_points[n].co[1] = q[j]
        for c in f: c.update()
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAI), copy=True, compress=True); assert md5() == '5c1208c54dfe2f7e180f1fe8d1bbd63b'
json.dump({'conta de hoje refeita, maior diferença fora do tail_17 (graus)': R, 'ações': M}, open(REL, 'w'), indent=1, ensure_ascii=False); print('APLICAR_OK'); [print(a, m) for a, m in M.items()]
