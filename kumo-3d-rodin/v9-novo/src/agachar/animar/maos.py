"""Procura como pousar a mão no joelho, com a palma apoiada e os dedos por cima. Só leitura: o .blend aberto não é salvo.
  blender -b <oficial.blend> --python src/agachar/animar/maos.py -- <poses.json> <pose> <E ou D> <semente> <peso.npz> <pasta temporária> [mao_*.json de onde partir]
  Com a semente 0, não procura: só mede a mão que já está na pose.
  Procura o punho, a direção dos dedos, a virada da palma e a dobra dos dedos. Ganha por pele da palma e dos dedos encostada (até 6 mm) e perde por mão ou braço dentro do corpo, punho muito quebrado e pontas muito dobradas."""
import bpy, sys, json, math, runpy, numpy as np
from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
CFG, POSE, LADO, SEM, PESO, P, *DE = sys.argv[sys.argv.index('--') + 1:]; SEM = int(SEM); p = json.load(open(CFG))[POSE]
json.dump({'x': p}, open(f'{P}/_{LADO}{SEM}.json', 'w')); sys.argv = ['x', '--', f'{P}/_{LADO}{SEM}.json', PESO, f'{P}/_{LADO}{SEM}']; G = runpy.run_path('src/agachar/poses.py'); PB, RB, ob, up = G['PB'], G['RB'], G['ob'], G['up']
l, s = ('L', 1) if LADO == 'E' else ('R', -1); V = G['malha'](); gn = {g.index: g.name for g in ob.vertex_groups}; me = ob.data
W = [[(gn[g.group], g.weight) for g in v.groups if gn[g.group] in PB and g.weight > 1e-4 and RB[gn[g.group]].use_deform] for v in me.vertices]; dono = [max(w, key=lambda x: x[1])[0] if w else '' for w in W]
MAO = ('hand', 'metacarpo', 'dedo', 'polegar'); na_mao = [d.startswith(MAO) and d.endswith('.' + l) for d in dono]; I = np.where(na_mao)[0]; braco = ('forearm', 'upper_arm', 'shoulder')
corpo = [i for i, f in enumerate(me.polygons) if not any(dono[v].startswith(MAO + braco) for v in f.vertices)]; perna = {i for i in corpo if any(dono[v].endswith('.' + l) for v in me.polygons[i].vertices)}
VL = [Vector(x) for x in V]; TR = [me.polygons[i].vertices[:] for i in corpo]; bv = BVHTree.FromPolygons(VL, TR)
sys.path.insert(0, 'src/agachar/animar'); from dentro import fabrica; dentro = fabrica(V, TR)
bp = BVHTree.FromPolygons(VL, [me.polygons[i].vertices[:] for i in corpo if i in perna])
B = sorted({b for i in I for b, _ in W[i]}); wi = np.zeros((len(I), len(B)))
for a, i in enumerate(I):
    for b, w in W[i]: wi[a, B.index(b)] += w
wi /= wi.sum(1, keepdims=True); co = np.c_[np.array([me.vertices[i].co[:] for i in I]), np.ones(len(I))]; inv = {b: RB[b].matrix_local.inverted() for b in B}
D = [(RB[f'dedo{i}_1.{l}'], RB[f'dedo{i}_2.{l}']) for i in (1, 2, 3)]; f0 = (sum((a.head_local for a, _ in D), Vector()) / 3 - RB[f'hand.{l}'].head_local).normalized(); q = sum((b.tail_local - a.head_local for a, b in D), Vector()); palma0 = (q - f0 * q.dot(f0)).normalized(); nr = np.array([me.vertices[i].normal[:] for i in I]); PALMAR = nr @ np.array(palma0) > .35
ar = np.zeros(len(V)); [ar.__setitem__(v, ar[v] + f.area / len(f.vertices)) for f in me.polygons for v in f.vertices]; ar = ar[I] * 1e4
GR = np.array([0 if dono[i].startswith(('hand', 'metacarpo')) else int(dono[i][4]) if dono[i].startswith('dedo') else 4 for i in I]); ARM = [f'{n}.{l}' for n in ('upper_arm', 'forearm', 'hand')]; G['PB']; B0 = {n: G['BASE'][n].copy() for n in ARM}
ob.hide_viewport = True; up()
IB = [i for i, d in enumerate(dono) if d == f'forearm.{l}' or (d == f'upper_arm.{l}' and (me.vertices[i].co - RB[f'upper_arm.{l}'].head_local).length > .10)]; BB = sorted({b for i in IB for b, _ in W[i]}); wb = np.array([[sum(w for b, w in W[i] if b == x) for x in BB] for i in IB]); wb /= wb.sum(1, keepdims=True); cb = np.c_[np.array([me.vertices[i].co[:] for i in IB]), np.ones(len(IB))]; ib = [RB[b].matrix_local.inverted() for b in BB]


