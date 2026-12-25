# Avaliação visual: G25 × corrigida

24/12. Pedida pelo Caio antes de qualquer correção. Só leitura: nenhum modelo, rig, peso, pose ou animação foi alterado.

**G25** é a candidata preferida. **Corrigida** é a variante experimental do passo 1 (`experimental/kumo_v9_O_exp_G25_giro_bracos`). O original (V9-O) entra só como referência.

## Resultado

Nenhuma das duas atende os quatro critérios.

| Critério | G25 melhor | Corrigida melhor | Iguais | Nenhuma atende |
|---|---|---|---|---|
| Intenção do gesto (leitura minha) | 3 | 10 | 16 | 3 |
| Silhueta | 8 | 3 | 18 | 7 |
| Distância entre os membros | 2 | 20 | 7 | 16 |
| Transições | 2 | 24 | 3 | 8 |

São 29 ações. As 14 que só mexem rosto e cauda não movem os braços. "Nenhuma atende" é uma contagem à parte, que se sobrepõe às outras três. Ação por ação: `0_placar.jpg`.

- **A corrigida ganha no corpo todo:** repouso, ciclos, distância e trocas.
- **A G25 ganha perto da cabeça:** aceno, comemoração, queda e a silhueta de O_Pensando.

## Os quatro critérios

**1. Intenção do gesto** (`1_gesto_G25_melhor.jpg`, `2_gesto_corrigida_melhor.jpg`)

- A mão direita da G25 fica torcida 45° em todos os quadros. No aceno isso ajuda, porque a palma vira para quem olha. No repouso e nos ciclos atrapalha: ela não combina com a esquerda.
- A corrigida repete o giro do original (0°, até 8° em alguns quadros). Volta a mão relaxada e volta também o aceno de perfil.
- Apontar, O_Apontar e KQ_Conversar não comunicam em nenhuma versão, nem no original.

**2. Silhueta** (`3_silhueta_de_frente.jpg`, `4_silhueta_em_quatro_angulos.jpg`)

| Mão que se lê de frente (% dos quadros) | Original | G25 | Corrigida |
|---|---|---|---|
| O_Pensando, direita | 100 | 100 | **26** |
| O_Acenar, direita | 100 | 100 | **80** |
| Cair, esquerda | 100 | 100 | **72** |
| Comemorar, esquerda | 100 | 100 | **81** |
| KQ_Sentado, esquerda | 100 | **46** | 100 |

A 45°, uma das mãos some em 75 a 88% dos quadros, nas três versões.

**3. Distância entre os membros** (`5_distancia_entre_membros.jpg`)

| Quadros (de 1546) | Original | G25 | Corrigida |
|---|---|---|---|
| Braço esquerdo dentro do tronco | 314 | **573** | 308 |
| Braço direito dentro do tronco | 329 | 267 | 304 |
| Braço direito afastado sem motivo do tronco | 0 | **309** | 14 |
| Mão direita dentro da cabeça | 67 | 71 | **94** |
| Mão esquerda dentro da cabeça | 18 | 19 | 23 |

Na G25 os braços ficam assimétricos: o esquerdo entra e o direito se solta. A corrigida devolve o espaço dos dois, mas entra mais na cabeça.

**4. Transições** (`6_transicoes.jpg`)

- **Um dentro do outro:** 336 de 832 momentos na G25, 132 na corrigida. Exceção: KQ_Andar > Parado vai de 0 a 60 mm na corrigida.
- **Mudança brusca:** de Parado para Piscar ou outra ação só de rosto ou cauda, a mão direita da G25 gira 51° sozinha. Na corrigida, 11°.
- **Tranco:** praticamente igual nas três. A troca do Godot anda em velocidade constante, então a mão arranca e para de uma vez. Não vem do modelo.
- **Postura:** cabeça e tronco se movem igual nas três. A cabeça desce no máximo 21 mm numa troca.

## O que atacar primeiro (proposta, nada começou)

| Ordem | Problema | Onde mexeria | Por quê |
|---|---|---|---|
| 1 | Mãos perto da cabeça em O_Acenar, O_Pensando, Cair e Comemorar | Pose dos braços nessas 4 ações, numa cópia da corrigida | É onde a corrigida mais perde para a G25 |
| 2 | Tranco nas trocas | Só no Godot: curva ou tempo da troca | Não toca no modelo e vale para qualquer versão. Ainda não testado |
| 3 | Gestos que não comunicam: Apontar, O_Apontar, KQ_Conversar | Pose nova | Já vem do original |
| 4 | Família KQ_ | Refazer ou descartar | 10 das 12 já reprovam em distância no original |

Partir da corrigida é uma sugestão: os defeitos da G25 (mão torcida, braço esquerdo no tronco) aparecem em quase todas as ações e a corrigida já os resolve na origem. A G25 continua a preferida até o Caio decidir.

## Limites desta avaliação

- O gesto é a minha leitura das fotos e das tiras, não uma medida. A palavra final é do Caio.
- Os cortes são propostas minhas:
  - **Silhueta:** a mão "se lê" com mais da metade fora do contorno. Uma versão ganha com 15 pontos a mais de frente ou 5 na média dos quatro ângulos.
  - **Distância:** "dentro" é mais de 15 mm. "Afastado" é mais de 25 mm além do original, quando o original estava a menos de 60 mm. Uma versão ganha com 5 pontos de diferença.
  - **Transições:** mesma regra de 5 pontos, na entrada e na saída por Parado. Parado foi julgado pelas trocas com ações de rosto e cauda.
  - **Nenhuma atende:** mão do gesto lida de frente em menos de 50% dos quadros, ou mais de 25% dos quadros com problema de distância ou de troca.
- Só um tempo de troca (0,25 s) e quatro ângulos de câmera.
- Alguns gestos menores (O_Agachar com o braço 8 cm afastado, por exemplo) são números que pedem o olho do Caio.

## Vídeos

- `video_1_gestos_e_silhueta.mp4`: O_Acenar, O_Pensando, Comemorar, O_Mostrar, O_Apontar, de frente.
- `video_2_ciclos_e_trocas.mp4`: Piscar, Caminhar, Correr, O_Agachar, KQ_Andar, KQ_Conversar, KQ_Sentar, a 25°.

Em cima a cor, embaixo a silhueta. Números em `medidas/`. Ferramentas em `src/avaliacao_visual/`.
