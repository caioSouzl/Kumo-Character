# Biblioteca 1 · Princípios de animação

Os princípios clássicos, traduzidos para o corpo do Kumo. As regras prontas para usar estão no [manual](MANUAL-KUMO.md); os tempos detalhados, em [02-TEMPO](02-TEMPO.md) e [03-GESTOS](03-GESTOS.md).

## 1. Solid posing (pose sólida)
- **O que é:** a pose se sustenta parada, com peso, volume e silhueta. Pose fraca não melhora com movimento.
- **No Kumo:** é o princípio mais importante. A cabeça ocupa quase toda a forma, então o gesto só aparece ao lado do corpo. Evite os dois braços em espelho ("gêmeos").
- **Conferir:** `silhueta_frente_pct` e `gemeos_pct`. Hoje 5 ações escondem a mão do gesto.
- **Fonte:** Lasseter [1]: a ação deve ficar ao lado da silhueta, não na frente do corpo.

## 2. Peso e equilíbrio
- **O que é:** o centro do peso fica sobre os pés, salvo quando o personagem está caindo ou se deslocando de propósito.
- **No Kumo:** 69% do volume é cabeça e o centro do peso fica a 61% da altura. Cabeça que vai para trás pede quadril para a frente.
- **Conferir:** `medidas/peso.json` e `medidas/movimento.json` (`pior_margem_mm`).
- **Fonte:** conta feita na malha dele. A regra geral eu só li em trechos de busca, porque as aulas completas bloquearam o acesso.

## 3. Timing (tempo)
- **O que é:** quantos quadros a ação leva. É o que diz se algo é pesado ou leve: o pesado demora a acelerar e a parar.
- **No Kumo:** em pulo, pouso e parada brusca, a cabeça precisa de mais quadros que o tronco para arrancar e para assentar.
- **Fonte:** Lasseter [1]; Cooper [2].

## 4. Spacing (espaçamento)
- **O que é:** quanto anda em cada quadro. Dois movimentos com o mesmo tempo e espaçamento diferente parecem coisas diferentes.
- **No Kumo:** no ar, o espaço por quadro encolhe na subida e cresce na descida, sempre na mesma proporção. O Pular cresce de novo nos quadros 13 a 15.
- **Conferir:** gráfico do quadril no Graph Editor, ou `figuras.py` (figura 4).

## 5. Arcos
- **O que é:** partes do corpo andam em curvas. Linha reta e quina parecem máquina.
- **No Kumo:** confira quadril, mãos e a ponta do focinho, que está longe do pescoço e aumenta qualquer tremida.
- **Conferir:** `quinas`. Quebrar um arco de propósito serve para impacto [2].

## 6. Antecipação
- **O que é:** um movimento pequeno para o lado contrário antes do principal. Prepara o olho; quanto mais clara, mais rápida pode ser a ação.
- **No Kumo:** os joelhos quase não dobram, então a preparação vem do tronco, da cabeça e dos olhos. O quadril desce no máximo 4 cm.
- **No jogo:** antecipação longa atrasa a resposta do botão. Use 2 a 4 quadros [2] [4].

## 7. Follow-through e overlapping (continuação e sobreposição)
- **O que é:** as partes não param juntas. As mais pesadas ou soltas arrastam mais e assentam depois.
- **No Kumo:** cabeça e cauda. A cauda já tem a mola aprovada (`estudo/cauda_biblioteca`). A cabeça é segurada pela trava `Cabeca_estavel` (80%): no impacto, o atraso se anima em `MCH_cabeca_mundo`.
- **No jogo:** devolva o controle ao jogador antes de o assentamento terminar [2] [5].

## 8. Squash & stretch (achatar e esticar)
- **O que é:** a forma cede à força e **o volume continua igual**.
- **No Kumo:** cabeça rígida (proposta). O efeito vem da pose: quadril desce, coluna encolhe, braços sobem. Sem escalar ossos.
- **Conferir:** junta que murcha não é squash, é defeito de rig ([biblioteca 2](05-DEFORMACAO-E-RIG.md)).

## Acima de todos: a ideia
Toda ação vem de um pensamento do personagem [1]. Princípio aplicado sem ideia dá movimento correto e vazio.

## Fontes
1. John Lasseter, *Principles of Traditional Animation Applied to 3D Computer Animation*, 1987 ([artigo](https://www.ics.uci.edu/~fowlkes/class/ics162/exercises/lasseter.pdf)). Lido inteiro.
2. Jonathan Cooper, [*The 12 principles of animation in video games*](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games).
3. [WKU, 12 princípios em 3D](https://people.wku.edu/joon.sung/edu/anim/3d/theory/principles.html) e [SIGGRAPH](https://education.siggraph.org/static/HyperGraph/animation/character_animation/principles/prin_trad_anim.htm).
4. Game Developer, [peso no jogo, parte 2: antecipação](https://www.gamedeveloper.com/design/adding-weight-to-your-game-design-part-2-anticipation).
5. Game Developer, [parte 5: continuação e sobreposição](https://www.gamedeveloper.com/design/adding-weight-to-your-game-design-part-5-follow-through-overlap).
