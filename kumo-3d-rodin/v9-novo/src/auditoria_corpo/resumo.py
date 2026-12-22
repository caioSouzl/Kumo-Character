"""Junta a varredura em grupos legíveis, por quadro. python3 src/auditoria_corpo/resumo.py <pasta> <versao> → r_<versao>.npz (fundo e área por grupo e quadro)"""
import sys, glob; from corpo import *
D, v = sys.argv[1:3]; c = Corpo(f'{D}/c_G25.npz'); fam = {}
for i, p in enumerate(PARTES): r = p.split('.')[0]; fam[i] = 'B' if r in ('braco', 'antebraco', 'mao') else 'P' if r in ('coxa', 'canela', 'pe') else {'tronco': 'T', 'cauda': 'R', 'cabeca': 'C', 'pescoco': 'N'}[r]
lado = [p[-1] if '.' in p else '' for p in PARTES]; z = c.pontos(c.co)[:, 2]; GE = c.geodesica(.13); vf = np.array([f[0] for f in c.F]); vq = np.r_[np.arange(c.nv), vf]
G = ['braço no tronco', 'mão na cabeça', 'mão na perna', 'um braço no outro', 'axila e ombro', 'cotovelo e punho', 'dedos', 'quadril e virilha', 'joelho e tornozelo', 'uma perna na outra', 'perna na cauda', 'cauda', 'pescoço', 'cabeça e boca']
def grupo(a, b, A, za):
    x, y = sorted((fam[a], fam[b])); s = x + y; ma, mb = PARTES[a].startswith('mao'), PARTES[b].startswith('mao')
    if s == 'BT': return 0 if A else 4
    if s in ('BC', 'BN'): return 1
    if s in ('BP', 'BR'): return 2
    if s == 'BB': return (3 if lado[a] != lado[b] else 6 if ma and mb else 0 if A else 5)
    if s == 'TT': return 7 if za < .62 else 4
    if s == 'PT': return 7
    if s == 'PP': return 8 if lado[a] == lado[b] else 9
    if s == 'PR': return 10
    if s in ('RR', 'RT'): return 11
    if s == 'CC': return 13
    return 12
PT = [np.load(a) for a in sorted(glob.glob(f'{D}/f_{v}_[0-9].npz'))]; n = sum(len(q['J']) for q in PT); F = np.zeros((n, len(G)), np.float32); AR = F.copy()
for Zz in PT:
    fu, qu = Zz['fundo_mm'], Zz['face']
    for r, j in enumerate(Zz['J']):
        i = np.where(fu[r] > 5)[0]
        if not len(i): continue
        q = qu[r, i]; A = GE[vq[i], vf[q]] >= .12
        for t in range(len(i)): g = grupo(c.pq[i[t]], c.pf[q[t]], A[t], z[i[t]]); F[j, g] = max(F[j, g], fu[r, i[t]]); AR[j, g] += c.aq[i[t]] * 1e4 * (fu[r, i[t]] > 15)
np.savez_compressed(f'{D}/r_{v}.npz', grupos=np.array(G), F=F, A=AR); print('RESUMO_OK', v)
