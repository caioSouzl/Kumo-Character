"""Ombro, cotovelo e punho nos quadros inteiros e nos meios de quadro, com as restrições ligadas (só leitura; pedido do Codex).
  blender -b <arquivo.blend> --python src/braco_reto/meio_quadro.py -- <saida.json>
  python3 src/braco_reto/meio_quadro.py <antes.json> <depois.json> <resultado.json>"""
import sys, json
if '--' in sys.argv:
    import bpy; rig = bpy.data.objects['Kumo_Rig']; P = rig.pose.bones; sc = bpy.context.scene; ad = rig.animation_data; R = {}
    for t in ad.nla_tracks: t.mute = True
    for a in ('O_Apontar', 'O_Duvida', 'O_Mostrar', 'O_Pensando'):
        ad.action = None
        for b in P: b.matrix_basis.identity()
        A = bpy.data.actions[a]; ad.action = A; ad.action_slot = A.slots[0]; i, f = map(int, A.frame_range); R[a] = []
        for k in range(2 * i, 2 * f + 1): sc.frame_set(k // 2, subframe=(k % 2) / 2); R[a].append([k / 2, {b: list(P[b].head) for b in ('upper_arm.L', 'forearm.L', 'hand.L', 'upper_arm.R', 'forearm.R', 'hand.R')}])
    json.dump(R, open(sys.argv[sys.argv.index('--') + 1], 'w')); print('MEIO_OK')
else:
    a, b = [json.load(open(x)) for x in sys.argv[1:3]]; O = {}
    for n in a:
        d = [(1000 * sum((p - q) ** 2 for p, q in zip(x[1][o], y[1][o])) ** .5, x[0], o) for x, y in zip(a[n], b[n]) for o in x[1]]; m = max(d); O[n] = {'inteiros (mm)': round(max(e for e, k, _ in d if k % 1 == 0), 2), 'meios (mm)': round(max(e for e, k, _ in d if k % 1), 2), 'pior': [m[1], m[2]]}
    json.dump(O, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print(O)
