# Shape keys corretivas da cabeça no Godot

Vale para a cópia candidata `V9-O/correcao/experimental/kumo_v9_O_cand_corretiva_75.blend`. Ela ainda não foi incorporada ao e1e4b.

No Blender, 6 drivers ligam as shape keys `Corr_cabeca_frente`, `_tras`, `_lado_E`, `_lado_D`, `_giro_E` e `_giro_D` à rotação da cabeça. O Godot não importa drivers. Há duas maneiras de reproduzir o efeito no jogo, e as duas foram conferidas contra o Blender.

## Regras obrigatórias para integrar no jogo (etapa 6)

1. **Calcule os valores com `corretiva_cabeca.gd`**, em tempo real, ligado ao `skeleton_updated`, como está no script.
2. **Não confie só nos valores gravados nas animações.** Eles acertam com uma animação tocando sozinha. Erram até 0,07 em misturas e trocas suaves, e não acompanham LookAt, IK nem rotação por código. Se as animações trouxerem esses valores, o script os sobrescreve no mesmo quadro.
3. **Importação do glb:** `animation/fps=24` e o otimizador de animação do AnimationPlayer desligado (`validacao/resultado/importacao_godot.txt`). Vale para o Kumo inteiro, não só para a correção.
4. **LookAtModifier3D no Godot 4.4:** primeiro `skeleton.add_child(lookat)`, depois `bone_name = "head"`. Na ordem inversa, ele não acha o osso e não faz nada, sem erro.
5. **Limite de ângulo no LookAt** (`use_angle_limitation` e o limite do eixo principal e do secundário). Sem limite, por cima do trote a cabeça chegou a 89° e saltou 15,8° entre dois quadros. A correção para de crescer em 50°.

## 1. Pesos gravados nas animações (sem código)

O exportador glTF do Blender calcula os drivers quadro a quadro e grava os pesos das 6 shape keys em cada animação. Conferido nas 43 ações exportadas: os pesos são iguais aos do Blender (erro 0).

Para isso, exporte com estas opções:

```python
bpy.ops.export_scene.gltf(..., export_animations=True, export_animation_mode='ACTIONS',
    export_force_sampling=True, export_skins=True, export_def_bones=False,
    export_morph=True, export_morph_animation=True)
```

Desde a etapa 6, `central/exportar_central.py` usa `export_morph=True`, e as shape keys vão para o arquivo. Antes usava `export_morph=False`.

Limites:
- Só vale para animações feitas no Blender, tocadas sozinhas.
- Quando o Godot mistura duas animações (AnimationTree, crossfade), ele mistura os pesos em linha reta. O resultado fica perto do certo, mas não igual. Medido na validação ampliada: erro de até 0,07 nas misturas e 0,04 na troca suave.
- Movimentos feitos no jogo não recebem nenhum peso: cabeça olhando para um alvo, estabilizador calculado no Godot, IK.

## 2. Cálculo no jogo (recomendado)

`corretiva_cabeca.gd` calcula os 6 valores a cada quadro, a partir da pose final do esqueleto. Isso cobre misturas, movimentos procedurais e o estabilizador. Se as animações também trouxerem os pesos gravados, o script os sobrescreve no mesmo quadro, porque roda depois da animação.

O cálculo, igual ao do Blender:

1. **Pose final.** Leia neck e head depois da animação, do IK e do estabilizador. No Godot 4.4 (versão do projeto), use o sinal `skeleton_updated` e `get_bone_global_pose`.
2. **Rotação relativa.** `local = pose_global(neck)⁻¹ · pose_global(head)`, depois `q = repouso(head)⁻¹ · local`. É a rotação da cabeça em relação ao pescoço, medida a partir do repouso. No Blender 5.2, é o que o driver lê em `LOCAL_SPACE`, já com o estabilizador.
3. **Decomposição em Y** (o eixo do osso; `SWING_TWIST_Y` do Blender). Antes, se `q.w < 0`, troque o sinal de `q`.
   - `giro = 2·atan2(q.y, q.w)`
   - `c = cos(giro/2)` e `s = sin(giro/2)`
   - `X = 2·asin(q.x·c + q.z·s)`
   - `Z = 2·asin(q.z·c − q.x·s)`
4. **Valores.** Cada valor é `limitar(ângulo / 40°, 0, 1,25)`:

