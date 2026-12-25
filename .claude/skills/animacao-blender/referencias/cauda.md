# Cauda: rig e modelagem (vídeos estudados em 12/12)

## 1. Onda com um controlador só (TikTok @onlylowpoly, sem fala)
- Corrente `tail.001…`, mais um osso `CTRL` com **Deform desligado**.
- Todos os ossos em rotação **XYZ Euler**.
- Em cada osso, um driver em **Rotation X**, do tipo Scripted Expression, com três variáveis tiradas do CTRL, todas em Local Space:
  - `phase` = Rotation X do CTRL;
  - `amp` = Scale X do CTRL;
  - `length` = Location Y do CTRL.
- Expressão: `sin(phase * 3 - k * length) * amp`, com `k` = 0,5 no 1º osso, 1 no 2º, 1,5 no 3º e 2 do 4º em diante. Copiar o driver para os outros ossos e trocar só o `k`.
- Resultado: girar o CTRL faz a onda correr pela cauda, escalar muda a amplitude e mover em Y muda o atraso entre os ossos.
- **Kumo:** driver não vai para o jogo. Animar com ele e assar em chaves (Bake Action, Visual Keying) antes de exportar.

## 2. Juntar uma cauda com rig ao rig do personagem (TikTok @shakiiart)
- Na armature da cauda, `Ctrl+A` → All Transforms.
- Renomear os ossos com nomes que o rig do personagem não tem (`Tail 1`, `Tail 2`…).
- Selecionar cauda e depois personagem, `Ctrl+J` (juntar armatures).
- Edit Mode: o pai do 1º osso da cauda passa a ser o **hips**.
- Malha da cauda: o modificador Armature passa a apontar para o rig do personagem.
- **Kumo:** já é assim (`tail_01` filho do hips, um rig só, `Kumo_Rig`).

## 3. Modelar a cauda a partir de uma curva (TikTok @.scarletsreign, VRChat)
- Add → Curve → Bezier. Rotacionar 90° em X e 90° em Z e pôr o 1º ponto na raiz.
- Data → Geometry → **Depth** (ex. 0,1) dá a grossura. **Alt+S** num ponto muda o raio ali: é o afinamento.
- Afinamento brusco = "rabo de rato". Subdividir entre os pontos e ajustar o raio de cada novo ponto até a curva ficar suave.
- **Resolution Preview** baixo (7) para poucos polígonos, e Resolution 4.
- Object → Convert → Mesh. Fechar a ponta: selecionar o último anel e `M` → At Center.
- Tufos: duplicar pedaços, Mirror, aplicar e depois Mesh → Clean Up → **Merge by Distance**.
- **Kumo:** é o mesmo princípio dos anéis em `v9-novo/src/cauda_corpo.py`. O raio deve vir de **poucos pontos suaves**, não de medidas com ruído; era a causa dos caroços.

## 4. Spline IK (YouTube, André Antunes, "tentáculo ou cauda em 120 s")
- Só a capa foi vista: o YouTube bloqueou o download.
- Corrente de ossos mais uma curva Bezier. No **último osso**, em Pose Mode, entra a restrição **Spline IK** com a curva como alvo e Chain Length = número de ossos.
- Mexer nos pontos da curva enrola ou estica a cauda inteira, e o comprimento dos ossos se mantém.
- **Kumo:** bom para fazer enrolada, esticada e reta com 4 a 6 pontos. Precisa ser assado antes de exportar.
