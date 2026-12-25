"""Etapas A e B: liga ao rig do Rigify tudo que o rig antigo tinha além do corpo básico, e refaz os pesos.

  blender -b <rig1.blend> --python src/rigify_integrar.py -- <saida.blend>

A: copia para o rig gerado (mesmo nome, mesma posição, mesmo rolamento) cauda, olhos, língua, mandíbula, pálpebras, dedos, correções
   e os auxiliares MCH_peito_rel / MCH_cabeca_rel, com restrições, drivers, propriedades e limites. Os pais passam a ser os
   ossos DEF- equivalentes. Assim as chaves já aprovadas desses ossos (cauda, olhos...) valem iguais no rig novo.
   NÃO copia: root/hips/spine/chest/neck/head, ombro/braço/antebraço/mão, coxa/canela/pé, pe_ik/joelho (o Rigify tem os seus)
   e o estabilizador MCH_cabeca_mundo (a estabilização da cabeça já está assada nas ações).
B: pesos. Grupos do corpo vão para os ossos DEF- (dividindo entre os dois segmentos); os demais grupos ficam como eram.
"""
import bpy, sys, re, numpy as np
from mathutils import Vector, Matrix
SAIDA = sys.argv[sys.argv.index('--') + 1]
K = bpy.data.objects['Kumo_Rig']; KB = K.data.bones; corpo = bpy.data.objects['Kumo']; R = bpy.data.objects['rig']
LADOS = 'LR'
CORPO = {'root', 'hips', 'spine', 'chest', 'neck', 'head', 'MCH_cabeca_mundo', 'pe_ik.L', 'pe_ik.R', 'joelho.L', 'joelho.R'}
for s in LADOS: CORPO |= {f'{n}.{s}' for n in ('shoulder', 'upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot')}
COPIAR = [b.name for b in KB if b.name not in CORPO]
PAI = {'hips': 'DEF-spine', 'spine': 'DEF-spine.001', 'chest': 'DEF-spine.002', 'neck': 'DEF-spine.004', 'head': 'DEF-spine.006', 'root': 'root'}
for s in LADOS: PAI[f'shoulder.{s}'] = f'DEF-shoulder.{s}'; PAI[f'hand.{s}'] = f'DEF-hand.{s}'
MAPA_ALVO = dict(PAI)
# referência: malha ligada ao rig antigo, para comparar depois
ref = corpo.copy(); ref.data = corpo.data.copy(); ref.name = 'Kumo_ref'; bpy.context.scene.collection.objects.link(ref)
# ---- A: ossos
bpy.context.view_layer.objects.active = R; bpy.ops.object.mode_set(mode='EDIT'); E = R.data.edit_bones
for n in COPIAR:
    b = KB[n]; e = E.new(n); e.head = b.head_local; e.tail = b.tail_local
    e.matrix = b.matrix_local           # fixa a rotação (rolamento) igual ao osso original
    e.use_deform = b.use_deform; e.use_inherit_rotation = b.use_inherit_rotation; e.inherit_scale = b.inherit_scale; e.use_local_location = b.use_local_location
for n in COPIAR:
    b = KB[n]; pai = b.parent.name if b.parent else None
    if pai is None: continue
    novo = pai if pai in COPIAR else PAI[pai]
    E[n].parent = E[novo]; E[n].use_connect = bool(b.use_connect and pai in COPIAR)
bpy.ops.object.mode_set(mode='OBJECT')
col = R.data.collections.new('Kumo_extras')
for n in COPIAR: col.assign(R.data.bones[n])
erro = max((R.data.bones[n].matrix_local - KB[n].matrix_local).to_3x3().to_euler().x * 0 + max(abs(x) for r in (R.data.bones[n].matrix_local - KB[n].matrix_local) for x in r) for n in COPIAR)
print('INTEG ossos copiados', len(COPIAR), 'erro maximo de posicao/rolamento', round(erro, 7))
# ---- A: pose bones (modo de rotação, propriedades, restrições)
def copia_props(de, para, pular=()):
    for p in de.bl_rna.properties:
        if p.identifier in ('rna_type', 'type', 'name', 'target', 'subtarget', 'pole_target', 'pole_subtarget') or p.identifier in pular or p.is_readonly: continue
        try: setattr(para, p.identifier, getattr(de, p.identifier))
        except Exception: pass
nc = 0
for n in COPIAR:
    o, p = K.pose.bones[n], R.pose.bones[n]
    p.rotation_mode = o.rotation_mode
    for k in o.keys(): p[k] = o[k]
    try: p.id_properties_ui  # ok se existir
    except Exception: pass
    for k in o.keys():
        try: p.id_properties_ui(k).update(**o.id_properties_ui(k).as_dict())
        except Exception: pass
    for a in ('lock_location', 'lock_rotation', 'lock_scale', 'lock_rotation_w', 'lock_rotations_4d', 'ik_stretch', 'lock_ik_x', 'lock_ik_y', 'lock_ik_z'):
        try: setattr(p, a, getattr(o, a))
        except Exception: pass
    for c in o.constraints:
        d = p.constraints.new(c.type); d.name = c.name; copia_props(c, d)
        if hasattr(c, 'target') and c.target:
            d.target = R; st = c.subtarget; d.subtarget = MAPA_ALVO.get(st, st)
        nc += 1
