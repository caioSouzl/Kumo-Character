"""Alinha a cabeça com o tronco e centraliza a base da cauda na linha das cristas (pedido do Caio, 14/12).
blender -b estudo/boca/v9_antes_da_boca.blend --python src/alinhar.py -- saida.blend [marcas_entrada.json marcas_saida.json]
Variáveis: GIRO (graus, giro da cabeça em volta do eixo do pescoço), DX (m, deslocamento da cabeça),
CAUDA_DX (m, deslocamento da raiz da cauda), Z0/Z1 (faixa do pescoço onde a cabeça se mistura ao tronco)."""
import bpy, sys, os, json, math
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:]
GIRO = math.radians(float(os.environ.get('GIRO', '0')))
DX = float(os.environ.get('DX', '0'))
CAUDA_DX = float(os.environ.get('CAUDA_DX', '0'))
Z0, Z1 = float(os.environ.get('Z0', '1.04')), float(os.environ.get('Z1', '1.18'))
rig = bpy.data.objects['Kumo_Rig']; obj = bpy.data.objects['Kumo']
PIVO = Vector(rig.data.bones['head'].head_local)  # base da cabeça (eixo vertical do giro)

def suave(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def peso_cabeca(z): return suave((z - Z0) / (Z1 - Z0))
def mover_cabeca(p, w):
    a = GIRO * w; c, s = math.cos(a), math.sin(a)
    x, y = p.x - PIVO.x, p.y - PIVO.y
    return Vector((PIVO.x + x * c - y * s + DX * w, PIVO.y + x * s + y * c, p.z))
M_CAB = Matrix.Translation(PIVO + Vector((DX, 0, 0))) @ Matrix.Rotation(GIRO, 4, 'Z') @ Matrix.Translation(-PIVO)

# cauda: fração do deslocamento em cada osso (cabeça do osso), some até o 6º osso
CAUDA = [f'tail_{i:02d}' for i in range(1, 27)]
F = [1.0, 0.8, 0.55, 0.3, 0.1, 0.0] + [0.0] * 30
def f_ponto(i): return F[i] if i < len(F) else 0.0

# --- malha (pose de repouso) ---
gi = {g.index: g.name for g in obj.vertex_groups}
ossos = rig.data.bones
for v in obj.data.vertices:
    p = v.co.copy()
    # cauda
    tot = 0.0; acc = 0.0
    for g in v.groups:
        n = gi.get(g.group)
        if n is None or g.weight <= 0 or n not in ossos or not ossos[n].use_deform: continue
        tot += g.weight
        if n in CAUDA:
            k = CAUDA.index(n); b = ossos[n]
            h, t = Vector(b.head_local), Vector(b.tail_local); d = t - h
            u = max(0.0, min(1.0, (p - h).dot(d) / d.length_squared))
            acc += g.weight * (f_ponto(k) * (1 - u) + f_ponto(k + 1) * u)
    if tot > 0 and acc > 0: p.x += CAUDA_DX * acc / tot
    # cabeça
    w = peso_cabeca(p.z)
    if w > 0: p = mover_cabeca(p, w)
    v.co = p
obj.data.update()

# --- ossos ---
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
def sub(n):
    out = [n]
    for c in eb[n].children: out += sub(c.name)
    return out
grupo = set(sub('head')) | {'MCH_cabeca_mundo', 'MCH_cabeca_rel'}
for n in grupo:
    if n in eb: eb[n].transform(M_CAB)
eb['neck'].tail = eb['head'].head
for i, n in enumerate(CAUDA):
    b = eb[n]; b.head.x += CAUDA_DX * f_ponto(i)
    if not b.use_connect or i == 0: pass
for i, n in enumerate(CAUDA):  # pontas seguem a cabeça do próximo
    if i + 1 < len(CAUDA): eb[n].tail = eb[CAUDA[i + 1]].head
    else: eb[n].tail.x += 0.0
bpy.ops.object.mode_set(mode='OBJECT')
print('ALINHAR giro', math.degrees(GIRO), 'dx', DX, 'cauda', CAUDA_DX, 'pivo', tuple(round(c, 3) for c in PIVO))
for n in ('head', 'jaw', 'olho.L', 'olho.R', 'tail_01', 'tail_02'):
    print(' ', n, tuple(round(c, 3) for c in rig.data.bones[n].head_local))

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]))
if len(args) >= 3:
    m = json.load(open(args[1]))
    def conv(lst):
        out = []
        for q in lst:
            p = Vector(q) if isinstance(q, (list, tuple)) else Vector((q['x'], q['y'], q['z']))
            r = mover_cabeca(p, peso_cabeca(p.z))
            out.append([r.x, r.y, r.z] if isinstance(q, (list, tuple)) else {**q, 'x': r.x, 'y': r.y, 'z': r.z})
        return out
    for k in ('linha', 'area'):
        if k in m: m[k] = conv(m[k])
    json.dump(m, open(args[2], 'w'), indent=1)
    print('MARCAS', args[2])
