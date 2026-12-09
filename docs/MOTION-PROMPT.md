# Motion Prompt: lista de nomes (192)

Fonte: repositório `motion-prompt` (showheyohtaki). Cada nome tem um exemplo animado na galeria
(https://showheyohtaki.github.io/motion-prompt/) e um texto de especificação em `api/v1/en/e/<id>.txt`.

Como usar: peça ao agente pelo número ou pelo nome em inglês, e diga duração e intensidade.
Exemplo: "Use o motion-prompt com #128 e #136 para dar um ar de stop-motion ao Kumo."
Instalar a habilidade: `npx skills add showheyohtaki/motion-prompt`

Os significados abaixo são traduzidos por mim a partir das listas em inglês.

## Para o Kumo (resumo)
- **#128 Stop-motion style** e **#136 Line boil**: o efeito de 8 fps com tremor de linha. O tremor do contorno que já existe no Kumo é o #136.
- **#011 Squash & stretch**, **#121 Anticipation**, **#122 Follow-through**: gestos mais vivos (a cauda pede o #122).
- **#005 Mask reveal**, **#006 Typewriter**, **#008 Kinetic typography**: títulos e textos do vídeo explicativo.
- **#033 Rack focus**, **#030 Orbit**, **#183 Establishing shot**: planos de abertura.

---

## MOVIMENTO (#001-024)
**Entradas e texto**
- #001 Pop-in: aparece com um pequeno salto
- #002 Stagger: itens aparecem um após o outro, com pequeno atraso
- #003 Burst: linhas e pontos explodem para fora quando algo surge
- #004 Line draw: uma linha se estende como se fosse desenhada
- #005 Mask reveal: o texto sobe de trás de uma borda invisível
- #006 Typewriter: o texto aparece letra por letra
- #007 Count-up: um número sobe rápido até o valor final
- #008 Kinetic typography: palavras se movem e crescem no ritmo da fala

**Acabamento**
- #009 Easing: acelera e desacelera, em vez de velocidade fixa
- #010 Overshoot: passa um pouco do alvo e volta
- #011 Squash & stretch: achata e estica, dando ar elástico
- #012 Shape morph: uma forma vira outra suavemente
- #013 Liquid motion: formas se movem e se juntam como líquido
- #014 Motion trail: rastro que some atrás de um objeto
- #015 Particles: muitos pedacinhos voam e se espalham
- #016 Parallax: camadas perto e longe em velocidades diferentes, dando profundidade

**Transições e destaques**
- #017 Mask transition: a próxima cena aparece dentro de uma forma que cresce
- #018 Shape transition: formas cobrem a tela e revelam a próxima cena
- #019 Liquid transition: um líquido escorre e troca a cena
- #020 Zoom through: entra num objeto e atravessa para a próxima cena
- #021 Flip: vira como uma carta
- #022 Light sweep: uma faixa de luz cruza uma superfície
- #023 Glitch: a imagem "quebra", como em defeito
- #024 Impact shake: o quadro todo treme quando algo cai

## CÂMERA (#025-048)
**Movimento**
- #025 Pan: gira a câmera para os lados
- #026 Tilt: gira a câmera para cima ou para baixo
- #027 Dolly in: a câmera anda em direção ao assunto
- #028 Zoom in: aproxima com a lente, a câmera parada
- #029 Tracking shot: acompanha o assunto
- #030 Orbit (Arc shot): gira em volta do assunto
- #031 Crane up: sobe a câmera
- #032 Dolly zoom (Vertigo): o assunto fica, o fundo se deforma

**Estilo e tempo**
- #033 Rack focus: troca o foco entre perto e longe
- #034 Handheld: leve tremor, como câmera na mão
- #035 FPV drone shot: voo rápido e imersivo
- #036 Dutch angle: quadro inclinado na diagonal
- #037 Slow motion: ação mais lenta
- #038 Speed ramp: muda a velocidade no meio do plano
- #039 Time-lapse: horas comprimidas em segundos
- #040 Freeze frame: congela a ação por um instante

**Transições**
- #041 Jump cut: mesmo enquadramento, pulo no tempo
- #042 Match cut: corta em forma ou movimento parecido
- #043 Whip pan: giro rápido com borrão para o próximo plano
- #044 Cross dissolve: funde um plano no outro
- #045 Wipe: uma borda em movimento troca o plano
- #046 Smash cut: corte brusco para uma cena contrastante
- #047 J-cut: o áudio da próxima cena começa antes
- #048 L-cut: o áudio da cena anterior continua

## INTERFACE (#049-072)
**Abrir e sobrepor**
- #049 Modal dialog: janela no meio, com a página atrás escurecida
- #050 Drawer (Off-canvas): painel de menu que desliza do lado
- #051 Bottom sheet: painel que sobe de baixo
- #052 Accordion: clica no título para mostrar ou esconder o conteúdo
- #053 Dropdown (select): campo que abre uma lista de opções embaixo
- #054 Tooltip: rótulo curto ao passar o mouse
- #055 Popover: painel pequeno que aponta para um botão
- #056 Toast notification: mensagem curta num canto, que some sozinha

**Escolher e alternar**
- #057 Tabs: clica num rótulo para trocar o painel
- #058 Carousel: slides que passam de lado, um por vez
- #059 Toggle switch: liga ou desliga uma opção
- #060 Segmented control: botões unidos que trocam a visão
- #061 Filter chips: pílulas que adicionam ou tiram um filtro
- #062 Range slider: duas alças numa barra, mínimo e máximo
- #063 Stepper (+/-): botões que mudam um número de um em um
- #064 Pagination: botões numerados entre páginas

**Navegação e estado**
- #065 Hamburger menu: ícone de três linhas que abre o menu
- #066 Breadcrumbs: trilha de links que mostra onde a página está
- #067 Mega menu: painel largo de links agrupados
- #068 Step indicator: mostra em que etapa de um processo você está
- #069 Skeleton screen: formas cinzas no lugar do conteúdo que carrega
- #070 Spinner: círculo girando que significa "espere"
- #071 Badge: pontinho com número que mostra uma contagem
- #072 Empty state: a tela quando ainda não há nada na lista

## PÁGINA WEB (#073-096)
**Rolagem**
- #073 Parallax scrolling: camadas de fundo andam mais devagar que o conteúdo
- #074 Fade-in on scroll: elementos aparecem ao entrar na tela
- #075 Sticky header: o cabeçalho fica no topo ao rolar
- #076 Pinning: uma seção fica fixa enquanto o conteúdo avança
- #077 Horizontal scroll: rolar para baixo move o conteúdo para o lado
- #078 Scroll snap: a rolagem para exatamente na próxima seção
- #079 Scroll progress bar: barra no topo mostra quanto foi lido
- #080 Highlighter animation: marca-texto desenhado sob as palavras-chave

**Passar o mouse e clicar**
- #081 Hover lift: o elemento sobe com sombra mais funda
- #082 Image zoom on hover: a foto cresce dentro de uma moldura fixa
- #083 Cursor follower: uma forma segue o mouse com atraso
- #084 Magnetic button: o botão é puxado pelo cursor
- #085 Ripple effect: ondulação a partir do ponto clicado
- #086 Underline animation: o sublinhado cresce da esquerda
- #087 Before/after slider: arrasta uma divisória para comparar antes e depois
- #088 Exit-intent popup: popup quando o visitante vai sair

**Carregar, navegar e loops**
- #089 Preloader: tela exibida enquanto a página carrega
- #090 Lazy loading: imagens carregam só ao aparecer
- #091 Infinite scroll: mais itens carregam sozinhos no fim
- #092 Page transition: animação que liga duas páginas
- #093 Smooth scroll: links internos deslizam até o destino
- #094 Marquee: texto ou logos passando em faixa sem fim
- #095 Animated gradient: cores de fundo que derivam e se misturam
- #096 Floating animation: elementos que balançam suavemente

## FOTO (#097-120)
**Luz e hora do dia**
- #097 Backlighting: a luz fica atrás do assunto
- #098 Rim light: luz de trás que contorna a borda do assunto
- #099 Silhouette: o assunto vira uma forma preta contra o céu claro
- #100 Split lighting: luz lateral que divide o rosto em metade clara e escura
- #101 Rembrandt lighting: luz alta de lado que deixa um triângulo claro na bochecha em sombra
- #102 Butterfly lighting: luz alta de frente que faz sombra de borboleta sob o nariz
- #103 Golden hour: luz baixa e quente depois do nascer ou antes do pôr do sol
- #104 Blue hour: céu azul-escuro depois do pôr do sol ou antes do nascer

**Lente e câmera**
- #105 Bokeh: pontos de luz fora de foco viram discos suaves
- #106 Tilt-shift: desfoque em cima e embaixo, cena real parece miniatura
- #107 Long exposure: obturador aberto, luzes em movimento viram linhas
- #108 Panning shot: segue o assunto, só o fundo fica riscado
- #109 Lens flare: anéis e pontos de luz de uma fonte forte
- #110 Fisheye lens: lente ultra-ampla que estufa o centro
- #111 Chromatic aberration: franjas vermelhas e azul-violeta nas bordas
- #112 Vignette: os cantos escurecem e levam o olhar ao centro

**Tons e acabamento**
- #113 High-key: imagem clara, branca, com sombras muito suaves
- #114 Low-key: imagem escura em que só as partes iluminadas aparecem
- #115 Black and white: tira a cor, mostra só o brilho
- #116 Duotone: imagem em duas cores, uma para escuros e outra para claros
- #117 Teal and orange: sombras para azul-petróleo, pele e luzes para laranja
- #118 Film grain: grão fino de filme sobre a imagem
- #119 Light leak: brilho vermelho-alaranjado, como luz vazando no filme
- #120 Double exposure: duas fotos sobrepostas num quadro

## MOVIMENTO, PARTE 2 (#121-144)
**Técnicas**
- #121 Anticipation: recua um pouco antes de avançar
- #122 Follow-through: partes continuam balançando depois que o corpo para
- #123 Bounce: cai e quica cada vez mais baixo
- #124 Wiggle: treme em pequenas sacudidas aleatórias
- #125 Pulse: o tamanho pulsa como um batimento
- #126 Motion path: anda por uma curva que você define
- #127 Ping-pong loop: toca para frente e para trás, repetidamente
- #128 Stop-motion style: movimento "picado", com quadros descartados

**Texto e formas**
- #129 Text scramble: letras embaralham e se assentam
- #130 Wave text: letras sobem e descem em onda
- #131 Text on a path: texto corre por uma linha ou curva
- #132 Variable font animation: o peso da letra muda suavemente
- #133 Text mask: letras recortadas mostrando uma imagem dentro
- #134 Repeater: duplica uma forma e gira as cópias
- #135 Kaleidoscope: padrões espelhados e simétricos
- #136 Line boil: linhas desenhadas à mão tremem de quadro a quadro

**Transições**
- #137 Push: a próxima cena empurra a atual para fora
- #138 Blinds: a próxima cena abre por tiras finas
- #139 Cube: troca de cena como um cubo girando
- #140 Page curl: descola como papel para mostrar a próxima página
- #141 Pixelate: vira blocos grosseiros e troca
- #142 Shatter: quebra como vidro e os cacos voam
- #143 Exploded view: peças se separam para mostrar a estrutura
- #144 Split screen: divide o quadro para mostrar cenas lado a lado

## PÁGINA WEB, PARTE 2 (#145-168)
**Rolagem**
- #145 Timeline on scroll: a linha do tempo cresce ao rolar
- #146 Scroll text reveal: o texto escurece letra por letra ao rolar
- #147 Stacking cards: cartões se empilham ao rolar
- #148 Background color change on scroll: o fundo muda de cor por seção
- #149 Hide-on-scroll header: some ao rolar para baixo, volta ao rolar para cima
- #150 Scrollspy: destaca no menu a seção atual
- #151 Back-to-top button: aparece mais abaixo e leva ao topo
- #152 Zoom on scroll: a imagem cresce até encher a tela ao rolar

**Mouse e entrada**
- #153 3D tilt on hover: o cartão inclina em 3D seguindo o cursor
- #154 Spotlight hover: só a área em volta do cursor acende
- #155 Image swap on hover: passar o mouse troca a foto por outra
- #156 Text roll on hover: letras rolam para cima e trocam
- #157 Hover image reveal: passar o mouse num item mostra sua foto
- #158 Floating label: o rótulo sobe quando você começa a digitar
- #159 Inline validation: mostra certo ou errado enquanto digita
- #160 Loading button: mostra carregando e depois pronto, dentro do botão

**Vitrine**
- #161 View transition (shared element): a foto da lista cresce até a página de detalhe
- #162 Lightbox: abre a imagem grande sobre a página escurecida
- #163 Hotspots: pontos sobre uma imagem abrem notas ao clicar
- #164 Countdown timer: conta o tempo que falta para um prazo
- #165 Animated shape divider: divisória ondulada que não para de se mover
- #166 Like button animation: o coração estoura com partículas ao curtir
- #167 Scroll-down cue: sinal em loop que convida a rolar para baixo
- #168 Background video: vídeo tocando atrás da seção principal

## CÂMERA, PARTE 2 (#169-192)
**Movimento**
- #169 Pedestal: sobe ou desce a câmera inteira, em linha reta
- #170 Barrel roll: gira a câmera uma volta no próprio eixo
- #171 Hyperlapse: time-lapse enquanto a câmera se desloca
- #172 Long take: um plano contínuo, sem cortes
- #173 Steadicam: movimento suave e flutuante
- #174 Follow shot: segue atrás do assunto
- #175 Locked-off shot: câmera fixa, só o assunto se move
- #176 Fly-through: voa por uma abertura para o próximo espaço

**Ângulos e enquadramento**
- #177 Low angle: de baixo para cima
- #178 High angle: de cima para baixo
- #179 POV shot: pelos olhos do personagem
- #180 Over-the-shoulder: uma pessoa vista por cima do ombro da outra
- #181 Bird's-eye view: de cima, na vertical
- #182 Deep focus: tudo nítido, de perto e de longe
- #183 Establishing shot: plano aberto que mostra o lugar
- #184 Extreme close-up: um pequeno detalhe enche o quadro

**Transições e edição**
- #185 Insert shot: entra num detalhe da mesma cena
- #186 Morph cut: junta dois takes para a emenda sumir
- #187 Fade to black: escurece até o preto
- #188 Iris out: um círculo fecha até o preto
- #189 Cutaway: corta para outra coisa e volta
- #190 Cross-cutting: alterna entre duas cenas simultâneas
- #191 Bullet time: o tempo para enquanto a câmera gira
- #192 Montage: sequência de planos curtos que condensa o tempo
