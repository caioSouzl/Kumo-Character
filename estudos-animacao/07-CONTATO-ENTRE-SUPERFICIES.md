# Módulo 07 · Contato entre superfícies

**Proposta.** Uma escala só para dizer quando corpo encostando em corpo é normal e quando é defeito. Dados em `manual/medidas/contato.json`.

## Quatro coisas diferentes

| Nome | O que é | O que fazer |
|---|---|---|
| **Proximidade** | Partes distantes a menos de 20 mm, sem tocar | Aviso. Olhar o quadro seguinte |
| **Contato** | Toca, até 5 mm | Normal |
| **Colisão** | Uma parte entra em outra que não é vizinha (mão na barriga) | Defeito acima de 15 mm. Quase sempre é pose |
| **Dobra interna** | A pele da própria junta se dobra para dentro (cotovelo, virilha, axila) | Normal até certo ponto. Julgar por volume e no olho |

## A escala para partes distantes

| Faixa | Nome | Quadros hoje (antebraço e mão, 1.546) |
|---|---|---|
| Mais de 20 mm de folga | Livre | 1.008 |
| 5 a 20 mm de folga | Perto | 47 |
| Até 5 mm, sem cruzar | Encosta | 8 |
| Até 15 mm para dentro | Cruza de leve | 20 |
| 15 a 40 mm | Entra | 50 |
| Mais de 40 mm | Entra muito | **413** |

Quase não há meio-termo: ou o braço está livre, ou está muito dentro. Isso aponta para pose errada, não para ajuste fino.

Os cortes de 5, 15, 20 e 40 mm são escolha minha. O conferidor antigo usa outros (5 mm na cabeça, 10 mm no tronco) e só olha a mão. Se o Caio aprovar esta escala, ela passa a valer nas duas ferramentas.

## Dá para confiar no detector?

Comparei dois métodos em todos os quadros: superfície que cruza e pele enterrada.

| Onde | Resultado | Como usar |
|---|---|---|
| Partes distantes | Discordam em 4 de 1.546 quadros | Confiar no número |
| Vizinhas (axila, virilha, cotovelo) | Discordam em 162 quadros | Número mais volume mais olho |
| Mesma parte (cauda, mão fechada, boca) | Cruza em quase todos os quadros | Só comparar com o repouso e olhar |

## Regiões especiais

- **Cauda:** em repouso as voltas não se cruzam. Em movimento, a espiral entra em si mesma em 253 quadros, de 11 ações, até 75 mm (Cair, Comemorar, KQ_No_Ar e 8 `Cauda_`). É só diagnóstico: os pesos dela não mudam, e o Caio decide se isso aparece.
- **Axilas:** a esquerda dobra mais de 15 mm em 236 quadros e a direita em 313. Parte vem de braço colado no corpo; em O_Agachar e Apontar, o braço direito aparece mesmo sem mão na barriga.
- **Virilha:** 81 quadros na esquerda e 6 na direita, só em ações `KQ_`.
- **Mão esquerda:** já se cruza um pouco em repouso (12 pontos). Desconte antes de acusar uma animação.

## Volume e compressão

- **85% do volume é indicador, não garantia.** A junta pode guardar volume e mesmo assim formar uma dobra feia.
- Abaixo de 70% eu trato como defeito. É corte meu, não lei.
- Contra o corpo, a pele do Kumo não amassa sozinha. Mão apoiada precisa parar na superfície, na pose.

## O que falta

- Escolher com o Caio 6 a 8 quadros, do leve ao grave, e ver se a escala bate com o olho dele.
- Medir quanto tempo a colisão dura e se ela aparece na câmera do jogo.
