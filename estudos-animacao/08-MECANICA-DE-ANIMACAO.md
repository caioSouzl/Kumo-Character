# Módulo 08 · Mecânica de animação

**Proposta.** Como a velocidade muda dentro da ação e entre uma ação e outra. Completa os [princípios](04-PRINCIPIOS-ANIMACAO.md) com regras que dá para medir.

## Dentro da ação

| Regra | Tipo | Hoje no Kumo |
|---|---|---|
| No ar, a velocidade só muda pela gravidade | Princípio | O Pular acelera de novo nos quadros 13 a 15 |
| Todas as ações usam a mesma gravidade | Proposta | Pular 69%, Comemorar 49% da real |
| O pesado demora a arrancar e a parar | Princípio | A cabeça é travada em 80% e quase não assenta |
| Quadril, mãos e focinho andam em arco | Princípio | Quebra em Cair, KQ_Dancar, KQ_Levantar e O_Agachar |
| As partes não param no mesmo quadro | Princípio | Ainda não medido |
| Quina na curva só em impacto, golpe ou piscada | Proposta | Ainda não medido |

70% de gravidade é escolha de estilo, a testar. O número certo é o que ficar bom no pulo e se repetir nas outras ações.

## Em loop

A emenda precisa de **posição e velocidade iguais**. Só a posição igual ainda dá um tranco. Hoje não emendam: Correr, KQ_Andar, KQ_Parado, KQ_Dancar e KQ_Trotar.

## Entre uma ação e outra

Comparei o começo e o fim de cada ação com o Parado (`manual/medidas/transicoes.json`). Isso o manual 1.0 não olhava, e é onde o jogo mais mostra defeito.

| Tipo | Ações | O que precisa |
|---|---|---|
| Sai do Parado e volta | Pular, O_Agachar, KQ_Parado, Comemorar | Nada, ou uma troca curta |
| Sai do Parado e **fica na pose** | Apontar, O_Apontar, O_Duvida, O_Mostrar, O_Pensando | Uma volta. A mão ou o antebraço termina 31 a 81 cm longe |
| **Já começa** com o braço longe | Acenar, O_Acenar, Cair | Uma entrada. A mão começa 68 a 84 cm longe |
| Ciclos | Caminhar, O_Andar, Correr, O_Correr | Troca suave no pé certo |

**Regras propostas:**
1. Toda ação declara de onde sai e onde termina.
2. Gesto que segura a pose tem três partes: entrada, espera e volta.
3. Se a troca suave faz a mão atravessar o corpo, a ação precisa de entrada própria.

## O que falta medir

- Velocidade e aceleração de cabeça, quadril, mãos e ponta da cauda, quadro a quadro.
- Se tudo para junto no fim de cada gesto.
- As trocas que o jogo vai usar de verdade, com a mão atravessando ou não o corpo no meio.

## Pronto quando

Um pulo e um gesto seguirem estas regras e o Caio aprovar os dois vídeos. Só então os tempos viram padrão.
