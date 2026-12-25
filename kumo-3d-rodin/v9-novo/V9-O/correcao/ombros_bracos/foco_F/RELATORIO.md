# Foco F: `shoulder.R` no pescoço

Investigação só em cópias da C_r20. A C_r20 (`experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20.blend`), a ABCD e o e1e6 não mudaram.

## Conclusão
- **Nenhuma variante melhorou.** Quanto mais `shoulder.R` se tira da base do pescoço, mais a base do pescoço e o alto do ombro direito esticam nas animações.
- **Recomendação: manter a C_r20 como está e não corrigir F.**
- Nas fotos, as variantes ficam quase iguais à C_r20. A diferença aparece nos mapas: o vermelho aumenta na nuca e no alto do ombro (imagens 1 e 4).
- O pico do trote que motivou F já caiu com a correção de C:
  - KQ_Trotar, alto do ombro D, arestas acima de 100%: e1e6 93 → C_r20 23;
  - arestas acima de 30% no trote: 680 → 444.
- Na C_r20, o que ainda estica na base direita fica na passagem entre `shoulder.R` e `upper_arm.R` no alto do ombro, não no pescoço.

## O que é F
- Perto do pescoço, `shoulder.R` sobe mais alto que `shoulder.L` (`perfil_ombro_pescoco.json`):

| Altura (z) | shoulder.R média | shoulder.L média |
|---|---|---|
| 1,10 | 0,44 | 0,19 |
| 1,12 | 0,28 | 0,12 |
| 1,14 | 0,15 | 0,05 |

- O Kumo não é simétrico: o osso `shoulder.R` é mais longo (18 cm contra 12 cm) e vai mais para trás, e a malha do lado direito do pescoço tem mais vértices (132 contra 87). Por isso o lado esquerdo serve de referência, mas não de molde.

## Variantes testadas
Só pesos, só na base do pescoço direita (z acima de 1,02 a 1,06, até 17 a 21 cm do eixo do pescoço, com entrada e saída suaves).
- Referência: o peso de `shoulder.L` em volta do ponto espelhado, suavizado (2,5 cm). Só se tira o excesso de `shoulder.R` acima dela; nada é copiado.
- Travados: todos os vértices que A, B, C e D mudaram, o lado esquerdo, a cauda e `thigh.L`. `head` não muda.
- Geometria, materiais, UVs, shape keys (as seis corretivas da cabeça) e ações não mudam.

| Variante | Quanto do excesso sai | Para onde vai |
|---|---|---|
| F25, F50, F75, F100 | 25% a 100% | `neck` e `chest`, na proporção do vértice |
| F50_alto, F100_alto | 50% e 100%, só acima de z 1,06 | `neck` e `chest` |
| F25c, F50c, F100c | 25% a 100% | só `chest` |

Cada variante muda de 87 a 91 vértices.

## Números (43 animações)
Corpo inteiro (mesma medida das junções A–D):

| Caso | Crônicas | Quadros >100% | Arestas >30% |
|---|---|---|---|
| C_r20 | 2 | 14 297 | 116 437 |
| F25c | 2 | 14 307 | 116 658 |
| F50c | 2 | 14 319 | 117 313 |
| F50 | 2 | 14 384 | 117 694 |
| F100 | 2 | 14 641 | 121 631 |

Base do pescoço e ombro D (arestas >30% / >100% / encolhendo >25% / dobras):

| Caso | Base do pescoço D | Alto do ombro D | KQ_Trotar, base D |
|---|---|---|---|
| e1e6 | 32 689 / 6 127 / 4 401 / 3 324 | 37 766 / 8 211 / 9 686 / 8 391 | 1 130 / 81 / 197 / 30 |
| C_r20 | 17 344 / 521 / 6 099 / 1 150 | 20 744 / 1 433 / 10 053 / 2 978 | 901 / 0 / 197 / 30 |
| F25c | 17 565 / 531 / 6 218 / 1 102 | 20 745 / 1 434 / 10 058 / 2 976 | 902 / 0 / 194 / 26 |
| F50c | 18 239 / 543 / 6 359 / 1 045 | 20 880 / 1 435 / 10 103 / 2 976 | 934 / 0 / 197 / 16 |
| F50 | 18 533 / 608 / 6 245 / 1 081 | 20 882 / 1 435 / 10 059 / 2 976 | 923 / 12 / 191 / 24 |
| F100 | 22 443 / 865 / 6 581 / 1 315 | 20 932 / 1 435 / 10 109 / 3 003 | 1 012 / 57 / 219 / 36 |

