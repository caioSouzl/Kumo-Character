"""Limite de cada olho em 8 direções: até onde a pupila fica com 60% à mostra, com teto de 44 graus. python3 src/olhos_giro/v2/limites.py <alcance.json> <limites.json>"""
import json, sys
a = json.load(open(sys.argv[1]))['limites [controle, graus que o olho gira]']; r = {s: {d: min(44., v['60%'][1]) for d, v in a[s].items()} for s in 'LR'}; json.dump(r, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False); print('LIMITES', r)
