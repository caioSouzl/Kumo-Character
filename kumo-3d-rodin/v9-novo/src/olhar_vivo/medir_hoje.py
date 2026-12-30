"""Só leitura. Quanto os olhos demoram hoje em cada ação. blender -b <arquivo> --python src/olhar_vivo/medir_hoje.py -- <saida.json>"""
import bpy, sys, json, numpy as np
fps = bpy.context.scene.render.fps; fc = lambda a: [f for l in a.layers for st in l.strips for c in st.channelbags for f in c.fcurves]; R = {}
for a in sorted(bpy.data.actions, key=lambda a: a.name):
    cs = {f.array_index: f for f in fc(a) if f.data_path == 'pose.bones["controle_olhar"].location' and f.array_index < 2}
    if not cs or max(abs(p.co[1]) for f in cs.values() for p in f.keyframe_points) < 1e-4: continue
    fr = np.arange(int(a.frame_range[0]), int(a.frame_range[1]) + 1); v = np.array([[cs[i].evaluate(f) if i in cs else 0 for i in (0, 1)] for f in fr]) * 11; d = np.linalg.norm(np.diff(v, axis=0), axis=1); m = d > .05; mov = []; i = 0
    while i < len(m):
        if not m[i]: i += 1; continue
        j = i
        while j < len(m) and m[j]: j += 1
        g = float(np.linalg.norm(v[j] - v[i]))
        if g >= 1: mov.append({'graus': round(g, 1), 'quadros': j - i, 'pico (graus/s)': round(float(d[i:j].max() * fps))})
        i = j
    R[a.name] = mov
T = [x for v in R.values() for x in v]; k = lambda c: [min(x[c] for x in T), max(x[c] for x in T)]
out = {'quadros por segundo': fps, 'movimentos de 1 grau ou mais: menor e maior': {c: k(c) for c in ('graus', 'quadros', 'pico (graus/s)')}, 'ações': R}
json.dump(out, open(sys.argv[-1], 'w'), indent=1, ensure_ascii=False); print('HOJE', out['movimentos de 1 grau ou mais: menor e maior'])
