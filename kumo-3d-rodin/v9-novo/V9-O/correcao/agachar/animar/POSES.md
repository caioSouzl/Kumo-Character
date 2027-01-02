# Agachar: poses principais

**Atualização de 28/12:** o Caio enviou a revisão do Codex, que recomenda manter as sete poses, e elas foram [animadas numa cópia](ANIMACAO.md).

27/12. **Em avaliação:** o Caio pediu para aprovar as poses antes da animação. Nada foi animado, e nenhum `.blend` mudou. A cópia experimental será criada depois da aprovação, a partir do e1e10.

**A ação em uma frase:** ele olha para baixo, se acomoda agachado com as mãos nos joelhos, olha para a frente e levanta.

![As sete poses](1_poses.jpg)

## As poses

| Pose | O que acontece | Quadril desce | Tronco inclina | Cabeça avança |
|---|---|---|---|---|
| 1. Em pé | Igual ao `Parado` | 0 | 0° | 0 |
| 2. Prepara | Olha para baixo, os joelhos soltam | 3 cm | 0° | 2 cm |
| 3. Desce | O quadril vai para trás e as mãos buscam os joelhos | 15 cm | 12° | 9 cm |
| 4. Chega | Ponto mais baixo, a cabeça sente o peso | 27 cm | 13° | 10 cm |
| 5. Fica | Mãos apoiadas, olhar para a frente | 26 cm | 12° | 7 cm |
| 6. Empurra | A cabeça sobe primeiro, as mãos começam a soltar | 22 cm | 16° | 7 cm |
| 7. Sobe | Os braços se soltam, e ele volta para a pose 1 | 11 cm | 6° | 0 |

## O que mudou na pose agachada

![As mãos](2_maos.jpg)

- **Mãos:** antes, só as pontas dos dedos tocavam. Agora os dedos repousam: a esquerda por cima do joelho e a direita ao lado dele, sobre a coxa.
- **Pés:** antes, as pontas viravam para fora em relação ao Kumo em pé, e a sola teria de escorregar até 6 cm na animação. Agora não saem do lugar.
- **Altura:** o quadril ficou 1,3 cm mais alto na pose que fica (26,2 em vez de 27,5). Assim a perna direita quase não entra no tronco.

## Conferência

| Item | Resultado |
|---|---|
| Sola | Não sai do lugar em nenhuma pose |
| Peso | Dentro dos pés em todas, com 2,5 cm de folga ou mais |
| Joelhos agachados (poses 3 a 6), corte 70% | Esquerdo de 115 a 126%, direito de 81 a 84% |
| Braços e mãos no corpo | Até 24 mm (corte 40), onde a mão encosta na perna |
| Entre as pernas, perto da cauda | **De 51 a 53 mm nas poses 4, 5 e 6: não passa.** É o defeito que já existia no e1e10 |

## O que ainda incomoda

- **Palma:** não encosta inteira. O braço é curto, e o direito esbarra no tronco se a mão for mais para a frente.
- **Mão direita na pose 6:** já está quase solta.
- **Joelho esquerdo:** passa de 100%, ou seja, fica mais cheio do que em pé.

## Depois da aprovação

Animar numa cópia do e1e10, conferir **todos** os quadros das transições no Godot, também os ímpares, e apresentar o vídeo.

## Arquivos

- `poses.json` e `medidas/poses.json`.
- Scripts em `kumo-3d-rodin/v9-novo/src/agachar/animar/`: `maos.py` procura o apoio da mão e `folhas.py` monta as imagens. O `src/agachar/poses.py` ganhou `curva` (dobra dos dedos) e `cotovelos`; a pose antiga continua igual.
