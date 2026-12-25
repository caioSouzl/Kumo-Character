# Módulo 09 · Validação entre Blender e Godot

**Proposta.** A animação aprovada no Blender precisa ser a mesma no jogo. Detalhes técnicos em [`LEIAME_corretiva_cabeca.md`](../kumo-3d-rodin/v9-novo/V9-O/correcao/godot/LEIAME_corretiva_cabeca.md).

## O que já está provado

Testado no Godot 4.4.1 com uma cópia do e1e5:

| Item | Resultado |
|---|---|
| 43 animações, valores da corretiva da cabeça | Iguais ao Blender (erro até 0,0001) |
| Malha inteira em 203 poses | Diferença de até 0,06 mm |
| Misturas, trocas suaves e LookAt (1.024 amostras) | Sem saltos nem tremor causados pela corretiva |

**A G25 e a cópia com os braços corrigidos também foram testadas** (24/12, [validação final](../kumo-3d-rodin/v9-novo/V9-O/correcao/giro_bracos/validacao_final/VALIDACAO_FINAL.md)):

| Medida observada | Resultado |
|---|---|
| 43 animações, 1.546 quadros | Até 0,08 mm |
| Entre dois quadros | Típico 1,3 mm; pernas até 43° em KQ_Trotar |
| Trocas de 0,25 s | Braços até 60 mm; pernas até 206 mm |
| Piscar, boca e cauda tocadas sozinhas | Levam os braços ao repouso: tocar por cima da ação principal |
| Repetição | Não vem no arquivo: marcar no jogo |

## Regras que já valem

1. Importar a 24 fps, com o otimizador de animação **desligado**. Ligado, ele apaga chaves.
2. Calcular a corretiva da cabeça com `corretiva_cabeca.gd`, em tempo real. O valor gravado erra em misturas.
3. LookAt com limite de ângulo. Sem ele, a cabeça chegou a 89°.
4. No Godot 4.4, pôr o `LookAtModifier3D` no esqueleto antes de escolher o osso.
5. Só ossos e Shape Keys. Constraints e drivers não viajam: precisam ser assados ou refeitos em código.

## Caminho proposto para cada animação

| Etapa | Passa se |
|---|---|
| 1. Aprovada no Blender | O Caio viu o vídeo |
| 2. Exportada | Mesmos ossos, pesos, quadros e Shape Keys do arquivo |
| 3. Importada | 24 fps, sem otimizador, mesma duração |
| 4. Comparada | Malha com diferença de até 1 mm (proposta) |
| 5. Trocas | Sem salto ao entrar e sair, nas trocas que o jogo usa |
| 6. Vista no jogo | Vídeo lado a lado, na câmera do jogo, aprovado pelo Caio |

## Uma decisão antes de tudo

O projeto do jogo, nesta branch, ainda usa um Kumo provisório desenhado por código, e o documento de design fala em trocá-lo por **sprites**. Então:

- **Kumo em 3D no jogo:** vale o caminho acima.
- **Kumo em sprites:** a corretiva e o LookAt deixam de importar. O que se valida é a imagem: tamanho, quadros por segundo, contorno e emenda do loop.

## O que falta medir

- Repetir a comparação dentro do jogo, quando ele usar o Kumo em 3D.
- Desempenho no aparelho em que o jogo vai rodar.
- As trocas entre ações, listadas no [módulo 08](08-MECANICA-DE-ANIMACAO.md).
