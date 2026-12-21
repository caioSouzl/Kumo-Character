"""Variantes das junções A, B, C e D (pesos novos fora do Blender; nada é gravado no .blend aqui).
Cada junção tem sua regra:
  braco  o osso do braço daquele lado (a parte que acompanha o braço);
  corpo  os ossos do corpo que dividem o peso com ele ali (cada vértice mantém a proporção entre eles);
  raio   distância pela malha, a partir dos vértices da costura, em que a passagem é refeita;
  z      faixa de altura liberada.
Método: a parte do braço (braco / (braco + corpo)) vira um campo harmônico (média dos vizinhos, peso 1/comprimento) na
região liberada, presa nos valores do e1e6 em volta. O corpo de cada vértice mantém a proporção entre seus ossos; um
vértice que era só braço recebe a proporção média dos vizinhos.
Fica sempre preso:
  o tronco abaixo do fundo da axila (z < 0,912, a peça separada do braço): é a correção 3b, sem peso de braço;
  a peça do braço abaixo do fundo da axila (a face de dentro do braço continua seguindo o braço);
  qualquer vértice com 2% ou mais de cabeça, pescoço, garganta, antebraço, mão, dedos, cauda ou coxa;
  o que está fora do raio e da faixa de z.
Nos vértices liberados só mudam o osso do braço e os ossos do corpo da junção; os outros pesos (um resto pequeno de
antebraço ou pescoço, por exemplo) ficam exatamente iguais.
No máximo 4 ossos por vértice; a soma do vértice não muda."""
import numpy as np, collections, heapq
ZAP = 0.912
JUNTAS = {
    'A': dict(braco='upper_arm.R', corpo=('chest', 'shoulder.R', 'spine', 'hips'), z=(0.88, 1.00), nome='axila D atrás'),
    'B': dict(braco='upper_arm.L', corpo=('shoulder.L', 'chest', 'spine'), z=(0.88, 1.00), nome='axila E frente'),
    'C': dict(braco='upper_arm.R', corpo=('shoulder.R', 'spine', 'chest'), z=(0.95, 1.08), nome='alto do ombro D'),
    'D': dict(braco='upper_arm.R', corpo=('chest', 'shoulder.R', 'spine', 'hips'), z=(0.90, 1.00), nome='frente da axila D'),
}
PROIBIDOS = ('head', 'neck', 'jaw', 'garganta', 'forearm', 'hand', 'dedo', 'polegar', 'metacarpo', 'tail_', 'thigh', 'palpebra', 'lingua')


def sementes(cronicos):
    cr, oc = cronicos['cronico_e1e6'], cronicos['ocasional_e1e6']
    return {'A': cr[2]['vertices'] + oc[2]['vertices'], 'B': cr[0]['vertices'] + cr[1]['vertices'] + oc[0]['vertices'],
            'C': cr[4]['vertices'] + oc[3]['vertices'], 'D': cr[3]['vertices']}


class Malha:
    def __init__(self, co, edges, gnomes):
        self.co, self.E, self.gn = co, edges, list(gnomes); NV = len(co)
        self.L = np.linalg.norm(co[edges[:, 0]] - co[edges[:, 1]], axis=1)
        self.viz = collections.defaultdict(list)
        for (a, b), l in zip(edges, self.L): self.viz[a].append((b, l)); self.viz[b].append((a, l))
        # peças abaixo do fundo da axila (como na etapa 3b): a maior é o tronco
        comp = -np.ones(NV, int); k = 0
        for v in range(NV):
            if co[v, 2] >= ZAP or comp[v] >= 0: continue
            st = [v]; comp[v] = k
            while st:
                x = st.pop()
                for y, _ in self.viz[x]:
                    if co[y, 2] < ZAP and comp[y] < 0: comp[y] = k; st.append(y)
            k += 1
        tr = collections.Counter(comp[comp >= 0]).most_common(1)[0][0]
        self.tronco_3b = comp == tr

    def dist(self, seeds, rmax):
        d = {int(s): 0.0 for s in seeds}; h = [(0.0, int(s)) for s in seeds]
        while h:
            x, v = heapq.heappop(h)
            if x > d.get(v, 9): continue
            for u, l in self.viz[v]:
                y = x + l
                if y <= rmax and y < d.get(u, 9): d[u] = y; heapq.heappush(h, (y, u))
        return d


