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
