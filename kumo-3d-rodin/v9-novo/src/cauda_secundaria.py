"""Movimento secundário e equilíbrio da cauda, calculados a partir do corpo e assados em chaves.

  blender -b <arquivo.blend> --python src/cauda_secundaria.py -- <saida.blend> <relatorio.json> [Acao1,Acao2,...]

Para cada ação de corpo, lê o quadril (hips) quadro a quadro e simula uma mola amortecida em dois eixos
(para cima e para baixo, e para os lados). Entradas:
  - aceleração vertical do quadril: o corpo sobe, a cauda fica para trás (desce); pousa, ela chicoteia para cima;
  - aceleração lateral e giro do quadril em torno de z: a cauda atrasa em relação ao corpo;
  - inclinação lateral (equilíbrio): o corpo pende para um lado, a cauda vai para o outro.
O ângulo resultante entra pelos primeiros ossos e corre até a ponta com atraso (a ponta chega uns 6 quadros
depois), por cima das chaves de cauda que a ação já tem. Só ossos e chaves: vale para o Roblox.
Ações em loop são simuladas por 3 ciclos e o último é gravado, para o loop fechar.
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Quaternion

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
ACOES = A[2].split(',') if len(A) > 2 else ['Caminhar', 'Correr', 'Pular', 'Comemorar', 'Cair', 'Acenar', 'Apontar', 'Parado']
LOOP = {'Caminhar', 'Correr', 'Parado', 'Acenar', 'Cair'}
sc = bpy.context.scene; fps = sc.render.fps; dt = 1.0 / fps
rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; rig.animation_data_create()
CAUDA = [f'tail_{i:02d}' for i in range(1, 27)]; N = len(CAUDA)
X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))

# mola: 2 Hz, amortecimento 0,35 (balança uma vez e meia e assenta)
WN = 2 * math.pi * 2.0; ZETA = 0.35
K_VERT, K_LAT, K_GIRO, K_EQUIL = 4.0, 4.0, 12.0, 1.0
LIM_P, LIM_Y = math.radians(25), math.radians(18)
# reforço por ação (pedido do Caio em 15/12: cauda mais forte no pulo): ganho vertical, limite e chicote da ponta
FORTE = {'Pular': dict(vert=2.4, lim=math.radians(45), ponta=0.8)}
ATRASO = 0.25            # quadros por osso: a ponta chega ~6 quadros depois da raiz
# como o ângulo se divide nos primeiros ossos (soma 1): concentrado na raiz, para a cauda girar inteira a partir
# do corpo. Os 8 primeiros ossos somam 71 cm; dividido por igual, a base só entortava e a ponta mexia 1/3.
PESO_BASE = [0.30, 0.25, 0.18, 0.12, 0.08, 0.04, 0.02, 0.01]
PONTA = range(17, 26)    # ossos que ganham um chicote extra no fim
REP = {}

def zerar():
    for b in pb: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0); b.scale = (1, 1, 1)

# sinais medidos no rig (como em cauda_biblioteca.py)
def ponta():
    bpy.context.view_layer.update(); return rig.matrix_world @ pb[CAUDA[-1]].tail
zerar(); P0 = ponta()
for n in CAUDA[:6]: pb[n].rotation_quaternion = Quaternion(X, math.radians(5))
BAIXO = 1 if ponta().z < P0.z else -1
zerar()
for n in CAUDA[:6]: pb[n].rotation_quaternion = Quaternion(Z, math.radians(5))
ESQ = 1 if ponta().x > P0.x else -1
zerar()

def mola(F):
    """x'' = F - 2 zeta wn x' - wn^2 x  (F já em rad/s²), integrado quadro a quadro com subpassos."""
    x = v = 0.0; out = []
    for f in F:
        for _ in range(4):
            h = dt / 4; acc = f - 2 * ZETA * WN * v - WN * WN * x; v += acc * h; x += v * h
        out.append(x)
    return np.array(out)

def atrasado(s, t):     # s amostrado em quadros inteiros, lido em t fracionário (borda segura)
    t = min(max(t, 0.0), len(s) - 1.0); i = int(t); u = t - i
    return s[i] if i + 1 >= len(s) else s[i] * (1 - u) + s[i + 1] * u

