# Fechamento da parte superior do Kumo V9-O

22/12. Só leitura e registro: nenhum modelo mudou nesta etapa. Nada foi incorporado ao e1e6.

## Quem é quem

| Papel | Arquivo (em `V9-O/`) | sha256 |
|---|---|---|
| Original, intocado | `kumo_v9_O.blend` | `011b1b53…feea` |
| **Referência oficial** | `correcao/kumo_v9_O_corrigido_e1e6.blend` | `006fcc14…57d0` |
| **Candidata preferida** | `correcao/experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20_G25.blend` | `4e21d159…8991` |
| Candidata anterior, guardada | `correcao/experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20.blend` | `a5fab2c7…940e` |
| Combinação ABCD, guardada | `correcao/experimental/kumo_v9_O_exp_juncoes_ABCD.blend` | `12bb9f47…2c80` |

A G25 é o e1e6 com os pesos de 105 vértices refeitos (z 0,888 a 1,08), só em `chest`, `spine`, `shoulder` e `upper_arm`. Malha, UVs, materiais, ossos, ações, cabeça, cauda, `thigh.L` e as seis corretivas são iguais (`integridade_G25_vs_e1e6.json`).

## Correção dos números (22/12)
Os números abaixo desta seção foram medidos sem zerar a pose entre as ações: ossos sem chaves herdavam o giro da ação anterior. **Era erro da medição; o modelo e as fotos estão certos.** Valem estes:

| Tronco de cima e braços | Original | e1e6 | G25 |
|---|---|---|---|
| Arestas crônicas | 0 | 13 | **0** |
| Quadros com aresta >100% | 11 557 | 30 768 | **12 484** |
| Maior esticamento | 381% | 979% | **446%** |
| Arestas >30% | 56 055 | 93 913 | 87 000 |
| Cruzamentos: dobra local | 5 696 | 32 625 | 18 264 |
| Cruzamentos: contato entre partes | 3 407 | 10 761 | 10 243 |

Por região (>30% / >100% / dobras, `fechamento_limpo.json`):

| Região | Original | e1e6 | G25 |
|---|---|---|---|
| Pescoço | 216 / 0 / 0 | 171 / 0 / 0 | 171 / 0 / 0 |
| Peito e costas | 1 084 / 0 / 21 | 445 / 0 / 0 | 565 / 0 / 0 |
| Ombro e axila D | 23 762 / 5 079 / 7 244 | 56 146 / 20 336 / 21 278 | 50 986 / 6 555 / 10 222 |
| Ombro e axila E | 21 737 / 5 194 / 2 942 | 31 616 / 10 158 / 8 154 | 29 772 / 5 871 / 5 916 |
| Cotovelo D | 7 016 / 189 / 506 | 2 493 / 0 / 72 | 2 493 / 0 / 72 |
| Cotovelo E | 4 475 / 0 / 109 | 2 857 / 0 / 206 | 2 857 / 0 / 206 |

- **As decisões não mudam.** A G25 continua melhor que o e1e6 e que a C_r20, e nenhuma das 43 animações ganha arestas >100% com ela.
- A lista de dobras a mais da G25 (foco G) não foi refeita com a medida nova.
- A tabela das pernas foi substituída por `../pernas/diagnostico/RELATORIO.md`.

## Resultado
**A parte superior está estável o bastante para seguir para as pernas.** Ela não está perfeita: restam amassados pequenos nas axilas, listados em "Pendente".

43 animações, 1 546 quadros:

| Tronco de cima e braços | Original | e1e6 | G25 |
|---|---|---|---|
| Arestas crônicas (>100% em mais da metade dos quadros) | 0 | 17 | **2** |
| Quadros com aresta >100% | 12 310 | 39 381 | **14 249** |
| Maior esticamento | 381% | 979% | **446%** |
| Arestas >30% | 64 681 | 123 648 | 115 877 |
| Cruzamentos: dobra local | 6 262 | 49 531 | 30 145 |
| Cruzamentos: contato entre partes | 3 796 | 17 002 | 16 454 |

**A G25 é bem melhor que o e1e6, mas nos números ainda não alcança o original.** As fotos mostram por quê (imagens 2 e 3):
- **No original**, levantar o braço puxava a pele do lado do corpo como uma membrana. Eram poucas arestas, mas grandes e bem visíveis.
- **Na G25**, o lado do corpo fica limpo. O que estica ou amassa ficou concentrado no fundo da axila, em muitas arestas pequenas.

Por região (>30% / >100% / dobras, `fechamento.json`):

| Região | Original | e1e6 | G25 |
|---|---|---|---|
| Pescoço | 655 / 0 / 0 | 548 / 0 / 0 | 548 / 0 / 0 |
| Peito e costas | 1 232 / 0 / 27 | 725 / 0 / 0 | 845 / 0 / 0 |
| Ombro e axila D | 28 104 / 5 688 / 8 546 | 77 831 / 27 779 / 29 295 | 71 265 / 8 124 / 14 618 |
| Ombro e axila E | 22 765 / 5 194 / 2 942 | 35 857 / 11 302 / 11 522 | 35 436 / 6 067 / 6 707 |
| Cotovelo D | 8 526 / 189 / 534 | 2 997 / 0 / 128 | 2 997 / 0 / 128 |
| Cotovelo E | 4 615 / 0 / 109 | 2 857 / 0 / 206 | 2 857 / 0 / 206 |

