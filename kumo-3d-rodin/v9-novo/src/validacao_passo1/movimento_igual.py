"""O movimento é o mesmo, fora o giro retirado? (só leitura, matrizes da pele quadro a quadro)
python3 src/validacao_passo1/movimento_igual.py <pasta npz> <saida.json>     usa m_G25, m_g1 (corrigida) e m_orig, e c_g1
 1. giro da cópia em relação à G25, visto do próprio osso: tem de ser UMA constante por osso nos 1546 quadros (se for, nenhum gesto, tempo ou velocidade mudou)
 2. todos os outros ossos: matriz idêntica
 3. caminho da mão: distância até a G25 e até o original, e tamanho do percurso"""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS; from scipy.spatial.transform import Rotation as Ro
D, out = sys.argv[1:3]; Z = {v: np.load(f'{D}/m_{v}.npz') for v in ('G25', 'g1', 'orig')}; fac = Z['g1']['fac'].astype(str); N = [str(x) for x in Z['g1']['nomes']]; assert N == [str(x) for x in Z['G25']['nomes']] and all((z['fac'].astype(str) == fac).all() for z in Z.values()); ac = list(dict.fromkeys(fac)); R = {'quadros': len(fac), 'ossos': {}, 'velocidade': {}, 'mao': {}}
A, B = Z['G25']['M'].astype(float), Z['g1']['M'].astype(float); braco = lambda n: n.split('.')[0].rstrip('0123456789_') in ('shoulder', 'upper_arm', 'forearm', 'hand', 'metacarpo', 'dedo', 'polegar') ; mexe = np.isin(fac, [a for a in ac if np.abs(A[fac == a] - B[fac == a]).max() > 1e-5]); R['acoes_iguais'] = [a for a in ac if not mexe[fac == a].any()]
parados, pior = [], 0.
for i, n in enumerate(N):
    if not braco(n): e = float(np.abs(A[:, i] - B[:, i]).max()); pior = max(pior, e); e > 1e-5 and parados.append([n, e]); continue
    q = Ro.from_matrix(A[mexe, i, :3, :3]).inv() * Ro.from_matrix(B[mexe, i, :3, :3]); o = Ro.from_matrix(np.median(q.as_matrix(), 0)); d = np.degrees((o.inv() * q).magnitude()); f = np.where(d > .1)[0]; R['ossos'][n] = {'constante_graus': round(float(np.degrees(o.magnitude())), 1), 'desvio_mediano': round(float(np.median(d)), 4), 'quadros_fora': len(f), 'desvio_max': round(float(d.max()), 1), 'acoes_fora': dict(collections.Counter(fac[mexe][f].tolist()))}
R['outros_ossos'] = {'quantos': len(N) - len(R['ossos']), 'maior_diferenca': pior, 'diferentes': parados}
# velocidade de giro (graus por quadro), osso a osso: a mesma nas duas versões?
for n in ('upper_arm.L', 'forearm.L', 'hand.L', 'upper_arm.R', 'forearm.R', 'hand.R'):
    i = N.index(n); d = {}
    for v, M in (('G25', A), ('corrigida', B)): r = Ro.from_matrix(M[:, i, :3, :3]); w = np.degrees((r[:-1].inv() * r[1:]).magnitude()); w[fac[1:] != fac[:-1]] = 0; d[v] = w
    e = np.abs(d['G25'] - d['corrigida']); j = int(e.argmax()); R['velocidade'][n] = {'maior_diferenca_graus_por_quadro': round(float(e.max()), 2), 'onde': f'{fac[j]} q{j - int(np.where(fac == fac[j])[0][0])}', 'quadros_com_mais_de_0,1': int((e > .1).sum())}
c = Corpo(f'{D}/c_g1.npz'); L = {v: LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz') for v in Z}; C = {v: Corpo(f'{D}/c_{v}.npz') for v in Z}
for l in 'ED':
    P = {}
    for v in Z: ix = np.where((C[v].pv == PARTES.index(f'mao.{l}')) & C[v].corpo)[0]; P[v] = np.array([L[v].deform(C[v].W, j, ix).mean(0) for j in range(len(fac))])
    for a in ac:
        k = np.where((fac == a) & mexe)[0]
        if not len(k): continue
        per = lambda p: float(np.linalg.norm(np.diff(p[k], axis=0), axis=1).sum()); R['mao'].setdefault(a, {})[l] = {'longe_da_G25_mm': round(1000 * float(np.linalg.norm(P['g1'][k] - P['G25'][k], axis=1).max())), 'longe_do_original_mm': round(1000 * float(np.linalg.norm(P['g1'][k] - P['orig'][k], axis=1).max())), 'percurso_cm': {v: round(100 * per(P[v]), 1) for v in Z}}
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); [print(k, v) for k, v in R['ossos'].items() if 'dedo' not in k and 'poleg' not in k and 'metac' not in k]; print(R['outros_ossos'], R['acoes_iguais']); [print(k, v) for k, v in R['velocidade'].items()]; [print(a, m) for a, m in R['mao'].items()]
