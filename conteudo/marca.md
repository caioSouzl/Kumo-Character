# Kumo: marca

## Direção oficial: Biotech Editorial
Natureza geométrica + tecnologia + design editorial + personalidade. O post tem que parecer feito dentro do universo onde o Kumo vive: nem infantil, nem 100% tech.

Características: fundos com degradês suaves ou cor sólida; formas geométricas grandes e simples; folhas estilizadas sem detalhe; elementos tech discretos (hexágonos, trilhas de circuito); título grande, arredondado e expressivo; Kumo integrado à composição; bastante espaço livre para texto.

## Os 4 estilos (cada um com uma família de cor)
| Estilo | Para quê | Família de cor | Fundo | Elementos |
|---|---|---|---|---|
| **A. Editorial natural** | curiosidades, explicações | Creme | degradê `#f6ecd3` → `#cfe6bf` | folhas geométricas verdes, círculo amarelo |
| **B. Biotech futurista** | IA, ciência, tecnologia | Tecnologia | degradê `#0a1a4a` → `#1d3fd0` | hexágonos finos, trilha de circuito amarela, fichas |
| **C. Pop geométrico** | listas, humor, descobertas | Rosa | sólido `#ff5c8a` | círculos e blocos grandes, destaque em bloco noite |
| **D. Editorial premium** | apresentações, especiais | Noite | sólido `#241a38` | círculo de halo, moldura fina dourada |

Oficial: Biotech Editorial (A e B como base). Segunda linguagem: Pop geométrico (C), só para conteúdo descontraído. Exemplos: `conteudo/templates/biotech/` (`post-a.png` a `post-d.png`, fonte `p.html`). Carrossel de referência misturando os estilos: `conteudo/carrosseis/polvo/`.

## Ideia central e regra 60 / 30 / 10
O Kumo é feito para mudar de cor. **Cada peça é um "look" do Kumo**, e a paleta sai das cores dele.

| Parte do Kumo | Peso | Uso no post |
|---|---|---|
| **Corpo** | 60% | cor dominante do personagem, escolhida para contrastar com o fundo |
| **Manchas** | 30% | formas de apoio, detalhes grandes |
| **Contorno e olhos** | 10% | destaque pequeno e nítido |

Barriga, branco do olho e pupila ficam como no original.

## As 4 famílias de cor (look do Kumo)
| Família | Fundo | Texto | Destaque | Kumo: corpo / manchas / contorno+olhos |
|---|---|---|---|---|
| **Noite** | `#241a38` | creme `#fff3df` | amarelo `#f3c74f` | `#9a6bff` / `#3fb97d` / `#f3c74f` |
| **Tecnologia** | `#1d3fd0` (degradê com `#0a1a4a`) | creme `#fff3df` | amarelo `#ffc83d` | `#ffc83d` / `#ff7a1a` / `#14123a` |
| **Creme** | `#f6ead3` (degradê com `#cfe6bf`) | verde-noite `#17382a` | amarelo `#f3c74f`, verde `#2f7a4f` | `#2f6bff` / `#19c3d8` / `#e0544b` |
| **Rosa** | `#ff5c8a` | noite `#241a38` | amarelo `#f3c74f` sobre bloco noite | `#3fb97d` / `#17704c` / `#f3c74f` |

## Papéis do Kumo (variar para os posts não ficarem iguais)
- **Apresentador:** ao lado do título (estilo A).
- **Explorador:** interage com objetos e elementos gráficos (estilo B).
- **Comentarista:** pequeno, com balão em Shantell Sans (estilo C).
- **Personagem principal:** ocupa boa parte do post, em publicações especiais (estilo D).
Não pôr o Kumo em todos os espaços; em carrossel, nem todo slide precisa dele.

## Fixo x variável
- **Fixo:** Fredoka nos títulos, formas geométricas, estilo do Kumo (renders reais), símbolo da marca (espiral da cauda + "kumo"), composição limpa.
- **Variável:** cor de fundo, degradês, folhas e circuitos, texturas, cenários e objetos.

## Tipografia (substitui Anybody/Archivo)
| Fonte | Função |
|---|---|
| **Fredoka** 600/700 | títulos e chamadas (assinatura da marca); palavra-chave em bloco de cor arredondado |
| **Nunito** 600/800 | textos e explicações |
| **Shantell Sans** 500/600 | comentários, observações, frases descontraídas |
| **TikTok Sans** 600 | informações auxiliares: tag do canto, créditos, legendas de foto |

Dois tamanhos grandes por peça, no máximo três. Todas no Google Fonts.

## Regras
1. O corpo do Kumo nunca é parecido com o fundo. Sem contraste, ele some.
2. Texto: creme em fundo escuro, escuro em fundo claro. Palavra-chave num bloco arredondado da cor de destaque.
3. Um look por peça; em carrossel, a família de cor pode mudar entre slides só se o símbolo, as fontes e a estrutura se mantiverem (ex.: carrossel do polvo: B, A, C, D).
4. Fotos só como figuras editoriais: cantos arredondados, crédito pequeno em TikTok Sans. Usar apenas imagens de domínio público/CC0/CC BY (crédito obrigatório em CC BY).
5. Antes de publicar, checar contraste e sobreposição (título, Kumo, balão).
6. Sem produtos, afiliados ou vendas. CTA só de interação (seguir, curtir, comentar, salvar, compartilhar) ou nenhum.

## Voz
Português do Brasil, frases curtas, direto, um assunto por peça. Tom de descoberta: o Kumo mostra o que achou sobre o mundo. Linhas: curiosidades, inteligência artificial e outros.

---
# Histórico (substituído pelo Biotech Editorial)
O que vem abaixo é o sistema anterior (fundo chapado, Anybody + Archivo). Fica só como referência dos templates antigos.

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