def variante(M, W0, juntas, seeds, raios, iters=3000, lim_proib=0.02, baixo=None, piso=0.75, fixos=None, z=None):
    """juntas: lista de letras; raios: {letra: metros}. Devolve (W novo, relatório).
    baixo: {letra: metros} libera também o alto da peça do braço abaixo do fundo da axila, até essa distância das
    sementes, sem deixar a parte do braço cair abaixo de piso (a face de dentro do braço continua seguindo o braço).
    fixos: máscara de vértices que não podem mudar (por exemplo, os que outra junção já refez).
    z: {letra: (zmin, zmax)} troca a faixa de altura da junção."""
    W = W0.copy(); gn = M.gn; NV = len(M.co); R = {}
    proib = np.array([any(n.startswith(p) for p in PROIBIDOS) for n in gn])
    tem_proib = W0[:, proib].sum(1) >= lim_proib
    braco_baixo = (M.co[:, 2] < ZAP) & ~M.tronco_3b
    for J in juntas:
        P = JUNTAS[J]; ib = gn.index(P['braco']); ic = [gn.index(n) for n in P['corpo']]
        d = M.dist(seeds[J], raios[J]); zz = M.co[:, 2]; faixa = (z or {}).get(J, P['z'])
        livre = np.zeros(NV, bool)
        for v in d: livre[v] = True
        livre &= ~M.tronco_3b & ~braco_baixo & ~tem_proib & (zz >= faixa[0]) & (zz <= faixa[1])
        if fixos is not None: livre &= ~fixos
        lb = np.zeros(NV, bool)
        if baixo and baixo.get(J):
            for v, x in M.dist(seeds[J], baixo[J]).items(): lb[v] = True
            lb &= braco_baixo & ~tem_proib
        livre |= lb
        # outros ossos (fora de braco+corpo) ficam como estão; o vértice precisa ser quase todo braco+corpo
        tot = W[:, ib] + W[:, ic].sum(1); livre &= tot > 0.9
        s0 = np.where(tot > 1e-9, W[:, ib] / np.maximum(tot, 1e-9), 0.0)
        body = W[:, ic]; bt = body.sum(1, keepdims=True); comp = np.where(bt > 1e-9, body / np.maximum(bt, 1e-9), 0)
        E = M.E; w = 1 / M.L; s_ = np.r_[E[:, 0], E[:, 1]]; d_ = np.r_[E[:, 1], E[:, 0]]; ww = np.r_[w, w]
        ok = tot > 1e-6   # só vizinhos que têm braco+corpo contam na média
        sw = np.bincount(s_, weights=ww * ok[d_], minlength=NV)
        s = s0.copy()
        for _ in range(iters):
            nb = np.bincount(s_, weights=ww * ok[d_] * s[d_], minlength=NV) / np.maximum(sw, 1e-12)
            s[livre] = nb[livre]; s[lb] = np.maximum(s[lb], piso)
        # proporção do corpo para quem não tinha corpo: média dos vizinhos com corpo (repetida até preencher)
        temc = (bt[:, 0] > 1e-6)
        for _ in range(20):
            falta = livre & ~temc
            if not falta.any(): break
            wc = ww * temc[d_]; acc = np.zeros((NV, len(ic)))
            for k in range(len(ic)): acc[:, k] = np.bincount(s_, weights=wc * comp[d_, k], minlength=NV)
            sm = acc.sum(1); pode = falta & (sm > 0)
            comp[pode] = acc[pode] / sm[pode, None]; temc = temc | pode
        nw = W[livre].copy(); t = tot[livre]
        nw[:, ib] = s[livre] * t; nw[:, ic] = (1 - s[livre])[:, None] * t[:, None] * comp[livre]
        # no máximo 4 ossos: só saem ossos da junção (os outros ficam), a sobra volta aos ossos da junção que ficam
        mexe = np.zeros(len(gn), bool); mexe[ib] = True; mexe[ic] = True
        for k in range(len(nw)):
            v = np.where(livre)[0][k]
            nw[k, mexe & (nw[k] <= 1e-4)] = 0
            nz = np.where(nw[k] > 1e-4)[0]
            if len(nz) > 4:
                cand = [i for i in nz if mexe[i]]; outros = len(nz) - len(cand)
                keep = sorted(cand, key=lambda i: -nw[k, i])[:4 - outros]; drop = [i for i in cand if i not in keep]
                nw[k, drop] = 0
            alvo = W[v, mexe].sum(); atual = nw[k, mexe].sum()
            nw[k, mexe] *= alvo / atual
        W[livre] = nw
        mud = np.where(np.abs(W - W0).max(1) > 1e-4)[0]
        R[J] = {'nome': P['nome'], 'raio_m': raios[J], 'vertices_livres': int(livre.sum()),
                'vertices_mudados_ate_aqui': int(len(mud)), 'maior_troca': round(float(np.abs(W - W0).max()), 3)}
    return W, R
