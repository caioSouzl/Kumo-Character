# Etapa 6: teste hc incorporado (pescoço → peito), referência e1e6

**Arquivo:** `V9-O/correcao/kumo_v9_O_corrigido_e1e6.blend`. Foi auditado como candidato, aprovado por Caio e registrado: veja `REGISTRO_E1E6.md`.

- É uma cópia nova do e1e5, com o teste hc aplicado (`src/simular_pescoco_peito.py -- pesos 1.03 0.20 hc`).
- **Aprovado como nova referência.** O e1e5 fica guardado, sem nenhuma mudança.
- O arquivo é idêntico, byte a byte, à cópia experimental que você aprovou (mesmo md5 `9ab48cd4…`).
- O dump completo das duas é igual: pesos, malha, shape keys, ossos e ações.

## Integridade (`integridade.json`)

| Item | Resultado |
|---|---|
| Malha, faces, UVs, materiais, modificadores | Iguais ao e1e5 |
| Ossos, constraints, ações (43) | Iguais |
| As 6 shape keys `Corr_cabeca_*` e os drivers | Iguais |
| Pesos que mudaram | Só `chest` e `neck`, nos mesmos 124 vértices (z 1,034 a 1,146). Maior troca: 0,22 |
| `head`, `shoulder.L`, `shoulder.R`, `upper_arm.L`, `upper_arm.R` | Iguais |
| Garganta | Igual (a garganta B continua fora) |
| Cauda | Igual |
| `thigh.L` | Igual, incluindo os 15 vértices da base da cauda |
| Ossos por vértice | No máximo 4 com peso acima de 0,0001 |
| Soma dos pesos | 0,9999 a 1,0007 (como no e1e5) |
| **Repouso** | Diferença máxima de 0,0001 mm (arredondamento). A aparência parada não muda |

**Os 5 ossos em 3 vértices:** os vértices 869, 973 e 974 já tinham, no e1e5, um 5º osso com peso abaixo de 0,0001. Não mudaram.

## Shape keys corretivas da cabeça (`comparacao_auditorias.json`)

- **Igual ao e1e5:** valores em repouso, chaves e o valor de cada corretiva quadro a quadro nas 43 animações.
- **O que muda:** só onde a pele do pescoço vai em cada pose. As corretivas continuam disparando nos mesmos ângulos.

## Testes de deformação

### Diagnóstico do pescoço (`diagnostico_candidato.json`)

- É idêntico ao do teste hc.
- Arestas que esticam mais de 30%:

| Movimento | e1e5 | Candidato |
|---|---|---|
| Pescoço girando 16°, livre | 38 | 5 |
| Pescoço girando 16°, cabeça estabilizada | 27 | 2 |
| Pescoço girando 24°, livre | 92 | 44 |
| Pescoço girando 24°, cabeça estabilizada | 68 | 22 |
| Maior esticamento a 24°, livre | 104% | 65% |

### Cruzamentos (19 testes, 4 ângulos cada)

O total cai de **2388 para 2356**. Só 3 testes mudaram, todos para menos:

| Teste | e1e5 | Candidato |
|---|---|---|
| Pescoço a 120° | 41 | 34 (pescoço com tronco: 11 → 4) |
| Pescoço para trás a 90° | 109 | 86 |
| Pescoço para trás a 120° | 136 | 134 |

### Auditoria geral de deformação (`comparacao_auditorias.json`)

**Iguais ao e1e5:**
- ombros;
- cotovelos;
- joelhos;
- quadril;
- tronco;
- cauda;
- agachar.

**O que muda:**
- **A passagem peito → pescoço fica mais larga:** a troca de peso se espalha por 90 mm em vez de 74. É o efeito esperado: uma passagem gradual.
- **Pontos que se movem fora do esperado, no giro extremo do pescoço** (45°, 90° e 120°, passando do limite de 50° do rig):
  - A 120°, 10 pontos do ombro E se movem até 11 mm (antes, 1 ponto até 2 mm).
  - A 120°, o tronco se move até 50 mm (antes, 42 mm).
  - É a pele da base acompanhando o giro, que antes ficava presa.
  - **Dentro do limite do rig, não aparece.**

## As 43 animações (`conferencia_43_animacoes.json`)

**Poses de braço e de peito** (braço de lado a 90° e 150°, braço à frente, ombro para cima, peito à frente e girando):
- 0,00 mm de diferença.
- Os mesmos números de esticamento.
- **Os braços e os ombros não mudaram.**

**Animações:**
- **14** não mudam nada: as 11 de cauda, Caminhar, Correr e Pular.
- **Maior diferença de posição:** 12 mm, em KQ_Trotar e Lingua_Lancar, no quadro de maior giro do pescoço.

Arestas esticando mais de 30%, somadas em todos os quadros e animações:

| Região | e1e5 | Candidato |
|---|---|---|
| Pescoço e base | 26.207 | 25.689 (−2%) |
| Ombros | 118.358 | 117.857 |

**Melhoram mais:**

