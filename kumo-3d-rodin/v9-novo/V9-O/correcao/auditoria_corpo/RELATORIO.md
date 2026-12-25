# Auditoria crítica do corpo do Kumo

Só leitura. Nenhum modelo, peso, pivô, malha, Shape Key ou animação foi alterado. As simulações existiram só na memória. 43 animações, 1546 quadros, em V9-O original, e1e6, C_r20 e G25.

## Conclusão

**A arquitetura atual não sustenta animação de qualidade em dobras fundas, mas não é ela que causa a maior parte do que se vê hoje.** São duas causas somadas:

1. **Animação (a maior).** Só corrigindo as poses, na simulação, a pele enterrada cai de 634 para 108 cm² em média por quadro.
2. **Arquitetura.** Os joelhos murcham a partir de 45–70° e as animações pedem 63–83°. Cada junta tem um osso só, o joelho está fora do centro da perna e não há osso auxiliar nem corretiva.

O esqueleto não precisa ser trocado. Precisa de pivôs da perna revistos, ossos auxiliares e corretivas em algumas juntas.

## Um erro meu que afeta o e1e6 e a G25

Na etapa 1 da correção (pivôs dos braços), ajustei as chaves para manter a direção dos **ossos**, mas o repouso dos ossos tinha mudado. A **pele** ficou com um giro extra constante nas 29 animações que usam os braços, do e1e3c até a G25 (as outras 14, de cauda, língua, boca e piscada, não têm chave de braço):

| | Braço | Antebraço | Mão |
|---|---|---|---|
| Esquerdo | 27° | 14° | 0° |
| Direito | 28° | 38° | 47° |

O ombro direito também girou 16°. Eu tinha escrito "cada pose continua igual (erro 0,0°)". Isso vale para os ossos, não para a pele. Não apareceu antes porque as medidas olhavam arestas esticadas, e não corpo dentro de corpo.

Resultado: o braço esquerdo entra no tronco em animações calmas que antes estavam limpas (Caminhar: 0 → 63 mm).

## Comparação das versões

| | Original | e1e6 | C_r20 | G25 | Só animação (sim.) | Animação + arquitetura (sim.) |
|---|---|---|---|---|---|---|
| Quadros limpos (nada além de 15 mm) | 45% | 20% | 30% | 30% | 52% | 55% |
| Quadros graves (mais de 40 mm) | 506 | 713 | 705 | 705 | 299 | 216 |
| Pele enterrada, média por quadro | 565 cm² | 646 | 634 | 634 | 108 | 63 |
| Braço no tronco, quadros | 496 | 705 | 666 | 666 | 207 | 193 |
| Joelho e tornozelo, quadros | 302 | 301 | 301 | 301 | 271 | 132 |

- **Antigo:** pernas, tornozelos, virilha, cauda e as mãos dentro da barriga nas animações KQ.
- **Introduzido pelas correções:** o giro dos braços e parte da compressão do pescoço (O_Agachar: 45 → 78 mm).
- **Melhorou com as correções:** esticamento, barbatana da axila e, da e1e6 para a C_r20, a dobra da axila (1000 → 771 quadros).
- **C_r20 e G25 são iguais neste critério.** A G25 continua a melhor em esticamento, mas em separação corporal perde para o original.

## Respostas

### 1. Defeitos estruturais principais
- **Joelhos fora do centro da perna:** 51 mm no esquerdo e 82 mm no direito, para uma perna de cerca de 100 mm de raio. É a causa principal do volume perdido.
- **Quadril direito** 66 mm fora do centro; **tornozelo direito** 39 mm.
- **Um osso por junta**, sem auxiliar, em joelho, cotovelo, torção do antebraço e quadril.
- **Corpo com pouca folga:** canela de 13 cm para um pé de 40 cm, antebraços a cerca de 5 cm do tronco e cabeça larga sobre braços curtos.

