# Lettering KUMO em 3D (kinetic typography)

Animação de 10 s do lettering KUMO em vidro verde, no estilo Frutiger Aero:
partículas e circuitos desenham as letras, elas ganham volume, a natureza
cresce em volta e o logo termina parado, centralizado e legível.

- **Formato:** 16:9, 3840×2160 (4K) e 1920×1080, 30 fps, 10 s.
- **O "o" não tem o espiral** (pedido do Caio): virou um anel limpo.
- **A ponta direita do "u" tem a leve curva da referência:** sobe suave pela
  esquerda, fica quase reta no topo e desce num canto mais justo à direita.
  Não é um semicírculo; a curva foi medida no contorno da referência (erro
  médio abaixo de 1 px).
- As letras são vetores refeitos da referência aprovada e renderizados em 3D
  de verdade (three.js). Não há imagem gerada por IA: formas, proporções e
  cores não deformam em nenhum quadro.

## Arquivos

| Arquivo | O que é |
|---|---|
| `final/mp4/kumo-lettering-4k.mp4` | Vídeo final em 4K (H.264, BT.709). |
| `final/mp4/kumo-lettering-1080p.mp4` | O mesmo em 1080p, para redes e prévias. |
| `final/png/kumo-lettering-final-4k.png` | Último quadro (composição final) em 4K. |
| `final/png/kumo-lettering-final-1080p.png` | O mesmo em 1920×1080. |
| `final/svg/kumo-lettering.svg` | Lettering em vetor (sem espiral), verde com o creme do "u". |
| `lettering.html` + `cena.js` | A animação em si. Abra por um servidor local. |
| `dados/letras.json` | Contornos das letras (coordenadas da referência, 2126×740). |
| `dados/cor-letras.png`, `dados/sdf-letras.png` | Cor medida na referência e distância até a borda de cada letra. |
| `ferramentas/vetorizar.py` | Refaz `letras.json` a partir da imagem de referência. |
| `ferramentas/mapas.py` | Refaz os dois mapas a partir da referência. |
| `ferramentas/svg.py` | Gera o SVG a partir de `letras.json`. |
| `ferramentas/render.cjs` | Exporta quadros ou vídeo (Chromium sem tela). |
| `ferramentas/exportar.sh` | Refaz tudo de uma vez: `sh exportar.sh <referencia.png>`. |

A imagem de referência não fica no repositório (está em Referências, no Drive).

## Linha do tempo

| Tempo | O que acontece |
|---|---|
| 0–2 s | Fundo creme. Pontos de luz verde surgem, linhas de circuito acendem e as partículas voam até desenhar o contorno das letras. |
| 2–4 s | K, U, M e O se enchem de vidro verde, um por vez, e ganham volume. A câmera se aproxima devagar. Os circuitos de fundo somem. |
| 4–6 s | Vinhas, folhas e fios crescem em volta; circuitos de luz correm dentro das letras; gotas e bolhas aparecem. |
| 6–8 s | Uma faixa de luz atravessa KUMO, uma estrela brilha no fim e a câmera para de frente. |
| 8–10 s | Os enfeites secundários baixam, o logo fica parado no centro e um pulso suave de luz passa pelas letras. |

Os tempos ficam em `cena.js`: `T_CONT` (contornos), `T_ENCHE` (vidro), as
chamadas de `folha(...)`, `bolha(...)` e a função `renderAt(t)`.

## Ver e exportar

```sh
# prévia no navegador (em brand/lettering/)
python3 -m http.server 8000
# abra http://localhost:8000/lettering.html   (?t=9.9 mostra um instante)

# quadros soltos para conferir
cd ferramentas
node render.cjs --w 1920 --h 1080 --quadros 1,3,5,7,9.9 --saida ./provas

# vídeo 4K
node render.cjs --w 3840 --h 2160 --video kumo-4k.mp4 --fps 30 --trabalhadores 2 --crf 16
```

O render usa o Chromium do Playwright com WebGL por software (SwiftShader) e
a mesma versão do three.js da página (0.187.0). Cada quadro é desenhado por
`window.renderAt(t)`, então o resultado é sempre igual.

## Cores e material

- Verde de cada ponto da letra medido na própria referência (`cor-letras.png`).
- Creme do "u": claro no topo da haste (`#f1e5b8`), cáqui no meio da tigela e
  oliva embaixo; na curva de baixo à esquerda ele se funde no verde, sem corte.
  As cores da tigela foram medidas na referência ângulo a ângulo.
- Fundo: `#FCF6E8`.
- Vidro: material físico com verniz, iridescência leve e reflexo de um estúdio
  com caixas de luz; as laterais refletem verde, não cinza.

## Geometria 3D

- Cada letra é extrudada com bisel arredondado de 11 px (`ExtrudeGeometry` do
  three.js).
- A face da frente é refeita por `refazTampas` (em `cena.js`). O three.js
  triangula essa face sobre o contorno recuado 11 px; onde uma curva fecha mais
  que isso, o contorno recuado se cruza e a triangulação sai errada (o "m"
  ficava com os vãos entre as pernas preenchidos). A função desfaz esses
  cruzamentos antes de triangular; as laterais e o bisel não mudam.
