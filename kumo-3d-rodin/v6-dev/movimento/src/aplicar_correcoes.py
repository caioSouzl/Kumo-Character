"""Aplica as correções aprovadas pelo Caio (04/12) no modelo do Kumo e salva uma cópia.

  1. Boca: a costura dos lábios vira uma faixa presa ao lábio de cima (fix_mouth.seal_seam).
     Fechada fica igual ao original, sem fresta; aberta não estica numa parede de pele.
     Versão aprovada pelo Caio (09/12); substitui o corte da costura (open_mouth).
  2. Língua: mais grossa ao esticar, ponta em bulbo e leve curva
     (blender/finish/fix_tongue.py).
  3. Boca aberta sem pedaços verdes: as faces das pálpebras enterradas na cabeça (que só
     apareciam pela boca aberta) passam ao material do interior da boca (hide_inner.py).

Não salva por cima do original: grava no caminho passado em --out.
Os caminhos das texturas ficam como estavam no arquivo original.

blender kumo_v8_movimento.blend -b --python aplicar_correcoes.py -- --out <novo.blend>
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "blender", "finish"))
import fix_mouth
import fix_tongue
import hide_inner

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[argv.index("--out") + 1] if "--out" in argv else None
if not out:
    sys.exit("uso: ... -- --out <novo.blend>")
src = bpy.data.filepath
if os.path.abspath(out) == os.path.abspath(src):
    sys.exit("recusado: --out não pode ser o arquivo original")

print("[correcoes] boca:", fix_mouth.seal_seam())
print("[correcoes] língua:", fix_tongue.apply())
print("[correcoes] interior:", hide_inner.apply())
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
print("[correcoes] salvo em", out)
