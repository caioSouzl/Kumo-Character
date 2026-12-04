"""Limites das juntas: cada osso só gira até onde o corpo do Kumo deixa (o joelho não dobra para trás, o cotovelo não
vira ao contrário, a perna não atravessa a outra). Pedido do Caio (04/12).

Convenção (a mesma da Central): giro do osso em relação ao repouso, ângulos de Euler em graus.
No Blender: restrição Limit Rotation, espaço LOCAL, ordem ZYX (= THREE.Euler 'XYZ' da Central).
- Sinais medidos girando cada osso +30° (o Kumo olha para -Y):
  coxa +X leva a perna à frente; canela -X dobra o joelho (em repouso o joelho já está dobrado ~33° E / ~23° D);
  antebraço +X dobra o cotovelo (repouso dobrado ~32° E / ~17° D); braço +X leva à frente; dedos +X fecham;
  mandíbula -X abre; coluna, pescoço e cabeça +X inclinam para a frente.
- No Blender, os limites ficam só nos ossos sem outras restrições (as pernas seguem o IK, que já tem o joelho guiado;
  cabeça e ombros têm restrições próprias). Cada faixa é alargada para caber tudo o que as animações já usam (+5°),
  então nenhuma animação muda. A Central aplica a tabela inteira, nas pernas também.

  blender --background kumo_v8_movimento.blend --python limites.py -- <limites.json> <relatório.json>"""
import bpy, sys, json, math
from mathutils import Matrix
A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]

def lado(l, r): return {'L': l, 'R': r}
LIM = {
    'spine': [[-30, 45], [-30, 30], [-30, 30]],
    'chest': [[-30, 45], [-30, 30], [-30, 30]],
    'neck': [[-40, 45], [-50, 50], [-35, 35]],
    'head': [[-45, 40], [-70, 70], [-40, 40]],
    'jaw': [[-40, 2], [-3, 3], [-3, 3]],
}
for s in 'LR':
    LIM[f'upper_arm.{s}'] = [[-60, 170], [-90, 90], lado([-35, 150], [-150, 35])[s]]
    LIM[f'forearm.{s}'] = [lado([-33, 145], [-18, 145])[s], [-80, 80], [-25, 25]]
    LIM[f'hand.{s}'] = [[-70, 70], [-60, 60], [-40, 40]]
    LIM[f'metacarpo.{s}'] = [[-15, 30], [-15, 15], [-15, 15]]
    for k in (1, 2, 3):
        LIM[f'dedo{k}_1.{s}'] = [[-35, 100], [-10, 10], [-25, 25]]
        LIM[f'dedo{k}_2.{s}'] = [[-35, 110], [-10, 10], [-15, 15]]
    LIM[f'polegar_1.{s}'] = [[-35, 70], [-30, 30], [-30, 40]]
    LIM[f'polegar_2.{s}'] = [[-35, 80], [-15, 15], [-15, 15]]
    LIM[f'thigh.{s}'] = [[-40, 120], [-40, 40], lado([-25, 70], [-70, 25])[s]]
    LIM[f'shin.{s}'] = [lado([-150, 34], [-150, 24])[s], [-30, 30], [-15, 15]]
    LIM[f'foot.{s}'] = [[-50, 40], [-25, 25], [-30, 30]]

rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; sc = bpy.context.scene
def delta(p):
    P = p.parent
    rr = (P.bone.matrix_local.inverted() @ p.bone.matrix_local) if P else p.bone.matrix_local
    return (rr.inverted() @ (P.matrix if P else Matrix.Identity(4)).inverted() @ p.matrix).to_quaternion()
def zyx(q): e = q.to_euler('ZYX'); return [math.degrees(e.x), math.degrees(e.y), math.degrees(e.z)]

# o que as animações usam (pose final, com IK e restrições)
usado = {}
for a in bpy.data.actions:
    rig.animation_data_create(); rig.animation_data.action = a; f0, f1 = a.frame_range
    for f in range(int(f0), int(f1) + 1):
        sc.frame_set(f)
        for n in LIM:
            e = zyx(delta(pb[n])); u = usado.setdefault(n, [[0, 0], [0, 0], [0, 0]])
            for i in range(3): u[i] = [min(u[i][0], e[i]), max(u[i][1], e[i])]
rig.animation_data.action = None
for p_ in pb: p_.location = (0, 0, 0); p_.rotation_quaternion = (1, 0, 0, 0); p_.rotation_euler = (0, 0, 0)   # sem sobra da última animação lida
sc.frame_set(0)

REP = dict(blender={}, alargados={})
for n, L in LIM.items():
    p = pb[n]
    if any(c.type != 'LIMIT_ROTATION' for c in p.constraints): continue      # IK, cabeça estável, ombro: ficam só na Central
    F = [[min(L[i][0], usado[n][i][0] - 5), max(L[i][1], usado[n][i][1] + 5)] for i in range(3)]
    if F != L: REP['alargados'][n] = [[round(x, 1) for x in f] for f in F]
    for c in [c for c in p.constraints if c.type == 'LIMIT_ROTATION']: p.constraints.remove(c)
    c = p.constraints.new('LIMIT_ROTATION'); c.name = 'Limite'; c.owner_space = 'LOCAL'; c.euler_order = 'ZYX'
    for i, ax in enumerate('xyz'):
        setattr(c, f'use_limit_{ax}', True); setattr(c, f'min_{ax}', math.radians(F[i][0])); setattr(c, f'max_{ax}', math.radians(F[i][1]))
    REP['blender'][n] = [[round(x, 1) for x in f] for f in F]
json.dump(dict(convencao="graus; giro em relação ao repouso; THREE.Euler 'XYZ' (= Blender ZYX); [[minX,maxX],[minY,maxY],[minZ,maxZ]]", limites=LIM),
          open(SAIDA, 'w'), indent=1, ensure_ascii=False)
REP['ossos_central'] = len(LIM); REP['ossos_blender'] = len(REP['blender'])
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False); print('LIMITES', REP['ossos_central'], REP['ossos_blender'], 'alargados:', list(REP['alargados']))
bpy.ops.wm.save_mainfile()
