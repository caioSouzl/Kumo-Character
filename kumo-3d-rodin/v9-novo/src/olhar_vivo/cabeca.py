"""A cabeça acompanha os olhos (teste). Você diz o quadro e para onde; os olhos saltam, a cabeça vai atrás e os olhos voltam para o meio sem largar o alvo.
  No Blender, numa cópia experimental:  import cabeca; cabeca.gravar(rig, 'Meu_olhar', [(1, 0, 0), (14, 2.8, 0)], fim=72)
  x, y como em olhar.py (controle_olhar). A cabeça e o pescoço são girados; a correção de cada olho vai em controle_olho.L/R."""
import math
import olhar

PARADA = 8.0            # graus: olhada menor que isto é só com os olhos (escolha nossa)
PARTE = 0.75            # do que passa de PARADA, quanto a cabeça faz (escolha nossa)
ATRASO = 2              # quadros que a cabeça sai depois dos olhos (regra do projeto, 24 quadros por segundo)
GUINADA, SOBE, DESCE = 35.0, 20.0, 15.0      # limite da cabeça, em graus
PESCOCO = 0.3           # parte do giro feita pelo pescoço

graus = lambda v: math.degrees(math.atan(olhar.T11 * v)); unidade = lambda g: math.tan(math.radians(g)) / olhar.T11


def cabeca_para(x, y):
    """Quanto a cabeça gira (graus: para a direita do Kumo, para cima) para um olhar (x, y)."""
    a, e = graus(x), graus(y); g = math.hypot(a, e); k = PARTE * max(0.0, g - PARADA) / g if g else 0.0
    return max(-GUINADA, min(GUINADA, k * a)), max(-DESCE, min(SOBE, k * e))


def trajeto_cabeca(marcas, fim, fps=24):
    """[(para a direita, para cima) em graus, um por quadro]."""
    marcas = sorted(marcas); de = para = (0.0, 0.0); ini, D, P, i = 0.0, 1e-6, [], 0
    for f in range(fim + 1):
        atual = tuple(a + (b - a) * olhar.macio((f - ini) / fps / D) for a, b in zip(de, para))
        while i < len(marcas) and marcas[i][0] + ATRASO <= f:
            _, x, y = marcas[i]; i += 1; h = cabeca_para(x, y); g = math.dist(atual, h); de, para, ini, D = atual, h, f, 0.2 + 0.008 * g
        P.append(atual)
    return P


def gravar(rig, nome, marcas, fim, piscar=True):
    """Ação `nome` com olhos, cabeça e piscadas. Não mexe em nenhuma ação que já existe."""
    import bpy
    from mathutils import Quaternion, Vector
    a, piscadas = olhar.gravar(rig, nome, marcas, fim, piscar=piscar); fps = bpy.context.scene.render.fps
    G, _ = olhar.trajeto(marcas, fim, fps); H = trajeto_cabeca(marcas, fim, fps); pb = rig.pose.bones; antes = rig.animation_data.action; rig.animation_data.action = a; estavel = rig['cabeca_estavel']
    E = {s: rig.data.bones['olho.' + s].matrix_local.to_3x3() for s in 'LR'}; M = {n: rig.data.bones[n].matrix_local.to_quaternion() for n in ('neck', 'head')}
    for f, ((x, y), (yaw, pit)) in enumerate(zip(G, H)):
        rig['cabeca_estavel'] = 0.0; rig.keyframe_insert('["cabeca_estavel"]', frame=f)                    # solta a cabeça (senão ela fica presa ao mundo)
        R = Quaternion((0, 0, 1), math.radians(-yaw)) @ Quaternion((1, 0, 0), math.radians(-pit))       # o Kumo olha para -y e a direita dele é -x
        nk = Quaternion().slerp(R, PESCOCO)
        for n, extra in (('neck', nk), ('head', nk.inverted() @ R)):
            pb[n].rotation_quaternion = M[n].inverted() @ extra @ M[n]; pb[n].keyframe_insert('rotation_quaternion', frame=f)
        c = {}
        for s in 'LR':                                                                                  # o olho desfaz o giro da cabeça
            v = E[s].inverted() @ (R.inverted() @ (E[s] @ Vector((olhar.T11 * x, 1.0, olhar.T11 * y)))); c[s] = (v.x / v.y / olhar.T11, v.z / v.y / olhar.T11)
        m = ((c['L'][0] + c['R'][0]) / 2, (c['L'][1] + c['R'][1]) / 2); pb['controle_olhar'].location = (m[0], m[1], 0); pb['controle_olhar'].keyframe_insert('location', frame=f)
        for s in 'LR': pb['controle_olho.' + s].location = (c[s][0] - m[0], c[s][1] - m[1], 0); pb['controle_olho.' + s].keyframe_insert('location', frame=f)
    for b in pb: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
    rig.animation_data.action = antes; rig['cabeca_estavel'] = estavel
    return a, piscadas
