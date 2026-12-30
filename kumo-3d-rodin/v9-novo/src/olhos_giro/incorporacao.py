"""Confere a referência e1e14. python3 src/olhos_giro/incorporacao.py <comparação contra o e1e13.json> (na pasta v9-novo)"""
import sys, json, hashlib, re, ast
P = 'V9-O/correcao/'; X = P + 'experimental/'; O = P + 'kumo_v9_O_corrigido_'
h = lambda p, a='md5': hashlib.new(a, open(p, 'rb').read()).hexdigest()
NOVO, COPIA = O + 'e1e14.blend', X + 'kumo_v9_O_exp_e1e13_olhos_giro_2.blend'
G = dict(ast.literal_eval(re.search(r'^GUARDADOS = (\{.*?\})\n(?=\S)', open('src/braco_espelho/conferir_incorporacao.py').read().replace("O + ", "'" + O.split('/')[-1] + "' + ").replace("'" + O.split('/')[-1] + "' + 'e1", "'O:e1").replace("X + '", "'X:"), re.S | re.M).group(1)))
G = {(O + k[2:] if k.startswith('O:') else X + 'kumo_v9_O_exp_' + k[2:]): v for k, v in G.items()}
G.update({O + 'e1e13.blend': '2576ec09f8ea9a7f8c27df78012a42f7', O + 'e1e12.blend': 'ce9a97271215d00563063fc59b770e76', 'kumo_v9.blend': 'e6b74eaa55d38d4058639ba4adcfa149'})
c = json.load(open(sys.argv[1]))
R = {'arquivo': NOVO.split('/')[-1], 'md5': h(NOVO), 'sha256': h(NOVO, 'sha256'), 'idêntico à cópia aprovada, byte a byte': open(NOVO, 'rb').read() == open(COPIA, 'rb').read(), 'contra o e1e13': c, 'arquivos guardados intactos': {n: h(n) == m for n, m in G.items()}}
ok = {'cópia': R['idêntico à cópia aprovada, byte a byte'], 'animações': not c['curvas']['mudaram'] and not c['curvas']['sumiram'] and not c['curvas']['novos'], 'pesos': c['pesos do e1e13 que mudaram'] == 0, 'só os olhos nos ossos': all('olho' in x or x.startswith('brilho.') for k in ('ossos', 'restricoes') for x in c[k]['mudaram'] + c[k]['novos']), 'guardados': all(R['arquivos guardados intactos'].values())}
json.dump(R, open(P + 'olhos_giro/incorporacao/conferencia.json', 'w'), ensure_ascii=False, indent=1)
print('CONFERENCIA_OK' if all(ok.values()) else 'CONFERENCIA_FALHOU', [k for k in ok if not ok[k]], len(G), 'guardados', R['md5'], R['sha256'])
