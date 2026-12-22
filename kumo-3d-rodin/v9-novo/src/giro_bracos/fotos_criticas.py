"""Quadros críticos: original × G25 × corrigida. python3 src/giro_bracos/fotos_criticas.py <pasta> <tarefas.npz>"""
import sys; sys.path.insert(0, 'src/auditoria_corpo'); from tarefas import *
P = {'repouso': [('Parado', 24), ('KQ_Parado', 30), ('Pose_Apresentacao', 0)], 'perto do tronco': [('Caminhar', 3), ('Correr', 1), ('KQ_Mexer', 24), ('KQ_Levar_Golpe', 5)], 'elevação': [('Acenar', 24), ('O_Acenar', 28), ('Comemorar', 15), ('Cair', 12)], 'cruzando à frente': [('O_Pensando', 17), ('O_Duvida', 24), ('KQ_Conversar', 40), ('KQ_Trotar', 10)], 'lateral': [('Apontar', 15), ('O_Apontar', 18), ('O_Mostrar', 22), ('KQ_Dancar', 2)]}
if __name__ == '__main__':
    D, OUT = sys.argv[1:3]; T = Tarefas(D)
    for v in ('orig', 'G25', 'g1'):
        for a, q in [x for l in P.values() for x in l]:
            c, X = T.malha(v, a, q)
            for vi in ('frente', 'tqE', 'tqD'): T.add(f'k_{v}_{a}_{vi}', c, X, vi)
            T.add(f'k_{v}_{a}_x', c, X, 'frente', modo='enterrado', raio=1)
    T.salvar(OUT)
