# Etapa 7, item 1: junções A, B, C e D (investigação experimental)

Nada foi incorporado ao e1e6. O e1e6 oficial continua com md5 `9ab48cd424d56030b1ed147b5b597e55`. Só mudaram pesos, em cópias.

## O que foi feito
Cada junção recebeu a própria transição, sem transferência uniforme de pesos:
- A parte do braço (`braço / (braço + corpo)`) vira uma passagem suave pela malha (média dos vizinhos), num raio de 8 cm a partir da costura.
- Cada vértice mantém a proporção entre os seus ossos do corpo (peito, coluna, ombro).
- No máximo 4 ossos por vértice, e a soma de cada vértice não muda.

Ficaram presos em todas as variantes:
- O tronco abaixo do fundo da axila: é a correção 3b. Continua com peso de braço zero, então a barbatana não volta.
- Todo vértice com 2% ou mais de cabeça, pescoço, garganta, antebraço, mão, dedos, cauda ou coxa.
- Os restos pequenos desses ossos (antebraço ou pescoço abaixo de 2%) ficam exatamente iguais.

| Junção | Ossos | Regra |
|---|---|---|
| A, axila direita por trás | upper_arm.R × peito, ombro.R, coluna, quadril | Raio 8 cm; também o alto da peça do braço abaixo do fundo da axila (6 cm), com o braço nunca abaixo de 92% |
| B, axila esquerda pela frente | upper_arm.L × ombro.L, peito, coluna | Raio 8 cm |
| C, alto do ombro direito | upper_arm.R × ombro.R, coluna, peito | Raio 8 cm (z 0,95 a 1,08) |
| D, frente da axila direita | upper_arm.R × peito, ombro.R, coluna, quadril | Raio 8 cm |

Para A foram testadas 3 regras:

| Regra de A | Crônicas em A | Torção do tronco a 120° |
|---|---|---|
| A1: sem mexer na peça do braço | 3 | 59 |
| A2: braço até 85% na peça do braço | 1 | **68**, piora |
| **A (escolhida):** braço até 92% | 2 | 59, igual ao e1e6 |

## Números
Arestas do tronco de cima e dos braços (5 mm ou mais), nas 43 animações (1546 quadros). "Crônica" é uma aresta que estica mais de 100% em mais da metade dos quadros.

| | Original | e1e6 | A | B | C | D | **ABCD** |
|---|---|---|---|---|---|---|---|
| Arestas crônicas | 0 | 17 | 7 | 14 | 14 | 13 | **2** |
| Quadros com aresta >100% | 12 310 | 39 381 | 25 914 | 34 194 | 32 521 | 33 792 | **14 738** |
| Maior esticamento | 381% | 979% | 979% | 801% | 979% | 979% | **446%** |
| Quadros com aresta >30% | 64 681 | 123 648 | 137 955 | 124 072 | 113 065 | 123 316 | 124 737 |

Por foco: crônicas / quadros >100% / maior esticamento.

| Foco | Original | e1e6 | Só a variante do foco | ABCD |
|---|---|---|---|---|
| A | 0 / 1591 / 251% | 12 / 19 170 / 801% | 2 / 5738 / 402% | 2 / 5558 / 402% |
| B | 0 / 2115 / 307% | 3 / 10 521 / 979% | 0 / 5779 / 446% | 0 / 5779 / 446% |
| C | 0 / 0 / 71% | 2 / 6371 / 500% | 0 / 975 / 262% | 0 / 386 / 182% |
| D | 0 / 0 / 37% | 2 / 2257 / 479% | 0 / 702 / 255% | 0 / 368 / 182% |
| Resto do tronco | 0 / 8604 / 381% | 0 / 3319 / 315% | — | 0 / 3165 / 240% |

Animações pedidas: arestas×quadros acima de 100% / maior esticamento.

| Animação | Original | e1e6 | ABCD |
|---|---|---|---|
| Parado (beliscão em repouso) | 0 / 28% | 833 / 316% | 49 / 106% |
| O_Agachar | 1202 / 264% | 2352 / 801% | 1214 / 402% |
| Pular | 267 / 262% | 1046 / 979% | 400 / 431% |
| Comemorar | 851 / 342% | 1331 / 870% | 861 / 412% |

- Nenhuma das 43 animações tem mais arestas acima de 100% que no e1e6.
- **Efeito colateral:** em 7 animações aumentam as arestas esticadas entre 30% e 100%: Apontar, Boca_Abrir, Cair, O_Acenar, O_Agachar, O_Apontar e O_Mostrar, com 12% a 24% a mais.
  - É a passagem distribuída por mais arestas, em vez de rasgar numa só.
  - Não aparece no mapa como mancha cheia (vermelho cheio = 100%). Confira nas imagens.
- O vértice que mais se desloca em relação ao e1e6 é o 842, no fundo da axila direita: 66 mm no Parado e 118 mm no O_Agachar.
  - No e1e6, ele ia com o braço e rasgava a costura.
  - Agora acompanha a passagem.
  - Os outros vértices mudados se deslocam menos.

## Cruzamentos e contatos nas 43 animações
Pares de faces que se cruzam, somados em todos os quadros, no tronco de cima, nos ombros e na base da cabeça. Pares que já se cruzam em repouso ficam de fora (`src/juntas_ombro/cruzamentos.py`).

| | Original | e1e6 | A | B | C | D | ABCD |
|---|---|---|---|---|---|---|---|
| Pele dobrando na própria junta (<5 cm) | 6262 | 49 531 | 33 388 | 48 251 | 48 328 | 48 731 | **31 168** |
| Pele próxima (5 a 15 cm) | 9688 | 33 814 | 28 080 | 31 072 | 33 134 | 32 645 | **24 931** |
| Contato entre partes (>15 cm) | 3796 | 17 002 | 16 582 | 16 936 | 16 975 | 16 614 | **16 456** |
| Quadros com dobra local | 368 | 1544 | 1542 | 1501 | 1544 | 1544 | **1342** |

