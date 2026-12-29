"""Refaz o braço esquerdo de Comemorar e Cair com o gesto do direito, numa cópia nova da mão de 3 dedos.
  blender -b V9-O/correcao/experimental/kumo_v9_O_exp_e1e11_mao_tres.blend --python src/braco_espelho/aplicar.py -- <saida.blend> <medidas.json> [abre em graus]
  Só mudam as curvas de giro do ombro, braço, antebraço, mão e dedos esquerdos dessas duas ações: uma chave por quadro. Recusa saída que já existe.
  'abre' afasta o braço da cabeça quando ele sobe acima da horizontal: 0 até lá, inteiro 30 graus acima."""
import bpy, sys, os, json, math, hashlib, numpy as np; from mathutils import Matrix, Vector, Quaternion
sys.path.insert(0, 'src/braco_espelho'); from espelho import Espelho, ORDEM, DEDOS, rot
SAI, REL, *A = sys.argv[sys.argv.index('--') + 1:]; ABRE = float(A[0]) if A else 0.; ACOES = ('Comemorar', 'Cair')
assert hashlib.md5(open(bpy.data.filepath, 'rb').read()).hexdigest() == '619965a9c82818570d38747944a8ba40', 'a base tem de ser a copia mao_tres'; assert not os.path.exists(SAI) and 'experimental' in SAI
rig = bpy.data.objects['Kumo_Rig']; ad = rig.animation_data; sc = bpy.context.scene; P = rig.pose.bones; E = Espelho(rig); R = {'afasta o braco da cabeca (graus)': ABRE}
for t in ad.nla_tracks: t.mute = True
G = lambda a, b: math.degrees(a.angle(b)); eixo = lambda n: rot(P[n].matrix).col[1]; nomes = [n + '.L' for n in ORDEM + DEDOS]
def abre(g):
    """gira o braço inteiro para fora e para a frente, no espaço do peito, conforme ele sobe"""
    pai = rot(P['chest'].matrix) @ E.B['chest'].transposed() @ E.B['shoulder.L'] @ g['shoulder.L'].to_matrix(); b = E.B['shoulder.L'].transposed() @ E.B['upper_arm.L']; m = pai @ b @ g['upper_arm.L'].to_matrix(); C = rot(P['chest'].matrix) @ E.B['chest'].transposed(); d = C.transposed() @ m.col[1]
    x = min(max(math.degrees(math.asin(max(-1, min(1, d.z)))) / 30, 0), 1); x = x * x * (3 - 2 * x); q = d.rotation_difference(Vector((1, -.2, 0)).normalized()); q = Quaternion(q.axis, min(q.angle, math.radians(ABRE) * x)); g['upper_arm.L'] = ((pai @ b).transposed() @ C @ q.to_matrix() @ C.transposed() @ m).to_quaternion(); return g
def medidas(l): u, f, h = (eixo(f'{n}.{l}') for n in ('upper_arm', 'forearm', 'hand')); return [G(u, f), G(f, h)]
def escreve(a, T):
    ac = bpy.data.actions[a]; cb = ac.layers[0].strips[0].channelbags[0]; novas = 0; refeitas = 0; i = int(ac.frame_range[0])
    for n in nomes:
        c = f'pose.bones["{n}"].'; assert not any(k.data_path.startswith(c) and k.data_path.split('.')[-1] not in ('rotation_quaternion', 'location', 'scale') for k in cb.fcurves) and bpy.data.objects['Kumo_Rig'].pose.bones[n].rotation_mode == 'QUATERNION'
        for k in range(1, len(T[n])):
            if T[n][k].dot(T[n][k - 1]) < 0: T[n][k].negate()
        for j in range(4):
            u = cb.fcurves.find(c + 'rotation_quaternion', index=j)
            if u is None: u = cb.fcurves.new(c + 'rotation_quaternion', index=j, group_name=n); novas += 1
            else: refeitas += 1; u.keyframe_points.clear()
            u.keyframe_points.add(len(T[n])); u.keyframe_points.foreach_set('co', [x for k, t in enumerate(T[n]) for x in (i + k, t[j])])
            for k in u.keyframe_points: k.interpolation = 'LINEAR'
            u.update()
    return refeitas, novas
TAB = {}
for a in ACOES:
    ac = bpy.data.actions[a]; ad.action = ac; ad.action_slot = ac.slots[0]; i, f = map(int, ac.frame_range); T = {n: [] for n in nomes}; v = []
    for b in P: b.matrix_basis = Matrix()
    for q in range(i, f + 1):
        sc.frame_set(q); v.append(medidas('L') + medidas('R')); g = E.giros(); g = abre(g) if ABRE else g
        for n in nomes: T[n].append(g[n])
    refeitas, novas = escreve(a, T); TAB[a] = T
    d, w = [], []
    for q in range(i, f + 1):
        sc.frame_set(q); g = E.giros(); g = abre(g) if ABRE else g; d.append([math.degrees(rot(P[n].matrix_basis).to_quaternion().rotation_difference(g[n]).angle) for n in nomes[:4]]); base = lambda n: P[n].bone.parent.matrix_local.to_3x3().transposed() @ P[n].bone.matrix_local.to_3x3(); w.append([math.degrees((rot(P[n].parent.matrix) @ base(n) @ g[n].to_matrix()).to_quaternion().rotation_difference(rot(P[n].matrix).to_quaternion()).angle) for n in nomes[:4]]); v[q - i] += medidas('L')
    v = np.array(v); n = lambda c: [round(float(v[:, c].min())), round(float(v[:, c].max()))]; W = np.array(w); W = np.minimum(W, 360 - W)
    R[a] = {'quadros': [i, f], 'curvas refeitas': refeitas, 'curvas novas': novas, 'cotovelo esquerdo, dobra (graus) [menor, maior]': {'hoje': n(0), 'novo': n(4)}, 'cotovelo direito': n(2), 'punho esquerdo, desvio (graus)': {'hoje': n(1), 'novo': n(5)}, 'punho direito': n(3), 'limites das juntas seguram o gesto em, no maximo (graus) [ombro, braco, antebraco, mao]': W.max(0).round(1).tolist()}
# as contas acima mexem na pose e no quadro; para o arquivo sair igual em todo o resto, a base é aberta de novo e só as curvas são escritas
BASE = bpy.data.filepath; TAB = {a: {n: [tuple(q) for q in t] for n, t in T.items()} for a, T in TAB.items()}; bpy.ops.wm.open_mainfile(filepath=BASE)
for a in ACOES: escreve(a, {n: [Quaternion(q) for q in t] for n, t in TAB[a].items()})
json.dump(R, open(REL, 'w'), indent=1, ensure_ascii=False); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAI), copy=True, compress=True); print('APLICAR_OK', json.dumps(R, ensure_ascii=False))
