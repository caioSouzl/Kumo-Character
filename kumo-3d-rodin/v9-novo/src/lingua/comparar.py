"""python3 src/lingua/comparar.py <blender.json> <outro.json>: maior distância, em mm, entre os ossos e entre as caixas da língua."""
import json, sys
a, b = (json.load(open(x)) for x in sys.argv[1:3]); d = lambda p, q: 1000 * sum((x - y) ** 2 for x, y in zip(p, q)) ** .5
for k in b:
    assert len(a[k]) == len(b[k]), (k, len(a[k]), len(b[k]))
    print(k, len(a[k]), 'quadros; ossos', round(max(d(p, q['ossos'][n]) for x, q in zip(a[k], b[k]) for n, p in x['ossos'].items()), 2), 'mm; peça', round(max(d(p, r) for x, q in zip(a[k], b[k]) for p, r in zip(x['caixa'], q['caixa'])), 2), 'mm')
