"""Legibilidade da silhueta por ação e ângulo. python3 src/avaliacao_visual/silhueta.py <pasta av> <saida.json>
Lê = mais da metade da mão fora do contorno do resto do corpo (mesmo corte do conferidor). Ângulos: 0 frente/costas, 45 e -45 três quartos, 90 perfil.
Espelho: o contorno de um ângulo é igual ao do lado oposto, só espelhado."""
import sys, json, numpy as np
D, out = sys.argv[1:3]; V = ('orig', 'G25', 'g1'); Z = {v: np.load(f'{D}/{v}.npz') for v in V}; Z = {v: {k: z[k] for k in ('fac', 'sil', 'bits', 'mao', 'omb', 'cabR')} for v, z in Z.items()}; fac = Z['g1']['fac']; Q = json.load(open(f'{D}/quadros.json')); R = {'acoes': {}, 'geral': {}}; A = ('0', '45', '-45', '90')
f = {v: Z[v]['sil'][..., 1] / np.maximum(Z[v]['sil'][..., 0], 1) for v in V}; fb = {v: Z[v]['sil'][..., 3] / np.maximum(Z[v]['sil'][..., 2], 1) for v in V}   # fração da mão / do braço todo fora do contorno
m = np.isin(fac, list(Q))
for v in V: R['geral'][v] = {'mao_le_%': {A[g]: [round(100 * float((f[v][m][:, g, l] > .5).mean())) for l in (0, 1)] for g in range(4)}, 'braco_fora_%': {A[g]: [round(100 * float(fb[v][m][:, g, l].mean())) for l in (0, 1)] for g in range(4)}}
I = {v: np.unpackbits(Z[v]['bits'], axis=-1) for v in V}
def xor(a, b, k): return 100 * (I[a][k] ^ I[b][k]).sum(-1) / I['orig'][k].sum(-1)
for a, q in Q.items():
    k = np.where(fac == a)[0]; l = 'ED'.index(q['mao']); r = {'mao': q['mao'], 'quadros': len(k)}
    for v in V: r[v] = {A[g]: [round(100 * float((f[v][k, g, h] > .5).mean())) for h in (0, 1)] for g in range(4)}; r[v]['media_mao_fora'] = [round(100 * float(f[v][k][:, :, h].mean())) for h in (0, 1)]
    r['perde'] = {v: {A[g]: [int(((f['orig'][k, g, h] > .5) & (f[v][k, g, h] < .35)).sum()) for h in (0, 1)] for g in range(4)} for v in ('G25', 'g1')}
    r['ganha'] = {v: {A[g]: [int(((f['orig'][k, g, h] < .35) & (f[v][k, g, h] > .5)).sum()) for h in (0, 1)] for g in range(4)} for v in ('G25', 'g1')}
    r['muda_contorno_%'] = {v: [round(float(x), 1) for x in xor(v, 'orig', k).mean(0)] for v in ('G25', 'g1')}; R['acoes'][a] = r
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R['geral'], ensure_ascii=False))
print('ação                 quadros | mão D lê % frente/45E/45D/perfil: orig G25 corr | mão E')
for a, r in R['acoes'].items(): print(f"{a:18s} {r['quadros']:3d} {r['mao']} | " + ' | '.join('/'.join(f"{r[v][g][h]:3d}" for g in A) for h in (1, 0) for v in V) + f" | muda {r['muda_contorno_%']}")