print('INTEG restricoes copiadas', nc)
# ---- A: drivers
nd = pulados = 0
for fc in list(K.animation_data.drivers):
    m = re.match(r'pose\.bones\["([^"]+)"\]', fc.data_path)
    if not m or m.group(1) not in COPIAR: pulados += 1; continue
    try: novo = R.driver_add(fc.data_path, fc.array_index)
    except Exception: novo = R.driver_add(fc.data_path)
    novo = novo if hasattr(novo, 'driver') else R.animation_data.drivers.find(fc.data_path, index=fc.array_index)
    dr, od = novo.driver, fc.driver
    dr.type = od.type; dr.expression = od.expression; dr.use_self = od.use_self
    for v in od.variables:
        nv = dr.variables.new(); nv.name = v.name; nv.type = v.type
        for i, t in enumerate(v.targets):
            nt = nv.targets[i]; nt.id = R if t.id == K else t.id
            nt.data_path = t.data_path; nt.bone_target = MAPA_ALVO.get(t.bone_target, t.bone_target)
            nt.transform_type = t.transform_type; nt.transform_space = t.transform_space; nt.rotation_mode = t.rotation_mode
    nd += 1
print('INTEG drivers copiados', nd, 'pulados (osso do corpo)', pulados, [fc.data_path for fc in K.animation_data.drivers if not re.match(r'pose\.bones\["([^"]+)"\]', fc.data_path) or re.match(r'pose\.bones\["([^"]+)"\]', fc.data_path).group(1) not in COPIAR][:6])
# ---- B: pesos
UM = {'hips': 'DEF-spine', 'spine': 'DEF-spine.001', 'head': 'DEF-spine.006'}
DIV = {'chest': ('DEF-spine.002', 'DEF-spine.003'), 'neck': ('DEF-spine.004', 'DEF-spine.005')}
for s in LADOS:
    UM[f'shoulder.{s}'] = f'DEF-shoulder.{s}'; UM[f'hand.{s}'] = f'DEF-hand.{s}'; UM[f'foot.{s}'] = f'DEF-foot.{s}'
    DIV[f'upper_arm.{s}'] = (f'DEF-upper_arm.{s}', f'DEF-upper_arm.{s}.001'); DIV[f'forearm.{s}'] = (f'DEF-forearm.{s}', f'DEF-forearm.{s}.001')
    DIV[f'thigh.{s}'] = (f'DEF-thigh.{s}', f'DEF-thigh.{s}.001'); DIV[f'shin.{s}'] = (f'DEF-shin.{s}', f'DEF-shin.{s}.001')
for n in list(DIV):
    a, b = DIV[n]
    if b not in R.data.bones: UM[n] = a; del DIV[n]        # sem segmento .001: o osso inteiro vai para o DEF único
gn = {g.index: g.name for g in corpo.vertex_groups}
def suave(x): x = min(1, max(0, (x - .3) / .4)); return x * x * (3 - 2 * x)
novo = {}
for v in corpo.data.vertices:
    p = Vector(v.co); acc = {}
    for g in v.groups:
        if g.weight <= 0: continue
        n = gn[g.group]
        if n in UM: acc[UM[n]] = acc.get(UM[n], 0) + g.weight
        elif n in DIV:
            h, t = Vector(KB[n].head_local), Vector(KB[n].tail_local); d = t - h
            s = suave(((p - h).dot(d)) / d.length_squared); a, b = DIV[n]
            acc[a] = acc.get(a, 0) + g.weight * (1 - s); acc[b] = acc.get(b, 0) + g.weight * s
        elif n in COPIAR: acc[n] = acc.get(n, 0) + g.weight
        else: print('INTEG grupo sem destino', n)
    novo[v.index] = acc
for n in [g.name for g in corpo.vertex_groups]: corpo.vertex_groups.remove(corpo.vertex_groups[n])
grupos = {}
for i, acc in novo.items():
    for n, w in acc.items():
        if w > 1e-5:
            if n not in grupos: grupos[n] = corpo.vertex_groups.new(name=n)
            grupos[n].add([i], w, 'REPLACE')
for m in corpo.modifiers:
    if m.type == 'ARMATURE': m.object = R
corpo.parent = R
tot = np.array([sum(a.values()) for a in novo.values()]); print('INTEG pesos grupos', len(grupos), 'soma min/max', round(tot.min(), 3), round(tot.max(), 3))
# ajuste Kumo: o DEF do braço superior e da coxa do Rigify herda a torção do ombro/pélvis; aqui ele copia o osso ORG (mesma torção do rig antigo)
for s in LADOS:
  for osso in ('upper_arm', 'thigh'):
    d = R.pose.bones[f'DEF-{osso}.{s}']
    for c in list(d.constraints): d.constraints.remove(c)
    c = d.constraints.new('COPY_TRANSFORMS'); c.name = 'Kumo_copia_ORG'; c.target = R; c.subtarget = f'ORG-{osso}.{s}'
ref.hide_set(True); ref.hide_render = True; K.hide_set(True); bpy.data.objects['metarig'].hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
