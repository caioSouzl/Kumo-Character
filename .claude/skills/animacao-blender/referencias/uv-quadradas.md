# UVs quadradas (técnica do Guilty Gear Xrd)

**Fonte:** vídeo de @phvortt no TikTok (1 min 27 s), mandado pelo Caio em 09/12. O vídeo mostra um personagem dele (Cider) e cenas de Guilty Gear.

## O problema
- Toda textura é uma imagem de pixels (bitmap).
- Uma linha pintada curva ou na diagonal fica serrilhada de perto. Uma linha reta, na horizontal ou na vertical da textura, fica limpa.
- Textura gigante (4K) resolve, mas pesa no jogo.

## A técnica (Arc System Works)
- As ilhas da UV viram **retângulos alinhados com a imagem**: cada fileira de faces vira uma faixa reta na UV.
- As linhas desenhadas na textura (vincos, dobras, costuras) são pintadas **retas**, na horizontal ou na vertical, sobre essas faixas.
- No modelo, a linha aparece curva, mas na textura ela é reta: sem serrilhado, mesmo em textura pequena (o vídeo compara 512, 1024, 2048 e 4096).

## O custo
- **Formato da linha vem da malha:** para uma linha ter uma curva específica, é preciso pôr arestas (geometria a mais) exatamente ali e entortar a malha.
- **Distorção interna forte:** a UV esticada em retângulo deforma o miolo da ilha; às vezes é preciso mexer na malha para compensar.

## Como fazer no Blender
- **Complemento gratuito:** o vídeo indica um que transforma a ilha em quadrados com um botão.
- **Sem complemento:**
  1. na UV, deixe uma face da ilha como um quadrado reto;
  2. com ela ativa, use **Follow Active Quads**, que alinha a ilha inteira a ela.
- **Triângulos atrapalham:** ilhas com triângulos não alinham sozinhas e precisam de ajuste à mão.

## No Kumo
- **Textura oficial:** a textura do Kumo (`kumo_quad_diffuse.png`) é oficial e não pode mudar. A técnica só valeria para uma **camada nova de linhas** por cima, ou para peças novas (roupa, acessório).
- **Bordas da palma:** a borda serrilhada da palma não é desse tipo. Ela vem das faces da malha (cor por face), não dos pixels da textura. Quem resolve é a malha mais fina ou uma textura própria da mão com UV quadrada.
- **Onde ajudaria:** linhas desenhadas que aparecem de perto nos posts, como as separações dos dedos, a linha da boca e marcas na barriga, numa textura de linhas com UV quadrada.
- **Contorno marrom:** é uma casca de malha, não textura. Não pixeliza, e a técnica não se aplica a ele.
