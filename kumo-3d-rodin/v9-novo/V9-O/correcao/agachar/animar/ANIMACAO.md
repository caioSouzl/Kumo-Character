# Agachar: animação experimental

28/12. **Aprovada pelo Caio em 28/12** e salva no oficial como e1e11 ([registro](incorporacao/REGISTRO_E1E11.md)). A cópia do vídeo, `experimental/kumo_v9_O_exp_e1e10_agachar.blend` (md5 `227e64d64007f1b7341c12524e50d42b`), é idêntica a ele.

**Vídeo:** [agachar.mp4](agachar.mp4), de frente, três quartos e perfil, em velocidade normal e depois 4 vezes mais devagar.

![Quadros](3_quadros.jpg)

## O movimento

A ação nova se chama `O_Agachar_2` e dura 2,5 segundos (quadros 0 a 60). A `O_Agachar` antiga continua lá, igual.

| Quadros | O que acontece |
|---|---|
| 0 a 6 | Olha para baixo e solta os joelhos |
| 6 a 18 | Desce, com uma piscada; o quadril puxa, e o tronco e a cabeça vêm depois |
| 16 a 18 | As mãos encostam nas pernas |
| 18 a 36 | Acomoda, levanta o olhar e respira |
| 36 a 44 | Começa a subir com as mãos ainda apoiadas |
| 45 a 60 | As mãos soltam (os dedos por último), os braços abrem e ele volta à pose em pé |

## Os cuidados pedidos

| Cuidado | Resultado |
|---|---|
| Pés plantados | A sola anda no máximo 0,03 mm |
| Mãos soltando aos poucos | A área encostada cai do quadro 36 ao 44: esquerda de 23 para 10 cm², direita de 16 para 7. No 45, nenhuma encosta |
| Mão direita mais tempo apoiada na subida | Na pose 6 encostava 1,7 cm². Na animação, 6,6 no mesmo ponto |
| Busca das mãos (`maos.py`) | Corrigida, veja abaixo |

## Conferência, nos 61 quadros

| Item | Resultado |
|---|---|
| Peso | Sempre dentro dos pés, com 2,1 cm de folga ou mais |
| Tronco | Inclina no máximo 16° |
| Joelhos, corte 70% | Nunca abaixo de 78% |
| Mãos e braços no corpo, corte 40 mm | Até 11 mm |
| Punhos | Dentro do limite da junta |
| Olhos e piscada | Olhos 2 quadros antes da cabeça; piscada 2 / 1 / 3 |
| Entre as pernas, perto da cauda, corte 40 mm | **Até 54 mm, em 34 dos 61 quadros: não passa.** É o defeito que já existia no e1e10 |
| Começo e fim | Iguais entre si e ao primeiro quadro do `Parado` |
| Godot e Blender | Diferença de até 0,04 mm |
| Trocas com as 43 animações, no Godot | Na virilha direita, 2 de 3.870 quadros passam de 40 mm; o pior tem 47 (`agachado → KQ_Pousar`) |
| O resto do modelo | 20.736 itens comparados com o e1e10, nenhum mudou |

## A correção do `maos.py`

O Codex estava certo: a busca ignorava mão mais de 60 mm e braço mais de 90 mm dentro do corpo. O corte existia porque a conta antiga errava perto da axila, onde a malha usada fica aberta.

- **Agora:** o buraco é fechado, e três raios dizem se o ponto está dentro, em qualquer profundidade (`dentro.py`).
- **Outro erro achado:** a busca não usava o limite certo do punho direito. Nas poses 5 e 6, ele pedia até 12° a mais. O esqueleto já cortava isso, então as fotos não mudam; na animação, o giro já é gravado dentro do limite.
- **As poses aprovadas pela régua nova:** nas poses 4, 5 e 6, a mão entra até 4 mm e o braço até 5. Não havia penetração funda escondida.

## A pálpebra escura do primeiro vídeo

O Caio notou que a pálpebra estava mais escura do que na Central. Era erro das minhas fotos, não do Kumo, e a explicação que dei antes ("é sombra") estava errada.

![Antes e corrigido](4_palpebra.jpg)

- **Causa:** o modelo guarda a direção da luz da pálpebra pronta para o jogo. O Blender refaz essa conta ao fotografar e cria manchas pretas. Isso já estava no `v9-novo/LEIAME.md`, e o `quadros.py` não levava em conta.
- **Correção:** só no `quadros.py`. O vídeo e a folha foram refeitos; nenhum modelo mudou.
- **A cor:** a tinta é o mesmo verde (51, 129, 66) no v9 original, no e1e10 e na cópia. No arquivo da Central e no exportado para o jogo, a diferença é de até 1 em 255.
- **No jogo:** nos dois arquivos exportados, nenhum canto da pálpebra fechada fica virado contra a luz.
- **Por que a Central parece mais lisa:** ela mostra a tinta pura, sem luz. No vídeo há luz, então o tom varia um pouco, como no resto da pele.

## O que ainda incomoda

- **Palma:** continua sem encostar inteira, como nas poses.
- **Alarme falso:** o conferidor antigo acusa a mão 30 mm dentro do tronco no quadro 46. As outras duas réguas dão zero ali, e as fotos de perto também.

## Arquivos

- Números em `medidas/`: `animacao.json`, `deformacao.json`, `transicoes.json`, `integridade.json`, `palpebra.json`, `conferidor.json` e `maos_das_poses.json`.
- Scripts em `kumo-3d-rodin/v9-novo/src/agachar/animar/`: `animar.py` grava a cópia, `quadros.py` fotografa, `medir_animacao.py` mede, `conferir_palpebra.py` compara a cor da pálpebra e `video.py` monta o vídeo.
- `src/virilha/misturas.gd` e `misturas.py` passaram a aceitar o nome da ação do agachar.