- O único ganho é de dobras (F50c: 1 150 → 1 045), pago com mais esticamento.
- **Por animação** (`poranim_F.json`): F25c e F50c pioram KQ_Levantar e KQ_Pousar acima de 100% e não melhoram nenhuma animação. F100 piora 11 animações na faixa 30–100%.
- **Cruzamentos** nas 43 animações: todas as variantes têm um pouco mais (C_r20 30 167; F25c 30 206; F100 30 351).
- **Torção do tronco**: 59 em todas. Nas poses de teste estáticas, F melhora um pouco o ombro automático D a 120° (253 → 233) e o pescoço para trás a 120° (134 → 127 com F50). Isso não aparece nas animações.

## Giros e inclinações da cabeça
Poses pedidas (o estabilizador e os limites reduzem o que chega): giro ±60°, inclinação ±35°, frente e trás 35°, ombro D erguido 30° e combinações (`matrizes_cabeca.py`).
- Repouso: igual em todas.
- Com `neck` recebendo o peso (F25 a F100), a base D estica mais em todos os giros e inclinações. Exemplo, giro D 60°: 6 arestas >30% na C_r20, 11 em F50, 31 em F100.
- Com só `chest` (F25c a F100c), os giros ficam iguais, e o ombro erguido aperta mais a base (C_r20 2 arestas encolhendo, F50c 7).

## Imagens
1. `1_repouso_e_trote_q0.jpg`: base do pescoço pela frente e por trás, com mapa.
2. `2_trote_q7_e_lingua.jpg`: maior giro do pescoço (KQ_Trotar q7, 24°; Lingua_Lancar q10).
3. `3_ombro_erguido.jpg`: maior movimento do ombro D (O_Duvida q13, 38°; KQ_Pousar q11).
4. `4_ombro_e_costas.jpg`: alto do ombro D e costas. Em F100 o vermelho no alto do ombro cresce bem.

## Pendente para depois: a boca da axila direita
Não mexida nesta etapa. Fica registrada para investigação futura:
- **Borda dura no O_Agachar q15**: de perto, a abertura na frente da axila direita tem uma borda como um lábio, com o interior escuro. Parece defeito, não bolso natural. Igual na ABCD e na C_r20.
- **Faces achatadas**: a até 6 cm da boca, as faces com menos de 25% da área de repouso passam de 21 (e1e6) para 258 (ABCD) e 235 (C_r20). Ficam em O_Mostrar, KQ_No_Ar, O_Duvida e O_Agachar. Não é defeito automaticamente, mas precisa ser olhado.
- Tratar isso exige mexer em A e D, o que ainda não foi autorizado.
- Dados: `../juncoes_AD/C_r20/boca_axila.json` e `../juncoes_AD/C_r20/RELATORIO.md`.

## Arquivos
- `metricas_F.json`: regiões do pescoço e do ombro, 43 animações, KQ_Trotar e poses da cabeça.
- `global_F.json`, `poranim_F.json`, `cruz_F.json`, `poses_teste_F.json`, `variantes_F_pesos.json`, `perfil_ombro_pescoco.json`.
- Ferramentas: `src/juntas_ombro/variantes_f.py`, `metricas_f.py`, `matrizes_cabeca.py`, `compor_f.py`; vistas `pescoco_D` e `pescoco_D_tras` em `src/fotos_ombros.py`.
- Nenhuma cópia .blend de F foi guardada, porque nenhuma é recomendada. `variantes_f.py` refaz qualquer uma a partir da C_r20.
