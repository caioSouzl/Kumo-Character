# Kumo: marca (rascunho, confirmar com a arte final)

## Ideia central (decidida)
O Kumo é feito para mudar de cor. **Cada peça é um "look" do Kumo**, e a paleta do post sai das cores dele.

## Personagem
Camaleão 🦎. Geométrico e facetado, cabeça com cristas, cauda espiralada, manchas no corpo.

## Regra 60 / 30 / 10 (as cores do Kumo mandam)
| Parte do Kumo | Peso | Uso no post |
|---|---|---|
| **Corpo** | 60% | a cor dominante do personagem (escolhida para contrastar com o fundo) |
| **Manchas** | 30% | formas de apoio, ícones, detalhes grandes |
| **Contorno e olhos** | 10% | destaque pequeno e nítido |

## As 4 famílias (estilo de referência: fundos em degradê, destaque colorido nas palavras-chave)
| Família | Fundo | Texto | Destaque (palavras e etiqueta) | Uso |
|---|---|---|---|---|
| **Noite** | `#352851 → #2b2140 → #1d1530` | creme `#fff8ec` | âmbar `#f3c74f` (etiqueta verde `#47b881`) | bastidores, processo, o personagem |
| **Tecnologia** | `#141c5c → #2547c8 → #1597d6` | creme | âmbar `#f3c74f` | inteligência artificial |
| **Creme** | `#fff8ec → #ffe9cc` | noite `#2b2140` | coral `#e0544b` (etiqueta noite) | curiosidades, listas, explicações |
| **Rosa** | `#ff5c8a → #ff7aa0 → #ff8fb1` | noite `#2b2140` | âmbar `#f3c74f` (etiqueta noite) | humor, personagem, novidades |

Layout fixo: logo "kumo" com o ícone facetado no topo à esquerda, etiqueta do tema no topo à direita, título grande, subtítulo, Kumo embaixo à direita, rodapé com @ e CTA. Polígonos translúcidos nos cantos.

## Look do Kumo em cada família (60 / 30 / 10)
O corpo precisa contrastar com o fundo (de preferência cor complementar).
| Família | Corpo 60% | Manchas 30% | Contorno + olhos 10% |
|---|---|---|---|
| **Noite** | `#9a6bff` | `#47b881` | `#f3c74f` |
| **Tecnologia** | `#ffc83d` | `#ff7a1a` | `#1d1530` |
| **Creme** | `#2f6bff` | `#22d3ee` | `#e0544b` |
| **Rosa** | `#47b881` | `#1f7a54` | `#f3c74f` |

**Look base:** Kumo verde original (corpo `#47b881`, manchas `#1f7a54`, contorno e olhos `#f3c74f`) na foto de perfil e no avatar.

## Regras
1. O corpo do Kumo nunca é parecido com o fundo. Sem contraste, o Kumo some.
2. Texto: creme em fundo escuro, noite em fundo claro; as palavras-chave levam a cor de destaque da família.
3. Um look por peça; em carrossel, todos os slides no mesmo look.
4. Só estas 4 famílias na rotina. Família nova só com função clara.
5. Fixos em todos os looks: silhueta, cabeça geométrica, cristas, cauda, proporções, posição das manchas, logo, tipografia e layout. É isso que mantém o Kumo reconhecível.
6. Antes de publicar, checar contraste: texto, contorno e olhos contra o fundo.

## Tipografia (proposta)
Títulos: Bricolage Grotesque 800. Texto: Inter 500 a 700.

## Voz
Português do Brasil, frases curtas, direto, um assunto por peça. (confirmar tom)

## Sistema visual v2 (profissional)

- Fundo chapado (sem degradê), grão leve de impressão. Sem polígonos translúcidos, sem chips.
- Tipografia: Anybody 850 (título, largo) + Archivo (texto). Palavra de destaque sobre bloco de cor (a cor dos 10%).
- Faixa de cartela no rodapé: 60% corpo / 30% manchas / 10% olhos do Kumo da família. É a assinatura.
- Kumo real (renders em `conteudo/templates/kumo/`, recortados): poses 1 a 4 × 4 famílias. Lado direito/baixo, sombra chapada.
- Template: `conteudo/templates/post-4x5.html` (`#noite`, `#tec`, `#creme`, `#rosa`). Exemplo: `conteudo/templates/exemplo-4-familias.png`.

## Variação grade 3×3 (exemplo)

- Bloco de grade no topo (2fr 1fr 1fr): célula grande = corpo (60%), células médias = manchas (30%), célula pequena = olho/contorno (10%). Mesma grade em toda a sequência.
- Título e Kumo não se sobrepõem: título até 580 px, Kumo à direita, 540 px de altura.
- Template: `conteudo/templates/post-grid-3x3.html`. Exemplo: `conteudo/templates/exemplo-grid-3x3.png`.

## Variação capa de revista (v3, recriada do zero)

- Palavra-chave gigante no topo (Anybody 900, largura 150%, ajustada à largura do post), na cor das manchas ou dos olhos da família.
- Kumo grande na direita, cabeça sobre a palavra (profundidade), corpo cortado pela borda.
- Título curto embaixo à esquerda (Anybody 850, 66 px), apoio em Archivo, CTA sublinhado. Sem caixas, sem faixas.
- Template: `conteudo/templates/post-capa.html`. Exemplo: `conteudo/templates/exemplo-capa.png`.
