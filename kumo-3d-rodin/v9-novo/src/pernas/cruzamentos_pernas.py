"""Cruzamentos de faces nas pernas e na base da cauda (z de repouso < 0,62, sem as mãos), com o mesmo método de juntas_ombro/cruzamentos.py.
blender -b <arquivo.blend> --python src/pernas/cruzamentos_pernas.py -- <matrizes.npz> <conf.npz> <saida.json> [pesos.npz ...]"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'juntas_ombro', 'cruzamentos.py'); s = open(P).read(); velho = 'reg = (z > 0.78) & (z < 1.25)'
assert velho in s
s = s.replace(velho, "_g = [i for i, n in enumerate(L.gn) if n.startswith(('hand', 'dedo', 'polegar', 'metacarpo', 'forearm'))] + [i for i, n in enumerate(L.gn) if n.startswith('tail') and int(n.split('_')[1]) > 4]\nreg = (z < 0.62) & (np.load(a[1])['W'][:, _g].sum(1) < 0.05)")
__file__ = P; exec(compile(s, P, 'exec'))
