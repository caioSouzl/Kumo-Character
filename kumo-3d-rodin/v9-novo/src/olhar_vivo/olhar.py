"""Olhar com velocidade humana. Você diz o quadro e para onde; o salto do olho sai sozinho.
  Salto (sacada): dura 21 ms + 2,2 ms por grau, com largada e chegada macias. Salto grande pede piscada.
  No Blender, numa cópia experimental:  import olhar; olhar.gravar(rig, 'Meu_olhar', [(1, 0, 0), (24, 1.5, 0)], fim=72)
  x, y = controle_olhar (x positivo = direita do Kumo, y = cima). As mesmas contas estão em olhar.gd."""
import math, random

T11 = math.tan(math.radians(11))
PISCA_DESDE = 25.0      # graus; salto maior que isto leva uma piscada junto (escolha nossa)
PISCADA = 7             # quadros de 24 por segundo da ação Piscar


def angulo(a, b):
    u, v = ((T11 * p[0], 1.0, T11 * p[1]) for p in (a, b)); u, v = list(u), list(v)
    c = sum(i * j for i, j in zip(u, v)) / math.sqrt(sum(i * i for i in u) * sum(j * j for j in v))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def duracao(graus, calma=1.0): return (0.021 + 0.0022 * graus) * calma       # segundos
def macio(t): t = max(0.0, min(1.0, t)); return t * t * t * (10 - 15 * t + 6 * t * t)


def trajeto(marcas, fim, fps=24, calma=1.0, vida=False, semente=1):
    """marcas = [(quadro, x, y)]. Devolve ([(x, y) por quadro, de 0 a fim], [quadros em que começa uma piscada])."""
    marcas = sorted(marcas)
    if vida:                                                                                  # olhadinhas enquanto nada muda
        r = random.Random(semente); extra = []
        for (q, x, y), (p, *_) in zip(marcas, marcas[1:] + [(fim, 0, 0)]):
            t = q + r.uniform(.9, 1.8) * fps
            while t < p - .7 * fps:
                volta = t + r.uniform(.25, .5) * fps; extra += [(round(t), x + r.uniform(-.35, .35), y + r.uniform(-.2, .2)), (round(volta), x, y)]; t = volta + r.uniform(1.0, 2.2) * fps
        marcas = sorted(marcas + extra)
    de = para = (0.0, 0.0); ini, D, P, piscadas, i = 0.0, 1e-6, [], [], 0
    for f in range(fim + 1):
        atual = tuple(a + (b - a) * macio((f - ini) / fps / D) for a, b in zip(de, para))
        while i < len(marcas) and marcas[i][0] <= f:
            _, x, y = marcas[i]; i += 1; g = angulo(atual, (x, y)); de, para, ini, D = atual, (x, y), f, max(duracao(g, calma), 1e-6)
            if g >= PISCA_DESDE and (not piscadas or f - piscadas[-1] >= PISCADA): piscadas.append(f)
        P.append(atual)
    return P, piscadas


def gravar(rig, nome, marcas, fim, piscar=True, **kw):
    """Cria a ação `nome` com o olhar (e as piscadas). Não mexe em nenhuma ação que já existe."""
    import bpy
    assert 'experimental' in bpy.data.filepath and nome not in bpy.data.actions, 'só em cópia experimental e com nome novo'
    P, piscadas = trajeto(marcas, fim, bpy.context.scene.render.fps, **kw); pb = rig.pose.bones; antes = rig.animation_data.action if rig.animation_data else None
    a = bpy.data.actions.new(nome); a.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = a
    for f, (x, y) in enumerate(P): pb['controle_olhar'].location = (x, y, 0); pb['controle_olhar'].keyframe_insert('location', frame=f)
    if piscar and piscadas:
        curvas = [c for l in bpy.data.actions['Piscar'].layers for s in l.strips for b in s.channelbags for c in b.fcurves if 'palpebra' in c.data_path]; ini = int(bpy.data.actions['Piscar'].frame_range[0])
        chaves = {0: ini, fim: ini}
        for q in piscadas:
            for k in range(-1, PISCADA + 1):
                if 0 <= q + k <= fim: chaves[q + k] = ini + max(0, min(k, PISCADA - 1))
        for c in curvas:
            dono, prop = c.data_path.rsplit('.', 1); b = rig.path_resolve(dono)
            for f, origem in sorted(chaves.items()): getattr(b, prop)[c.array_index] = c.evaluate(origem); b.keyframe_insert(prop, index=c.array_index, frame=f)
    for b in pb: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
    rig.animation_data.action = antes
    return a, piscadas
