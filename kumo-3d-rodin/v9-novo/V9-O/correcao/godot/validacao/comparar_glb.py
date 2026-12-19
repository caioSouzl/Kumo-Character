"""Compara dois glb do Kumo: exportação com shape keys x exportação oficial (sem). python3 comparar_glb.py <com.glb> <sem.glb>"""
import json,struct,numpy as np,sys
def ler(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); b0=20+n+8
    def acc(i):
        a=J['accessors'][i]; bv=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        ct={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32}[a['componentType']]
        o=b0+bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride')
        if st and st!=k*np.dtype(ct).itemsize: return np.array([np.frombuffer(b[o+i*st:o+i*st+k*np.dtype(ct).itemsize],ct) for i in range(a['count'])])
        return np.frombuffer(b[o:o+a['count']*k*np.dtype(ct).itemsize],ct).reshape(a['count'],k)
    return J,acc
A,a=ler(sys.argv[1]); B,b=ler(sys.argv[2])
nA=[n['name'] for n in A['nodes']]; nB=[n['name'] for n in B['nodes']]
print('nós iguais', nA==nB, 'ossos', len(A['skins'][0]['joints']), len(B['skins'][0]['joints']))
print('transformações de repouso iguais', all({k:v for k,v in x.items() if k in('translation','rotation','scale')}=={k:v for k,v in y.items() if k in('translation','rotation','scale')} for x,y in zip(A['nodes'],B['nodes'])))
print('inverse bind iguais', np.array_equal(a(A['skins'][0]['inverseBindMatrices']), b(B['skins'][0]['inverseBindMatrices'])))
pa=A['meshes'][0]['primitives']; pb=B['meshes'][0]['primitives']
print('primitivas', len(pa), len(pb), 'alvos', [len(p.get('targets',[])) for p in pa], [len(p.get('targets',[])) for p in pb])
for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'):
    print(' ',k,'iguais', all(np.array_equal(a(x['attributes'][k]), b(y['attributes'][k])) for x,y in zip(pa,pb)))
print(' índices iguais', all(np.array_equal(a(x['indices']), b(y['indices'])) for x,y in zip(pa,pb)))
anA={x['name']:x for x in A['animations']}; anB={x['name']:x for x in B['animations']}
print('animações', len(anA), len(anB), sorted(anA)==sorted(anB))
dif=0; canais=0; pesos=0
for nm in anA:
    ca={(c['target'].get('node'),c['target']['path']):c for c in anA[nm]['channels']}; cb={(c['target'].get('node'),c['target']['path']):c for c in anB[nm]['channels']}
    pesos+=sum(1 for k in ca if k[1]=='weights')
    for k,c in cb.items():
        canais+=1; x=ca[k]; sx=anA[nm]['samplers'][x['sampler']]; sy=anB[nm]['samplers'][c['sampler']]
        if not (np.array_equal(a(sx['input']),b(sy['input'])) and np.array_equal(a(sx['output']),b(sy['output'])) and sx.get('interpolation')==sy.get('interpolation')): dif+=1
    extra=set(ca)-set(cb)
    assert all(k[1]=='weights' for k in extra), extra
print('canais de ossos comparados', canais, 'diferentes', dif, '| trilhas de shape keys novas', pesos)