for nome in ACOES:
    ac = bpy.data.actions[nome]; f0, f1 = (int(round(x)) for x in ac.frame_range); T = f1 - f0
    zerar(); rig.animation_data.action = ac
    if ac.slots: rig.animation_data.action_slot = ac.slots[0]
    loop = nome in LOOP or bool(ac.get('loop'))
    def ler(f):
        sc.frame_set(f); M = rig.matrix_world @ pb['hips'].matrix
        return M.translation.copy(), M.to_3x3(), [pb[n].rotation_quaternion.copy() for n in CAUDA], [pb[n].matrix.to_3x3().normalized() for n in CAUDA]
    L = {f: ler(f) for f in range(f0, f1 + 1)}
    if loop:   # 3 ciclos seguidos; o avanço da raiz a cada ciclo é somado, para não virar um salto na emenda
        anda = L[f1][0] - L[f0][0]
        seq = [(f0 + k % T, k // T) for k in range(3 * T + 1)]
        pos = np.array([(L[f][0] + anda * c)[:] for f, c in seq]); rot = [L[f][1] for f, _ in seq]
    else:
        pos = np.array([L[f][0][:] for f in range(f0, f1 + 1)]); rot = [L[f][1] for f in range(f0, f1 + 1)]
    Qc = {f: L[f][2] for f in L}; Rc = {f: L[f][3] for f in L}
    vel = np.gradient(pos, dt, axis=0); ac_ = np.gradient(vel, dt, axis=0)
    # o osso hips aponta para cima (eixo Y do osso) e tem o X para a esquerda do Kumo
    rumo = np.unwrap([math.atan2(m.col[0].y, m.col[0].x) for m in rot]); giro = np.gradient(rumo, dt)   # giro em torno de z
    incl = np.array([math.atan2(m.col[1].x, m.col[1].z) for m in rot])        # o eixo para cima pende para +x
    fo = FORTE.get(nome, {}); lim_p = fo.get('lim', LIM_P); chic = fo.get('ponta', 0.35)
    Fp = K_VERT * fo.get('vert', 1.0) * ac_[:, 2]                     # positivo = cauda desce (o corpo sobe e ela fica)
    Fy = -K_LAT * ac_[:, 0] + K_GIRO * giro - K_EQUIL * WN * WN * incl   # positivo = cauda vai para +x (esquerda do Kumo)
    th_p = lim_p * np.tanh(mola(Fp) / lim_p); th_y = LIM_Y * np.tanh(mola(Fy) / LIM_Y)   # limite suave, sem patamar
    k0 = 2 * T if loop else 0          # último ciclo
    # regrava as chaves da cauda
    for cb in [cb for l in ac.layers for st in l.strips for cb in st.channelbags]:
        for fc in [fc for fc in cb.fcurves if any(f'"{n}"' in fc.data_path for n in CAUDA)]: cb.fcurves.remove(fc)
    maxp = maxy = 0.0
    for j in range(T + 1):
        f = f0 + j; k = k0 + j
        for i, n in enumerate(CAUDA):
            t = k - ATRASO * i
            fim = 1.0 if loop else min(1.0, (T - j) / 4.0)   # sem loop: assenta nos 4 últimos quadros e termina na pose da ação
            fim = 0.5 - 0.5 * math.cos(math.pi * fim)
            p = atrasado(th_p, t) * fim; y = atrasado(th_y, t) * fim
            peso = PESO_BASE[i] if i < len(PESO_BASE) else (chic / len(PONTA) if i in PONTA else 0.0)
            # giros em torno dos eixos do MUNDO (x = cima/baixo da cauda que sai para trás, z = lados), levados para
            # o espaço do osso na pose do quadro: o eixo local X do osso torce ao longo da espiral e não serve
            Ri = Rc[f][i].inverted()
            q = Qc[f][i] @ Quaternion(Ri @ X, -p * peso) @ Quaternion(Ri @ Z, -y * peso)
            pb[n].rotation_quaternion = q; pb[n].keyframe_insert('rotation_quaternion', frame=f, group=n)
        maxp = max(maxp, abs(th_p[k])); maxy = max(maxy, abs(th_y[k]))
    for cb in [cb for l in ac.layers for st in l.strips for cb in st.channelbags]:
        for fc in [fc for fc in cb.fcurves if any(f'"{n}"' in fc.data_path for n in CAUDA)]:
            if loop and not any(m.type == 'CYCLES' for m in fc.modifiers): fc.modifiers.new('CYCLES')
    # conferência: cauda acima do chão, ponta fecha o loop
    zmin = 9.0
    for f in range(f0, f1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        zmin = min(zmin, min((rig.matrix_world @ pb[n].head).z for n in CAUDA))
    sc.frame_set(f0); a0 = ponta(); sc.frame_set(f1); a1 = ponta()
    REP[nome] = dict(quadros=[f0, f1], loop=loop, pico_cima_baixo_graus=round(math.degrees(maxp), 1),
                     pico_lados_graus=round(math.degrees(maxy), 1), cauda_z_min_m=round(zmin, 3),
                     loop_ponta_mm=round((a1 - a0).length * 1000, 1) if loop else None)

rig.animation_data.action = None; zerar()
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False)
print('SECUNDARIA', json.dumps(REP, ensure_ascii=False))
