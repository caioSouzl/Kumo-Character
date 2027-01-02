"""Só leitura (nada é salvo). Grava um olhar de teste na memória, confere que as ações antigas não mudam e anota o giro dos ossos.
  blender -b <copia experimental.blend> --python src/olhar_vivo/conferir.py -- <saida.json>"""
import bpy, sys, json, hashlib, numpy as np
sys.path.insert(0, 'src/olhar_vivo'); import olhar; sys.dont_write_bytecode = True
r = bpy.data.objects['Kumo_Rig']; fc = lambda a: [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
marca = lambda a: hashlib.md5(repr([(c.data_path, c.array_index, [tuple(p.co) for p in c.keyframe_points]) for c in fc(a)]).encode()).hexdigest()
antes = {a.name: marca(a) for a in bpy.data.actions}; M = [(1, 0, 0), (12, 1.6, 0), (30, -1.6, .3), (48, 0, 1.5), (62, .4, -1.2), (76, 0, 0)]
a, pisc = olhar.gravar(r, 'Olhar_teste', M, 92); P, _ = olhar.trajeto(M, 92, bpy.context.scene.render.fps)
c = {x.array_index: x for x in fc(a) if 'controle_olhar' in x.data_path}; erro = max(abs(c[i].evaluate(f) - P[f][i]) for f in range(93) for i in (0, 1))
R = {'ações antigas que mudaram': sum(marca(bpy.data.actions[n]) != h for n, h in antes.items()), 'ações conferidas': len(antes), 'piscadas em': pisc, 'curvas da pálpebra gravadas': sum('palpebra' in x.data_path for x in fc(a)), 'maior erro das chaves (controle)': float(erro)}
r.animation_data.action = None
for b in r.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
G = []
for x in (-5, -2.5, -1, -.3, 0, .3, 1, 2.5, 5):
    for y in (-5, -2.5, -1, 0, 1, 2.5, 5):
        r.pose.bones['controle_olhar'].location = (x, y, 0); bpy.context.view_layer.update(); o = {}
        for n in ('olho.L', 'olho.R', 'brilho.L', 'brilho.R'):
            p = r.pose.bones[n]; b = p.bone; q = ((b.matrix_local.inverted() @ b.parent.matrix_local) @ (p.parent.matrix.inverted() @ p.matrix)).to_quaternion(); o[n] = [q.w, q.x, q.y, q.z]
        G.append({'x': x, 'y': y, **o})
json.dump(G, open(sys.argv[-1], 'w')); print('CONFERIR', json.dumps(R, ensure_ascii=False))