### 2. Defeitos de animação (classe F)
- O giro extra dos braços, em 29 das 43 ações.
- As ações KQ vieram de outro corpo: mãos dentro da barriga (Conversar, No_Ar, Mexer, Pousar, Levantar, Sentar, Trotar) e joelhos dobrando ao contrário.
- Mão contra a cabeça ou o queixo em Comemorar, O_Acenar, Cair e O_Pensando.

### 3. Defeitos de peso
- **Antebraços sem miolo firme:** quase nenhum ponto pertence mais de 90% ao antebraço. Ele torce e afina.
- **Tornozelos:** transição de 175 mm no esquerdo e 257 mm no direito, invadindo o pé.
- **Virilha esquerda e base da cauda:** mistura de 319 mm no quadril, incluindo os 15 vértices de `thigh.L`.
- Mudar só esses pesos rendeu pouco na simulação e aumentou os quadros de perna contra cauda (57 → 74).

### 4. Onde há interpenetração real (classe A)
- Mão, antebraço e braço no tronco: até 188 mm.
- Um braço no outro, dentro do tronco: até 182 mm.
- Mão na coxa: até 86 mm. Mão na cabeça: até 64 mm.
- Perna na base da cauda (No_Ar e Trotar): até 81 mm.
- Cauda enrolada contra ela mesma: até 75 mm.

Outras classes:
- **B, autointerseção:** axila, virilha, atrás do joelho, peito do pé e pescoço no O_Agachar.
- **C, perda de volume:** joelhos, tornozelos, cotovelos e pescoço no O_Agachar.
- **D, estiramento:** base do quadril na flexão e boca da axila.
- **E, contato normal:** até 5 mm. Os pontos perto da boca são o interior dela; não contei como defeito, mas falta o seu olhar.

### 5. Juntas que perdem volume

| Junta | Pior caso na G25 | Quadros abaixo de 70% |
|---|---|---|
| Joelho esquerdo | sobra 29% | 159 |
| Joelho direito | 25% | 133 |
| Tornozelo esquerdo | 49% | 99 |
| Tornozelo direito | 56% | 155 |
| Cotovelo esquerdo | 59% | 23 |
| Pescoço (O_Agachar) | 62% | 21 |
| Cotovelo direito | 65% | 4 |

Punhos, peito, cintura, bacia e base da cauda se mantêm bem. Com os joelhos dobrando para o lado certo, a perda neles **aumenta** (159 → 253 e 133 → 209 quadros): a pose certa expõe o limite da junta.

### 6. Limites da arquitetura

| Movimento | Passa a falhar em | As animações pedem (95% dos quadros) |
|---|---|---|
| Joelho esquerdo / direito | 70° / 45° | 83° / 63° |
| Tornozelo, ponta desce | 40–50° | 58–62° |
| Coxa à frente | 65–80° | 59–67° |
| Cotovelo | 85–90° | 52–62° |
| Cabeça para trás | 25° | 24° em qualquer direção |

"Falhar" = volume abaixo de 70% (joelho, tornozelo, cotovelo) ou pele mais de 15 mm para dentro (coxa, cabeça).

### 7. O que cada problema precisa

| Precisa de | Regiões |
|---|---|
| **Animação** | braços e mãos no tronco, um braço no outro, mão na cabeça, joelhos ao contrário, perna na cauda, cauda enrolada |
| **Pesos** | tornozelos, antebraços, virilha e base da cauda (depois dos pivôs) |
| **Arquitetura** | joelhos, quadril, torção do antebraço, cotovelos em dobra funda, pescoço para trás |

Teste do joelho a 90°, volume que sobra:

| | Hoje | Pivô recuado metade | Pivô + osso auxiliar + corretiva |
|---|---|---|---|
| Esquerdo | 55% | 65% | 80% |
| Direito | 32% | 52% | 61% |

