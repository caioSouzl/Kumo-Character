# Assinatura animada do Kumo

Brand mark animado: o ícone surge, pisca, inclina a cabeça e fica parado,
pronto para virar marca d'água. Status: **protótipo, aguardando aprovação**.

## Arquivos

| Arquivo | O que é |
|---|---|
| `assinatura.html` | Arquivo-fonte da animação, com painel de controle. Abra no navegador. |
| `icones.js` | Os 10 ícones vetorizados (usados pela animação). |
| `icones/kumo-icone-NN.svg` | Os 10 ícones em SVG, cor única, fundo transparente. |
| `ferramentas/vetorizar.py` | Refaz os SVGs a partir da prancha de referência. |
| `ferramentas/render.cjs` | Exporta a animação em sequência PNG. |
| `prototipo/` | Prévia MP4, WebM com transparência, storyboard e PNG estático. |

## Controles (painel ou URL)

`assinatura.html?icone=6&cor=verde&modo=solido&posicao=inf-dir&tamanho=11&velocidade=1.2`

- `icone`: 1 a 10 (só o 6 pisca por enquanto; os outros surgem e inclinam)
- `cor`: `preto`, `branco`, `verde`, `livre` (+ `corLivre=#rrggbb`)
- `modo`: `vazado` (1 cor) ou `solido` (olhos preenchidos e contorno claro; legível em qualquer fundo)
- `fundo`: `claro`, `escuro`, `transparente`
- `formato`: `1:1`, `9:16`, `16:9`
- `posicao`: `centro`, `inf-dir`, `inf-esq`, `sup-dir`, `sup-esq`
- `tamanho`, `margem` (% do lado menor), `velocidade` (0.5 a 2), `opacidade` (final)

A linha do tempo fica no objeto `TEMPO` dentro de `assinatura.html`.

## Exportar

```sh
cd ferramentas
node render.cjs quadros "fundo=transparente&modo=solido" 30
ffmpeg -framerate 30 -i quadros/q%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p \
  -b:v 0 -crf 28 -auto-alt-ref 0 kumo-assinatura.webm
ffmpeg -framerate 30 -i quadros/q%04d.png -c:v prores_ks -profile:v 4444 \
  -pix_fmt yuva444p10le kumo-assinatura.mov
```
