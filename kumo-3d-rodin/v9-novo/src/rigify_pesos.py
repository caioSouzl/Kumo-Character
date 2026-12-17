"""Etapa 2 do teste Rigify: passa os pesos atuais do Kumo para os ossos DEF- do rig gerado e vincula a malha.

  blender -b <rig1.blend> --python src/rigify_pesos.py -- <saida.blend>

Cada grupo antigo vai para o osso DEF- equivalente; braços, antebraços, coxas, canelas, peito e pescoço dividem o peso
entre os dois segmentos do Rigify conforme a posição ao longo do osso (suavizado). Grupos sem osso equivalente (dedos,
cauda, olhos, língua, pálpebras, correções) seguem o ancestral mais próximo que tem equivalente: ficam rígidos nesta etapa.
"""
import bpy, sys, numpy as np
from mathutils import Vector
SAIDA = sys.argv[sys.argv.index('--') + 1]
K = bpy.data.objects['Kumo_Rig']; KB = K.data.bones; corpo = bpy.data.objects['Kumo']; R = bpy.data.objects['rig']
UM = {'hips': 'DEF-spine', 'spine': 'DEF-spine.001', 'head': 'DEF-spine.006'}
DIV = {'chest': ('DEF-spine.002', 'DEF-spine.003'), 'neck': ('DEF-spine.004', 'DEF-spine.005')}
for s in 'LR':
    UM[f'shoulder.{s}'] = f'DEF-shoulder.{s}'; UM[f'hand.{s}'] = f'DEF-hand.{s}'; UM[f'foot.{s}'] = f'DEF-foot.{s}'
    DIV[f'upper_arm.{s}'] = (f'DEF-upper_arm.{s}', f'DEF-upper_arm.{s}.001'); DIV[f'forearm.{s}'] = (f'DEF-forearm.{s}', f'DEF-forearm.{s}.001')
    DIV[f'thigh.{s}'] = (f'DEF-thigh.{s}', f'DEF-thigh.{s}.001'); DIV[f'shin.{s}'] = (f'DEF-shin.{s}', f'DEF-shin.{s}.001')
def equivalente(n):
    while n:
        if n in UM or n in DIV: return n
        b = KB.get(n); n = b.parent.name if b and b.parent else None
    return 'hips'
gn = {g.index: g.name for g in corpo.vertex_groups}
def suave(x): x = min(1, max(0, (x - .3) / .4)); return x * x * (3 - 2 * x)
novo = {}
for v in corpo.data.vertices:
    p = Vector(v.co); acc = {}
    for g in v.groups:
        if g.weight <= 0: continue
        e = equivalente(gn[g.group])
        if e in UM: acc[UM[e]] = acc.get(UM[e], 0) + g.weight
        else:
            h, t = Vector(KB[e].head_local), Vector(KB[e].tail_local); d = t - h
            s = suave(((p - h).dot(d)) / d.length_squared); a, b = DIV[e]
            acc[a] = acc.get(a, 0) + g.weight * (1 - s); acc[b] = acc.get(b, 0) + g.weight * s
    novo[v.index] = acc
antigo = [g.name for g in corpo.vertex_groups]
for n in antigo: corpo.vertex_groups.remove(corpo.vertex_groups[n])
grupos = {}
for i, acc in novo.items():
    for n, w in acc.items():
        if w > 1e-5:
            if n not in grupos: grupos[n] = corpo.vertex_groups.new(name=n)
            grupos[n].add([i], w, 'REPLACE')
for m in corpo.modifiers:
    if m.type == 'ARMATURE': m.object = R
corpo.parent = R
tot = np.array([sum(a.values()) for a in novo.values()]); print('PESOS grupos', len(grupos), 'soma min/max', round(tot.min(), 3), round(tot.max(), 3), 'vertices sem peso', int((tot < 1e-3).sum()))
K.hide_set(True); K.hide_render = True
bpy.data.objects['metarig'].hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