O joelho **não** pode ir ao centro exato: como a perna é curva para trás, ele passaria 21 a 34 mm para trás da linha entre quadril e tornozelo, e o IK dobraria ao contrário. Precisa ficar um pouco à frente dessa linha.

### 8. Ordem mais segura

Cada passo numa cópia independente, aprovado por você no corpo inteiro antes do seguinte.

1. **Desfazer o giro dos braços.** Só chaves, nas 29 animações com braços.
2. **Poses:** braços fora do corpo e joelhos das KQ. Comemorar, O_Acenar, Cair e O_Pensando ajustadas uma a uma.
3. **Pivôs da perna**, com as chaves convertidas junto e conferidas **pela pele**.
4. **Pesos** de tornozelo, antebraço, virilha e base da cauda. Aqui entra a decisão dos 15 vértices.
5. **Ossos auxiliares** em joelho, cotovelo, antebraço e quadril.
6. **Corretivas** só para o que sobrar nas dobras fundas.
7. **Exportação e teste no Godot.**

Pesos antes dos pivôs seriam trabalho perdido: mover o pivô muda onde a transição deve ficar.

## Quando começa e quando é pior (G25)

| Ação | Região | Começa | Pior |
|---|---|---|---|
| KQ_Sentar | mãos na barriga / joelho e tornozelo | q0 / q4 | q20, 154 mm / q22, 56 mm |
| KQ_Levantar | mãos na barriga | q0 | q8, 183 mm |
| Caminhar | braço esquerdo no tronco | q0 | q3, 63 mm |
| KQ_Trotar | braço / virilha | q0 / q0 | q9, 166 mm / q12, 80 mm |
| Correr | braço / joelho e tornozelo | q0 / q1 | q1, 73 mm / q2, 62 mm |
| KQ_Dancar | braço no tronco | q0 | q2, 57 mm |
| Pular | joelho e tornozelo | q5 | q7, 61 mm |
| KQ_Pousar | mãos na barriga / joelho e tornozelo | q0 / q0 | q13, 188 mm / q5, 84 mm |
| Comemorar | braço no tronco / mão na cabeça | q2 / q13 | q7, 86 mm / q15, 56 mm |
| O_Agachar | joelho / virilha / pescoço | q9 / q11 / q11 | q15, 106 mm / q16, 91 mm / q14, 78 mm |

Começar no q0 quer dizer que o defeito está na pose inteira, não num momento do movimento.

## O que as simulações não resolveram
- Mesmo com tudo junto, só 55% dos quadros ficam limpos (70% sem contar a cauda enrolada).
- Abrir os braços por regra automática piorou o Comemorar: a mão entrou 192 mm na cabeça. Isso precisa ser feito à mão.
- Os cotovelos não ganharam volume no pacote completo. Faltaria uma corretiva esculpida.
- Tornozelo direito com a ponta para baixo e pescoço no O_Agachar continuam ruins.
- A "corretiva" simulada é uma suavização automática que imita uma forma esculpida. A cauda ficou pior com ela (311 → 432 quadros); não usar lá.
- As imagens da simulação mostram direção, não o acabamento final.

## Como foi medido
- **Interpenetração:** pontos da pele que ficam dentro do próprio corpo e a distância até a pele visível. Contato até 5 mm, visível acima de 15 mm, grave acima de 40 mm.
- **Volume:** pedaço do membro em volta da junta, comparado ao repouso. O pescoço do original usa outra faixa de pesos e não é comparável ao da G25.
- Os quadros críticos também foram vistos em imagem. A aprovação visual é do Caio.

## Arquivos
`1_quadros_criticos_G25.jpg`, `2_versoes_bracos.jpg`, `3_antes_depois_simulacao.jpg`, `4_pernas_simulacao.jpg`, `5_progressao.jpg`, `6_bracos_que_precisam_de_olhar.jpg`, `7_causas_e_juntas.png`, `medidas.json`. Código em `src/auditoria_corpo/`.
