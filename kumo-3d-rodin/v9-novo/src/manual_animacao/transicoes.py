"""De onde cada ação parte e onde ela chega, comparado com o Parado (só leitura). Serve para saber quais trocas entre ações dão tranco no jogo.
python3 src/manual_animacao/transicoes.py <pasta npz> <versao> <saida.json>     distância da pele, em mm (maior de cada parte), do primeiro e do último quadro até o quadro mais próximo do Parado"""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS
D, v, out = sys.argv[1:4]; c = Corpo(f'{D}/c_{v}.npz'); L = LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz'); fac = L.fac.astype(str); G = {'corpo e braços': [p for p in PARTES if p != 'cauda' and p != 'cabeca'], 'cabeça': ['cabeca'], 'cauda': ['cauda']}
S = {g: np.where(np.isin(c.pv, [PARTES.index(p) for p in ps]) & c.corpo)[0] for g, ps in G.items()}; al = np.arange(c.nv); P = [L.deform(c.W, j, al) for j in np.where(fac == 'Parado')[0]]; R = {}
for a in dict.fromkeys(fac):
    if a.startswith(('Cauda', 'Boca', 'Lingua', 'Piscar', 'Pose')): continue
    k = np.where(fac == a)[0]; r = {}
    for n, j in (('começo', k[0]), ('fim', k[-1])): X = L.deform(c.W, j, al); q = min(P, key=lambda p: np.abs(X[S['corpo e braços']] - p[S['corpo e braços']]).max()); d = np.linalg.norm(X - q, axis=1) * 1000; r[n] = {g: round(float(d[i].max())) for g, i in S.items()}
    R[a] = r
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); [print(a, r) for a, r in R.items()]
