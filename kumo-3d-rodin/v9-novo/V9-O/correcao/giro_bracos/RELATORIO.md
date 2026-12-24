# Passo 1: giro extra dos braços desfeito

Cópia independente da G25: `experimental/kumo_v9_O_exp_G25_giro_bracos.blend`. Em avaliação. Nada foi incorporado, e o passo 2 não começou. Depois deste relatório veio a [validação final](validacao_final/VALIDACAO_FINAL.md), com Godot.

## Resultado

**O giro saiu.** As chaves corrigidas devolvem a orientação da pele do V9-O original com erro de 0,0° em todos os quadros. Em 90 dos 1546 quadros, um limite de rotação do rig ainda segura o braço em até 8,2°. Não mexi nesse limite, porque não estava autorizado.

**Nem tudo se resolveu com isso.** As mãos dentro da barriga nas ações KQ já existiam no original e continuam. Em O_Acenar, Cair e O_Pensando a mão encosta mais do que na G25.

## Onde estava o giro

29 das 43 ações, só em `rotation_quaternion` de 8 ossos (928 curvas, 8520 chaves). As outras 14 ações (cauda, língua, boca, piscada) não têm chave de braço e nunca tiveram o erro. Na auditoria eu tinha escrito "todas as animações"; corrigi lá.

| Osso | Giro extra antes | Depois | Observação |
|---|---|---|---|
| shoulder.L | 1,8° | 0,0° | |
| upper_arm.L | 27,4° | 0,0° | |
| forearm.L | 14,4° | 0,0° | 68 quadros presos no limite, até 6,4° |
| hand.L | 0,0° | 0,0° | chave refeita só para acompanhar o antebraço |
| shoulder.R | 16,0° | 0,0° | |
| upper_arm.R | 27,6° | 0,0° | 22 quadros presos no limite, até 8,2° |
| forearm.R | 38,0° | 0,0° | |
| hand.R | 46,9° | 0,0° | os dedos herdavam o mesmo giro |

Cada chave, antes e depois, está em `chaves_antes_depois.json`.

## Como foi corrigido

Não reassei nem ajustei poses. O giro é uma constante exata por osso: a diferença entre o repouso antigo e o novo. Cada chave recebeu essa constante. Tempos e tipo de curva são os mesmos.

Entre um quadro e outro, a curva pode se afastar do original: quase sempre menos de 2,5°, e no máximo 6,8° num trecho muito rápido do O_Pensando. Nos quadros inteiros a diferença é zero.

## O que melhorou

| | Original | G25 | Corrigida |
|---|---|---|---|
| Quadros limpos (nada além de 15 mm) | 690 | 458 | 690 |
| Quadros graves (mais de 40 mm) | 506 | 705 | 512 |
| Braço no tronco, quadros | 496 | 666 | 408 |
| Axila e ombro, quadros | 503 | 771 | 479 |
| Arestas esticadas no tronco | 8399 | 10874 | 7436 |
| Barbatana da axila | tem | não tem | não tem |

- **Braços e mãos sem nada além de 15 mm:** Parado, KQ_Parado, Caminhar e O_Andar. Acenar já estava assim na G25 e continua.
- Nessas ações ainda há contato em pernas ou cauda (15 a 26 mm), igual ao original. Não faz parte deste passo.
- **Braços e mãos quase sem contato:** Correr (17 → 7 quadros), Pular (28 → 4), O_Apontar (37 → 1, mas com 45 mm nesse quadro), O_Correr (10 → 3).
- **A sua leitura se confirma em parte:** 32% do esticamento do tronco na G25 vinha da conversão errada, não dos pesos. O resto continua existindo.
- As correções anteriores não se perderam: a barbatana do original não voltou.

## O que piorou em relação à G25

| Ação | Onde | Original | G25 | Corrigida |
|---|---|---|---|---|
| O_Acenar | mão na bochecha | 68 mm | 60 mm | 82 mm |
| O_Acenar | mão e antebraço, pior ponto | 62 mm | 19 mm | 85 mm |
| Cair | mão na cabeça | 57 mm | 64 mm | 81 mm |
| O_Pensando | punho | 0 mm | 70 mm | 59 mm, em mais quadros |
| KQ_Levar_Golpe | pescoço | 34 mm | 39 mm | 57 mm |
| KQ_Dancar | braço no tronco | 86 mm | 57 mm | 83 mm |
| O_Acenar | base do pescoço | 0 mm | 0 mm | 19 mm |

