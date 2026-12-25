# Etapa 1: joelhos das 8 ações KQ

22/12. Cópia experimental da G25. **Não aprovada como um todo e não incorporada.**

Arquivo: `V9-O/correcao/experimental/kumo_v9_O_exp_G25_pernas_e1.blend`
- md5 `0131de472e37663dbf63c757e58a5340`
- sha256 `7f709496814b79a67b16a06e7c94fc4ce2117b5e0c19e73bf5fa9792cbe07e41`

## Resultado
- **Os joelhos estão corrigidos nas 8 ações.** Nenhum dobra para trás, nem entre os quadros (testado a cada 1/4 de quadro).
- **KQ_No_Ar, KQ_Andar, KQ_Trotar e KQ_Dancar passam nos critérios.** A cauda e a virilha ficam iguais ou melhores que antes.
- **KQ_Sentar, KQ_Sentado, KQ_Levantar e KQ_Pousar não passam.** A base da cauda desce e engrossa, e aparece um beliscão na virilha esquerda.
- **As chaves de coxa e canela não resolvem isso.** Com o IK, elas só decidem se o joelho dobra para a frente ou para trás.

## O que mudou na cópia
Só os valores das chaves de giro de `thigh.L`, `thigh.R`, `shin.L` e `shin.R` nas 8 ações: 128 curvas. Os quadros e a interpolação são os mesmos.
Em vez de apagar as chaves, gravei a pose correta nelas. Assim, trocar de ação no Blender sem zerar a pose também não inverte mais o joelho.

## Critérios
| Critério | No_Ar, Andar, Trotar, Dancar | Sentar, Sentado, Levantar, Pousar |
|---|---|---|
| Joelho sem inversão | Sim | Sim |
| Movimento coerente | Sim | Sim |
| Cauda sem deformação nova | Sim | **Não** |
| Virilha sem beliscão | Sim | **Não** |
| Nada alterado fora do escopo | Sim | Sim |

O movimento natural é avaliação minha pelas imagens; a decisão é do Caio.

## Medidas (G25 → etapa 1)
Arestas >100% somadas em toda a ação. "15 vértices": maior deslocamento em relação ao quadril.

| Ação | Joelho para trás (E / D) | Cauda >100% | Virilha E >100% | 15 vértices |
|---|---|---|---|---|
| KQ_No_Ar | 61 / 61 → 0 / 0 | 484 → 0 | 572 → 0 | 99 → 27 mm |
| KQ_Andar | 7 / 8 → 0 / 0 | 6 → 3 | 21 → 13 | 67 → 57 mm |
| KQ_Trotar | 9 / 12 → 0 / 0 | 24 → 9 | 51 → 30 | 94 → 78 mm |
| KQ_Dancar | 4 / 0 → 0 / 0 | 0 → 0 | 0 → 0 | 40 → 40 mm |
| **KQ_Sentado** | 41 / 0 → 0 / 0 | 0 → **41** | 0 → **246** | 11 → **75 mm** |
| **KQ_Sentar** | 23 / 5 → 0 / 0 | 0 → **48** | 0 → **205** | 33 → **90 mm** |
| **KQ_Levantar** | 17 / 3 → 0 / 0 | 0 → **38** | 2 → **141** | 37 → **92 mm** |
| **KQ_Pousar** | 16 / 17 → 0 / 0 | 0 → **25** | 0 → **207** | 33 → **94 mm** |

- A virilha direita também piora um pouco: KQ_Pousar 0 → 59, KQ_Sentar 0 → 27 e KQ_Levantar 0 → 11.
- **Pouso profundo de KQ_Pousar preservado:** a dobra máxima dos joelhos é a mesma (152° E e 131° D), e o quadril, o tronco e os pés não mudam. Só o lado da dobra mudou.

## Movimento e transições
- **Trancos dentro das ações** (maior aceleração das pernas): caem ou ficam iguais nas 8. KQ_Andar 196 → 89 mm, KQ_Trotar 237 → 200, KQ_Pousar 162 → 74.
- Só um passo entre dois quadros aumenta: KQ_Levantar q19, 87 → 99 mm.
- **Entre ações:** nenhum salto novo. No_Ar → Pousar cai de 314 para 298 mm, e o ciclo de Dancar, de 61 para 47.
- **Saltos que já existiam e continuam** (diferença de pose entre o fim de uma ação e o começo da outra, nas pernas): Sentar → Sentado 147 mm e Levantar → Parado 139 mm. Vêm de outras chaves, como as dos pés. O jogo precisa misturar as ações nesses pontos.

## Por que a cauda e a virilha se deformam
Antes, o joelho invertido deixava a coxa esquerda quase em pé. Na pose correta ela sobe de 76° a 94°.
- **Cauda:** os 15 vértices travados têm de 11% a 27% de peso de `thigh.L`. Quando a coxa sobe, eles descem junto e puxam a base da cauda.
- **Virilha:** a passagem de peso entre o quadril e a coxa é brusca. O mesmo defeito aparece em O_Agachar, mais fraco.

## Alternativas testadas (só simulação, nada foi salvo)
| Alternativa | Virilha | Cauda | Conclusão |
|---|---|---|---|
| Abrir os joelhos para fora | Igual ou pior | Igual ou pior | Descartada |
| Girar a bacia 30° para trás | Melhora | Estica menos, mas entra 20 cm no chão | Não usar assim |
| Suavizar os pesos da virilha | **Resolve o beliscão** | Não muda | Boa, mas incompleta |
| Também limpar a cauda, com os 15 travados | Resolve | **Rasga e piora** | Descartada |
| Também limpar a cauda, com os 15 liberados | **Resolve o beliscão** | **Mantém a forma** | A melhor |

Na melhor alternativa (imagem 4):
- 177 vértices mudam de peso, sendo 15 os travados: o peso de `thigh` passa para `hips`.
- Cauda >100%: 0 em KQ_Sentar e KQ_Sentado, 2 em KQ_Levantar e 7 em KQ_Pousar.
- Virilha E >100%: 0 em todas, menos KQ_Pousar (207 → 31).
- O_Agachar e Correr também melhoram.
- O repouso não muda, porque pesos não movem a malha parada.
- Risco: vale para as 43 animações, então todas precisam ser conferidas. Sobra uma dobra pequena embaixo da coxa.

## Integridade
- **Cópia comparada à G25 em 20 736 itens:** malha, UVs, pesos, Shape Keys, drivers, ossos, restrições, materiais, imagens, cena e todas as curvas. Só as 128 curvas autorizadas mudaram (`integridade.json`).
- Os pesos dos 15 vértices são idênticos.
- Nas outras 35 ações, a diferença de pose é exatamente zero.
- A G25, o e1e6 e o V9-O original não mudaram.

## Não testado
Exportação para o Godot. Os arquivos do jogo continuam com o joelho invertido.

## Arquivos
- `video_1_sentar_levantar.mp4`, `video_2_ar_e_pouso.mp4`, `video_3_andar_trotar_dancar.mp4`: antes em cima, depois embaixo.
- `1_corpo_sentar_levantar_pousar.jpg`, `2_corpo_ar_andar_trotar.jpg`, `3_cauda_e_quadril.jpg`, `4_opcoes_virilha_cauda.jpg`.
- `medidas.json`, `integridade.json`.
- Scripts em `src/pernas/`: `etapa1_joelhos_KQ.py`, `etapa1_medir.py`, `etapa1_integridade.py`, `coxa_cauda.py`, `sim_virilha_cauda.py`, `sim_bacia.py`, `video_pernas.py`, `montar_video_etapa1.py`.
