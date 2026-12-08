# Cartilha de criação: Kumo

Guia prático para montar uma peça do Kumo do zero. Complementa `marca.md` (identidade) e `formatos.md` (medidas).

## 1. Antes de começar
1. Escolha o **formato** (feed, carrossel, Reels, TikTok, YouTube).
2. Escolha a **linha**: curiosidade, inteligência artificial ou outros.
3. Escolha a **família**: Noite (bastidores), Tecnologia (IA), Creme (curiosidade, listas), Rosa (humor, novidades).
4. Escreva o **brief** em uma linha: `FORMATO · FAMÍLIA · TEMA · CTA`.

## 2. Estrutura do post (feed 1080×1350)
Use o template `conteudo/templates/post-4x5.html`, ou os layouts `post-grid-3x3.html` e `post-capa.html`.

| Área | Medida | Conteúdo |
|---|---|---|
| Margem | 64 a 72 px em todos os lados | nada encosta na borda |
| Topo | altura ~150 px | logo "kumo" à esquerda, número "01/08" à direita |
| Bloco do título | 580 a 936 px de largura | título em 2 a 4 linhas |
| Kumo | 500 a 760 px de altura | canto inferior direito, cortado pela borda se quiser força |
| Rodapé | 64 px da base | CTA ou arrasta/segue |

**Regra de ouro:** título e Kumo não se sobrepõem. Se o título passar para a área do Kumo, reduza a fonte ou a altura do Kumo.

## 3. Tipografia
- **Título:** Anybody 850, largura 112 a 122%. Em capas, até 900 e 150%.
- **Texto:** Archivo 500 (corpo) e 700 (rótulos e CTA).
- **Tamanhos:** título 92 a 132 px, texto 30 a 38 px, rótulo 26 a 28 px. No máximo 3 tamanhos por peça.
- **Destaque:** uma palavra-chave por título, num bloco da cor de destaque da família.
- **Legível no celular:** nada abaixo de 26 px.

## 4. Cor (regra 60/30/10)
Cada peça tem um fundo chapado (sem degradê) e o Kumo com o look da família.

| Família | Fundo | Texto | Destaque | Kumo: corpo / manchas / contorno e olhos |
|---|---|---|---|---|
| Noite | `#241a38` | `#fff3df` | `#f3c74f` | `#9a6bff` / `#3fb97d` / `#f3c74f` |
| Tecnologia | `#1d3fd0` | `#fff3df` | `#ffc83d` | `#ffc83d` / `#ff7a1a` / `#14123a` |
| Creme | `#f6ead3` | `#241a38` | `#e0544b` | `#2f6bff` / `#19c3d8` / `#e0544b` |
| Rosa | `#ff5c8a` | `#241a38` | bloco `#241a38` com texto `#f3c74f` | `#3fb97d` / `#17704c` / `#f3c74f` |

- Corpo ocupa ~60% da cor do Kumo, manchas ~30%, contorno e olhos ~10%.
- Barriga, branco do olho e pupila ficam como no original.
- **Faixa de cartela** (opcional, assinatura): uma barra de 64 px na base, dividida em 60/30/10 com as cores do Kumo.

## 5. Kumo
- Use sempre as poses em `conteudo/templates/kumo/` (pose1 a pose4, por família).
  - pose1: parado, 3/4 (padrão)
  - pose2: cabeça erguida, olhar pra cima (curiosidade, IA)
  - pose3: braços abertos (fecho, CTA de seguir)
  - pose4: perfil com cauda (explicação, humor)
- Sombra suave embaixo, sem chão.
- Nunca deforme, gire ou recolora fora das famílias.

## 6. Carrossel (1080×1350, 6 a 10 slides)
1. **Slide 1:** gancho, título grande + Kumo.
2. **Meio:** um ponto por slide, mesma grade e mesma família.
3. **Penúltimo:** resumo.
4. **Último:** CTA de interação (seguir, salvar, comentar).

Contador "02 / 08" no topo e "arrasta →" no rodapé dos slides de 1 a 7.

## 7. Vídeo vertical (Reels, TikTok, Shorts, 1080×1920)
- Gancho em 0 a 3 s, o primeiro quadro já funciona como capa.
- Legenda embutida dentro da zona segura: topo 14%, base 25 a 35%, lados 6 a 15%.
- Entrega em blocos de 1 a 3 s.
- CTA de interação só no fim, ou nenhum.

## 8. CTA e legenda
- **CTA:** um por peça. Seguir, comentar (com pergunta clara), salvar (conteúdo para rever), compartilhar, ou nenhum.
- **Legenda:** linha 1 gancho; linhas 2 e 3 valor; CTA; 3 a 5 hashtags.
- Proibido: produto, afiliado, venda, promessa de dinheiro, entrega por comentário ou DM.

## 9. Checklist antes de publicar
- [ ] Brief completo e uma família só
- [ ] Título e Kumo sem sobreposição
- [ ] Texto legível a 26 px ou mais
- [ ] Contraste: texto, contorno e olhos contra o fundo
- [ ] Um CTA só, de interação
- [ ] Formato e zona segura conferidos
- [ ] Sem promessa que não dá para verificar

## 10. Exemplos prontos
- `conteudo/templates/exemplo-4-familias.png`: as quatro famílias no layout 4×5.
- `conteudo/templates/exemplo-grid-3x3.png`: layout com grade.
- `conteudo/templates/exemplo-capa.png`: layout de capa de revista.
- `conteudo/carrosseis/ia-preve/`: carrossel de 7 slides da família Tecnologia.
