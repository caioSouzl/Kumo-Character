"""Verificador do contrato: VERIFICADO / FALHOU / INCONCLUSIVO. Recusa contrato alterado depois de congelado."""
import json, hashlib, sys
c_path, m_path = sys.argv[1], sys.argv[2]
raw = json.load(open(c_path)); dig = hashlib.sha256(json.dumps(raw, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
if dig != open(c_path + '.sha256').read().split()[0]: sys.exit('contrato alterado depois de congelado')
m = json.load(open(m_path)); res = []
for ch in raw['checks']:
    v = m.get(ch['id'])
    if v is None: res.append((ch['id'], None, 'INCONCLUSIVO')); continue
    ok = ('min' not in ch or v >= ch['min']) and ('max' not in ch or v <= ch['max'])
    res.append((ch['id'], v, 'ok' if ok else 'FALHOU'))
for r in res: print(f"{r[2]:12s} {r[0]:24s} {r[1]}")
st = 'INCONCLUSIVO' if any(r[2] == 'INCONCLUSIVO' for r in res) else ('VERIFICADO' if all(r[2] == 'ok' for r in res) else 'FALHOU')
print('VEREDITO', st, 'contrato', dig[:12])
