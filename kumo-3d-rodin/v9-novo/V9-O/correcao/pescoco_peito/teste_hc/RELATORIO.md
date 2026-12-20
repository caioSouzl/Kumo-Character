# Teste hc: cópia experimental para avaliação visual

Somente avaliação. Nada foi incorporado ao e1e5, e os pesos dos ombros não foram tocados.

- **Cópia:** `V9-O/correcao/experimental/kumo_v9_O_exp_pescoco_hc.blend`. Foi feita a partir de uma cópia nova do e1e5 com `src/simular_pescoco_peito.py -- pesos 1.03 0.20 hc`.
- **e1e5:** intacto (md5 `9541e8ea5656e540a45e4884a37c1bb0`).

## O que mudou (`integridade.json`, `src/integridade_exp_pescoco.py`)

| Item | Resultado |
|---|---|
| Pesos | Só `chest` e `neck`, nos mesmos 124 vértices, entre z 1,034 e 1,146. Maior troca: 0,22 |
| head, shoulder.L, shoulder.R, upper_arm.L, upper_arm.R | Iguais |
| Cauda e `thigh.L` (todos os vértices, incluindo os 15) | Iguais |
| Malha, arestas, faces, UVs, materiais, modificadores | Iguais |
| As 6 shape keys corretivas (coordenadas, valores, limites, drivers) | Iguais |
| Esqueleto, constraints e as 43 ações | Iguais |
| Ossos por vértice (peso > 0,0001) | No máximo 4. Três vértices fora da região (869, 973 e 974) já tinham no e1e5 um quinto osso com peso abaixo de 0,0001, e continuam iguais. A soma dos pesos fica entre 0,9999 e 1,0007, como no e1e5 |
| A garganta (frente, ângulo < 30°) | Igual |

A cópia reproduz exatamente o teste da investigação: as deformações e o diagnóstico são idênticos.

## Números antes e depois

Arestas que esticam mais de 30%, na região inteira da passagem (`diagnostico_teste_hc.json`):

| Movimento | Original | e1e5 | Teste hc |
|---|---|---|---|
| Pescoço girando 16°, livre | 7 | 38 | 5 |
| Pescoço girando 16°, cabeça estabilizada | 0 | 27 | 2 |
| Pescoço girando 24°, livre | 28 | 92 | 44 |
| Pescoço girando 24°, cabeça estabilizada | 7 | 68 | 22 |
| Maior esticamento a 24°, livre | 64% | 104% | 65% |
| Trote, só a parte do pescoço (soma dos quadros) | 314 | 550 | 489 |

Na região mostrada nas imagens (`*_medidas.json`):

| Pose | Arestas > 30% (e1e5 → hc) | Maior esticamento | Maior encolhimento |
|---|---|---|---|
| Pescoço girando 16° | 3 → 0 | 41% → 23% | −30% → −23% |
| Pescoço girando 24° | 11 → 2 | 66% → 34% | −45% → −30% |
| Girando 24°, cabeça estabilizada | 9 → 2 | 57% → 32% | −42% → −26% |
| Inclinando 24° de lado, cabeça estabilizada | 19 → 3 | 96% → 42% | −91% → −38% |
| Trote, quadro 7 (maior giro do pescoço) | 29 → 23 | 162% → 162% | −70% → −70% |
| Trote, quadro 9 | 33 → 22 | 161% → 161% | −74% → −74% |
| Braços erguidos de lado 150° | 36 → 36 | igual | igual |
| Aceno, quadro 30 | 10 → 5 | igual | igual |

No trote, o pico de 162% não muda porque fica no ombro direito, e o teste não mexe nele.

### Rigidez: quanto do giro a pele acompanha, por altura (atrás e dos lados, pescoço girando 24°)

| Altura (z) | 1,04 | 1,06 | 1,08 | 1,10 | 1,12 | 1,14 |
|---|---|---|---|---|---|---|
| e1e5 | 0% | 9% | 14% | 43% | 75% | 92% |
| Teste hc | 0% | 16% | 25% | 46% | 66% | 90% |

O giro sobe em degraus mais suaves. O peito, abaixo de z 1,04, continua parado nos dois, e o pescoço não fica rígido: ele começa a girar mais cedo e de forma mais gradual.

### Afundamento e volume: perímetro do pescoço em relação ao repouso

| Pose | Altura | e1e5 | Teste hc |
|---|---|---|---|
| Girando 16° e 24° | z 1,00 a 1,09 | −0,9% a +1,7% | −1,2% a +1,7% |
| Girando 24°, estabilizada | z 1,00 a 1,09 | −1,0% a +1,7% | −1,3% a +1,7% |
| Inclinando 24° de lado | z 1,09 | −4,8% | −8,2% |

A diferença é pequena, mas um ponto pede atenção: na inclinação de lado, o anel de z 1,09 fica 3,4 pontos mais estreito no teste hc. É a única medida em que o teste hc parece um pouco mais fino, e nas imagens não aparece afundamento.

O corte em z 1,12 já pega a base da cabeça, e os cortes nas poses de braço e de trote pegam ombro e braço. Por isso esses valores não servem para julgar o pescoço.

## Imagens

Fotos em argila, sem textura, um pouco de baixo, porque a cabeça cobre o pescoço. Câmera ortográfica, a mesma nos dois arquivos. No trote e no aceno, a câmera acompanha o pescoço e o peito.

