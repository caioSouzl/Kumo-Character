# Piloto de O_Acenar

24/12. Autorizado pelo Caio só para esta ação, numa cópia nova da variante corrigida. **Aguarda a avaliação dele.** O método não foi aplicado a nenhuma outra animação.

Cópia: `experimental/kumo_v9_O_exp_G25_giro_acenar.blend` (md5 `ee94259f8f93cb996a008bc9ee1b3e11`), feita a partir de `experimental/kumo_v9_O_exp_G25_giro_bracos.blend`, que continua igual.

## Resultado

O aceno voltou a mostrar a palma, como na G25, e a mão não entra mais na cabeça. O preço é a mão ficar 7 cm mais baixa.

| Critério | Medida | Original | G25 | Corrigida | Piloto |
|---|---|---|---|---|---|
| Gesto | Palma para quem olha (100% = de frente) | de lado | 58% | de lado | 49% |
| Gesto | Vaivém de lado / sobe e desce | 14 / 10 cm | 14 / 10 cm | 13 / 8 cm | 13 / 10 cm |
| Gesto | Altura média da mão | 124 cm | 125 cm | 124 cm | 118 cm |
| Silhueta | Mão legível de frente | 100% | 100% | 81% | 100% |
| Silhueta | Mão legível a 40°, lado esquerdo dele | 66% | 70% | 58% | 100% |
| Silhueta | Mão legível a 40°, lado direito dele | 0% | 0% | 0% | 40% |
| Distância | Tempo com a mão ou o antebraço dentro da cabeça | 60% | 53% | 100% | 0% |
| Distância | Pior entrada | 7 cm | 6 cm | 8 cm | nenhuma |
| Transições | Pior entrada na cabeça, em 8 trocas | 2,1 cm | 1,7 cm | 5,2 cm | nenhuma |
| Transições | Maior tranco da mão (1/60 s) | 6,5 cm | 6,9 cm | 6,4 cm | 5,7 cm |

"Legível" = mais da metade da mão fora do contorno do corpo. "Dentro" = mais de 5 mm. São cortes meus, não regras aprovadas.

## Contato, ocultação e interpenetração

- **Contato intencional:** nenhum. Acenar é um gesto no ar, então qualquer toque nesta ação é defeito.
- **Ocultação visual:** a 40° pelo lado direito, a mão passa na frente do rosto em 60% do tempo, sem encostar e sem cobrir o olho. De perfil, também passa na frente do rosto. É o ângulo, não um defeito.
- **Interpenetração:** nenhuma no piloto. A menor folga até a cabeça é de 0,9 cm.

## O que mudou

Só os valores das chaves de rotação de `upper_arm.R`, `forearm.R` e `hand.R` em O_Acenar: 12 curvas, 147 chaves.

| Osso | Mudança em relação à corrigida |
|---|---|
| `upper_arm.R` | 9° |
| `forearm.R` | 45°, a maior parte girando em torno do próprio antebraço (é o que vira a palma) |
| `hand.R` | 28° |

- É o mesmo giro em todas as chaves de cada osso. Por isso os tempos, o ritmo do aceno e o fechamento do ciclo continuam iguais.
- O giro que na G25 estava em todas as animações agora existe só dentro desta ação. No Parado, a mão volta relaxada.
- O braço esquerdo não precisou mudar.

## Conferido

- 20.736 itens comparados com a corrigida: nada mudou fora dessas 12 curvas (`medidas/integridade.json`). Malha, pesos, ossos, pivôs, limites e Shape Keys iguais.
- No `.glb`, 42 das 43 animações são idênticas (`medidas/glb_o_que_muda.json`).
- Blender e Godot iguais nos 49 quadros (diferença de 0,001 mm).
- A pele do braço estica menos: 3,5 arestas acima do dobro por quadro, contra 8,9 na corrigida e 23,9 na G25.
- Nenhum limite de rotação do rig corta a pose.

## O que continua em aberto

1. **Mão mais baixa.** Subir mais encosta na cabeça ou leva o braço para trás: o braço do Kumo é curto e a cabeça é larga. Em duas poses mais altas (2 e 4 cm), o antebraço encostou na cabeça e a pele do ombro esticou mais.
2. **Tranco.** Parecido nas quatro versões. A mistura do Godot começa e termina de repente. O piloto não resolve isso e não prova nada sobre outras curvas de mistura.
3. **A ação já começa com a mão no alto.** Não há preparação antes do aceno; não mexi porque os tempos deveriam ficar iguais.
4. **O gesto é leitura minha.** Os números dizem que a palma aparece, não que o aceno é simpático.

## Arquivos

- `0_resumo.jpg`, `1_gesto.jpg`, `2_silhueta.jpg`, `3_contato_ocultacao_interpenetracao.jpg`, `4_transicoes.jpg`
- `video_1_aceno_tres_angulos.mp4`: G25, corrigida e piloto, de frente e a 40° dos dois lados
- `video_2_entrada_e_saida.mp4`: trocas com Parado e O_Andar, em velocidade normal e 4 vezes mais lento
- Ferramentas: `src/piloto_acenar/`. Ordem: `procurar.py` (procura a pose), `aplicar.py` (grava na cópia), `gravar_piloto.gd` e `godot_npz.py` (Godot), `medir_piloto.py` e `resumo.py` (medidas), `folhas_piloto.py` e `video_piloto.gd` (imagens e vídeos).
