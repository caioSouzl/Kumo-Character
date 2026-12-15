# Assinatura animada do Kumo

Brand mark animado: o ícone surge, pisca, inclina a cabeça e fica parado,
pronto para virar marca d'água. Status: **aprovado**. Ícone principal: 6.
Os outros 9 ícones têm o mesmo conjunto de versões em `final/outros-icones/`.

## Arquivos

| Arquivo | O que é |
|---|---|
| `assinatura.html` | Arquivo-fonte da animação, com painel de controle. Abra no navegador. |
| `icones.js` | Os 10 ícones vetorizados (usados pela animação). |
| `icones/kumo-icone-NN.svg` | Os 10 ícones em SVG, cor única, fundo transparente. |
| `ferramentas/vetorizar.py` | Refaz os SVGs a partir da prancha de referência. |
| `ferramentas/render.cjs` | Exporta a animação em sequência PNG. |
| `final/webm/` | Animações com fundo transparente (WebM VP9 com alpha). |
| `final/mov/` | As mesmas em MOV ProRes 4444 com alpha. Fora do Git (pesado); cópia no Drive. |
| `final/svg/`, `final/png/` | Ícone estático em preto, branco, verde e sólido (PNG 1024 px). |
| `final/marca-dagua/` | Quadro final da marca d'água 9:16 e 16:9, para esticar no editor. |
| `final/outros-icones/icone-NN/` | Mesmas pastas e versões para os ícones 1 a 10 (exceto o 6). |
| `ferramentas/exportar.sh` | Refaz todas as versões de um ícone de uma vez: `sh exportar.sh 3`. |
| `prototipo/` | Prévia e storyboard aprovados. |

## Controles (painel ou URL)

`assinatura.html?icone=6&cor=verde&modo=solido&posicao=inf-dir&tamanho=11&velocidade=1.2`

- `icone`: 1 a 10. Os ícones com olhos piscam; 5 e 9 (espirais) giram ao entrar e pulsam. O movimento de cada um fica em `MOVIMENTO`.
- `cor`: `preto`, `branco`, `verde`, `livre` (+ `corLivre=#rrggbb`)
- `modo`: `vazado` (1 cor) ou `solido` (olhos preenchidos e contorno claro; legível em qualquer fundo)
- `fundo`: `claro`, `escuro`, `transparente`
- `formato`: `1:1`, `9:16`, `16:9`
- `posicao`: `centro`, `inf-dir`, `inf-esq`, `sup-dir`, `sup-esq`
- `tamanho`, `margem` (% do lado menor), `velocidade` (0.5 a 2), `opacidade` (final)

A linha do tempo fica no objeto `TEMPO` dentro de `assinatura.html`.

## Versões

- **Assinatura 1:1**: preto, branco, verde (1 cor) e sólido (olhos preenchidos e contorno claro).
- **Assinatura 9:16 e 16:9**: sólido, centralizado.
- **Marca d'água 9:16 e 16:9**: sólido, canto superior esquerdo, 11% do lado menor, 85% de opacidade.
  A animação só acontece na entrada; depois use o PNG estático pelo resto do vídeo.
- A versão branca de 1 cor inverte os olhos (o vazado vira escuro). Em fundo escuro, prefira a sólida.

## Exportar

```sh
cd ferramentas
node render.cjs quadros "fundo=transparente&modo=solido" 30
ffmpeg -framerate 30 -i quadros/q%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p \
  -b:v 0 -crf 28 -auto-alt-ref 0 kumo-assinatura.webm
ffmpeg -framerate 30 -i quadros/q%04d.png -c:v prores_ks -profile:v 4444 \
  -pix_fmt yuva444p10le kumo-assinatura.mov
```
