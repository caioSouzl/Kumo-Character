"""Grava os dois olhares de teste na cópia experimental, salva e mede.
  blender -b <cópia experimental.blend> --python src/olhar_vivo/testar_cabeca.py -- <saida.json>"""
import bpy, sys, json, math, hashlib
from mathutils import Quaternion, Vector
sys.dont_write_bytecode = True; sys.path.insert(0, 'src/olhar_vivo'); import olhar, cabeca
OUT = sys.argv[-1]; r = bpy.data.objects['Kumo_Rig']; s = bpy.context.scene
fc = lambda a: [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
marca = lambda a: hashlib.md5(repr([(c.data_path, c.array_index, [tuple(p.co) for p in c.keyframe_points]) for c in fc(a)]).encode()).hexdigest()
antes = {a.name: marca(a) for a in bpy.data.actions}; estavel = r['cabeca_estavel']
M = [(1, 0, 0), (14, 2.8, 0), (46, -2.8, .4), (78, -1.4, 0), (98, .5, 2.2), (122, 1.6, -1.2), (146, 0, 0)]; FIM = 171
A, _ = olhar.gravar(r, 'Olhar_so_olhos', M, FIM); B, pisc = cabeca.gravar(r, 'Olhar_com_cabeca', M, FIM)
G, _ = olhar.trajeto(M, FIM, 24); H = cabeca.trajeto_cabeca(M, FIM, 24); E = {k: r.data.bones['olho.' + k].matrix_local.to_3x3() for k in 'LR'}
assentado = [f for f in range(FIM + 1) if all(math.dist(G[f], G[g]) < 1e-3 for g in range(max(0, f - 2), f + 1))]      # o olho já chegou
parado = [f for f in assentado if all(math.dist(H[f], H[g]) < .2 for g in range(max(0, f - 2), f + 1))]                     # olho e cabeça já pararam
indo = [f for f in assentado if f and math.dist(H[f], H[f - 1]) > .05]                                                        # olho chegou e a cabeça ainda gira
def medir(a):
    r.animation_data.action = a; r.animation_data.action_slot = a.slots[0]; erro, fora, cab, fim_, meio = [], [], [], [], []
    for f in range(FIM + 1):
        s.frame_set(f); h = r.pose.bones['head']; q = (h.matrix.to_quaternion() @ h.bone.matrix_local.to_quaternion().inverted()); frente = q @ Vector((0, -1, 0))
        cab.append((math.degrees(math.atan2(-frente.x, -frente.y)), math.degrees(math.asin(max(-1, min(1, frente.z))))))
        for k in 'LR':
            o = r.pose.bones['olho.' + k]; d = (o.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
            alvo = (E[k] @ Vector((olhar.T11 * G[f][0], 1, olhar.T11 * G[f][1]))).normalized()
            if f in assentado: erro.append(math.degrees(d.angle(alvo)))
            if f in parado: fim_.append(math.degrees(d.angle(alvo)))
            if f in indo: meio.append(math.degrees(d.angle(alvo)))
            fora.append(math.degrees(d.angle((q @ (E[k] @ Vector((0, 1, 0)))).normalized())))                        # quanto o olho está fora do meio
    return {'olho fora do alvo com tudo parado: maior e média (graus)': [round(max(fim_), 1), round(sum(fim_) / len(fim_), 1)], 'olho fora do alvo depois de chegar, com a cabeça ainda girando: maior e média (graus)': [round(max(meio), 1), round(sum(meio) / len(meio), 1)], 'quadros: depois de chegar, cabeça girando, tudo parado': [len(assentado), len(indo), len(parado)], 'olho fora do meio: maior e média (graus)': [round(max(fora), 1), round(sum(fora) / len(fora), 1)]}, cab
ra, _ = medir(A); rb, cab = medir(B)
ped = max(max(abs(c[0] - h[0]), abs(c[1] - h[1])) for c, h in zip(cab, H))
r.animation_data.action = None
for b in r.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
r['cabeca_estavel'] = estavel
R = {'cabeça estável do rig antes do teste': round(estavel, 2), 'só olhos': ra, 'com cabeça': rb, 'maior giro da cabeça (graus): para o lado, para cima ou baixo': [round(max(abs(c[0]) for c in cab), 1), round(max(abs(c[1]) for c in cab), 1)], 'cabeça pedida x obtida: maior diferença (graus)': round(ped, 2), 'piscadas nos quadros': pisc, 'ações antigas que mudaram': sum(marca(bpy.data.actions[n]) != h for n, h in antes.items()), 'ações antigas conferidas': len(antes)}
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); bpy.ops.wm.save_mainfile(compress=True); print('TESTE_CABECA', json.dumps(R, ensure_ascii=False))