LR = next(c for c in PB[f'hand.{l}'].constraints if c.type == 'LIMIT_ROTATION'); passa = lambda e: max(max(a - math.degrees(getattr(LR, 'max_' + k)), math.degrees(getattr(LR, 'min_' + k)) - a, 0) for a, k in zip(e, 'xyz'))   # graus além do limite do punho


def por(x):
    for n in ARM: PB[n].matrix_basis = B0[n]
    up(); az, pi, ro = x[3:6]; f = Vector((s * math.sin(az) * math.cos(pi), -math.cos(az) * math.cos(pi), -math.sin(pi))); c = Vector((0, 0, -1)); c = (c - f * c.dot(f)).normalized(); c = Matrix.Rotation(s * ro, 3, f) @ c
    G['mao_ate'](l, s, Vector(x[:3]) / 1000, f, c, x[9]); G['curvar'](l, *x[6:9]); return f, c


def nota(x, tudo=False):
    por(x); M = np.array([np.array(PB[b].matrix @ inv[b]) for b in B]); X = np.einsum('vb,bij,vj->vi', wi, M, co)[:, :3]; d, dp = np.empty(len(I)), np.empty(len(I))
    for k, v in enumerate(X):
        v = Vector(v); d[k] = bv.find_nearest(v)[3] * (-1 if dentro(v) else 1); dp[k] = bp.find_nearest(v)[3]
    d *= 1000; dp *= 1000; en = np.maximum(-d - 2, 0); c = np.exp(-(dp / 7) ** 2) * PALMAR * ar; g = [c[GR == k].sum() / max((ar * PALMAR)[GR == k].sum(), 1e-6) for k in range(5)]
    h = PB[f'hand.{l}']; fa = PB[f'forearm.{l}'].vector; dedos = sum((PB[f'dedo{i}_1.{l}'].head for i in (1, 2, 3)), Vector()) / 3 - h.head; pu = math.degrees(fa.angle(dedos)); lim = np.array([math.degrees(v) for v in h.matrix_basis.to_euler()])
    Y = np.einsum('vb,bij,vj->vi', wb, np.array([np.array(PB[b].matrix @ m) for b, m in zip(BB, ib)]), cb)[:, :3]; eb = 0
    for v in Y: v = Vector(v); u = bv.find_nearest(v)[3] * 1000; eb = max(eb, u if u > eb and dentro(v) else 0)
    longe = (h.head - Vector(x[:3]) / 1000).length * 1000; cota = PB[f'upper_arm.{l}'].tail
    perto = [np.average(np.minimum(dp[(GR == k) & PALMAR], 200), weights=ar[(GR == k) & PALMAR]) for k in range(4)]   # puxa a mão para o joelho mesmo de longe
    n = -.012 * perto[0] - .005 * sum(perto[1:]) + 3 * g[0] + g[1] + g[2] + g[3] + .3 * g[4] - .004 * (en ** 2 * ar).sum() - .02 * en.max() - .002 * max(pu - 55, 0) ** 2 - .0004 * max(abs(x[6]) - 50, 0) ** 2 - .0004 * max(abs(x[7]) - 50, 0) ** 2 - .01 * longe - .1 * max(eb - 5, 0) - 2 * max(abs(x[3]) - .6, 0) - .0006 * passa(lim) ** 2
    return (n, dict(nota=round(n, 2), perto=[round(float(v)) for v in perto], contato=[round(float(v), 2) for v in g], cm2=round(float(c.sum()), 1), encostada_mm=round(float(dp[PALMAR].min()), 1), braco_entra_mm=round(float(eb), 1), entra_mm=round(float(-d.min()), 1), punho=round(pu), giro_mao=[round(v) for v in lim], passa_do_limite=round(passa(lim), 1), falta_mm=round(longe, 1))) if tudo else n


