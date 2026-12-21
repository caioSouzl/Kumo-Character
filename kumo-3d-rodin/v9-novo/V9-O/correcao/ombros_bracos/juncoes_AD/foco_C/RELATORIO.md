# Foco C: a dobra escura no O_Agachar

Investigação feita só em cópias da ABCD. A ABCD (`experimental/kumo_v9_O_exp_juncoes_ABCD.blend`, sha256 `12bb9f47…2c80`) não mudou. O e1e6 também não.

## Conclusão
- **A "boca" escura não vem de C.** Ela aparece quando A ou D entram (frente da axila direita). C sozinha fica igual ao e1e6 (imagem 1).
- No e1e6 as duas superfícies da axila se atravessavam e formavam só um risco fino. A e D separam essas superfícies, e o bolso natural da axila aparece.
- Cruzamentos na frente da axila direita (O_Agachar q15 / Pular q14): e1e6 22/19, só A 4/7, só C 25/15, só D 11/11, ABCD 3/0.
- Os vértices da boca (843, 844, 845, 929, 973 e 2288 a 2292) são de A ou D. Como A e D não podiam mudar, **nenhuma variante só de C tira a boca.**
- Pela regra combinada, **a ABCD fica como está.**
- C_r15 e C_r20 melhoram os números sem nenhuma mudança visível. Ficam só como refinamento opcional; nada foi incorporado.

## Variantes testadas
Todas mudam só vértices de C que A, B e D não tocam (72 vértices travados; 13 só de C). Nenhuma mexe em geometria, materiais, UVs, shape keys, ações, cabeça, pescoço, garganta, cotovelos, mãos ou cauda.

| Variante | O que faz |
|---|---|
| C_volta | Vértices só de C voltam ao e1e6 |
| C_t25, C_t50, C_t75 | Mistura entre ABCD e e1e6 |
| C_r05 a C_r25 | Transição de C com raio de 5 a 25 cm |
| C_zalto, C_zlargo e combinações | Faixa de altura diferente |

## Números (43 animações)
| Caso | Crônicas | Quadros >100% | Arestas 30–100% | Vértices escuros | Dobras vivas | Cruzamentos locais |
|---|---|---|---|---|---|---|
| e1e6 | 17 | 39 381 | - | 13 120 | 29 572 | - |
| ABCD | 2 | 14 738 | 124 737 | 8 748 | 16 212 | 31 168 |
| C_volta | 5 | 21 125 | 136 272 | 9 660 | 19 215 | 32 254 |
| C_t50 | 2 | 16 682 | 129 417 | 8 916 | 16 650 | 31 566 |
| C_r15 | 2 | 14 346 | 117 346 | 8 009 | 15 122 | 30 360 |
| C_r20 | 2 | 14 297 | 116 437 | 7 766 | 14 618 | 30 167 |
| C_r25 | 2 | 14 264 | 115 673 | 7 289 | 14 030 | 29 771 |

- **C_volta e C_t50** pioram muitas animações: o bico esticado volta.
- **C_r15, C_r20 e C_r25** não pioram nenhuma das 43 animações. Melhoram a faixa 30–100% em mais de 5% em 33 a 35 delas.
- **C_r25** aperta mais o alto do ombro (arestas encolhendo mais de 25%: 14 833 contra 13 576 na ABCD). No Pular aparece mais azul ali. Descartada.
- **Torção do tronco**: 59 cruzamentos em todas as variantes. Correção 3b mantida (o pedaço do tronco abaixo da axila não muda).
- **Poses de teste**: só mudam o ombro direito a 120° (ABCD 180, C_r15 179, C_r20 164, C_r25 148) e o cotovelo com braço erguido em C_t50 (77 → 79).

## Quadros pedidos
| Pose | ABCD | C_r15 | C_r20 |
|---|---|---|---|
| Parado (>100% / 30–100% / máx.) | 49 / 2 326 / 106% | 49 / 2 317 / 106% | 49 / 2 326 / 106% |
| O_Agachar (>100% / 30–100% / máx.) | 1 214 / 4 794 / 402% | 1 081 / 4 608 | 1 078 / 4 518 |
| Pular (>100% / 30–100% / máx.) | 400 / 2 771 / 431% | 399 / 2 557 | 399 / 2 538 |
| O_Agachar q15: arestas encolhendo / >100% | 7 / 14 | 6 / 9 | 6 / 8 |
| Pular q14: arestas encolhendo / >100% | 10 / 0 | 12 / 0 | 11 / 0 |

O medidor de sombra não capta a boca (14 vértices escuros na ABCD contra 13 no e1e6), porque ela é um bolso aberto, não um vinco. A avaliação dela é visual.

## Imagens
1. `1_origem_da_boca.jpg`: e1e6, só C, só A, só D e ABCD no O_Agachar q15.
2. `2_variantes_C.jpg`: Parado, O_Agachar q15 e Pular q14, foto e mapa.
3. `3_braco_erguido_e_frente.jpg`: braço erguido (Comemorar q14) e frente no Pular q14.
4. `4_vizinhos.jpg`: costas e junção D nas 3 poses. Nenhuma dobra nova nas variantes.

Mapa: vermelho estica (cheio = 100%), azul encolhe (cheio = 60%).

## Arquivos
- `metricas_C.json`, `variantes_C_pesos.json`, `poranim_C.json`, `ombro_compressao.json`, `sombra_C.json`, `sombra_teste.json`, `cruz_C.json`, `poses_teste_C.json`.
- Ferramentas: `src/juntas_ombro/variantes_c.py`, `sombra.py`, `compor_c.py`; `juntas.py` ganhou vértices travados e faixa de altura (a ABCD sai igual com o código novo).

## Próximo passo possível
Tratar a boca exige mexer na frente da axila direita, em vértices de A e D. Isso só com autorização do Caio, numa nova cópia.
