"""Regras do Kumo oficial que a página da Central precisa refazer quando a pose é feita nela (o GLB não leva drivers nem restrições). Só lê o .blend.
  blender -b <oficial.blend> --python central/dados_da_pagina.py -- <saida.json>
  formas: osso, canal e conta de cada driver; "c" são os pontos da curva (retas entre eles; fora deles, vale o último). limites: Limit Rotation (ZYX do Blender = XYZ do three.js), em graus; canela e pé usam IK e não têm limite no .blend, então valem os de PERNA, medidos nas animações que dobram a perna para o lado certo e na pose Agachado. corretivos: ossos corr_* (Transformation)."""
import bpy, sys, json
PERNA = {'shin.L': [[-150, 34], [-30, 34], [-28, 15]], 'shin.R': [[-150, 24], [-30, 30], [-15, 15]], 'foot.L': [[-50, 76], [-25, 30], [-30, 31]], 'foot.R': [[-50, 60], [-25, 44], [-30, 42]]}
OUT = sys.argv[sys.argv.index('--') + 1]; rig = bpy.data.objects['Kumo_Rig']; ks = bpy.data.objects['Kumo'].data.shape_keys; D = {'formas': [], 'limites': {}, 'corretivos': {}}; g = lambda x: round(x * 57.29577951, 1)
for d in ks.animation_data.drivers:
    c = [[round(p.co[0], 3), round(p.co[1], 5)] for p in d.keyframe_points]; reta = all(abs(x - y) < 1e-6 for x, y in c)
    assert reta or (d.extrapolation == 'CONSTANT' and all(p.interpolation == 'LINEAR' for p in d.keyframe_points)), d.data_path
    f = {'o': 'Kumo', 'k': d.data_path.split('"')[1], 'e': d.driver.expression, 'v': [[v.name, v.targets[0].bone_target, v.targets[0].transform_type, v.targets[0].rotation_mode] for v in d.driver.variables]}
    if not reta: f['c'] = c
    D['formas'].append(f)
for b in rig.pose.bones:
    for c in b.constraints:
        if c.type == 'LIMIT_ROTATION': D['limites'][b.name] = [[g(getattr(c, f'{m}_{a}')) for m in ('min', 'max')] for a in 'xyz']
        if c.type == 'TRANSFORM' and b.name.startswith('corr_'):
            a = c.map_to_x_from; assert a == c.map_to_y_from == c.map_to_z_from and c.map_to == 'LOCATION'; v = lambda m: [getattr(c, f'to_{m}_{e}') for e in 'xyz']
            D['corretivos'][b.name] = {'fonte': 'chest' if c.subtarget == 'MCH_peito_rel' else 'head', 'ref': 'hips' if c.subtarget == 'MCH_peito_rel' else 'chest', 'eixo': a, 'de_graus': [g(getattr(c, f'from_{m}_{a.lower()}_rot')) for m in ('min', 'max')], 'para_min': v('min'), 'para_max': v('max')}
D['limites'].update(PERNA); json.dump(D, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':')); print('DADOS_OK', len(D['formas']), len(D['limites']), len(D['corretivos']))
