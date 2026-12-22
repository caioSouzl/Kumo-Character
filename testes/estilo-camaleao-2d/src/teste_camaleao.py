"""Teste 2D, estilo 'para, balança, estala' (mesmo estilo do teste 3D em testes/estilo-camaleao).
Usa as camadas e o rig de animar_v2 (rig2d.py) e a planilha de tempo (planilha.py). Sem fala, em loop.

  python3 src/teste_camaleao.py camadas <saída>
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig2d import Rig
from planilha import Canal as C, amostrar, conferir, tabela, grafico
CAM, OUT = sys.argv[1], sys.argv[2]; os.makedirs(os.path.join(OUT, 'quadros'), exist_ok=True)
FPS, N = 24, 96
def piscada(f0, fecha=2, segura=1, abre=3):
    return [(f0, 0, 'lin'), (f0 + fecha, 1, 'entra'), (f0 + fecha + segura, 1, 'segura'), (f0 + fecha + segura + abre, 0, 'sai')]
# viradas da cabeça: (quadro, graus). Positivo = anti-horário. O bote (estala) é a de 42.
VIRADAS = [(10, -4), (22, 4), (42, 14), (56, 0), (78, -4)]
# olhos chegam 2 quadros antes de cada virada, para o mesmo lado (ver 02-TEMPO.md); piscada na virada grande
def _virada(ang_seq, fim):   # cada virada: segura 2 quadros, vai em 3 (a cabeça chega 2 quadros depois dos olhos)
    k, prev = [(0, 0, 'lin')], 0
    for t, a in ang_seq:
        k.append((t, prev, 'segura')); k.append((t + 3, a, 'passa' if t == 42 else 'sai')); prev = a
    k.append((fim, prev, 'segura')); return k
cabeca = C(_virada(VIRADAS, 95))
def _olhadas():   # cada olhada: segura 2 quadros antes da virada, vai em 3 quadros e fica (como animar_v2)
    k, prev, out = [(0, 0, 'lin')], 0, []
    for t, a in VIRADAS:
        v = 8 * math.copysign(1, a) if a else -4
        k.append((t - 2, prev, 'segura')); k.append((t + 1, v, 'sai')); prev = v
    k.append((95, prev, 'segura')); return k
olhar_x = C(_olhadas())
olhar_y = C([(0, 0, 'lin'), (95, 0, 'segura')])
PISC = [b for t, _ in VIRADAS for b in piscada(t - 2, 2, 2, 4)]
fecha = C([(0, 0, 'lin')] + PISC)
braco = C([(0, 0, 'lin'), (12, 2, 'suave'), (24, -2, 'suave'), (36, 0, 'suave'), (41, 20, 'sai'), (48, 8, 'suave'), (56, 0, 'suave'), (95, 0, 'segura')])
cauda_b = C([(0, 0, 'lin'), (8, 5, 'suave'), (16, -5, 'suave'), (24, 5, 'suave'), (32, 0, 'suave'), (40, -6, 'sai'), (44, 18, 'passa'), (52, 4, 'suave'), (62, 0, 'suave'), (95, 0, 'segura')])
# preparação de 8 quadros agachando (30–38), depois o pulo curto do bote (41–47)
pulo = C([(0, 0, 'lin'), (38, 0, 'segura'), (41, -26, 'sai'), (47, 0, 'suave'), (50, 0, 'segura'), (95, 0, 'segura')])
sy_c = C([(0, 1, 'lin'), (30, 1, 'segura'), (38, 0.92, 'suave'), (41, 1.03, 'sai'), (45, 1, 'suave'), (95, 1, 'segura')])
def passo2(f):   # fora do bote, tudo anda em 2 quadros (animação 'em dois')
    return f if 36 <= f <= 50 else f - f % 2
def pose(f):
    g = passo2(f); b = braco(g)
    return dict(cabeca=cabeca(g), olhar=(olhar_x(g), olhar_y(g)), fecha_E=fecha(g), fecha_D=fecha(g),
                braco_E=-b, braco_D=b, cauda=cauda_b(g), sx=1 / math.sqrt(sy_c(g)), sy=sy_c(g), dy=pulo(g))
rig = Rig(CAM); W, H = rig.W, rig.H
CW, CH = 1080, 1350; BG = (237, 229, 211); ESC = 1.20; CHAO = CH - 100
def quadro(f):
    p = pose(f); fig = rig.imagem(p)
    sx, sy = p['sx'] * ESC, p['sy'] * ESC; fw, fh = int(round(W * sx)), int(round(H * sy))
    fig = fig.resize((fw, fh), Image.LANCZOS)
    tela = Image.new('RGBA', (CW, CH), BG + (255,))
    alt = -p['dy']; k = 1 - min(0.45, alt / 260); sw, sh = int(330 * k * p['sx']), int(46 * k)
    sombra = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); ImageDraw.Draw(sombra).ellipse([CW / 2 - 30 - sw / 2, CHAO - sh / 2, CW / 2 - 30 + sw / 2, CHAO + sh / 2], fill=(60, 50, 30, int(70 * k)))
    tela.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
    pe_x = W * 0.385; x = int(round(CW / 2 - 30 - pe_x * sx)); y = int(round(CHAO - (H - 18) * sy + p['dy'] * ESC))
    tela.alpha_composite(fig, (x, y)); return tela.convert('RGB')
if __name__ == '__main__':
    P = [pose(f) for f in range(N)]
    c = {'fecha': np.array([p['fecha_E'] for p in P]), 'cabeca': np.array([p['cabeca'] for p in P]), 'olhar_x': np.array([p['olhar'][0] for p in P]),
         'sy': np.array([p['sy'] for p in P]), 'dy': np.array([p['dy'] for p in P])}
    print(tabela(conferir(c)))
    if '--so-planilha' in sys.argv: sys.exit(0)
    grafico({'piscar': c['fecha'], 'olhar ← →': c['olhar_x'], 'cabeça (°)': c['cabeca'], 'esticar (sy)': c['sy'], 'altura': -c['dy']},
            os.path.join(OUT, 'planilha.png'), 'Teste 2D · para, balança, estala (um ponto por quadro, 24 qps)')
    topo = 9999
    for f in range(N):
        im = quadro(f); im.save(os.path.join(OUT, 'quadros', f'q{f:04d}.png'))
        x = np.asarray(im).astype(int); lin = np.nonzero((np.abs(x - BG).max(-1) > 25).any(1))[0]; topo = min(topo, lin.min())
    print(('✔' if topo >= 10 else '✘') + f' cabe na tela: menor folga em cima {topo} px', 'quadros', N)
