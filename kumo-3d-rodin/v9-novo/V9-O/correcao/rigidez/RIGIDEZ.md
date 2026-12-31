# Por que o Kumo parece não ter osso por dentro

Pedido do Caio em 31/12: "é como se ele não tivesse rigidez no corpo, como se ele torcesse e continuasse torcendo sem parar".

**Situação: em avaliação.** É só análise. Nenhum modelo, osso, peso ou animação mudou. Foram medidas as 29 animações de corpo do e1e14, quadro a quadro.

## Resposta curta

O tronco quase não torce. **Quem torce são os braços**, e o motivo principal é um erro do Claude no programa que criou as animações `O_`.

![Braço torcendo](braco_torcendo.jpg)

No terceiro painel, o braço de apoio do `O_Mostrar` é o direito.

No `O_Apontar`, o braço que nem está apontando roda para um lado (−16° a −85°), inverte e roda para o outro (até +73°).

## As causas

### A. O braço torce à toa (certeza alta)

Em quatro gestos, o ombro percorre muito mais giro do que precisa para ir de uma pose parada à outra:

| Animação | Braço | Percorre | Precisava |
|---|---|---|---|
| `O_Pensando` | esquerdo | 189° | 14° |
| `O_Duvida` | esquerdo | 279° | 66° |
| `O_Apontar` | esquerdo | 256° | 89° |
| `O_Mostrar` | esquerdo | 150° | 31° |

**De onde vem:** `src/animacoes_v9o.py`, função `braco_alvo`. Com o braço quase esticado, a conta do cotovelo fica instável. O comentário do código diz que ali "o giro entra aos poucos", mas o freio está fixo em `wb = 1.0`, ou seja, desligado. Sobra só um limite de 15° por quadro. Ele transforma o pulo em uma torção longa e de velocidade constante.

### B. O giro fica preso no ombro (certeza média)

Em `Apontar`, `O_Agachar`, `O_Apontar` e `O_Duvida`, de 31° a 60° de giro acontecem entre duas fatias vizinhas do ombro, em vez de se espalhar pelo braço. A pele ali encolhe até 58% da seção original. O Kumo não tem osso de torção no braço.

Cuidado: `Cair` e `Comemorar` também encolhem (57% e 61%) com pouco giro. Erguer o braço já estrangula o ombro sozinho.

### C. Só o braço se mexe (interpretação do Claude)

Em `Apontar`, `O_Apontar`, `O_Duvida`, `O_Mostrar`, `O_Pensando` e `KQ_Mexer`, a mão anda de 33 a 63 cm e o quadril anda de 0,5 a 1,6 cm. Falta o corpo passar o peso e sustentar o gesto. É isso que daria a sensação de haver algo dentro.

### D. O tronco torce demais (um caso)

Só no `KQ_Trotar`: a cintura varia 48°. Nas outras, no máximo 15°.

## O que foi descartado

- **O estúdio acumular giro.** As animações que repetem voltam à mesma pose depois de 20 voltas, e o estúdio bate com o Blender (`medidas/estudio.json`).
- **O tronco murchar ao torcer.** A seção dele não cai abaixo de 87%.

## O que a pesquisa diz