if SEM == 0:   # mede a mão da pose, sem procurar
    v3 = lambda q: Vector((s * q[0], -q[1], q[2])).normalized(); f, c = v3(p['dedos'][LADO]), v3(p['palmas'][LADO]); b = Vector((0, 0, -1)); b = (b - f * b.dot(f)).normalized(); c = (c - f * c.dot(f)).normalized()
    x = [*p['punhos'][LADO], math.atan2(s * f.x, -f.y), -math.asin(f.z), s * math.atan2(b.cross(c).dot(f), b.dot(c)), *p['curva'][LADO], p['cotovelos'][LADO]]; R = nota(x, True)[1]; R.update(x=[float(v) for v in x], joelho=[float(v * 1000) for v in PB[f'shin.{l}'].head]); json.dump(R, open(f'{P}/mao_{LADO}0.json', 'w')); print('MAO', LADO, 0, json.dumps(R)); sys.exit()


# procura (CMA-ES curto)
k0 = PB[f'shin.{l}'].head * 1000; x0 = np.array([k0.x, k0.y + 60, k0.z + 110, 0, .5, 0, 5, 15, 0., 15]); lo = np.array([-500, -250, 200, -.8, -.4, -1.2, -25, -25, -30., -10]); hi = np.array([500, 200, 520, .8, 1.5, 1.2, 70, 80, 45., 60]); sg = np.array([35, 40, 35, .3, .3, .3, 15, 15, 12., 20]); r = np.random.default_rng(SEM); n = 10; la, mu = 14, 7; w = np.log(mu + .5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); me_ = 1 / (w ** 2).sum()
cs = (me_ + 2) / (n + me_ + 5); ds = 1 + cs; cc = (4 + me_ / n) / (n + 4 + 2 * me_ / n); c1 = 2 / ((n + 1.3) ** 2 + me_); cm = min(1 - c1, 2 * (me_ - 2 + 1 / me_) / ((n + 2) ** 2 + me_)); C, ps, pc, sig = np.eye(n), np.zeros(n), np.zeros(n), 1.; NG = 170
if DE: q = json.load(open(DE[0])); x0 = np.array(q['x']); x0[:3] += np.array(PB[f'shin.{l}'].head) * 1000 - np.array(q['joelho']); sg *= .25; NG = 70
m = (x0 + (0 if DE else 1) * r.normal(0, .5, n) * sg) / sg; chi = math.sqrt(n) * (1 - 1 / (4 * n)); best = (-1e9, None)
for g in range(NG):
    e, Q = np.linalg.eigh(C); e = np.sqrt(np.maximum(e, 1e-12)); Y = (r.normal(size=(la, n)) * e) @ Q.T; X = np.clip((m + sig * Y) * sg, lo, hi); f = [nota(x) for x in X]; o = np.argsort(f)[::-1]
    if f[o[0]] > best[0]: best = (f[o[0]], X[o[0]].copy())
    Y = (X / sg - m) / sig; y = (w[:, None] * Y[o[:mu]]).sum(0); m = m + sig * y; ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * me_) * (Q @ ((Q.T @ y) / e)); pc = (1 - cc) * pc + math.sqrt(cc * (2 - cc) * me_) * y; C = (1 - c1 - cm) * C + c1 * np.outer(pc, pc) + cm * sum(a * np.outer(b, b) for a, b in zip(w, Y[o[:mu]])); sig *= math.exp(cs / ds * (np.linalg.norm(ps) / chi - 1))
x = best[1]; F, c = por(x); R = nota(x, True)[1]; R.update(punhos=[round(float(v)) for v in (s * 0 + x[0], x[1], x[2])], dedos=[round(v, 3) for v in (s * F.x, -F.y, F.z)], palmas=[round(v, 3) for v in (s * c.x, -c.y, c.z)], curva=[round(float(v)) for v in x[6:9]], cotovelos=round(float(x[9])), x=[float(v) for v in x], joelho=[float(v * 1000) for v in PB[f'shin.{l}'].head]); json.dump(R, open(f'{P}/mao_{LADO}{SEM}.json', 'w')); print('MAO', LADO, SEM, json.dumps(R))
