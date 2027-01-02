# Joelho novo, passo 2: o peito do pé

26/12. **Aceito pelo Caio como base experimental** no mesmo dia; o agachamento continua em avaliação. É outra cópia experimental, feita a partir da do passo 1. O oficial (e1e8) não mudou, e nada foi incorporado.

Arquivo: `V9-O/correcao/experimental/kumo_v9_O_exp_e1e8_joelho_2_pe.blend`, md5 `0dded8bd6f58fdaf569669d8e955131d`.

A referência visual agora é o agachar **com o tronco mais ereto**.

## Resultado

- **O vinco entre a canela e o pé sumiu.** O peito do pé fica cheio e redondo, e o calcanhar mantém a forma.
- **O joelho não recuperou volume:** 47% e 44%, quase igual ao passo 1. Visto de lado, ele até aparece um pouco menos, porque a frente da perna virou uma descida contínua até o pé.
- **Nas animações, a pele estica bem menos,** e os movimentos ficaram mais suaves em todas as que dobram a perna.
- **O Kumo parado é o mesmo:** a maior diferença em `Parado` é de 0,02 mm.

![Pernas de perto](2_pernas_de_perto.jpg)

![Corpo inteiro](1_corpo_inteiro.jpg)

Vídeos: `agachar.mp4` (corpo inteiro), `pernas.mp4` (de perto) e `animacoes.mp4` (Caminhar, Correr e Pular, em metade da velocidade).

## O que mudou na cópia

- **Pesos de 167 vértices** entre 7,5 e 18 cm do chão. O peito do pé seguia a canela e agora segue o pé. O pé só ganha pele, nunca perde.
- **As 4 formas do passo 1** foram refeitas, e entraram **2 pequenas**, movidas pelo pé. Todas servem só para manter o Kumo em pé igual, e somem quando o joelho dobra.

Não mudaram: malha, ossos, curvas das 43 animações, pesos da cauda e os 15 vértices de `thigh.L`.

## Agachar com o tronco ereto

| | Oficial | Passo 1 | Passo 2 |
|---|---|---|---|
| Volume dos joelhos (E / D) | 35% / 31% | 47% / 45% | 47% / 44% |
| Pele que entra, no pior ponto | 95 mm | 58 mm | 58 mm |
| Canela esquerda na coxa | 81 mm | 57 mm | 50 mm |

## Nas animações

Todos os quadros das 43 animações. "Muito esticadas" são arestas que passam do dobro do tamanho. "Esmagadas" ficam com menos de 40%.

| | Oficial | Passo 1 | Passo 2 |
|---|---|---|---|
| Muito esticadas, fora das KQ | 3.576 | 3.220 | **1.558** |
| Esmagadas, fora das KQ | 2.804 | 1.805 | 1.710 |
| Muito esticadas, nas KQ | 14.591 | 14.805 | **4.290** |
| Esmagadas, nas KQ | 2.377 | 1.878 | **2.508** |

**O que piorou em relação ao passo 1:**

- O joelho esquerdo perde de 1 a 4 pontos de volume. Em O_Agachar, vai de 38 para 34% (no oficial, 29%).
- Em Correr, a pele entra 50 mm, contra 37 (no oficial, 62).
- Em O_Correr, ela entra 64 mm, igual ao passo 1 e mais do que no oficial (55).
- Em O_Agachar e O_Correr há um pouco mais de arestas esmagadas (905 → 947 e 114 → 133).
- Nas KQ, o tornozelo afina mais. O pior caso é KQ_Pousar: 49% no oficial, 35% no passo 1 e 19% agora.

![Outras animações](3_outras_animacoes.jpg)

## Por que não mexi na panturrilha

Também testei levar a parte de trás da canela com o pé. O agachar fica melhor: a canela direita entra 13 mm na coxa, em vez de 58, e as arestas muito esticadas caem para 1.138. Mas em KQ_Pousar o joelho direito cai de 37 para 6% de volume. Isso acontece porque, nas KQ, o joelho dobra para o lado errado. Fica guardado para quando essas ações forem refeitas.

## O que ainda não passa

1. **Volume dos joelhos:** 47% e 44%; o manual pede 70%.
2. **Pele que entra:** 58 mm atrás do joelho direito e 54 mm na virilha direita; o corte é 40.
3. **Canela esquerda:** na pose ereta, ela tomba 44° para o lado; o corte é 30°. Isso é da pose, não da pele.
4. **Mãos:** ficam perto dos joelhos, mas ainda não apoiadas neles.

O agachamento **não** está finalizado.

## Próximo passo

Autorizado em 26/12 e feito: `../passo3/JOELHO_REDONDO.md`. O plano era este:

**Passo 3: formas que devolvem volume ao joelho**, em outra cópia, ajustadas pela pose ereta. A ideia é que só apareçam quando o joelho dobra para o lado certo, para não mexer nas KQ. O mesmo recurso pode aliviar a parte de trás do joelho e a virilha.

Depois vem a pose: joelhos mais altos, canela esquerda mais reta e mãos apoiadas.

## Conferência

- Da cópia do passo 1 para esta, 5.641 itens foram comparados um a um: só mudou o que está na lista (`medidas/conferir.json`).
- Contra o oficial, 20.736 itens: só os grupos já autorizados (`medidas/integridade.json`).
- Godot 4.4.1: as 43 animações tocam igual ao Blender, com diferença de até 0,08 mm. Misturas entre animações e IK do jogo continuam sem teste.
- Trancos: nenhuma ação piora, e as que dobram a perna melhoram (`medidas/trancos.json`).

## Arquivos

Scripts em `kumo-3d-rodin/v9-novo/src/joelho/`, com o uso no topo de cada um.

| Script | Faz | Resultado |
|---|---|---|
| `peito_do_pe.py` | Calcula os pesos e as formas | `passo2.json` |
| `aplicar_passo2.py` | Grava a cópia | o `.blend` |
| `conferir.py` | Só mudou o autorizado? | `medidas/conferir.json` |
| `medir.py` | Oficial e cópia nas 43 animações | `medidas/animacoes.json` e `com_panturrilha.json` |
| `trancos.py`, `comparar_godot.py` | Trancos e Godot | `medidas/trancos.json` e `godot.json` |
| `malhas_video.py`, `montar_passo2.py` | Vídeos e imagens | nesta pasta |

As medidas da pose estão em `medidas/poses_deforma.json`. Os números do passo 1 estão em `../medidas/`.
