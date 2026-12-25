"""Gesto, silhueta e distância entre os membros, quadro a quadro: oficial e1e7 contra a cópia com a pele da G25 (só leitura).
  ENTERRADO_SO=… RASTER_SO=… python3 src/pele_oficial/medir_corpo.py <pasta com c_*.npz e m_*.npz de e1e7, nova e p1> <saida.json> [ações separadas por vírgula]
Usa as mesmas contas de src/avaliacao_visual (medir.py e distancia.py) e de src/auditoria_corpo/corpo.py.
  gesto      quanto andam o centro e o giro das mãos e da cabeça
  silhueta   parte do contorno que muda, em % da área do corpo, em 4 ângulos (0 frente, 45 e -45 três quartos, 90 perfil); e se a mão "lê" (mais da metade fora do contorno do corpo)
  distância  antebraço ou mão até tronco, cabeça, pernas, outro braço e cauda, em mm; negativo = está dentro (só conta acima de 3 mm)"""
import sys, json, multiprocessing; sys.path[:0] = ['src/avaliacao_visual', 'src/auditoria_corpo', 'src/juntas_ombro']; from medir import *
D, OUT = sys.argv[1:3]; V = ('e1e7', 'nova'); C = {v: Corpo(f'{D}/c_{v}.npz') for v in V}; L = {v: LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz') for v in V}; c = C['e1e7']; fac = np.array([str(x) for x in L['e1e7'].fac]); AL = ('tronco', 'cabeça', 'pernas', 'outro braço', 'cauda'); tudo = np.arange(c.nv)
BT = {v: bits_tri(C[v]) for v in V}; VJ = conjuntos(c); fT = c.pf[c.dono]; boca = np.isin(c.T, np.where(c.w0[:c.nv] != 0)[0]).any(1); nP = len(PARTES)
alvo = lambda l, al: [I(x) for x in (al or [f'{m}.{"D" if l == "E" else "E"}' for m in ('braco', 'antebraco', 'mao')])]
OK = {(l, a): np.isin(fT, alvo(l, al)) & ~boca for l in 'ED' for a, al in enumerate(ALVO)}; VM = {(l, m): np.where((c.pv == I(f'{p}.{l}')) & c.corpo)[0] for l in 'ED' for m, p in enumerate(('antebraco', 'mao'))}
def mede(v, j):   # partes e alvos são os do e1e7 nas duas versões, para a comparação ser do mesmo pedaço de pele
    X = L[v].deform(C[v].W, j, tudo); _, f, q = c.medir(X); g = np.zeros((nP, nP)); m = (f > 0) & (q >= 0); a, b = c.pq[m], c.pf[q[m]]; np.maximum.at(g, (a, b), f[m] * 1000); g = np.maximum(g, g.T); im = [imagem(c, X, BT['e1e7'], x) for x in ANG]; d = np.zeros((2, 2, 5))
    for li, l in enumerate('ED'):
        for mi, p in enumerate(('antebraco', 'mao')):
            for ai, al in enumerate(ALVO): fundo = g[I(f'{p}.{l}'), alvo(l, al)].max(); d[li, mi, ai] = -fundo if fundo > 3 else 1000 * c.perto(X, OK[l, ai], X[VM[l, mi]])[0].min()
    le = [[((i & h) > 0).sum() and float((((i & h) > 0) & ((i & (255 - h - b)) == 0)).sum() / ((i & h) > 0).sum()) for h, b in ((4, 2), (16, 8))] for i in im]
    return X, d, im, np.array(le, float)
def quadro(j):
    (Xa, da, ia, la), (Xb, db, ib, lb) = mede('e1e7', j), mede('nova', j); ge = [float(max(np.linalg.norm(Xa[i] - Xb[i], axis=1).max() for i in (VJ['E']['mao'], VJ['D']['mao'], VJ['cab']))) * 1000]
    return j, ge[0], [100 * float(((x > 0) ^ (y > 0)).sum() / (x > 0).sum()) for x, y in zip(ia, ib)], la, lb, da, db
def aceno():   # a mesma conta de src/piloto_acenar/conferir_incorporacao.py: arestas do braço direito e do ombro nos 49 quadros de O_Acenar
    m = C['nova']; g = [i for i, n in enumerate(m.gn) if n in ('shoulder.R', 'upper_arm.R', 'forearm.R', 'hand.R') or n.startswith(('dedo', 'polegar', 'meta')) and n.endswith('.R')]; s = m.W[:, g].sum(1) > .02; e = m.edges[s[m.edges].any(1) & m.corpo[m.edges].all(1)]; r = np.linalg.norm(m.co[e[:, 0]] - m.co[e[:, 1]], axis=1); e, r = e[r > .002], r[r > .002]; R = {}
    for v in ('e1e7', 'nova', 'p1'): l = LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz'); w = np.load(f'{D}/c_{v}.npz')['W']; q = np.array([np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / r for X in (l.deform(w, j, tudo) for j in np.where(l.fac == 'O_Acenar')[0])]); R[v] = {'pior esticada': round(float(q.max()), 2), 'arestas acima de 2x, média por quadro': round(float((q > 2).sum(1).mean()), 1), 'arestas abaixo de 0,5x, média por quadro': round(float((q < .5).sum(1).mean()), 1)}
    return R
if __name__ == '__main__':
    quer = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else set(fac); J = [j for j in range(len(fac)) if fac[j] in quer]
    with multiprocessing.get_context('fork').Pool(4) as p: Q = p.map(quadro, J, chunksize=4)
    f = np.array([fac[q[0]] for q in Q]); ge = np.array([q[1] for q in Q]); si = np.array([q[2] for q in Q]); la, lb = (np.array([q[k] for q in Q]) for k in (3, 4)); da, db = (np.array([q[k] for q in Q]) for k in (5, 6)); dentro = lambda d: d.min(2) < -15   # d.min(2): antebraço ou mão, o que estiver mais perto
    A4 = ('frente', '3/4 esquerda', '3/4 direita', 'perfil'); mda, mdb = da.min(2), db.min(2); R = {'quadros': len(J), 'gesto: maior movimento da pele das mãos e da cabeça (mm)': round(float(ge.max()), 6), 'silhueta: parte do contorno que muda (%)': {n: {'média': round(float(si[:, k].mean()), 3), 'maior': round(float(si[:, k].max()), 2), 'onde': f'{f[si[:, k].argmax()]} quadro {int(si[:, k].argmax() - np.where(f == f[si[:, k].argmax()])[0][0])}'} for k, n in enumerate(A4)},
         'silhueta: leituras da mão que mudam de lado (de ' + str(la.size) + ')': {'ganha': int(((la <= .5) & (lb > .5)).sum()), 'perde': int(((la > .5) & (lb <= .5)).sum())}, 'distância': {}, 'pele do aceno (p1 = piloto aprovado)': aceno(), 'por ação': {}}
    for ai, al in enumerate(AL): x, y = mda[:, :, ai], mdb[:, :, ai]; R['distância'][al] = {'quadros dentro (mais de 15 mm) [e1e7, nova]': [int((x < -15).any(1).sum()), int((y < -15).any(1).sum())], 'pior (mm) [e1e7, nova]': [round(float(x.min()), 1), round(float(y.min()), 1)], 'maior mudança num quadro (mm)': round(float(np.abs(x - y).max()), 1), 'são os mesmos quadros': bool(((x < -15) == (y < -15)).all()), 'quadros em que a folga muda mais de 5 mm [mais perto, mais longe]': [int((y - x < -5).any(1).sum()), int((y - x > 5).any(1).sum())]}
    for a in dict.fromkeys(f.tolist()):
        k = f == a; r = {'contorno que muda, maior (%)': round(float(si[k].max()), 2), 'mão lê menos (quadros-ângulo)': int(((la[k] > .5) & (lb[k] <= .5)).sum())}; e = {}
        for li, l in enumerate('ED'):
            for ai, al in enumerate(AL):
                x, y = mda[k][:, li, ai], mdb[k][:, li, ai]
                if np.abs(x - y).max() > 5: q = int(np.abs(x - y).argmax()); e[f'{l} {al}'] = {'quadros dentro [e1e7, nova]': [int((x < -15).sum()), int((y < -15).sum())], 'pior [e1e7, nova]': [round(float(x.min()), 1), round(float(y.min()), 1)], 'maior mudança': [q, round(float(x[q]), 1), round(float(y[q]), 1)]}
        if e: r['distância muda mais de 5 mm'] = e
        R['por ação'][a] = r
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(json.dumps({k: v for k, v in R.items() if k != 'por ação'}, ensure_ascii=False, indent=1)); [print(a, json.dumps(r, ensure_ascii=False)) for a, r in R['por ação'].items() if len(r) > 2 or r['contorno que muda, maior (%)'] > .5 or r['mão lê menos (quadros-ângulo)']]