| Shape key | Ângulo |
|---|---|
| `frente` | `+X` |
| `tras` | `−X` |
| `lado_E` | `−Z` |
| `lado_D` | `+Z` |
| `giro_E` | `+giro` |
| `giro_D` | `−giro` |

   A intensidade de 75% já está dentro das shape keys. O valor 1 aplica a correção aprovada.

A fórmula foi conferida assim:
- **Contra o driver do Blender:** 450 poses aleatórias, com e sem estabilizador e com todas as constraints. Erro 0,0001.
- **Contra as rotações exportadas no `.glb`:** 43 animações. Erro 0,0001. No `.glb`, head é filho de neck, como no Blender.

## Estabilizador

O estabilizador (`Cabeca_estavel`, 80%) é uma constraint do Blender. Na exportação, o Blender grava o efeito dele nas rotações dos ossos (o exportador avisa "Baking animation because of unsupported constraints"). As animações exportadas já trazem a cabeça estabilizada, e a fórmula lê exatamente essa rotação.

Se o jogo tiver um estabilizador próprio, o cálculo tem de rodar depois dele. `skeleton_updated` já garante isso, porque vem depois dos modificadores do esqueleto.

Com o estabilizador ligado, a cabeça gira 80% do controle. Por isso as shape keys chegam a 0,8 a 40° de controle, igual no Blender.

## Como conferir no Godot

O script não foi executado aqui: este ambiente não tem o Godot instalado. A conferência no Godot usa `referencia_corretiva_cabeca.json`:

1. **Fórmula** (`formula`, 62 casos): para cada `q_rel_xyzw`, `valores(Quaternion(x, y, z, w))` tem de dar `valores`, com diferença de até 0,001.
2. **Esqueleto importado:** `skeleton.get_bone_rest(head)` tem de ter a mesma rotação de `repouso_head_glb_xyzw`, ou a oposta. Se for diferente, a importação mudou o repouso (por exemplo, com o "Rest Fixer" do retarget). Nesse caso, desligue essa opção para o Kumo.
3. **Animações** (`animacoes`): toque KQ_Trotar, O_Agachar, KQ_Dancar, O_Duvida, O_Pensando, KQ_Levar_Golpe e Parado, e registre os 6 valores por quadro. A linha 0 é o primeiro quadro da ação (0 ou 1, conforme a ação). A diferença tem de ficar abaixo de 0,01.

Se os passos 1 e 3 baterem, o jogo reproduz o Blender, inclusive com o estabilizador.

## Importação

- Mantenha as blend shapes na importação (o padrão do Godot já faz isso).
- Os nomes dos ossos (`neck`, `head`) e das blend shapes precisam ficar como no Blender.

## Validação no Godot 4.4.1 (feita em 19/12, sobre o e1e5)

Pasta `validacao/`. O glb foi exportado de uma cópia do e1e5 com `exportar_validacao.py` (cópia do exportador central com `export_morph=True`). O exportador central não mudou.

Resultado:
- As 6 shape keys chegam com os nomes e a ordem certos, e as 43 animações trazem a trilha delas. head continua filho de neck. No repouso, todos os valores são 0.
- Fórmula do script contra a tabela do Blender: 62 casos, erro máximo 0,00005.
- Todas as 43 animações, quadro a quadro (1.546 quadros), com o estabilizador ligado e com ele desligado:
  - valores gravados nas animações (opção 1): erro máximo 0,00002;
  - valores do script (opção 2): erro máximo 0,0001.
- O sinal `skeleton_updated` aciona o script sozinho, sem chamada manual. Teste em 36 quadros, erro 0,00000003.
- Malha inteira: 5.394 vértices em 203 poses (108 com o estabilizador ligado, 95 com ele desligado). Pele e shape keys foram calculadas pelo próprio Godot. A maior distância até o Blender é de 0,06 mm.
- Imagens: `validacao/resultado/godot_x_blender_*.jpg` (Blender, Godot com a correção ligada, desligada e a diferença).

**Duas configurações de importação são obrigatórias** (`validacao/resultado/importacao_godot.txt`):
1. `animation/fps=24`, a mesma taxa do Blender. O padrão do Godot é 30, e ele reamostra a animação.
2. O otimizador de animação do AnimationPlayer desligado. Ligado (o padrão), ele apaga chaves de rotação: a cabeça de O_Mostrar ficou com 22 das 45 chaves.

