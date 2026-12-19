# Shape keys corretivas da cabeça no Godot

Vale para a cópia candidata `V9-O/correcao/experimental/kumo_v9_O_cand_corretiva_75.blend`. Ela ainda não foi incorporada ao e1e4b.

No Blender, 6 drivers ligam as shape keys `Corr_cabeca_frente`, `_tras`, `_lado_E`, `_lado_D`, `_giro_E` e `_giro_D` à rotação da cabeça. O Godot não importa drivers. Há duas maneiras de reproduzir o efeito no jogo, e as duas foram conferidas contra o Blender.

## 1. Pesos gravados nas animações (sem código)

O exportador glTF do Blender calcula os drivers quadro a quadro e grava os pesos das 6 shape keys em cada animação. Conferido nas 43 ações exportadas: os pesos são iguais aos do Blender (erro 0).

Para isso, exporte com estas opções:

```python
bpy.ops.export_scene.gltf(..., export_animations=True, export_animation_mode='ACTIONS',
    export_force_sampling=True, export_skins=True, export_def_bones=False,
    export_morph=True, export_morph_animation=True)
```

Atenção: `central/exportar_central.py` usa hoje `export_morph=False`. Com essa opção, as shape keys não vão para o arquivo.

Limites:
- Só vale para animações feitas no Blender, tocadas sozinhas.
- Quando o Godot mistura duas animações (AnimationTree, crossfade), ele mistura os pesos em linha reta. O resultado fica perto do certo, mas não igual.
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
