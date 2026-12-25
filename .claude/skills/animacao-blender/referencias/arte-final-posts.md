# Do desenho 2D à arte final animada (estudo de caso)

**Fonte:** vídeo de @phvortt no TikTok (2 min 47 s, em português), mandado pelo Caio em 10/12. É uma fanart 3D de Cider (jogo Absolum) para um concurso, do modelo até a arte final animada. Mesmo autor do vídeo de UVs quadradas (`uv-quadradas.md`).

## O processo, na ordem
1. **Referências:**
   - juntou o máximo de imagens do jogo;
   - a arte conceitual não tinha vistas neutras de todos os lados, então modelou por cima de várias poses.
2. **Corpo assimétrico:** modelou um lado, aplicou o Mirror e então mudou o outro lado à mão.
3. **Rig cedo:** o rig veio logo depois do modelo, porque a peça difícil (o braço mecânico) definia o resto.
4. **Braço em segmentos que esticam como gancho:**
   - um osso para o antebraço;
   - um osso por segmento, filho do antebraço;
   - uma corrente de ossos para cada corda entre os segmentos. Elas são filhas da raiz do rig e ficam presas aos segmentos por restrições, então esticam quando os segmentos se afastam.
5. **UVs quadradas e pintura à mão (Substance Painter):** com as faixas retas na UV, a borda escura das peças vira um retângulo preto pintado de uma vez, sem passar o pincel à mão.
6. **Material simples:** só a cor base (sem shader especial) e o contorno. O estilo do jogo é chapado e não pedia mais.
7. **Composição:**
   - passou bastante tempo buscando poses de referência;
   - escolheu uma pose que mostra a peça mais trabalhada (o braço) e o corpo inteiro: o personagem no ar, prestes a agarrar alguém.
8. **Splash art animada:** em vez de uma imagem parada, fez um loop curto, como as artes animadas de capa de jogo.
   - desenhou à mão (no GIMP) 4 quadros de um elemento 2D (a lâmina girando) e colou sobre o 3D;
   - fez o fundo à mão, no estilo do jogo: céu, lua, árvores e inimigos em primeiro plano;
   - montou tudo no DaVinci Resolve.

## No Kumo
- **Posts animados:** o formato de splash art animada serve bem para os reels do Kumo.
  - Uma pose forte com um loop pequeno: respirar, a cauda balançando, um piscar.
  - Elementos 2D desenhados por cima: brilhos, linhas de movimento, um smear (ver as etapas em `SKILL.md`).
  - Fundo próprio no estilo dele.
  - Custa bem menos que uma animação inteira.
- **Escolha da pose:** pose de referência primeiro, pensada para mostrar o que o Kumo tem de melhor (olhos, língua, cauda), não só o corpo parado.
- **Material:** o Kumo já segue a linha "cor chapada e contorno" (emissão e casca marrom). Não precisa de shader especial para os posts.
- **Correntes que esticam:** a técnica dos segmentos ligados por cordas presas por restrições serve para acessórios ou para a língua, se um dia ela precisar esticar em partes. Hoje a língua usa 12 ossos e desliza.
- **Assimetria:** para acessórios só de um lado (lenço, bolsa), faça o lado espelhado, aplique o Mirror e depois edite. Não modele os dois lados do zero.
