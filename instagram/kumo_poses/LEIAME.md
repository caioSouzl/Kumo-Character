# Kumo para posts do Instagram

PNG com fundo transparente, 1080×1350, Kumo centralizado com margem (posicione no template).
Uma base por pose na cor verde original, recolorida para as 4 famílias sem novo render.

| Família | Corpo (60%) | Manchas (30%) | Aro da íris + contorno (10%) |
|---|---|---|---|
| noite | `#9a6bff` | `#3fb97d` | `#f3c74f` |
| tecnologia | `#ffc83d` | `#ff7a1a` | `#14123a` |
| creme | `#2f6bff` | `#19c3d8` | `#e0544b` |
| rosa | `#3fb97d` | `#17704c` | `#f3c74f` |

Barriga, branco do olho e pupila ficam como no original.

Poses (todas feitas):

| Arquivo | Pose | Ângulo | Ajustes de rig |
|---|---|---|---|
| `pose1_*` | parado, 3/4 | `--angle -28` | nenhum |
| `pose2_*` | cabeça erguida e virada, olhos pra cima | `--angle -28` | `--rigprops '{"cabeca_estavel":0}' --bones '{"controle_olhar":{"loc":[0,0,1.4]},"head":{"rot":[-12,0,15]}}'` |
| `pose3_*` | de frente, braços abertos | `--angle 0` | `--bones '{"upper_arm.L":{"rot":[0,0,70]},"upper_arm.R":{"rot":[0,0,-70]}}'` |
| `pose4_*` | perfil, cauda enrolada | `--angle 90` | nenhum |

Refazer:

```bash
# base (modelo original, visual aprovado)
blender kumo_v8_movimento.blend -b --python blender/finish/render_kumo.py -- --out <pasta> \
  --repo <checkout do modelo> --action Pose_Apresentacao --frame 1 --angle -28 \
  --res 1080x1350 --percent 100 --samples 64 --transparent --look anterior \
  --seam-lip --chin-lit --fix-tongue --no-before --name pose1_verde.png
# recolor
python3 blender/finish/recolor.py <pasta>/pose1_verde.png instagram/kumo_poses pose1
```
