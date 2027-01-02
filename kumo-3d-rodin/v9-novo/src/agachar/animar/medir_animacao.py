"""Mede a animação quadro a quadro (só leitura). Usa malhas.npz e ossos.json de quadros.py.
  blender -b <copia.blend> --python src/agachar/animar/medir_animacao.py -- <ação> <pasta> <peso.npz> <saida.json>
  sola: quanto a sola anda e quanto levanta ou afunda. mão: distância da mão à pele da perna, área encostada (até 5 mm) e quanto a mão e o braço entram no corpo (dentro/fora pela contagem de travessias, como em maos.py).
  punho: giro além do limite da junta. peso: folga do centro do peso dentro da área dos pés. arcos: aceleração do quadril e das mãos, mm por quadro²."""
import bpy, sys, json, math, runpy, numpy as np; from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
N, P, PESO, OUT = sys.argv[sys.argv.index('--') + 1:]; Z = np.load(f'{P}/malhas.npz'); O = json.load(open(f'{P}/ossos.json')); ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; gn = {g.index: g.name for g in ob.vertex_groups}; PB = rig.pose.bones
dono = [max(((g.weight, gn[g.group]) for g in v.groups if gn[g.group] in PB), default=(0, ''))[1] for v in me.vertices]; pf = [p.vertices[:] for p in me.polygons]; K = sorted(Z.files); X = {k: Z[k].astype(float) for k in K}; MAO = ('hand', 'metacarpo', 'dedo', 'polegar'); R = []
corpo = [f for f in pf if not any(dono[v].startswith(MAO + ('forearm', 'upper_arm', 'shoulder')) for v in f)]; sys.path.insert(0, 'src/agachar/animar'); from dentro import aneis, fabrica; AN = aneis(corpo)
X0 = X[K[0]]; sola = {l: [i for i, d in enumerate(dono) if d.startswith(('foot.', 'toe', 'pe')) and d.endswith('.' + l) and X0[i, 2] < X0[[j for j, e in enumerate(dono) if e.startswith('foot.' + l)], 2].min() + .012] for l in 'LR'}
LR = {l: next(c for c in PB[f'hand.{l}'].constraints if c.type == 'LIMIT_ROTATION') for l in 'LR'}
for k in K:
    x = X[k]; VT = [Vector(v) for v in x]; bv = BVHTree.FromPolygons(VT, corpo); dentro = fabrica(x, corpo, AN)
    r = {'quadro': int(k[1:]), 'sola_anda_mm': round(max(np.linalg.norm(x[s] - X0[s], axis=1).max() for s in sola.values()) * 1000, 2)}
    for l, L in (('L', 'E'), ('R', 'D')):
        m = [i for i, d in enumerate(dono) if d.startswith(MAO) and d.endswith('.' + l)]; b = [i for i, d in enumerate(dono) if d == f'forearm.{l}' or (d == f'upper_arm.{l}' and (me.vertices[i].co - rig.data.bones[d].head_local).length > .10)]; pe = [f for f in corpo if any(dono[v] in (f'thigh.{l}', f'shin.{l}', f'joelho_extra.{l}') for v in f)]; bp = BVHTree.FromPolygons(VT, pe)
        d = np.array([bp.find_nearest(VT[i])[3] for i in m]) * 1000; ms = set(m); a = 0
        for f in pf:
            if all(v in ms for v in f): t = [VT[v] for v in f]; c = sum(t, Vector()) / len(t); a += sum((t[i] - t[0]).cross(t[i + 1] - t[0]).length / 2 for i in range(1, len(t) - 1)) * 1e4 if bp.find_nearest(c)[3] < .005 else 0
        en = lambda I: round(max([bv.find_nearest(VT[i])[3] * 1000 for i in I if dentro(VT[i])], default=0), 1); r[L] = {'dist_mm': round(float(d.min()), 1), 'encosta_cm2': round(a, 1), 'mao_entra_mm': en(m), 'braco_entra_mm': en(b)}
        e = [math.degrees(v) for v in Matrix(np.array(__import__('mathutils').Quaternion(O[str(r['quadro'])][f'hand.{l}'][2]).to_matrix()).tolist()).to_euler(LR[l].euler_order)]; r[L]['punho'] = [round(v) for v in e]; r[L]['punho_passa'] = round(max(max(a - math.degrees(getattr(LR[l], 'max_' + q)), math.degrees(getattr(LR[l], 'min_' + q)) - a, 0) for a, q in zip(e, 'xyz')), 1)
    R.append(r)
# equilíbrio: a mesma conta das poses (poses.py), com a ação tocando
json.dump({}, open(f'{P}/_v.json', 'w')); sys.argv = ['x', '--', f'{P}/_v.json', PESO, f'{P}/_v']; G = runpy.run_path('src/agachar/poses.py'); a = bpy.data.actions[N]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]
for r, k in zip(R, K): bpy.context.scene.frame_set(r['quadro']); m = G['medir'](X[k]); r.update(peso_folga_mm=min(m['peso_folga_mm'].values()), quadril_desce_mm=m['quadril_desce_mm'], tronco_graus=m['tronco_inclina_graus'], sola_do_chao_mm=m['sola_sai_do_chao_mm'])
arc = {}
for n in ('hips', 'hand.L', 'hand.R', 'neck'):
    p = np.array([O[str(r['quadro'])][n][0] for r in R]) * 1000; ac = np.linalg.norm(p[2:] - 2 * p[1:-1] + p[:-2], axis=1); arc[n] = {'maior_passo_mm': round(float(np.linalg.norm(np.diff(p, axis=0), axis=1).max()), 1), 'maior_aceleracao': round(float(ac.max()), 1), 'quadro': int(ac.argmax()) + 1}
mx = lambda f: max((f(r), r['quadro']) for r in R); res = {'ação': N, 'quadros': len(R), 'peso, menor folga [mm, quadro]': min((r['peso_folga_mm'], r['quadro']) for r in R), 'tronco inclina no máximo [graus, quadro]': mx(lambda r: r['tronco_graus']), 'quadril desce [mm, quadro]': mx(lambda r: r['quadril_desce_mm']), 'sola sai do chão [mm, quadro]': mx(lambda r: r['sola_do_chao_mm']), 'sola anda [mm, quadro]': mx(lambda r: r['sola_anda_mm']), **{f'{t} {L} [quanto, quadro]': mx(lambda r: r[L][q]) for L in 'ED' for t, q in (('mão entra, mm,', 'mao_entra_mm'), ('braço entra, mm,', 'braco_entra_mm'), ('punho além do limite, graus,', 'punho_passa'))}, 'arcos': arc, 'por quadro': R}; json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'por quadro'}, ensure_ascii=False)); [print(r['quadro'], r['sola_anda_mm'], *[(r[L]['dist_mm'], r[L]['encosta_cm2'], 'entra', r[L]['mao_entra_mm'], r[L]['braco_entra_mm'], r[L]['punho'], r[L]['punho_passa']) for L in 'ED']) for r in R]; print('MEDIR_ANIMACAO_OK')