A causa não é o giro. Os pivôs dos braços mudaram de lugar (28 a 61 mm), então a mesma orientação leva a mão a um ponto um pouco diferente: 2 a 3 cm em geral. O pior caso é a mão direita no O_Agachar, 14 cm, somando o limite. Corrigir isso é ajuste de pose, ou seja, passo 2.

O esticamento também subiu em KQ_Mexer (116 → 232), O_Pensando (615 → 893) e O_Mostrar (1737 → 1828). Os pesos atuais foram ajustados com os braços girados, e isso precisa ser reavaliado antes de mexer neles.

## Transições

Simulei 104 trocas entre ações, com 3 poses intermediárias cada, misturando osso a osso.

| | Original | G25 | Corrigida |
|---|---|---|---|
| Poses com braço ou mão mais de 15 mm dentro | 52 | 156 | 50 |
| Salto do braço entre Parado e Piscar | 12° | 54° | 12° |

Na G25, a mão direita saltava 54° ao entrar em Piscar, Lingua_Lancar, Boca_Abrir e nas ações de cauda. A corrigida troca igual ao original.

## Movimento intencional

A orientação de braço, antebraço e mão é igual à do original quadro a quadro, então nenhum gesto se perdeu. O comprimento do caminho das mãos muda até 16% por causa dos pivôs novos, menos na mão direita de O_Mostrar, que chega a 44% (corrigido na validação final; antes eu tinha escrito "até 18%").

| Verificado | Ações |
|---|---|
| Repouso | Parado, KQ_Parado, Pose_Apresentacao |
| Elevação | Acenar, O_Acenar, Comemorar, Cair |
| Cruzando à frente | O_Pensando, O_Duvida, KQ_Conversar, KQ_Trotar |
| Lateral | Apontar, O_Apontar, O_Mostrar, KQ_Dancar |
| Perto do tronco | Caminhar, Correr, KQ_Mexer, KQ_Levar_Golpe |

## Integridade

- 20 736 itens comparados com a G25: 928 curvas mudaram, todas de rotação dos 8 ossos. Nada fora disso.
- Pesos, ossos, malha, UV, materiais, Shape Keys, drivers, limites, cauda e os 15 vértices de `thigh.L`: idênticos.
- Tempos das chaves e duração das 43 ações: idênticos.
- G25, e1e6, V9-O original e as outras cópias: sem alteração.

## Encontrado e não mexido

1. **Limites de rotação.** Foram alargados na etapa 1 para as poses giradas. Para as poses certas, faltam 6,4° em `forearm.L` e 8,2° em `upper_arm.R`. Atinge O_Agachar (22 quadros), KQ_Conversar (54), KQ_Levantar (6), KQ_Trotar (4), KQ_Dancar (3) e O_Mostrar (1). Sem o limite, a simulação dá 0,0° em todos. Comparação em `5_limites_do_rig.jpg`.
2. **Repetição das curvas.** Em 14 ações que se repetem, a etapa 1 também tirou dos braços o modificador que repete o movimento além do último quadro. Dentro da ação nada muda; só aparece no Blender ao tocar além do fim.

## Arquivos

Vídeos (original, G25 e corrigida lado a lado, com as 29 ações): `video_1_repouso_andar_correr.mp4`, `video_2_gestos.mp4`, `video_3_acoes_KQ.mp4`.
Imagens: `1_repouso_e_tronco.jpg`, `2_elevacao_e_lateral.jpg`, `3_cruzando_a_frente.jpg`, `4_o_que_ainda_encosta.jpg`, `5_limites_do_rig.jpg`, `6_troca_de_acoes.jpg`.
Medidas: `chaves_antes_depois.json`, `poses_contra_original.json`, `interpenetracao.json`, `esticamento.json`, `transicoes.json`, `integridade.json`. Código em `src/giro_bracos/`.
