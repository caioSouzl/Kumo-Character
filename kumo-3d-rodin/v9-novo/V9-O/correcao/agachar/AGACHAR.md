# Estudo de poses do agachar

**Em avaliação**, 25/12/2026. Nenhum modelo, rig, peso ou animação mudou: as poses foram montadas só para medir e fotografar.

O Caio enviou uma orientação sobre a diferença entre agachar e se curvar. Ela pede três poses (leve, média e profunda), de frente, de perfil e de três quartos. A regra visual: ele fica mais baixinho, sem parecer que cai para a frente.

![Três vistas](1_tres_vistas.jpg)

![Pernas de perto](2_pernas.jpg)

## Resultado

| | Hoje | Leve | Médio A | Médio B | Profundo |
|---|---|---|---|---|---|
| Cabeça baixa | 25 cm | 5 cm | 12 cm | 12 cm | 21 cm |
| Cabeça vai para a frente | **10 cm** | 2 cm | 2 cm | 2 cm | 2 cm |
| Tronco inclina | 18° | 5° | 13° | 5° | 11° |
| Peito tomba | **35°** | 4° | 9° | 4° | 8° |
| Quadril vai para trás | 4 cm | 4 cm | 12 cm | 4 cm | 10 cm |
| Joelhos avançam (esq. / dir.) | 8 / 7 cm | 2 / 1 cm | −1 / −3 cm | 5 / 5 cm | 3 / 2 cm |
| Volume que sobra no joelho (esq. / dir.) | **28 / 25%** | 73 / 71% | 71 / 72% | **46 / 43%** | **39 / 36%** |
| Pele entrando em outra parte, no máximo | **105 mm** | 13 mm | 17 mm | **61 mm** | **89 mm** |
| Cabe na perna de hoje | não | **sim** | **sim** | não | não |

- Tudo conta a partir do `Parado`. "Hoje" é o ponto mais baixo do `O_Agachar` (quadro 14).
- "Cabe" quer dizer: joelho com 70% do volume ou mais e pele entrando até 40 mm. São os cortes do manual, que continuam propostas. O volume está arredondado para baixo.
- Nas quatro poses novas, a sola não sai do lugar, a cabeça fica nivelada como no `Parado`, o peso fica dentro dos pés e nenhuma mão entra no corpo.

**O de hoje não cai de verdade.** O peso continua sobre os pés. Ele parece cair porque o peito tomba 35° e a cabeça avança 10 cm.

## Por que duas médias

Com a perna de hoje, não dá para ter tudo na mesma altura:

- **Médio A, quadril para trás.** Cabe no corpo de hoje, mas foge da orientação: o quadril recua muito, os joelhos não avançam e o tronco inclina mais.
- **Médio B, joelhos à frente.** Segue a orientação, com o tronco quase reto. Mas o joelho perde mais da metade do volume, então espera a correção da perna.

| Jeito de descer | A cabeça baixa até | Joelhos avançam | Tronco |
|---|---|---|---|
| Reto | 3 cm | 3 / 3 cm | 2° |
| Quadril recua ¾ do que desce | 5 cm | 2 / 1 cm | 5° |
| Quadril recua o mesmo que desce | 6 cm | 2 / 0 cm | 7° |
| Quadril recua 1¼ do que desce | 12 cm | −1 / −4 cm | 13° |

## O que ainda incomoda

- **Médio A:** aparece uma dobra na virilha: um vinco fino na esquerda e um amassado na direita. Passa nos cortes, mas de perto se vê.
- **Leve:** é discreto. Serve de preparação, não de agachar completo.
- **São poses paradas.** O quadril começar, e joelhos e tornozelos dobrarem juntos, só se vê na animação, que não foi feita.

## Dois números do manual estavam errados

Erros meus, corrigidos na [versão 1.2](../../../../../estudos-animacao/REVISAO-DO-MANUAL.md):

- **"Peso até 41 mm fora dos pés" no `O_Agachar`: alarme falso.** A menor folga é de 16 mm (15 na cópia em que o manual foi medido). O que acontece é outra coisa: ele se estica antes de descer e depois de subir, e a sola sai do chão até 6 mm (quadros 2 a 5 e 40 a 42).
- **"O quadril desce 8 cm antes de estragar o joelho esquerdo":** são 5 cm a partir do repouso, ou 4 a partir do `Parado`. A conta antiga usava o pé acompanhando a canela, e não plantado no chão.

## Conferência

- As quatro poses viraram chaves numa cópia temporária, salva e reaberta. O corpo voltou igual (diferença de até 0,001 mm).
- Refiz as medidas por outro caminho: a altura e o avanço da cabeça dão o mesmo número, a folga do peso muda até 5 mm e o tronco, até 2°.
- O oficial e os outros arquivos congelados têm o mesmo md5 de antes, e os antigos deram 27 OK.

## Arquivos

- Poses: `poses.json`. Números: `medidas/`. Scripts: `kumo-3d-rodin/v9-novo/src/agachar/`, com o uso no topo de cada um.

## Próximo passo

Eu tinha sugerido refazer o `O_Agachar` numa cópia com o Médio A. Antes disso, o Caio pediu o teste com os [pés mais abertos](abertura/ABERTURA.md), e a sugestão atual está lá. O Médio B e o Profundo continuam esperando a correção da perna.
