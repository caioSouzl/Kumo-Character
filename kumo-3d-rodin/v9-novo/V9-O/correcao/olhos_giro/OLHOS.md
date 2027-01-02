# Olhos que se movem

30/12. **Em avaliação: protótipo para o Caio e o Codex criticarem.** Tudo está na cópia `experimental/kumo_v9_O_exp_e1e13_olhos_giro.blend` (md5 `4fff63289ba697e9efccb171072ebba9`), feita do e1e13. O oficial e o estúdio não mudaram.

**O pedido do Caio:** mover o olho por todo o globo ocular sem mudar a pupila nem a íris. A pontinha branca é o reflexo da luz.

![Hoje e novo](1_olhar.jpg)

O vídeo `olhar.mp4` mostra a frente e o lado esquerdo: direita, esquerda, cima, baixo e uma piscada. Esquerda e direita são sempre as do Kumo.

## Como é hoje

- Íris, pupila e reflexo são **tinta** na cabeça. Os ossos `olho.L/R` existem, mas não movem nada.
- **O globo já é quase uma esfera.** Raio de 258 mm no esquerdo e 248 no direito, com erro médio de 2 mm.
- **A cavidade já existe:** em volta do globo, a pele é mais alta. Uma íris que gira some sozinha atrás da borda.
- Os ossos dos olhos estão fora do centro: 50 mm no esquerdo e 137 no direito.
- Nove animações já têm olhar gravado (até 7,9°), que hoje não aparece.

## O que o protótipo faz

1. **Globo limpo:** embaixo da íris entra a cor do lado oposto do próprio olho.
2. **Íris com pupila:** uma peça fina, com os pixels de hoje, que gira em volta do centro do globo. Só foi completado o pedaço do anel que ficava encostado na borda.
3. **Reflexo:** outra peça, presa à cabeça. Um controle, `brilho.L/R`, diz quanto ela segue o olho.
4. **Ossos:** `olho.L/R` foram para o centro de cada globo. O controle `controle_olhar` continua valendo 11° por unidade e agora chega a 5 unidades (era 1).
5. **Globo mais redondo:** 106 pontos do globo desceram até 7,5 mm, para não furar a íris.

## Medidas

| Medida | Resultado |
|---|---|
| Mudança na forma da íris ao girar | 0,0005 mm |
| Íris ou reflexo furando a pálpebra na piscada (15 olhares, 7 quadros) | 0 pontos |
| Pupila à mostra com o Kumo parado | esquerdo: 95%; direito: 100% |
| Pixels pintados na textura do Kumo, só nos olhos | 58.022 |

**Quanto cada olho gira antes de esconder a pupila** (medido com os ossos; o controle vai até 44°):

| Olho | Direção | 60% à mostra | 30% à mostra |
|---|---|---|---|
| Esquerdo | Para o nariz | 9° | 18° |
| Esquerdo | Para fora | 44° ou mais | 44° ou mais |
| Esquerdo | Cima / baixo | 24° / 27° | 39° / 42° |
| Direito | Para o nariz | 13° | 23° |
| Direito | Para fora | 44° ou mais | 44° ou mais |
| Direito | Cima / baixo | 28° / 30° | 42° / 44° ou mais |

As diagonais estão em `medidas/alcance.json`. A pupila já fica perto do nariz com o Kumo parado, e por isso some rápido para esse lado.

**Correção (30/12):** a primeira versão trazia faixas calculadas por uma conta aproximada, e não pelo osso. O Codex apontou o erro. Na mesma revisão, o Claude viu que a imagem trazia esquerda e direita trocadas. Os dois foram corrigidos; o modelo não mudou.

Contra o e1e13, mudam as três imagens, os quatro ossos do olhar, o limite de dois deles e 106 pontos do globo. Entram as duas peças, quatro imagens da íris e dois ossos do reflexo. Pesos, animações e os outros pontos são iguais.

## O que ainda incomoda

- **Borda facetada:** perto da pele, o recorte da pupila mostra as quinas da malha. No olho esquerdo parado, até 5 mm de malha cobrem 5% da pupila.
- **Os dois olhos giram o mesmo ângulo.** Olhando muito para um lado, a pupila de um deles quase some. A tabela acima serve de base para limites separados.
- **Reflexo parado:** quando a pupila se afasta, ele fica sobre a parte clara.
- **Kumo parado muda um pouco:** o contorno da íris perto do nariz ficou mais visível.
- **Não testado:** Godot, a página do estúdio, as 9 animações com olhar e a distância mínima entre a íris (1,3 mm acima do globo) e o globo vista de longe.

## Outros caminhos

| Caminho | A favor | Contra |
|---|---|---|
| **Peça que gira (este)** | Forma fixa, funciona em Blender, Godot e Roblox sem programa especial | Duas peças a mais; o recorte depende da malha da borda |
| Pintura calculada na tela (shader) | Recorte perfeito, sem peças novas | Um programa para cada lugar (Blender, Godot, página); não vai para o Roblox |
| Deslizar a textura (UV) | Leve | Deforma a pupila perto da borda |
| Globo inteiro girando | O mais realista | Em novembro, no v8, a beirada da esfera saía da pele; o Caio preferiu o globo parado e só a íris girando |

## Arquivos

- Números em `medidas/`: `globos.json`, `olhos.json`, `alcance.json`, `piscada.json` e `conferencia.json`.
- Scripts em `kumo-3d-rodin/v9-novo/src/olhos_giro/`: `desenrolar.py`, `pintar.py`, `montar.py`, `medir.py`, `alcance.py`, `fotos.py` e `video.py`.
