"""Tarefas de foto do manual (só leitura; renderizar com src/auditoria_corpo/fotos.py). python3 src/manual_animacao/fotos_manual.py <pasta npz> <saida.npz>
  versões na pasta: g1 = cópia com os braços corrigidos; amp = prova de amplitude (src/auditoria_corpo/amplitude.py)."""
import sys; sys.path.insert(0, 'src/auditoria_corpo'); from tarefas import *
SIL = [('Acenar', 24), ('O_Apontar', 18), ('O_Mostrar', 20), ('O_Duvida', 22), ('O_Pensando', 30), ('KQ_Mexer', 13), ('KQ_Levantar', 13), ('KQ_Conversar', 44)]
DOB = [('joelho dobra .E', 'E', (30, 60, 75, 100), (-.0, 0, .22), .75), ('joelho dobra .D', 'D', (30, 45, 60, 100), (-.28, 0, .22), .75), ('cotovelo dobra .E', 'tqE', (30, 60, 90, 120), (.12, -.1, .78), .75), ('tornozelo ponta desce .E', 'E', (20, 35, 50, 60), (.05, 0, .14), .7), ('quadril à frente, joelho junto .E', 'E', (30, 60, 80, 110), (0, 0, .4), 1.05), ('cabeça atrás', 'E', (15, 25, 40, 60), (-.07, 0, 1.15), 1.3), ('cabeça à frente', 'E', (15, 25, 40, 60), (-.07, 0, 1.1), 1.3)]
if __name__ == '__main__':
    D, out = sys.argv[1:3]; T = Tarefas(D)
    for v in ('frente', 'D'): c, X = T.malha('g1', 'repouso', 0); T.add(f'peso_{v}', c, X, (0, -1, 0) if v == 'frente' else (-1, 0, 0), (-.07, .1, .98), 2.15, 'partes')
    for i, (a, q) in enumerate(SIL):
        c, X = T.malha('g1', a, q); al = (-.07, 0, .95); T.add(f'sil_{i}_c', c, X, 'frente', al, 2.05); T.add(f'sil_{i}_s', c, X, 'frente', al, 2.05, cor=np.zeros((c.nv, 3)))
    L = T.versao('amp')[1]; ang = np.load(f'{D}/m_amp.npz')['ang']
    for i, (a, v, G, al, e) in enumerate(DOB):
        for g in G: q = int(np.where(ang[L.fac.astype(str) == a] == g)[0][0]); c, X = T.malha('amp', a, q); T.add(f'dob_{i}_{g}', c, X, v, al, e)
    T.salvar(out)
