# Estudo 3 · Os 8 gestos do V9-O

Pesquisa feita em 17/12 para as animações do V9-O, o Kumo de mídia social: Andar, Correr, Agachar, Acenar, Dúvida, Pensando, Apontar e Mostrar. Cada regra vira um número que `kumo-3d-rodin/v9-novo/src/conferir_animacao.py` mede, junto com as regras que o repositório já tinha (`02-TEMPO.md` e a skill `animacao-blender`).

## Regras que valem para todos
- **Preparação, exagero e assentamento:** um gesto não gira e para seco. Ele passa um pouco do ponto e volta. Fonte: [Lynda, *Animation Foundations: Gesture*](https://origin-www.lynda.com/Animation-tutorials/Weight-physicality-limb/497768/537783-4.html). O conferidor mede se a mão passa do ponto final e volta.
- **Nada de movimento linear:** entrar e sair devagar das poses. Fonte: [Smashing Magazine, *Shruggie*](https://www.smashingmagazine.com/2018/09/animation-imessage-app-store-shruggie/).
- **Quem lidera e quem arrasta:** o pulso puxa a mão e os dedos; o que é mais pesado chega mais tarde. Primeiro se bloqueia a ação principal, depois se atrasam as pontas. Fontes: [EVL, *Follow Through and Overlapping Action*](https://www.evl.uic.edu/ralph/508S99/follow.html); [Animation Mentor](https://www.animationmentor.com/?p=96605).
- **Olhos antes da cabeça:** olhos e mãos podem começar antes da cabeça e do corpo, para guiar o olhar de quem assiste ([School of Motion, PDF de tempo](https://docs.google.com/document/d/1-UKPGz_HIVFMMLtFhHX7q_7RWS2_wxPPlme1kEoTcAE/export?format=pdf)). No Kumo: 2 quadros (`02-TEMPO.md`).
- **Evitar gêmeos:** os dois lados fazendo a mesma coisa ao mesmo tempo parecem duros. Quebra-se com uma inclinação ou com um lado atrasado. Fonte: [Animator Island, *Twinning 102*](https://www.animatorisland.com/?p=2053).

## Andar e Correr
- Poses: contato, baixo, passagem e alto. A cabeça fica mais alta no "alto" e sobe junto com o quadril. Fontes: [Adobe, *walk cycle*](https://www.adobe.com/uk/creativecloud/animation/discover/animation-walk-cycle.html); [Wikipedia, *Walk cycle*](https://en.wikipedia.org/wiki/Walk_cycle).
- Num ciclo de 24 quadros: contato 1 e 13, baixo 4 e 16, passagem 7 e 19, alto 10 e 22 ([Pluralsight](https://www.pluralsight.com/blog/tutorials/walk-cycle-animation-in-blender)).
- Duração do ciclo a 24 qps: 12 quadros é corrida ou andar muito rápido; 16, corrida lenta ou andar de desenho; 8, corrida muito rápida. Mínimo de 8 para correr ([Pluralsight, *12 steps*](https://www.pluralsight.com/blog/tutorials/12-steps-walk-cycle-animation); [Adobe, *run cycle*](https://www.adobe.com/uk/creativecloud/animation/discover/animation-run-cycle.html)).
- **Andar sempre tem um pé no chão; correr tem um momento sem nenhum.** O conferidor mede isso.
- Menos diferença entre o alto e o baixo dá um andar triste; mais, um andar animado ([Adobe](https://www.adobe.com/uk/creativecloud/animation/discover/animation-walk-cycle.html)).

## Agachar
- O quadril leva o peso: ele passa para cima dos pés antes, com uma pequena compressão de joelho e tornozelo. Depois, o peito e a cabeça passam um pouco e assentam ([Cursa, *Body Mechanics Mini-Shots*](https://cursa.app/en/page/character-animation-starter-kit-body-mechanics-mini-shots-lift-push-sit-and-stop)).
- Os joelhos não descem retos: ficam tensos e então dobram de uma vez com o peso ([blog de estudante, UAL](https://yuhanlin.myblog.arts.ac.uk/?p=421)).
- A curva do quadril precisa ser um arco limpo ([blog de estudante, UAL](https://lucylueng.myblog.arts.ac.uk/2021/12/08/fmp15-animation_crouch/)); o peso fica na pelve ([Key to Keyframes](https://keytokeyframes.blogspot.com/2011_05_22_archive.html)).
- Preparação maior parece mais desenho; menor parece mais duro ([Toon Boom](https://learn.toonboom.com/modules/animation-principles/topic/anticipation-principle?c=11)).
- No Kumo (proposta, em avaliação): a cabeça desce reta, com o olhar na altura e o peito aberto. O de hoje leva a cabeça 10 cm para a frente e parece uma reverência ([estudo do agachar](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/AGACHAR.md)). Com os [pés mais abertos](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/abertura/ABERTURA.md) ele desce mais e parece mais agachado, mas precisa de um passinho antes.

## Acenar
- O pulso lidera e a mão chega atrasada a cada vai e vem. Bloqueie o braço, depois atrase a mão ([EVL](https://www.evl.uic.edu/ralph/508S99/follow.html); [Animation Mentor](https://www.animationmentor.com/?p=96605)).
- No Kumo: o braço fica do lado da cabeça, nunca acima de ~120° (some atrás da cabeça na vista de frente).

## Dúvida
- Ombros para cima, sobrancelhas erguidas, cantos da boca para cima ([*Drawn to Life*, cap. 99](https://www.oreilly.com/library/view/drawn-to-life/9780240810966/xhtml/112_chapter99.xhtml)).
- Dar de ombros simétrico parece gêmeo: inclinar o corpo para um lado e girar um pouco ([Animator Island](https://www.animatorisland.com/?p=2053)).
- Alternativa para "não entendi": as duas mãos perto da cabeça, em círculo ([NVIDIA, gesto *Dont_Understand*](https://docs.nvidia.com/ace/animation-graph-microservice/1.0/default-animation-graph.html)). No Kumo isso cruza a cabeça; não usar.

## Pensando
- Preparação: olha um pouco para cima antes de levar a mão ao queixo; depois **segura** a pose tempo bastante para ler como pensamento ([Instructables](https://instructables.com/Basic-Thinking-Facial-Expression-Animation)).
- Dedo na bochecha ou têmpora = consideração; punho sob o queixo = determinação ([O'Reilly, *Pose*](https://oreilly.com/library/view/pose/9781681984308/Text/pose117.xhtml)).
- Nariz e queixo um pouco atrasados para não parecer parado ([blog de estudante, UAL](https://nicole.myblog.arts.ac.uk/?p=807)).
- No Kumo, o braço é curto: a mão chega à lateral do focinho, não ao meio do queixo. O conferidor mede a distância da mão até a cabeça e se ela entra na malha.

## Apontar e Mostrar
- O braço aponta, passa um pouco e assenta; depois pode cair ([Lynda](https://origin-www.lynda.com/Animation-tutorials/Weight-physicality-limb/497768/537783-4.html)).
- Mostrar = mão aberta, palma para cima ou para fora, para o lado. Não achei fonte com número de quadros para esses dois gestos; o tempo segue preparação, passar do ponto e assentar, ajustado no olho.

## O que ficou sem fonte
Nenhuma fonte deu número de quadros para dar de ombros, pensar, apontar ou mostrar. Também nenhuma tratou de personagem de cabeça grande. Esses tempos ficam por conta do olho, e a aprovação é do Caio.