Nenhuma variante aumenta cruzamentos. A maior parte da diferença entre o original e o e1e6 continua. Ela vem das etapas 2 e 3b e dos focos E, F e G, que ficam para depois.

## Poses de teste (`investigar_cruzamentos.py`, mesma bateria das etapas 3 a 6)
Todas as poses deram o mesmo número que o e1e6, menos estas:

| Teste | Original | e1e6 | A | B | C | D | ABCD |
|---|---|---|---|---|---|---|---|
| Torção do tronco 120° (etapa 3c) | 60 | 59 | 59 | 59 | 59 | 59 | **59** (não piora) |
| Ombro D erguido 120° | 228 | 182 | 180 | 182 | 182 | 182 | 180 |
| Cotovelo D com braço erguido 120° | 86 | 79 | 77 | 79 | 82 | 79 | 77 |

C sozinha piora um pouco o cotovelo erguido (79 → 82). Na combinação, isso não aparece.

## Integridade (`integridade_variantes.json`, cada cópia × e1e6)
- Vértices, arestas, faces, UVs, materiais, modificadores, shape keys, drivers, ossos, constraints e as 43 ações estão idênticos.
- Cauda idêntica. Os 345 vértices de `thigh.L`, entre eles os 15 da base da cauda, estão idênticos.
- Cabeça idêntica.
- Pescoço, garganta, cotovelos (antebraço) e mãos também: nenhum desses grupos mudou.
- No máximo 4 ossos por vértice com peso acima de 0,0001. A soma dos pesos fica igual ao e1e6.
- Barbatana:
  - 0 vértices mudados no tronco abaixo do fundo da axila.
  - O peso de braço nesse tronco continua 0.
  - Na peça do braço abaixo do fundo da axila, 5 vértices passaram de upper_arm.R 1,00 para 0,92.

| Variante | Vértices mudados | Grupos | Altura (z) |
|---|---|---|---|
| A | 32 | spine, chest, shoulder.R, upper_arm.R | 0,888 a 0,993 |
| B | 37 | spine, chest, shoulder.L, upper_arm.L | 0,912 a 0,987 |
| C | 19 | spine, chest, shoulder.R, upper_arm.R | 0,955 a 1,080 |
| D | 18 | spine, chest, shoulder.R, upper_arm.R | 0,912 a 0,993 |
| ABCD | 85 | os seis acima | 0,888 a 1,080 |

## Imagens
Mesmos quadros e ângulos em todas as versões: Parado, O_Agachar q15 e Pular q14, com foto e mapa de esticamento. Linhas: original, e1e6, só a variante da junção e a combinação ABCD.
- `1_juncao_A.jpg`: axila direita por trás.
- `2_juncao_B.jpg`: axila esquerda pela frente.
- `3_juncao_C.jpg`: alto do ombro direito.
- `4_juncao_D.jpg`: frente da axila direita.

### O que as imagens mostram
- **A:**
  - No Pular, o rasgo escuro do fundo da axila diminui bastante.
  - No Parado, o beliscão fica menor, mas ainda aparece.
  - No O_Agachar, a forma muda pouco.
- **B:**
  - No Parado e no Pular, a mancha vermelha da frente da axila quase some.
  - As duas pontas no alto do ombro esquerdo no O_Agachar não mudam. Elas não são da junção B: são do foco G, que fica para depois.
- **C:**
  - No Parado, o calombo no alto do ombro some.
  - No O_Agachar, o bico esticado vira uma dobra escura sob o ombro. **Isto é uma deformação nova na vizinhança: confira com atenção.**
- **D:**
  - No O_Agachar e no Pular, a área esticada diminui.
  - No Parado, sobra um ponto pequeno de beliscão na frente da axila. No e1e6, ali havia uma faixa esticada.

## Arquivos
- `../../experimental/kumo_v9_O_exp_juncoes_ABCD.blend`: cópia do e1e6 com a combinação ABCD.
- As variantes isoladas não foram salvas como .blend. Os pesos estão em `variantes_pesos.json` (vértice → pesos novos). Para recriar uma cópia, rode `src/juntas_ombro/variantes.py` e depois `aplicar_pesos.py`.
- Medidas: `metricas.json`, `por_animacao.json`, `cruzamentos_43_animacoes.json`, `poses_teste.json` e `integridade_variantes.json`.
- Código em `src/juntas_ombro/`:
  - `matrizes.py` e `lbs.py`: deformação fora do Blender, igual à do Blender a 0,001 mm.
  - `juntas.py`: as regras das junções.
  - `metricas.py`, `variantes.py`, `aplicar_pesos.py`, `cruzamentos.py` e `compor_juntas.py`.
  - As fotos vêm de `src/fotos_ombros.py`, com as vistas novas `alto_D` e `frente_D`.

## Para decidir
- **Melhor combinação: ABCD.**
  - Crônicas: 17 → 2.
  - Quadros com aresta >100%: 39 381 → 14 738.
  - Maior esticamento: 979% → 446%.
  - O beliscão no Parado quase some.
  - Sem piorar a torção 3c, sem barbatana e com menos cruzamentos.
- As 2 crônicas que sobram estão em A, no fundo da axila direita. Ali o tronco preso pela 3b encontra o braço. Tirá-las exigiria deixar o tronco seguir o braço, e isso traria a barbatana de volta.
- Não mexi nos focos E, F e G.
