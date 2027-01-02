# Braço esquerdo com o mesmo gesto do direito

29/12. **Aprovado:** entrou no oficial como e1e12 ([registro](incorporacao/REGISTRO_E1E12.md)). O texto abaixo é o do teste. Tudo está na cópia `experimental/kumo_v9_O_exp_e1e11_mao_tres_braco.blend` (md5 `ce9a97271215d00563063fc59b770e76`), feita da cópia da mão de 3 dedos. O oficial e o estúdio não mudaram.

O Caio circulou numa foto o braço que aparece à direita da tela (o esquerdo do Kumo): "uma deformidade que não acompanha o gesto natural". A foto é do `Comemorar`.

## A causa

O defeito é do movimento, não da pele nem dos ossos. No `Comemorar` e no `Cair`, os dois braços deveriam fazer o mesmo gesto, mas o cotovelo esquerdo dobrava muito mais. Já era assim em `kumo_v9_O.blend`.

| Cotovelo, dobra | Esquerdo antes | Esquerdo depois | Direito |
|---|---|---|---|
| Comemorar | 25 a 57° | 4 a 20° | 4 a 20° |
| Cair | 19 a 64° | 4 a 23° | 4 a 23° |

## O que foi feito

- O braço esquerdo passou a copiar o gesto do direito, espelhado e visto do peito, do ombro aos dedos.
- Quando o braço sobe acima da horizontal, ele abre até 24° para o lado. Sem isso, a mão entrava na cabeça.

![Antes e depois](1_braco.jpg)

O vídeo `braco.mp4` mostra as duas animações, antes e depois, em velocidade normal e lenta.

## O que foi conferido

- **Só esse braço mudou:** 52.855 itens comparados. Mudaram 96 curvas, todas do braço e da mão esquerdos nessas duas animações.
- **Mão e antebraço no corpo:** no Comemorar, entravam até 65 mm em 16 quadros; no Cair, até 59 mm em 11. Agora não entram em nenhum.
- **Godot 4.4.1:** as 44 animações batem com o Blender em até 0,08 mm.

## O que ainda incomoda

- **Altura das mãos:** com os braços no alto, a mão esquerda fica um pouco mais aberta e mais baixa que a direita.
- **Outras animações:** não mexi. No `Pular`, o braço esquerdo fica um pouco mais baixo que o direito, mas os cotovelos dobram igual.
- **Trocas entre animações:** a entrada e a saída do Comemorar e do Cair não foram medidas com o braço novo.

## Arquivos

- Números em `medidas/`: `aplicar.json`, `conferencia.json`, `corpo.json` e `godot.json`. Em `aplicar.json`, o "punho" é o ângulo do osso; os ossos das duas mãos não são iguais em repouso, então 36° e 13° dão a mesma forma.
- Scripts em `kumo-3d-rodin/v9-novo/src/braco_espelho/`: `espelho.py` (contas), `aplicar.py` (grava a cópia), `medir.py` e `folhas.py`.
