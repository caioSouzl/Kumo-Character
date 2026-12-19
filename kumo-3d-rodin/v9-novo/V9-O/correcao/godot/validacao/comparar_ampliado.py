"""Compara a validação ampliada do Godot com a verdade do Blender.
python3 comparar_ampliado.py <pasta_amp> <ref_on.npz da validação base> <pasta malhas da validação base> <saida.json>
pasta_amp: on.json/off.json (validar_ampliado.gd), ref_on.npz/ref_off.npz (referencia_ampliada_blender.py), malhas/."""
import sys, json, numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
P, REF0, M0, SAIDA = sys.argv[1:5]
conv = lambda X: np.stack([X[..., 0], X[..., 2], -X[..., 1]], -1)
# casamento de vértices Godot -> Blender por várias poses da validação base (vértices que coincidem numa pose se separam em outra)
Z0 = np.load(REF0); gp = []; bp = []
for a in Z0['acoes']:
    for j, q in enumerate(Z0[a + '__quadros']):
        gp.append(np.fromfile(f'{M0}/on_{a}_{int(q)}.f32', np.float32).reshape(-1, 3)); bp.append(conv(Z0[a + '__malha'][j]))
_, IX = cKDTree(np.concatenate(bp, 1)).query(np.concatenate(gp, 1))
R = {}
for rot in ('on', 'off'):
    A = json.load(open(f'{P}/{rot}.json'))['amostras']; Z = np.load(f'{P}/ref_{rot}.npz'); T = Z['valores']
    G = np.array([s['final'] for s in A]); grupos = defaultdict(list)
    for i, s in enumerate(A): grupos[s['teste']].append(i)
    out = {}
    for g, ii in grupos.items():
        ii = np.array(ii); e = np.abs(G[ii] - T[ii]).max(1)
        d = {'amostras': len(ii), 'valor_max': round(float(T[ii].max()), 3), 'erro_script_max': round(float(e.max()), 5),
             'pior': A[ii[e.argmax()]]['tag']}
        an = [s['anim'] for s in (A[i] for i in ii)]
        if an[0] is not None:
            ea = np.abs(np.array(an) - T[ii]).max(1); d['erro_so_animacao_max'] = round(float(ea.max()), 4); d['pior_so_animacao'] = A[ii[ea.argmax()]]['tag']
        # malha
        em = []
        for i in ii:
            if 'malha' in A[i]:
                gm = np.fromfile(f'{P}/malhas/{A[i]["malha"]}', np.float32).reshape(-1, 3)
                em.append(float(np.linalg.norm(gm - conv(Z['malha_' + str(i)])[IX], axis=1).max() * 1000))
        if em: d['malhas'] = len(em); d['malha_erro_max_mm'] = round(max(em), 4)
        # saltos e oscilações: sequências contínuas (mesmo prefixo de tag)
        seqs = defaultdict(list)
        for i in ii: seqs[A[i]['tag'].rsplit(' t', 1)[0] if ' t' in A[i]['tag'] else g].append(i)
        dif_passo = 0.0; passo_max = 0.0; osc = 0
        for s in seqs.values():
            s = np.array(s)
            if len(s) < 3: continue
            dg = np.diff(G[s], axis=0); dt = np.diff(T[s], axis=0)
            dif_passo = max(dif_passo, float(np.abs(dg - dt).max())); passo_max = max(passo_max, float(np.abs(dg).max()))
            if g.startswith('codigo_') and g != 'codigo_cone':   # ângulo sobe 1° por passo: valor não pode ir e voltar
                for c in range(6):
                    v = dg[:, c][np.abs(dg[:, c]) > 1e-6]; osc += int((np.diff(np.sign(v)) != 0).sum())
        d['maior_passo'] = round(passo_max, 4); d['passo_godot_menos_blender_max'] = round(dif_passo, 5)
        if g.startswith('codigo_') and g != 'codigo_cone': d['inversoes_de_sentido'] = osc
        out[g] = d
    R['estabilizador_' + ('ligado' if rot == 'on' else 'desligado')] = out
    print(rot, json.dumps(out, ensure_ascii=False, indent=1))
json.dump(R, open(SAIDA, 'w'), ensure_ascii=False, indent=1)
