# Kumo: regras para gerar vídeo (Reels, TikTok, Shorts)

Aprendido do reel de @robertmckeaveney (Instagram, 380 mil curtidas): "tudo tem um lugar na tela". Lido em 2026-12-16: vídeo vertical 720×1280, 23 s. Resumo do que ele ensina e como usamos.

## O que o vídeo ensina
1. **Linha dos olhos no terço de cima** (≈ 21% da altura). Nunca no meio da tela.
2. **Legenda na altura do peito/centro** (≈ 52 a 58%), nunca embaixo, onde ficam os botões e a descrição.
3. **Imagens e elementos no miolo** da tela; nunca nas bordas.
4. **Zona vermelha (evitar):** topo, base e as duas laterais, por causa dos botões e da descrição do app.
5. Resultado: cada elemento tem seu espaço e o vídeo parece mais profissional.

Na demonstração dele a área livre vai de ~14% a 86% na largura e ~11% a 83% na altura.

## Como aplicamos no Kumo (usar a mais restritiva entre ele e `formatos.md`)
Quadro 1080×1920:
| Elemento | Onde |
|---|---|
| Linha dos olhos / rosto / olhos do Kumo | ≈ 21% do topo (y ≈ 410) |
| Legenda embutida | faixa de 52 a 58% (y ≈ 1000 a 1115), centralizada, palavra por palavra |
| Texto, gráficos, Kumo | dentro de: topo 14% (y ≥ 270), base 35% (y ≤ 1250), lados 14% (x de 150 a 930) |
| Botões / descrição | nada importante na base 35% nem na lateral direita (TikTok: 15%) |

Overlay para conferir qualquer frame: `conteudo/templates/zona-segura-video.png` (1080×1920, transparente: vermelho = evitar, verde = livre, linha vermelha = olhos, faixa amarela = legenda).

## Checklist antes de gerar/publicar
1. Mapeei olhos/Kumo, legenda e elementos nas posições acima?
2. Sobrepus o overlay num frame e nada importante cai no vermelho?
3. Legenda fora da base (nunca colada embaixo)?
4. Entrega em blocos de 1 a 3 s, 1 CTA de interação só (ver `formatos.md`).
5. Fontes: Fredoka na legenda de destaque, Nunito no apoio (ver `marca.md`).

## Para vídeo gerado (Kumo animado / IA)
- Compor o quadro já com essas zonas: Kumo com a cabeça perto de 21% do topo, corpo no miolo; nunca cortado pela base.
- Planejar o espaço da legenda (52 a 58%) livre de detalhes que concorram com o texto.
- Se o gerador de vídeo cortar ou mudar a proporção, reenquadrar em 1080×1920 e rechecar com o overlay.
