# ABCD × C_r20

Comparação direta entre as duas candidatas experimentais. Nada foi incorporado ao e1e6, e a ABCD não mudou.

## As duas cópias
| Cópia | Arquivo | sha256 |
|---|---|---|
| ABCD | `experimental/kumo_v9_O_exp_juncoes_ABCD.blend` | `12bb9f47…2c80` |
| C_r20 | `experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20.blend` | `a5fab2c7…940e` |

C_r20 é a ABCD com a transição de C refeita num raio de 20 cm:
- Só 29 vértices mudam, entre z 0,956 e 1,08.
- `shoulder.R` e `upper_arm.R` trocam peso entre si (no máximo 0,252).
- `chest` e `spine` mudam no máximo 0,005, para manter a composição do corpo.
- Geometria, UVs, materiais, modificadores, shape keys, drivers, ossos, constraints, ações, cabeça, cauda e `thigh.L` estão iguais (`integridade_vs_ABCD.json`). A e D não mudaram.

## Recomendação
**C_r20 como candidata preferida, mantendo a ABCD guardada como está.**
- Nas fotos, as duas são praticamente iguais em repouso, O_Agachar q15, Pular q14 e braço elevado, de frente e por trás.
- Nos números, C_r20 é igual ou melhor em quase tudo e não piora nenhuma das 43 animações.
- Ponto de atenção: no mapa do alto do ombro no Pular q14, C_r20 mostra uma mancha azul (compressão) um pouco maior. Nas fotos não se vê diferença.

## Números (43 animações)
| Indicador | ABCD | C_r20 |
|---|---|---|
| Arestas crônicas | 2 | 2 |
| Quadros com aresta >100% | 14 738 | 14 297 |
| Arestas entre 30% e 100% | 124 737 | 116 437 |
| Vértices escuros | 8 748 | 7 766 |
| Dobras vivas | 16 212 | 14 618 |
| Cruzamentos locais | 31 168 | 30 167 |
| Torção do tronco (120°) | 59 | 59 |
| Ombro direito a 120° (cruzamentos) | 180 | 164 |

| Quadro | ABCD | C_r20 |
|---|---|---|
| Parado (>100% / 30–100%) | 49 / 2 326 | 49 / 2 326 |
| O_Agachar (>100% / 30–100%) | 1 214 / 4 794 | 1 078 / 4 518 |
| Pular (>100% / 30–100%) | 400 / 2 771 | 399 / 2 538 |
| O_Agachar q15: encolhendo / >100% | 7 / 14 | 6 / 8 |
| Pular q14: encolhendo / >100% | 10 / 0 | 11 / 0 |

## A boca da axila direita
Medida só nas faces a até 6 cm da boca, nas 43 animações (`boca_axila.json`). Ela não foi fechada.

| Indicador | e1e6 | ABCD | C_r20 |
|---|---|---|---|
| Vincos (ângulo cresce >90°) | 4 098 | 128 | 127 |
| Vincos fortes (>120°) | 1 880 | 44 | 44 |
| Faces esmagadas (<25% da área) | 21 | 258 | 235 |
| Faces esticadas (>250% da área) | 3 865 | 2 009 | 2 224 |

- A boca é a mesma nas duas candidatas, porque vem de A e D. Ela não decide entre ABCD e C_r20.
- Comparadas ao e1e6, as duas têm 30 vezes menos vincos, mas mais faces achatadas. As faces achatadas se concentram em O_Mostrar, KQ_No_Ar, O_Duvida e O_Agachar.

### Bolso natural ou defeito? (imagem 5)
- **O_Mostrar q22, O_Duvida q46 e KQ_No_Ar q0:** parece uma dobra natural da axila, macia e sem pontas. No e1e6 esses quadros mostram a malha se atravessando.
- **O_Agachar q15:** de perto, a abertura tem borda dura, como um lábio, com o interior escuro. Parece mais um defeito do que um bolso natural. De longe (vista de frente) quase não aparece, porque o braço cruza na frente e a cabeça cobre o ombro.
- Conclusão: na maior parte dos quadros é um bolso aceitável. O único ponto feio é o close do O_Agachar q15, igual nas duas candidatas. Tratá-lo exige mexer em A e D, o que não está autorizado.

## Imagens
1. `1_repouso.jpg`
2. `2_agachar_q15.jpg`
3. `3_pular_q14.jpg`
4. `4_braco_elevado.jpg`: Comemorar q14, de frente, por trás e na axila por trás.
5. `5_boca_da_axila.jpg`: e1e6, ABCD e C_r20 nos quadros em que a boca mais aparece.

Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%).

## Ferramentas
`src/juntas_ombro/bolso.py` (forma da boca) e `compor_r20.py` (folhas).
