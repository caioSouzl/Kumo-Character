# Comemorar: animação experimental

28/12. **Em avaliação:** o Caio aprovou as seis poses e autorizou animar numa cópia. Ele ainda não viu o vídeo. A animação existe só em `experimental/kumo_v9_O_exp_e1e11_comemorar.blend` (md5 `eb5b0c900e130f83f46c57c46c667423`). O oficial e o estúdio não mudaram.

- **Vídeo:** [comemorar.mp4](comemorar.mp4), de frente, três quartos e perfil, em velocidade normal e depois 4 vezes mais devagar.
- **Comparação:** [hoje_e_novo.mp4](hoje_e_novo.mp4), o de hoje ao lado do novo.

![Quadros](3_quadros.jpg)

## O movimento

A ação nova se chama `Comemorar_2` e dura 2,5 segundos (quadros 0 a 60). A de hoje dura 1,5 e continua lá, igual.

| Quadros | O que acontece |
|---|---|
| 0 a 9 | Encolhe e fecha as mãos |
| 9 a 13 | Empurra o chão, e os calcanhares sobem |
| 14 a 25 | No ar, com o punho direito no alto |
| 26 a 29 | Cai, os joelhos amortecem e os braços abrem |
| 31 a 50 | Olhos fechados, o punho vibra duas vezes |
| 50 a 60 | Abre os olhos, relaxa e volta à pose em pé |

## Conferência, em todos os quadros

| Item | Novo | Hoje |
|---|---|---|
| Mão ou braço dentro do corpo | 0 | até 67 mm |
| Pele entrando em outra parte ou nela mesma (corte 40) | até 26 mm | até 86 mm |
| Menor volume nas juntas (corte 70%) | 76% (joelho direito) | 78% (joelho direito) |
| Gravidade no ar | 70% da real, igual do começo ao fim | 49% na queda (manual) |

| Item | Resultado do novo |
|---|---|
| Altura do pulo | O quadril sobe 24 cm |
| Pés | Parados do quadro 0 ao 10 e do 27 ao 60. Na saída e na chegada, giram pela ponta, que anda até 6 mm |
| Chão | O pé nunca entra nele |
| Peso | Dentro dos pés em todos os quadros no chão, com 1,1 cm de folga ou mais |
| Punhos | Dentro do limite da junta |
| Olhos | 2 quadros antes da cabeça |
| Começo e fim | Iguais entre si |
| Godot e Blender | Diferença de até 0,02 mm |
| Trocas com as outras 44 animações, no Godot | Na virilha direita, até 28 mm (corte 40) em 3.960 quadros |
| O resto do modelo | 21.745 itens comparados com o e1e11, nenhum mudou |

## O que ainda incomoda

- **Punho:** a mão não fecha inteira.
- **Três quartos pela direita:** no alto do pulo, o punho fica na frente da cabeça.
- **Perna direita na saída:** o joelho abre 28° em um quadro. É o empurrão, mas é o ponto mais brusco.

## Alertas do conferidor antigo

- **"Pé escorrega", 12 mm:** é o giro pela ponta do pé, na saída e na chegada.
- **"Braço acima de 120°":** são 122,5°. A cabeça tomba e abre espaço; o braço não encosta.
- **"Piscada diferente":** ele fica de olhos fechados de propósito.

## Importar no Godot

Vale a regra do guia `09-BLENDER-E-GODOT.md`: 24 quadros por segundo e otimizador de animação desligado. No meu primeiro teste esqueci as duas coisas, e a pele saiu do lugar em até 29 mm.

## Arquivos

- Números em `medidas/`: `animacao.json`, `salto.json`, `deformacao.json`, `transicoes.json`, `integridade.json`, `conferidor.json`, e os do de hoje em `hoje_animacao.json` e `hoje_deformacao.json`. No `transicoes.json`, "43 ações" são as outras 44, e "agachar" é o `Comemorar_2`: são os nomes do script antigo.
- Scripts novos em `kumo-3d-rodin/v9-novo/src/comemorar/`: `animar.py` grava a cópia, `medir_salto.py` mede o salto e `comparar_video.py` monta a comparação.
- O `quadros.py` e o `video.py` do agachar ganharam opções de enquadramento e legenda.
