"""Quanto o antebraço e a mão entram no resto do corpo nas trocas gravadas por trocas.gd e em cada quadro das ações (só leitura).
  ENTERRADO_SO=<enterrado.so> python3 src/trocas/trocas.py <gravação sem extensão> <c.npz> <m.npz> <saida.json>
  c.npz: src/auditoria_corpo/extrair.py; m.npz: src/pernas/matrizes_limpas.py, do mesmo arquivo.
  Vale a ÁREA que entra, não só a profundidade: um ponto só pode dar 40 mm sem que nada apareça na foto. 100 cm² é onde começa a aparecer (V9-O/correcao/trocas/TROCAS.md).
  'piora' = o pior passo do meio da mistura menos o pior entre a pose de saída e a de chegada (o que é culpa da troca, e não da ação)."""
import sys, json; sys.dont_write_bytecode = True; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from concurrent.futures import ProcessPoolExecutor
G, CO, MA, OUT = sys.argv[1:5]; J = json.load(open(G + '.json')); S = J['amostras']; X = np.fromfile(G + '.f32', '<f4').reshape(len(S), len(J['ossos']), 3, 4).astype(float); Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); Y = np.zeros(X.shape[:2] + (4, 4)); Y[..., :3, :] = X; Y[..., 3, 3] = 1; Y = np.linalg.inv(Q) @ Y @ Q
c = Corpo(CO); L = LBS(MA, CO); fac = L.fac.astype(str); al = np.arange(c.nv); W = np.zeros((c.nv, len(J['ossos']))); [W.__setitem__((slice(None), k), c.W[:, c.gn.index(n)]) for k, n in enumerate(J['ossos']) if n in c.gn]; W /= np.maximum(W.sum(1, keepdims=True), 1e-12)
Z = np.load(MA); sn = [str(x) for x in Z['sknome']]; F = np.stack([Z['sk'][sn.index(n)] - Z['sk'][sn.index(str(Z['skrel'][sn.index(n)]))] for n in J['formas']]).astype(float)
ID = PARTES.index; BR = {l: [ID(f'antebraco.{l}'), ID(f'mao.{l}')] for l in 'ED'}; FORA = {l: [i for i, p in enumerate(PARTES) if p not in (f'braco.{l}', f'antebraco.{l}', f'mao.{l}', 'pescoco')] for l in 'ED'}; TR = ID('tronco')
def nota(P):
    """[mm, parte, área em cm²] por braço: só conta o que passa de 5 mm para dentro"""
    _, f, q = c.medir(P); r = []; outra = np.where(q >= 0, c.pf[q], -1)
    for l in 'ED':
        m = (np.isin(c.pq, BR[l]) & np.isin(outra, FORA[l])) | (np.isin(c.pq, FORA[l]) & np.isin(outra, BR[l])); i = np.argmax(np.where(m, f, 0)); a, b = c.pq[i], outra[i]; g = m & (f > .005); r += [round(float(f[i] * 1000), 1), PARTES[b if a in BR[l] else a], round(float(c.aq[g].sum() * 1e4), 1)] if g.any() else [0.0, '', 0.0]
    return r
def passo(j): s = S[j]; b = c.co + np.tensordot(np.array(s[5], float), F, 1); return nota(np.einsum('vij,vj->vi', np.einsum('vb,bij->vij', W, Y[j]), np.c_[b, np.ones(c.nv)])[:, :3])
def quadro(j): return nota(L.deform(c.W, j, al))
if __name__ == '__main__':
    k = [j for j, a in enumerate(fac) if not a.startswith(('Cauda_', 'Boca_', 'Lingua_', 'Piscar', 'Pose_'))]
    with ProcessPoolExecutor(int(sys.argv[5]) if len(sys.argv) > 5 else 4) as ex: A = list(ex.map(quadro, k, chunksize=20)); R = list(ex.map(passo, range(len(S)), chunksize=60))
    AC = {}
    for j, r in zip(k, A): AC.setdefault(fac[j], []).append(r)
    T = {}
    for s, r in zip(S, R): T.setdefault((s[0], s[1], s[2], s[3]), []).append(r)
    t = []; LADO = ((0, 'esquerdo'), (3, 'direito'))
    for (de, para, parte, dur), v in T.items():
        for i, l in LADO:
            p = max(range(1, len(v) - 1), key=lambda n: v[n][i + 2]); m = v[p]; pontas = max(v[0][i + 2], v[-1][i + 2]); t.append({'de': de, 'para': para, 'sai em': parte, 'mistura': dur, 'braço': l, 'passo': p, 'pontas_cm2': pontas, 'meio_cm2': m[i + 2], 'meio_mm': m[i], 'parte': m[i + 1], 'piora_cm2': round(m[i + 2] - pontas, 1)})
    json.dump({'godot': J['godot'], 'passos medidos': len(S), 'acoes': {a: {'quadros': len(v), **{l: dict(zip(('mm', 'parte', 'cm2'), max((r[i:i + 3] for r in v), key=lambda x: x[2])), quadro=max(range(len(v)), key=lambda n: v[n][i + 2]), acima_de_100_cm2=sum(r[i + 2] > 100 for r in v)) for i, l in LADO}} for a, v in AC.items()}, 'trocas': t}, open(OUT, 'w'), ensure_ascii=False, indent=0); print('MEDIDO', len(t))