| Animação | Pescoço e base (soma dos quadros) | Pico de um quadro |
|---|---|---|
| KQ_Dancar | 620 → 466 | 36 → 28 |
| Acenar | 311 → 245 | 10 → 5 |
| Lingua_Lancar | 3612 → 3528 | 129 → 126 |
| KQ_Trotar | 1375 → 1322 | 129 → 126 |
| KQ_Pousar | 1233 → 1176 | 78 → 71 |
| Cair | 396 → 352 | 19 → 17 |

**Pioram um pouco** (efeitos secundários, todos pequenos):

| Animação | Mudança |
|---|---|
| O_Agachar | Pescoço 1198 → 1257 (+5%); pico 48 → 50 |
| KQ_No_Ar | Pescoço 1590 → 1613 (+1,4%); pico 27 → 28. Ombros 7097 → 7120 |
| KQ_Pousar | Ombros 3166 → 3175 (+0,3%), mas o pescoço melhora |
| KQ_Sentar, KQ_Levar_Golpe, KQ_Conversar | +1 ou +2 arestas no total |

**Nenhuma animação ganhou um pico novo.** O pior quadro de todas fica no ombro D (146 arestas no trote). Esse pico vem de antes; no candidato cai para 138.

## Inclinação para a direita, z 1,13 (pasta `direita_z113/`)

Esta é a única exceção da medida anterior: −9,8% → −12,5%.

**Como foi medido** (`src/direita_z113_pescoco.py`):
- 21 vértices do lado direito com z de repouso entre 1,115 e 1,145.
- Espessura de cada um: a distância ao eixo do pescoço, em relação ao repouso.
- Inclinações de 8, 16 e 24°.

| Inclinação | Espessura média (e1e5) | Espessura média (candidato) |
|---|---|---|
| 8° | −3,6% | −3,7% |
| 16° | −7,9% | −8,1% |
| 24° | −12,7% | −13,1% |

**Cresce aos poucos com o ângulo e fica a menos de meio ponto do e1e5.**

Vértice a vértice, a 24° (`direita_z113/*_vertices.json`):

**Atrás e do lado** (ângulos 226–238°): **melhora.**
- Espessura: −20,0 → −18,1% e −19,4 → −16,0%.
- As arestas que mais encolhiam ficam bem melhores:

| Vértice | Pior aresta (e1e5) | Pior aresta (candidato) |
|---|---|---|
| 2628 | −72% | −34% |
| 2329 e 2332 | −62% | −28% |

**Na frente-direita** (253–297°): **piora até 3 pontos.**
- Espessura: −6,7 → −9,8% e −12,0 → −14,8%.
- **Por quê:** esses pontos passaram 0,06 a 0,10 do peso de neck para chest. Descem 3 a 4 mm menos com a cabeça (34 → 30 mm), e a cabeça inclinada fica um pouco mais perto deles.
- As arestas dali não encolhem mais: a pior vai de −24% para −15%.

**Nas imagens:**
- O close, o lado direito e a frente do pescoço ficam praticamente iguais nos dois arquivos (a cabeça fica transparente nas fotos).
- O contorno continua liso, sem dente nem afundamento.
- No mapa a 24°, a faixa azul (pele encolhendo) do e1e5 fica mais clara e espalhada no candidato.

**Conclusão:** a exceção é real, mas pequena, gradual e não aparece nas imagens. Em troca, a mesma região perde as dobras mais fortes.

## Imagens

Os números entre parênteses repetem o que é medido acima.

| Folha | O que mostra |
|---|---|
| `direita_z113/1_close_direito.jpg` | Close do lado direito: repouso, 8°, 16° e 24° (e1e5 em cima, candidato embaixo) |
| `direita_z113/2_lado_direito.jpg` | Lado direito, mesmas poses |
| `direita_z113/3_frente_pescoco.jpg` | Frente do pescoço, mesmas poses |
| `direita_z113/4_frente_inteira.jpg` | Frente com a cabeça |
| `direita_z113/5_mapa_24.jpg` | Mapa de esticamento a 24° (vermelho estica, azul encolhe) |

**Folhas anteriores:** as do teste hc (`teste_hc/` e `teste_hc/inclinacao/`) valem para o candidato, porque os pesos são os mesmos.

## Resumo

- **Igual ao e1e5:** a aparência parada, as seis corretivas da cabeça, os ombros, os braços, a cabeça, a garganta, a cauda e `thigh.L`.
- **O pescoço fica mais natural:**
  - Girando, o esticamento cai muito.
  - Inclinando, as dobras fortes somem.
  - Os cruzamentos caem.
- **Efeitos secundários:** pequenos.
  - O_Agachar sobe 5% no pescoço.
  - A frente-direita em z 1,13 encolhe até 3 pontos a mais na inclinação de 24°.
- **Fica para depois, à parte:** `shoulder.R` no pescoço e `upper_arm.L` no alto do ombro E.

**Incorporado:** o candidato foi renomeado para `kumo_v9_O_corrigido_e1e6.blend`, sem nenhuma outra mudança. O e1e5 fica guardado como está.
