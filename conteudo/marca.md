# Kumo: marca

## Ideia central
O Kumo é feito para mudar de cor. **Cada peça é um "look" do Kumo**, e a paleta do post sai das cores dele.

## Personagem
Camaleão. Geométrico e facetado, cabeça com cristas, cauda espiralada, manchas no corpo. Poses reais em `conteudo/templates/kumo/` (pose1 a pose4, por família).

## Regra 60 / 30 / 10 (as cores do Kumo mandam)
| Parte do Kumo | Peso | Uso no post |
|---|---|---|
| **Corpo** | 60% | cor dominante do personagem, escolhida para contrastar com o fundo |
| **Manchas** | 30% | formas de apoio, detalhes grandes |
| **Contorno e olhos** | 10% | destaque pequeno e nítido |

Barriga, branco do olho e pupila ficam como no original, nas quatro famílias.

## As 4 famílias
O nome é o fundo da família; a cor é o look do Kumo nela.

| Família | Fundo (chapado) | Texto | Destaque | Look do Kumo: corpo / manchas / contorno+olhos |
|---|---|---|---|---|
| **Noite** | `#241a38` | creme `#fff3df` | amarelo `#f3c74f` | `#9a6bff` / `#3fb97d` / `#f3c74f` |
| **Tecnologia** | `#1d3fd0` | creme `#fff3df` | amarelo `#ffc83d` | `#ffc83d` / `#ff7a1a` / `#14123a` |
| **Creme** | `#f6ead3` | noite `#241a38` | coral `#e0544b` | `#2f6bff` / `#19c3d8` / `#e0544b` |
| **Rosa** | `#ff5c8a` | noite `#241a38` | noite (bloco) com amarelo `#f3c74f` | `#3fb97d` / `#17704c` / `#f3c74f` |

Uso: Noite para bastidores e processo; Tecnologia para inteligência artificial; Creme para curiosidades e explicações; Rosa para humor e novidades.

## Regras
1. O corpo do Kumo nunca é parecido com o fundo. Sem contraste, ele some.
2. Texto: creme em fundo escuro, noite em fundo claro. A palavra-chave vai num bloco de cor (a cor de destaque da família).
3. Um look por peça; em carrossel, todos os slides no mesmo look.
4. Só estas 4 famílias na rotina. Família nova só com função clara.
5. Fixos em todos os looks: silhueta, cabeça geométrica, cristas, cauda, proporções, manchas, logo, tipografia e layout.
6. Antes de publicar, checar contraste: texto, contorno e olhos contra o fundo.
7. Sem produtos, afiliados ou vendas. CTA só de interação (seguir, curtir, comentar, salvar, compartilhar) ou nenhum.

## Tipografia
- Títulos: Anybody 850 (ou 900 em capas), largura 112 a 150%.
- Texto: Archivo 500 a 700.
- Dois tamanhos por peça, no máximo três.

## Voz
Português do Brasil, frases curtas, direto, um assunto por peça. Tom de descoberta: o Kumo mostra o que achou sobre o mundo humano.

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