- A parte da coluna presa às costelas é quase rígida; ela dobra na base da coluna e na base das costelas. O sistema de personagens da Unity divide o giro do membro entre o osso de cima e o de baixo, 50% por padrão, para a pele não estragar ([Unity](https://unity.com/blog/engine-platform/mecanim-humanoids)).
- No dia a dia, o antebraço humano usa cerca de 50° de giro para cada lado ([JBJS](https://orthobuzz.jbjs.org/2016/10/26/jbjs-classics-biomechanics-of-the-normal-elbow/)). É uma ideia de ordem de grandeza: não mede o ombro nem um camaleão.
- Movimento "flutuante" aparece quando o centro do corpo não se compromete com o apoio e quando as pausas escorregam ([Cursa](https://cursa.app/en/page/beginner-mistakes-in-3d-timing-and-motion-diagnosis-and-corrections)).
- O gesto passa pelas juntas em ordem: ombro, cotovelo, pulso e dedos ([Brian Lemay](https://brianlemay.com/Pages/animationschool/animation/1stsemesteranimation/successivebreaking.html)).
- Osso de torção é a saída comum para a pele que murcha, mas não há acordo: no mesmo fórum, outra pessoa diz que a pintura de peso resolve ([Unreal](https://forums.unrealengine.com/t/wrist-twist-collapse-in-editor/430689)).

## As 29 animações

"–" na ida e volta: a ação repete ou não tem pausas, e a conta não vale. As `KQ_` também ficaram fora dessa conta, porque já estão marcadas para refazer.

| Animação | Giro do ombro E / D (graus) | Ida e volta à toa E / D | Ombro mais estrangulado E / D | Cintura torce | Quadril anda / mão anda (mm) | O que aparece |
|---|---|---|---|---|---|---|
| `Acenar` | 0 / 0 | – | 0,98 / 0,76 | 0 | 0 / 30 | – |
| `Apontar` | 13 / 72 | 0 / 11 | 0,98 / 0,67 | 12 | 15 / 333 | B: giro preso no ombro; C: só o braço se mexe |
| `Cair` | 7 / 16 | – | 0,57 / 0,62 | 0 | 0 / 155 | – |
| `Caminhar` | 20 / 10 | – | 0,95 / 0,94 | 6 | 30 / 235 | – |
| `Comemorar` | 21 / 43 | – | 0,61 / 0,62 | 2 | 220 / 798 | – |
| `Correr` | 42 / 21 | – | 0,89 / 0,92 | 8 | 53 / 398 | – |
| `KQ_Andar` | 4 / 1 | – | 0,96 / 0,88 | 7 | 41 / 185 | – |
| `KQ_Conversar` | 2 / 1 | – | 0,90 / 0,85 | 0 | 3 / 157 | – |
| `KQ_Dancar` | 9 / 0 | – | 0,97 / 0,91 | 15 | 31 / 170 | – |
| `KQ_Levantar` | 3 / 4 | – | 0,95 / 0,77 | 3 | 182 / 463 | – |
| `KQ_Levar_Golpe` | 1 / 1 | – | 0,98 / 0,94 | 0 | 5 / 83 | – |
| `KQ_Mexer` | 18 / 2 | – | 0,71 / 0,95 | 0 | 5 / 381 | C: só o braço se mexe |
| `KQ_No_Ar` | 2 / 1 | – | 0,90 / 0,86 | 1 | 4 / 46 | – |
| `KQ_Parado` | 2 / 2 | – | 0,98 / 0,95 | 0 | 5 / 32 | – |
| `KQ_Pousar` | 11 / 7 | – | 0,82 / 0,77 | 3 | 262 / 357 | – |
| `KQ_Sentado` | 0 / 0 | – | 0,98 / 0,92 | 0 | 0 / 32 | – |
| `KQ_Sentar` | 2 / 1 | – | 0,96 / 0,89 | 4 | 183 / 347 | – |
| `KQ_Trotar` | 22 / 18 | – | 0,97 / 0,93 | 48 | 146 / 315 | D: tronco torce |
| `O_Acenar` | 0 / 16 | – | 0,69 / 0,79 | 0 | 0 / 70 | – |
| `O_Agachar` | 91 / 94 | 14 / 29 | 0,77 / 0,58 | 2 | 201 / 343 | B: giro preso no ombro |
| `O_Agachar_2` | 7 / 7 | 0 / 0 | 0,93 / 0,93 | 2 | 303 / 322 | – |
| `O_Andar` | 6 / 16 | – | 0,97 / 0,94 | 11 | 28 / 121 | – |
| `O_Apontar` | 158 / 46 | 167 / 50 | 0,63 / 0,74 | 10 | 16 / 484 | A: torce à toa; B: giro preso no ombro; C: só o braço se mexe |
| `O_Correr` | 8 / 31 | – | 0,94 / 0,91 | 10 | 37 / 244 | – |
| `O_Duvida` | 88 / 122 | 214 / 94 | 0,63 / 0,82 | 5 | 14 / 377 | A: torce à toa; B: giro preso no ombro; C: só o braço se mexe |
| `O_Mostrar` | 73 / 128 | 119 / 97 | 0,75 / 0,80 | 8 | 14 / 448 | A: torce à toa; C: só o braço se mexe |
| `O_Pensando` | 83 / 32 | 175 / 71 | 0,76 / 0,84 | 4 | 9 / 626 | A: torce à toa; C: só o braço se mexe |
| `Parado` | 1 / 2 | – | 0,98 / 0,95 | 0 | 10 / 25 | – |
| `Pular` | 74 / 34 | – | 0,68 / 0,79 | 1 | 400 / 832 | – |

## O que propomos (nada começa sem o "sim" do Caio)

1. **Tirar a torção à toa** nos quatro gestos, numa cópia. As poses paradas ficam iguais; só muda o caminho entre elas.
2. **Depois, fazer o corpo participar:** quadril e peito começam o gesto e o braço vem atrás.
3. **Por último, o osso de torção no braço**, se o ombro ainda estrangular. Muda o esqueleto e os pesos, então é o mais arriscado.

## Limites desta análise

- O número do giro depende de como ele é separado da subida do braço. Por isso as faixas coloridas da imagem servem de contraprova.
- "Precisava" é o menor giro entre as poses paradas. Um gesto real pode usar um pouco mais.
- Os cortes da tabela (45°, 30°, 30 cm com 2 cm, 25°) foram escolhidos pelo Claude.
- As causas B e C não foram testadas com uma correção.

## Perguntas para o Codex

1. **Causa A:** a leitura de `braco_alvo` está certa? Há outra origem para a ida e volta?
2. **Contas:** `torce`, `encaixe` e "necessário" medem o que o nome diz? O lado e o sinal estão certos?
3. **Causa C:** você concorda que falta o corpo participar, ou há explicação melhor para "não ter nada dentro"?
4. **Ordem:** começaria pela torção à toa, como propomos? O que faria diferente?
5. **Pesquisa:** falta alguma técnica de animação ou de esqueleto para dar sensação de estrutura?

Medidas em `medidas/`, scripts em `src/rigidez/`.

## Depois da revisão do Codex (31/12)

- **Conta corrigida:** o giro "necessário" não incluía os primeiros quadros quando a primeira parada vinha logo depois. Muda só `Comemorar` (à toa: esquerdo 20° → 9°, direito 15° → 1°) e `KQ_Trotar` (direito 18° → 1°), que já ficavam fora da tabela. Nenhuma conclusão muda.
- **Causa C é hipótese:** a distância do quadril não prova sozinha que falta sustentação. O teste certo é comparar o mesmo gesto com e sem participação do tronco.
- **Osso de torção:** resolve a pele, não a sensação de estrutura. Os 50% citados são o padrão da Unity, não um valor testado no Kumo.
- **Primeiro passo feito numa cópia:** `../braco_reto/BRACO_RETO.md`.
