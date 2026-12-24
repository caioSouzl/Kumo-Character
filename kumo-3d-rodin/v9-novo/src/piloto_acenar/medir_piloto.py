"""O_Acenar pelos quatro critérios, no Godot: original, G25, corrigida e piloto. python3 src/piloto_acenar/medir_piloto.py <versao> <pasta pa> → <pasta pa>/md_<versao>.npz
Separa três coisas que não são iguais:
  INTERPENETRAÇÃO  as superfícies se cruzam e a pele fica mais de 5 mm dentro (contas de manual_animacao/contato.py)
  CONTATO          não entra, mas a folga é menor que 5 mm
  OCULTAÇÃO        só visual, por ângulo: quanto da mão some atrás do corpo, quanto dela passa na frente da cabeça e quanto da cabeça e do olho direito a mão e o antebraço tapam. Não é defeito por si.
  PALMA            estimativa, por dois métodos (ver o fim do arquivo). 100% = de frente para quem olha, 0 = de lado, negativo = de costas"""
import sys, ctypes; sys.path.insert(0, 'src/piloto_acenar'); from modelo import *
v, D = sys.argv[1:3]; _f = ctypes.CDLL(D + '/frente.so'); c = Corpo(f'{D}/gd/c_{v}.npz'); L = LBS(f'{D}/gd/m_{v}.npz', f'{D}/gd/c_{v}.npz'); g25 = Corpo(f'{AC}/c_G25.npz'); fac = L.fac.astype(str); tempo = np.load(f'{D}/gd/m_{v}.npz')['tempo']; n = len(fac)
A, B = np.load(f'{D}/ct_{v}/cx_0.npz'), np.load(f'{D}/ct_{v}/cy_0.npz'); nP = len(PARTES); Y = B['Y'][1:, :nP, :nP]; G = A['G'][1:]; Y = Y + Y.transpose(0, 2, 1); G = np.maximum(G, G.transpose(0, 2, 1)); XS = A['X'][1:]
AL = {'tronco': ['tronco'], 'cabeca': ['cabeca', 'pescoco'], 'perna': ['coxa.E', 'coxa.D', 'canela.E', 'canela.D'], 'outro': None}; fT = g25.pf[g25.dono]; boca = np.isin(c.T, np.where(c.w0[:c.nv] != 0)[0]).any(1); dentro = np.zeros((n, 2, 2, 4)); folga = np.zeros((n, 2, 2, 4))
for li, l in enumerate('ED'):
    for mi, m in enumerate(('antebraco', 'mao')):
        vs = np.where((g25.pv == I(f'{m}.{l}')) & g25.corpo)[0]
        for ai, al in enumerate(AL.values()):
            x = [I(q) for q in (al or [f'{b}.{"D" if l == "E" else "E"}' for b in ('mao', 'antebraco', 'braco')])]; k = I(f'{m}.{l}'); dentro[:, li, mi, ai] = np.where(Y[:, k][:, x] > 0, G[:, k][:, x], 0).max(1); ok = np.isin(fT, x) & ~boca
            if li == 1 or ai == 1: folga[:, li, mi, ai] = [1000 * c.perto(X.astype(float), ok, X[vs].astype(float))[0].min() for X in XS]
# rótulos da imagem: 1 corpo, 2 cabeça, 3 olho direito dele, 4 antebraço direito, 5 mão direita, 6 mão esquerda
rot = np.ones(len(c.T), np.uint8); rot[fT == I('cabeca')] = 2; ce = g25.co[c.T].mean(1); rot[(fT == I('cabeca')) & (ce[:, 0] < -.22) & (ce[:, 2] > 1.36) & (ce[:, 2] < 1.60) & (ce[:, 1] < .10)] = 3; rot[fT == I('antebraco.D')] = 4; rot[fT == I('mao.D')] = 5; rot[fT == I('mao.E')] = 6; Nn = 420; ANG4 = (0, -40, 40, 90, -90); OLHO_MIN = 50   # abaixo disso o olho já está fora de vista pelo ângulo, e 'olho tapado' não se aplica (NaN)
def img(X, r, g):
    a = np.radians(g); u = X[:, 0] * np.cos(a) + (X[:, 1] - .1) * np.sin(a); d = -X[:, 0] * np.sin(a) + (X[:, 1] - .1) * np.cos(a); P = np.ascontiguousarray(np.c_[u / (2.5 / Nn) + Nn / 2, Nn / 2 - (X[:, 2] - 1.02) / (2.5 / Nn), d], float); im = np.zeros((Nn, Nn), np.uint8); z = np.zeros((Nn, Nn), np.float32); T = np.ascontiguousarray(c.T, np.int32); p = lambda q: q.ctypes.data_as(ctypes.c_void_p); _f.frente(p(P), p(T), len(T), p(np.ascontiguousarray(r)), Nn, p(im), p(z)); return im
so = {k: np.where(np.isin(rot, k), rot, 0).astype(np.uint8) for k in ((5,), (1, 2, 3, 6))}; oc = np.zeros((n, len(ANG4), 7))
for j in range(n):
    X = XS[j].astype(float)
    for gi, g in enumerate(ANG4):
        t = img(X, rot, g); m = img(X, so[(5,)], g) == 5; s = img(X, so[(1, 2, 3, 6)], g); cb = np.isin(s, (2, 3)); po = (s == 3).sum(); oc[j, gi] = [(t[m] == 5).mean(), (s[m] == 0).mean(), 1 - np.isin(t, (2, 3)).sum() / max(np.isin(s, (2, 3)).sum(), 1), 1 - (t == 3).sum() / po if po >= OLHO_MIN else np.nan, m.sum(), ((t == 5) & cb).sum() / m.sum(), (m & cb & (t != 5)).sum() / m.sum()]   # mão à vista; mão fora do contorno; cabeça tapada; olho tapado; pixels da mão; mão na frente da cabeça; mão escondida atrás da cabeça
VM = {l: np.where((g25.pv == I(f'mao.{l}')) & g25.corpo)[0] for l in 'ED'}; mao = np.stack([XS[:, VM[l]].mean(1) for l in 'ED'], 1); R = np.array([[rigido(c.co[VM[l]], X[VM[l]]) for l in 'ED'] for X in XS]); vc = np.where((g25.pv == I('cabeca')) & g25.corpo)[0]; cab = XS[:, vc].mean(1)
tips = np.mean([c.pon[f'dedo{i}_2.R'] for i in (1, 2, 3)], 0); fd = tips - c.cab['hand.R']; fd /= np.linalg.norm(fd); Vt = np.linalg.svd(g25.co[VM['D']] - g25.co[VM['D']].mean(0), full_matrices=False)[2]; nm = Vt[2] - fd * (Vt[2] @ fd); nm /= np.linalg.norm(nm)   # método 1, plano da mão: a direção mais fina da malha da mão no repouso, perpendicular aos dedos
pd = np.cross(c.pon['polegar_2.R'] - c.cab['hand.R'], fd); pd /= np.linalg.norm(pd); nm *= np.sign(nm @ pd)   # método 2, polegar x dedos: na mão direita, esse produto aponta para a palma. Ele também dá o sentido do método 1
np.savez_compressed(f'{D}/md_{v}.npz', fac=fac, tempo=tempo, dentro=dentro, folga=folga, oc=oc, mao=mao, R=R, cab=cab, palma=R[:, 1] @ nm, palma2=R[:, 1] @ pd, dedos=R[:, 1] @ fd); print('MD_OK', v, n)
