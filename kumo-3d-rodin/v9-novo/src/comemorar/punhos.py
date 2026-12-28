"""Acha a direção de mão mais parecida com a pedida que não passa do limite do punho nem torce demais o antebraço (só leitura).
  blender -b <oficial.blend> --python src/comemorar/punhos.py -- <poses.json> <peso.npz> <pasta temporária> <pedidos.json> <saida.json>
  pedidos: {"Pose": {"E": [[dedos: fora, frente, cima], [palma]]}}. A busca parte do braço pendurado na própria pose, como o poses.py. Escreve nas poses as chaves dedos e palmas encontradas."""
import sys, json, math, runpy, numpy as np; from mathutils import Vector, Matrix, Quaternion
CFG, PESO, P, PED, OUT = sys.argv[sys.argv.index('--') + 1:]; C = json.load(open(CFG)); Q = json.load(open(PED)); sys.argv = ['x', '--', CFG, PESO, P, 'so=nenhuma']; G = runpy.run_path('src/agachar/poses.py'); PB, up = G['PB'], G['up']; r = np.random.default_rng(1)
for n, lados in Q.items():
    for L, (fd, pd) in lados.items():
        l, s = ('L', 1) if L == 'E' else ('R', -1); v = lambda q: Vector((s * q[0], -q[1], q[2])); C[n].get('dedos', {}).pop(L, 0); C[n].get('palmas', {}).pop(L, 0); G['montar']({k: q for k, q in C[n].items() if k not in ('do_ombro', 'dedos', 'palmas', 'curva')}); ARM = [f'{o}.{l}' for o in ('upper_arm', 'forearm', 'hand')]; B0 = {o: PB[o].matrix_basis.copy() for o in ARM}; H0 = G['BASE'][ARM[1]]; alvo = PB[ARM[0]].head + v(C[n]['do_ombro'][L]) / 1000; cot = (C[n].get('cotovelos') or {}).get(L); LR = next(c for c in PB[ARM[2]].constraints if c.type == 'LIMIT_ROTATION'); f0 = v(fd).normalized(); p0 = v(pd); p0 = (p0 - f0 * p0.dot(f0)).normalized(); best = (1e9,)
        for i in range(900):
            x = r.normal(size=3); x = Vector(x / np.linalg.norm(x)) * math.radians(r.uniform(0, 100) if i else 0); R = Matrix.Rotation(x.length, 3, x.normalized()) if x.length else Matrix.Identity(3); f, c = R @ f0, R @ p0
            for o in ARM: PB[o].matrix_basis = B0[o]
            up(); G['mao_ate'](l, s, alvo, f, c, cot); e = [math.degrees(a) for a in PB[ARM[2]].matrix_basis.to_euler()]; pa = max(max(a - math.degrees(getattr(LR, 'max_' + t)), math.degrees(getattr(LR, 'min_' + t)) - a, 0) for a, t in zip(e, 'xyz')); q = (H0.to_quaternion().inverted() @ PB[ARM[1]].matrix_basis.to_quaternion()); to = abs(math.degrees(2 * math.atan2(q.y, q.w))); to = min(to, 360 - to); a = math.degrees(x.length); k = a + 20 * pa + 2 * max(to - 50, 0) + .15 * sum(map(abs, e))
            if k < best[0]: best = (k, a, pa, to, [round(z) for z in e], f.copy(), c.copy())
        w = lambda q: [round(s * q.x, 3), round(-q.y, 3), round(q.z, 3)]; C[n].setdefault('dedos', {})[L] = w(best[5]); C[n].setdefault('palmas', {})[L] = w(best[6]); print('PUNHO', n, L, 'longe do pedido', round(best[1]), 'passa', round(best[2], 1), 'torce', round(best[3]), 'punho', best[4])
json.dump(C, open(OUT, 'w'), ensure_ascii=False, indent=1); print('PUNHOS_OK')