## O que foi corrigido
Já no e1e6 (oficial):
- **Braços:** ossos no centro do braço, e as duas transições de ombro refeitas (etapas 1 e 2).
- **Cabeça e pescoço:** a cabeça não puxa mais o tronco (etapa 3).
- **Axila direita:** a barbatana saiu, e a torção do tronco não faz mais o braço atravessar o corpo (3b e 3c).
- **Cotovelos** direito e esquerdo (4a e 4b).
- **Giro e inclinação da cabeça:** seis Shape Keys corretivas a 75% (etapa 5), exportadas para o Godot.
- **Passagem do pescoço para o peito** (etapa 6).

Só na candidata G25:
- **Junções das axilas e do alto do ombro direito** (A, B, C e D): crônicas de 17 para 2.
- **Alto do ombro direito** (C_r20) e **esquerdo** (G25) mais suaves.
- **Costas da axila esquerda (foco E):** nunca foi tratado diretamente, mas a correção de B resolveu o esticamento. Arestas >100%: e1e6 2 929 → G25 236 (original 263). Sobram dobras (1 565 contra 129 no original) e um pontinho escuro no O_Acenar (imagem 4).

## O que foi mantido
- Aparência em repouso, malha, UVs, materiais, proporções, olhos, pálpebras, nariz e crista.
- Cauda e os 15 vértices de `thigh.L`.
- `shoulder.R` no pescoço (foco F): 9 variantes, nenhuma melhorou. **Encerrado.**
- `upper_arm.L` no alto do ombro esquerdo (foco G): G25 aprovada como candidata. **Encerrado.**

## Pendente
Defeitos conhecidos, para retomar só se aparecerem na câmera final:
1. **Axila direita:** borda dura no O_Agachar q15 e amassado no fundo com o braço erguido (Comemorar q14, O_Acenar q38). As duas arestas crônicas estão aqui. Tirá-las traria a barbatana de volta.
2. **Dobras a mais da G25:** KQ_Pousar, KQ_Mexer e O_Agachar (`../ombros_bracos/foco_G/dobras_a_mais_G25.json`).
3. **Dobras nas costas da axila esquerda** (foco E), acima.
4. **Axila com o braço a 150°:** igual ao original.

Decisões em aberto:
1. **Incorporar a G25 ao e1e6.** Não autorizado. Sugestão: decidir junto com as pernas.
2. **Garganta B:** só na cópia experimental, feita a partir do e1e4a. Se for usada, precisa ser refeita sobre a versão atual.
3. **Godot:** o jogo ainda usa os glb antigos. A G25 não foi exportada nem testada lá.
4. **Ossos `corr_*`:** continuam sem vértices.

## Ponto de partida das pernas
Nenhum peso de coxa, canela ou pé mudou até aqui: as pernas são iguais no original, no e1e6 e na G25.

| Região | >30% | >100% | Maior | Dobras | Animações piores |
|---|---|---|---|---|---|
| **Tornozelo e pé D** | 85 631 | **24 421** | 772% | 16 507 | KQ_No_Ar, O_Agachar, Lingua_Lancar |
| **Tornozelo e pé E** | 27 468 | 6 181 | 382% | 6 481 | KQ_Sentado, KQ_No_Ar, KQ_Sentar |
| Joelho E | 11 535 | 529 | 236% | 2 668 | KQ_Sentado, KQ_No_Ar |
| Joelho D | 14 064 | 70 | 120% | 1 507 | Lingua_Lancar, KQ_Trotar |
| Quadril E | 5 015 | 113 | 153% | 617 | KQ_No_Ar, O_Agachar |
| Quadril D | 4 429 | 43 | 230% | 1 085 | O_Agachar, O_Correr |

As faixas de altura se sobrepõem um pouco, então as linhas não devem ser somadas.

- **O pior ponto do corpo é a borda do pé direito**, onde ele encontra a canela: três vezes mais arestas >100% que o ombro e a axila direitos na G25. Ali um vértice com cerca de 50% de `shin.R` fica ao lado de outro com 100% de `foot.R`.
- **Os giros são grandes:** o joelho chega a 120–167° e o pé, em relação à canela, a mais de 130° em algumas ações KQ. Pode ser defeito da animação, e não dos pesos. O diagnóstico precisa separar os dois.
- Nos testes de pose, o agachamento a 90° já tem 91 cruzamentos, e o joelho, 27 (E) e 57 (D).

## Proposta para a próxima fase (não iniciada)
1. **Diagnóstico só de leitura:** tornozelos, joelhos e quadril nas 43 animações, com fotos. Separar o que é peso, pivô ou animação.
2. **Tornozelo e pé**, primeiro o direito e depois o esquerdo.
3. **Joelhos**, um lado por vez.
4. **Quadril** por último, porque encosta na cauda e nos 15 vértices de `thigh.L`, que continuam travados.
5. **Fechamento:** corpo inteiro nas 43 animações e, só então, a decisão sobre uma nova referência oficial.

Condições em todos os passos: cópias experimentais da G25, parte superior travada, repouso igual, pés sem escorregar nem entrar no chão, e aprovação visual do Caio.

## Imagens
1. `1_frente.jpg`  2. `2_axila_direita.jpg`  3. `3_axila_direita_mapa.jpg`  4. `4_costas.jpg`

## Como refazer
`src/juntas_ombro/fechamento.py`, `src/fotos_ombros.py` e `src/juntas_ombro/compor_fechamento.py`.
