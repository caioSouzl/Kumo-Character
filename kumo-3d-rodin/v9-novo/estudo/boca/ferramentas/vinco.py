import bpy, numpy as np, json
o=bpy.data.objects['Kumo']; me=o.data
P=np.array([o.matrix_world@v.co for v in me.vertices]); N=np.array([(o.matrix_world.to_3x3()@v.normal).normalized() for v in me.vertices])
viz=[[] for _ in P]
for e in me.edges: a,b=e.vertices; viz[a].append(b); viz[b].append(a)
cv=np.array([N[i]@(P[viz[i]].mean(0)-P[i])/max(np.linalg.norm(P[viz[i]]-P[i],axis=1).mean(),1e-6) if viz[i] else 0 for i in range(len(P))])
np.save('cv.npy',cv); np.save('P.npy',P); np.save('N.npy',N)
json.dump([list(map(int,v)) for v in viz],open('viz.json','w'))
