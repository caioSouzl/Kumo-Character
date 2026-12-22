"""Resume a varredura: pares de partes, ações, início e pico. python3 src/auditoria_corpo/analisar.py <pasta> <saida.json> G25 orig ...
  Classes (pela distância na pele, em repouso, entre o ponto enterrado e a pele que o cobre): A = 12 cm ou mais (partes diferentes); B = menos (dobra da junta).
  Fundo: até 5 mm = contato (E); mais de 15 mm = visível; mais de 40 mm = grave.
  'pose': pontos rígidos (90% ou mais do peso no osso da própria parte) enterrados mais de 5 mm: nenhum ajuste de peso na junta os tira de lá."""
import sys, json; from corpo import *
D, OUT, VS = sys.argv[1], sys.argv[2], sys.argv[3:]; c0 = Corpo(f'{D}/c_G25.npz'); GE = c0.geodesica(.13); vf = np.array([f[0] for f in c0.F]); vq = np.r_[np.arange(c0.nv), vf]; pq, pf = c0.pq, c0.pf; area = c0.aq * 1e4
nome = lambda a, b: ' × '.join(sorted((PARTES[a], PARTES[b]), key=PARTES.index)); R = {}
for v in VS:
    c = Corpo(f'{D}/c_{v}.npz'); fac = np.load(f'{D}/m_{v}.npz')['fac']; n = len(fac); F = np.zeros((n, c.nq), np.float32); Q = np.zeros((n, c.nq), np.int16)
    for k in range(3): z = np.load(f'{D}/f_{v}_{k}.npz'); F[z['J']] = z['fundo_mm']; Q[z['J']] = z['face']
    A = np.zeros((c.nv, len(PARTES))); [A.__setitem__((slice(None), PARTES.index(parte_do_osso(g))), A[:, PARTES.index(parte_do_osso(g))] + c.W[:, i]) for i, g in enumerate(c.gn)]
    dom = c.W.max(1) >= .9; rig = np.r_[dom, np.array([dom[f].all() for f in c.F])]
    ini = {a: int(np.where(fac == a)[0][0]) for a in dict.fromkeys(fac)}; S = collections.defaultdict(lambda: np.zeros((n, 4), np.float32))   # fundo, área >5, fundo rígido, nº
    for j in range(n):
        i = np.where((F[j] > 2) & (Q[j] >= 0))[0]
        if not len(i): continue
        q = Q[j, i]; cl = np.where(GE[vq[i], vf[q]] >= .12, 'A', 'B'); a, b = pq[i], pf[q]; ch = collections.defaultdict(list)
        for k in range(len(i)): ch[(cl[k], nome(a[k], b[k]))].append(i[k])
        for key, ii in ch.items(): f = F[j, ii]; r = rig[ii]; S[key][j] = (f.max(), area[ii][f > 5].sum(), f[r].max() if r.any() else 0, (f > 5).sum())
    T = []
    for (cl, p), M in S.items():
        for a, k in ini.items():
            m = M[fac == a]; vis = m[:, 0] > 15
            if m[:, 0].max() <= 5: continue
            T.append(dict(classe=cl, par=p, acao=a, quadros=len(m), q5=int((m[:, 0] > 5).sum()), q15=int(vis.sum()), q40=int((m[:, 0] > 40).sum()), pico_mm=round(float(m[:, 0].max())), no_quadro=int(m[:, 0].argmax()), inicio_15=int(vis.argmax()) if vis.any() else None, area_cm2=round(float(m[:, 1].max())), pose_mm=round(float(m[:, 2].max())), pose_q5=int((m[:, 2] > 5).sum())))
    R[v] = T; np.savez_compressed(f'{D}/s_{v}.npz', chaves=np.array([f'{a}|{b}' for a, b in S]), M=np.stack(list(S.values()))); print('ANALISAR_OK', v)
json.dump(R, open(OUT, 'w'), ensure_ascii=False)
