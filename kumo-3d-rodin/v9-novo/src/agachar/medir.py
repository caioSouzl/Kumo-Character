"""Deformação de cada pose do agachar, com as réguas do manual (só leitura). ENTERRADO_SO=<enterrado.so> python3 src/agachar/medir.py <c_versao.npz> <pasta com malhas.npz (poses.py)>
  volume: pedaço de tubo da pele em volta da junta, % do repouso (src/auditoria_corpo/volume.py). O manual chama de defeito perder 30%.
  entra: até onde uma parte do corpo entra em outra, em mm, com a área enterrada em cm² (src/auditoria_corpo/corpo.py). O manual chama de defeito passar de 40 mm."""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from volume import Juntas; from concurrent.futures import ThreadPoolExecutor
cf, P = sys.argv[1:3]; c = Corpo(cf); J = Juntas(c); Z = np.load(f'{P}/malhas.npz'); N = ['joelho.E', 'joelho.D', 'tornozelo.E', 'tornozelo.D', 'bacia', 'cintura', 'peito e ombros', 'pescoço', 'cauda base']; V0 = {n: J.volume(c.co, n) for n in N}; bom = c.valido


def um(k):
    X = Z[k].astype(float); _, f, q = c.medir(X); f = np.where(bom, f, 0); f[(c.pq == 0) & (c.pf[q] == 0)] = 0; pares = collections.defaultdict(lambda: [0., 0.])
    for i in np.where(f > .003)[0]: t = tuple(sorted((PARTES[c.pq[i]], PARTES[c.pf[q[i]]]))); pares[t][0] = max(pares[t][0], f[i] * 1000); pares[t][1] += c.aq[i] * 1e4
    return k, {'volume_pct': {n: round(100 * J.volume(X, n) / V0[n], 1) for n in N}, 'entra': {' x '.join(t): {'mm': round(v[0]), 'cm2': round(v[1])} for t, v in sorted(pares.items(), key=lambda x: -x[1][0]) if v[0] >= 5}}


with ThreadPoolExecutor(4) as ex: R = dict(ex.map(um, Z.files))
json.dump(R, open(f'{P}/deforma.json', 'w'), ensure_ascii=False, indent=1)
for k, r in R.items(): print(f"{k:22s}", ' '.join(f"{n.replace('tornozelo', 'torn.')} {v}" for n, v in r['volume_pct'].items() if n not in ('cintura',)), '|', ', '.join(f"{t} {v['mm']}" for t, v in list(r['entra'].items())[:7]))
print('MEDIR_OK', len(R))