Sem elas, a cabeça no Godot se afasta até cerca de 0,5° da do Blender em alguns quadros. O erro do script sobe para 0,014 a 0,03 e o dos valores gravados para 0,002. Isso muda a animação inteira, não só a correção.

O `validar_godot.gd` grava a malha deformada com `bake_mesh_from_current_skeleton_pose`. Para isso:
- o Godot precisa de renderizador, com tela ou Xvfb e `--rendering-driver opengl3`;
- a pele só é atualizada um quadro depois do `seek`;
- essa função ignora as shape keys. O script primeiro mistura as shape keys (`bake_mesh_from_current_blend_shape_mix`) e só então aplica a pele.

## Validação ampliada (19/12): misturas e movimentos feitos no jogo

Testes:
- **Exportação:** feita com a cópia do exportador, sobre uma cópia do e1e5, e comparada com a exportação oficial (`resultado/glb_com_x_sem_shape_keys.txt`). Só entram as 6 shape keys e 43 trilhas de valores. Ficaram idênticos:
  - os nós e as transformações de repouso;
  - as matrizes de ligação;
  - posições, normais, UVs, ossos e pesos de cada vértice, e os triângulos;
  - os 14.319 canais de animação dos ossos.
- **Referência:** as 62 poses da tabela (erro 0,00005) e as 7 animações do `referencia_corretiva_cabeca.json` (erro de até 0,0001, que é o arredondamento da tabela).
- **`validar_ampliado.gd`** (Godot) e **`referencia_ampliada_blender.py`** (verdade do Blender). Cada amostra grava a pose final de todos os 111 ossos. O Blender recebe essa pose com as constraints desligadas e calcula os drivers e a malha. Foram 1.024 amostras:
  - mistura de duas animações (AnimationTree, Blend2 a 25, 50 e 75%), 3 pares, com o estabilizador ligado e desligado: 432 amostras;
  - troca suave no AnimationPlayer (0,5 s), 3 pares, com o estabilizador ligado e desligado: 96 amostras;
  - cabeça girada por código a partir do repouso: de −60° a +60° em cada eixo, de 1 em 1 grau, mais um cone de 45° com giro: 400 amostras;
  - LookAtModifier3D com a cabeça seguindo um alvo, sozinho e por cima de KQ_Trotar: 96 amostras.

| Teste | Script contra Blender | Só valores gravados | Malha (mm) |
|---|---|---|---|
| Mistura | ≤ 0,00001 | até **0,071** | ≤ 0,021 |
| Troca suave | ≤ 0,00008 | até **0,044** | ≤ 0,021 |
| Cabeça por código | ≤ 0,00001 | não se aplica | ≤ 0,020 |
| LookAt | ≤ 0,00001 | não se aplica | ≤ 0,017 |
| LookAt sobre animação | ≤ 0,00001 | até **1,25** (ignora o LookAt) | ≤ 0,035 |

Saltos e oscilações:
- De um passo para o outro, o Godot muda exatamente o mesmo que o Blender (diferença ≤ 0,00008).
- Girando a cabeça de grau em grau, cada valor muda no máximo 0,025 por grau, e nenhum vai e volta.
- No LookAt sobre a animação, os passos maiores (até 0,44) acompanham saltos da própria cabeça, de até 15,8° entre quadros, causados pelo alvo fixo enquanto o corpo trota. O Blender faz o mesmo. Num jogo, o LookAt precisa de limite de ângulo.

Conclusões:
1. **Use o script (`corretiva_cabeca.gd`).** Os valores gravados nas animações só acertam com uma animação tocando sozinha.
2. O script lê a pose final, já com modificadores como LookAt e IK. O `skeleton_updated` é emitido depois dos modificadores e antes de a pele ser atualizada (código do Godot 4.4.1). Não há atraso de um quadro.
3. No Godot 4.4, o LookAtModifier3D precisa estar no esqueleto **antes** de receber `bone_name`; senão ele não acha o osso e não faz nada.

Achado à parte: o osso `labio_costura` fica com escala 0 em 10 animações (por exemplo O_Duvida). Isso vem das animações originais, e o Blender faz o mesmo; não tem relação com a correção.

Imagens: `resultado/ampliado_godot_x_blender_{tres_quartos,lado}.jpg` e `resultado/ampliado_valores_no_tempo.png`.