1. `1_repouso_e_giro.jpg`: repouso, giro de 16° e de 24°.
2. `2_cabeca_estabilizada.jpg`: giro de 24° e inclinação de 24° com a cabeça estabilizada.
3. `3_trote.jpg`: trote, quadros 7 e 9.
4. `4_bracos_levantados.jpg`: braços a 150° e aceno.
5. `5_mapas_esticamento.jpg`: mapas de esticamento de todas as poses, vista de trás em 3/4.

**O que se vê:**
- No repouso as duas versões são idênticas.
- No giro e na inclinação, a forma fica muito parecida. O mapa mostra a mancha vermelha da nuca e a azul da base bem mais fracas no teste hc.
- Nos braços erguidos são idênticas. A dobra forte na axila já existe no e1e5 e é assunto dos ombros, não do pescoço.

## Scripts

- `src/integridade_exp_pescoco.py`: conferência da cópia contra o e1e5.
- `src/fotos_pescoco_hc.py`: poses, fotos, mapas e medidas.
- `src/compor_fotos_pescoco_hc.py`: monta as folhas de imagens.

## Inspeção da inclinação lateral de 24° (pasta `inclinacao/`)

Só inspeção: nenhum peso foi alterado. A pose é a mesma da medida anterior: o pescoço inclina 24° e a cabeça fica estabilizada. A cabeça vai para a esquerda do Kumo, então o lado esquerdo é o que fecha. A inclinação para a direita foi medida também.

### Imagens

| Folha | O que mostra |
|---|---|
| `1_frente_tras.jpg` | Frente e trás, repouso e inclinado, e1e5 e hc |
| `2_lados.jpg` | Lados direito e esquerdo |
| `3_close_z109.jpg` | Close dos dois lados; a faixa vermelha marca o corte em z 1,09 |
| `4_sem_cabeca_frente_tras.jpg`, `5_sem_cabeca_lados.jpg` | Os mesmos ângulos com a cabeça transparente (acima de z 1,15), só na foto, porque a cabeça cobre o pescoço |
| `6_close_mapa.jpg` | Esticamento no close (vermelho estica, azul encolhe) |
| `7_cortes.jpg` | Cortes horizontais vistos de cima: repouso, e1e5 e hc |

### Resultado

**1. Onde fica o estreitamento.** Os cortes confirmam: em z 1,09, do lado que fecha, o contorno do hc fica até cerca de 2 cm mais para dentro que o do e1e5. O contorno continua liso, sem dente nem quina.

**2. De onde ele vem.** O pescoço do Kumo afina para cima: do lado esquerdo, o raio vai de 14,6 cm em z 1,09 para 8,6 cm em z 1,12. No hc, a pele do lado que fecha acompanha mais a inclinação e desce 10 mm em z 1,09, contra 2 mm no e1e5. Quem chega a z 1,09 é pele que estava mais acima, onde o pescoço já é mais fino. O corte em altura fixa mede essa outra fatia, não uma pele afundada.

**3. Espessura seguindo a própria pele** (`src/espessura_inclinacao_pescoco.py`, `*_espessura.json`). É a distância de cada ponto ao eixo do pescoço, comparada com o repouso.

Lado que fecha, inclinação para a esquerda:

| Altura de repouso | e1e5 | hc | Quanto desce (e1e5 → hc) |
|---|---|---|---|
| z 1,07 | −5,1% | −4,7% | 0,7 → 4,9 mm |
| z 1,09 | −11,4% | −9,7% | 1,7 → 10,2 mm |
| z 1,11 | −17,4% | −13,5% | 9,2 → 16,0 mm |
| z 1,13 | −14,1% | −13,6% | 17,8 → 19,3 mm |

Lado que fecha, inclinação para a direita:

| Altura de repouso | e1e5 | hc |
|---|---|---|
| z 1,09 | −19,1% | −17,1% |
| z 1,11 | −17,8% | −17,1% |
| z 1,13 | −9,8% | −12,5% |

O lado que abre, a frente e as costas ficam praticamente iguais nas duas versões (diferença ≤ 1,5 ponto).

Seguindo a própria pele, o hc comprime **menos** o lado que fecha. A única exceção é z 1,13 na inclinação para a direita, com 2,7 pontos a mais. Ele não afunda: a pele desce junto com o pescoço, em vez de ser espremida contra o peito.

**4. Esticamento e compressão das arestas** (`*_inclinacao.json`, região da passagem):

| Inclinação 24° | Arestas > 30% (e1e5 → hc) | Maior esticamento | Maior encolhimento | Arestas encolhendo > 30% |
|---|---|---|---|---|
| Para a esquerda | 17 → 3 | 93% → 40% | −90% → −36% | 9 → 2 |
| Para a direita | 13 → 1 | 99% → 34% | −73% → −38% | 10 → 3 |

O e1e5 tem uma dobra forte no lado que fecha (−90%). No hc ela cai para −36%.

**5. Nas fotos.** Sem a cabeça, o lado esquerdo inclinado mostra a mesma forma arredondada nas duas versões. O hc desce um pouco mais junto com a cabeça, sem degrau nem marca. A comparação final é visual, do Caio.

Scripts:
- `src/inclinacao_pescoco_hc.py`: fotos, cortes e perímetros;
- `src/espessura_inclinacao_pescoco.py`: espessura seguindo a pele;
- `src/compor_inclinacao_pescoco_hc.py`: monta as folhas.
