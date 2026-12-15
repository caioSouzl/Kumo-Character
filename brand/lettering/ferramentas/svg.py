"""Exporta o lettering KUMO (sem o espiral) como SVG vetorial.

Uso: python3 -I svg.py <letras.json> <saida.svg>

Desenha os contornos de letras.json (coordenadas da referência, 2126x740):
letras verdes com degradê e contorno escuro, e o creme do "u" com o mesmo
degradê creme -> oliva medido na referência. Na curva de baixo à esquerda o
creme escurece e some aos poucos no verde (de 115° a 160° em volta do centro da tigela),
sem corte, como na referência. O "o" é um anel limpo.
"""
import json
import math
import re
import sys

entrada, saida = sys.argv[1], sys.argv[2]
d = json.load(open(entrada))
L = d['letras']

# caixa que envolve todos os contornos (pontos de controle incluídos) + margem
nums = []
for k in 'Kumo':
    nums += [float(n) for n in re.findall(r'-?\d+(?:\.\d+)?', L[k]['path'])]
xs, ys = nums[0::2], nums[1::2]
M = 24
x0, y0 = int(min(xs)) - M, int(min(ys)) - M
x1, y1 = int(max(xs)) + M + 1, int(max(ys)) + M + 1
w, h = x1 - x0, y1 - y0

# onde o creme se funde no verde: da tigela a 115° até 160° (raio 140)
U = d['geo']['U']
ucx, ucy = (U['xl'] + U['xr']) / 2, U['cy']
pa = [ucx + 140 * math.cos(math.radians(115)), ucy + 140 * math.sin(math.radians(115))]
pb = [ucx + 140 * math.cos(math.radians(160)), ucy + 140 * math.sin(math.radians(160))]
# o degradê da máscara vale só numa fatia da tigela (112° a 181°); o resto do creme fica inteiro
fatia = ' '.join(f'{ucx + 260 * math.cos(math.radians(a)):.1f},{ucy + 260 * math.sin(math.radians(a)):.1f}' for a in (112, 140, 160, 181))
fatia = f'{ucx:.1f},{ucy:.1f} {fatia}'

letras = ''.join(
    f'    <path d="{L[k]["path"]}"/>\n' for k in 'Kumo'
)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" width="{w}" height="{h}">
  <title>KUMO</title>
  <defs>
    <linearGradient id="verde" gradientUnits="userSpaceOnUse" x1="0" y1="{y0 + M}" x2="0" y2="{y1 - M}">
      <stop offset="0" stop-color="#8fd03f"/>
      <stop offset="0.45" stop-color="#3fa531"/>
      <stop offset="1" stop-color="#1c7a2b"/>
    </linearGradient>
    <linearGradient id="creme" gradientUnits="userSpaceOnUse" x1="0" y1="335" x2="0" y2="520">
      <stop offset="0" stop-color="#f1e5b8"/>
      <stop offset="0.5" stop-color="#cfc98c"/>
      <stop offset="1" stop-color="#8aa552"/>
    </linearGradient>
    <linearGradient id="fimCreme" gradientUnits="userSpaceOnUse" x1="{pa[0]:.1f}" y1="{pa[1]:.1f}" x2="{pb[0]:.1f}" y2="{pb[1]:.1f}">
      <stop offset="0" stop-color="#fff"/>
      <stop offset="1" stop-color="#000"/>
    </linearGradient>
    <mask id="mascaraCreme" maskUnits="userSpaceOnUse" x="{x0}" y="{y0}" width="{w}" height="{h}">
      <rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#fff"/>
      <polygon points="{fatia}" fill="url(#fimCreme)"/>
    </mask>
  </defs>
  <g fill="url(#verde)" fill-rule="evenodd" stroke="#16632a" stroke-width="5" stroke-linejoin="round">
{letras}  </g>
  <path d="{L['u']['inlay']}" fill="url(#creme)" fill-rule="evenodd" stroke="#16632a" stroke-opacity="0.35" stroke-width="2.5" mask="url(#mascaraCreme)"/>
</svg>
'''
open(saida, 'w').write(svg)
print('ok', saida, f'{w}x{h}')
