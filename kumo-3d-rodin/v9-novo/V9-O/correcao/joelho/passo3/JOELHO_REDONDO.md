# Joelho novo, passo 3: joelho redondo e pose nova

26/12. **Aprovado e incorporado:** entrou no oficial como e1e9 ([registro](../incorporacao/REGISTRO_E1E9.md)). Este relatório foi escrito antes da aprovação, quando o oficial era o e1e8 e esta era só uma cópia experimental.

Arquivo: `V9-O/correcao/experimental/kumo_v9_O_exp_e1e8_joelho_3_redondo.blend`, md5 `3a3a5c2a5788f7e0ff32855234b162c0`.

## Primeiro, os ossos

O Caio pediu para conferir, antes das formas, se os ossos permitem a postura desejada. **Permitem, com um limite de altura.**

- **Canela esquerda tombada:** era da pose, não do osso. O quadril não estava centrado entre os pés. Movendo o quadril 3 cm para o lado direito do Kumo e girando 5°, ela vai de 44° para 20°, sem mexer nos pés.
- **Altura do joelho:** com a sola inteira no chão, o osso do joelho chega no máximo a 22 cm, porque a canela mede só 13 cm. O esquerdo foi de 18 para 21 cm. O direito já estava no teto.
- **Subir mais que isso** pede calcanhar erguido ou canela mais comprida. Não fiz nenhum dos dois.

## Resultado

- **Os joelhos estão cheios e redondos,** separados da canela e do pé.
- **O quadril está baixo, com a barriga entre as coxas,** e o tronco inclina 12°, igual à pose ereta de antes.
- **As mãos encostam nos joelhos.** O contato é nas pontas dos dedos, que entram até 6 mm na pele.
- **As KQ quase não mudam:** no máximo 5,9 mm, só em KQ_Andar e KQ_Trotar, sem piorar nenhuma medida. O Kumo parado não muda nada em relação ao passo 2.

![Corpo inteiro](1_corpo_inteiro.jpg)

![Pernas de perto](2_pernas_de_perto.jpg)

Vídeos: `agachar.mp4` (corpo inteiro), `pernas.mp4` (de perto) e `animacoes.mp4` (Caminhar, Correr e Pular, em metade da velocidade). Neles, o oficial e o passo 2 usam a pose ereta de antes, e o passo 3 usa a pose nova.

## Agachar: antes e agora

| | Passo 2 | Meta | Passo 3 | Passa? |
|---|---|---|---|---|
| Volume do joelho esquerdo | 47% | 70% | **83%** | Sim |
| Volume do joelho direito | 44% | 70% | **72%** | Sim, por pouco |
| Canela esquerda tombada | 44° | 30° | **20°** | Sim |
| Atrás do joelho direito | 58 mm | 40 mm | **21 mm** | Sim |
| Virilha direita | 54 mm | 40 mm | **62 mm** | Não, piorou |
| Coxa direita, dobrada nela mesma | 48 mm | 40 mm | **37 mm** | Sim |

Só com as formas, na pose ereta antiga, os joelhos já vão a 73% e 74%. Só com a pose nova, sem as formas, ficariam em 55% e 37%. O volume vem das formas; a posição vem da pose. A piora na virilha também vem da pose: sem as formas, já são 61 mm.

## Nas animações

Volume mínimo do joelho (esquerdo / direito), em todos os quadros:

| | Oficial | Passo 2 | Passo 3 |
|---|---|---|---|
| Caminhar | 66 / 63% | 71 / 73% | **76 / 75%** |
| Correr | 51 / 45% | 56 / 61% | **70 / 72%** |
| Pular | 49 / 43% | 56 / 58% | **72 / 77%** |
| O_Correr | 43 / 35% | 48 / 52% | **67 / 76%** |
| O_Agachar | 29 / 25% | 34 / 39% | **57 / 73%** |
| KQ, a pior | 46 / 37% | 60 / 36% | 60 / 36% |

**O que piorou em relação ao passo 2:**

- Arestas esmagadas fora das KQ: 1.710 → 2.166 (no oficial, 2.804). Quase tudo vem de O_Agachar: 947 → 1.307, mais que as 966 do oficial.
- A pele entra mais em Pular (27 → 41 mm), O_Andar (1 → 25), Comemorar (0 → 20), Cair (0 → 6) e Correr (50 → 55).
- O tornozelo esquerdo perde 6 pontos em O_Agachar (88 → 82%) e 2 em Correr.

![Outras animações](3_outras_animacoes.jpg)

![KQ e O_](4_kq_e_o.jpg)

## O que ainda não passa

1. **Virilha direita:** 62 mm, com corte de 40. É a dobra entre a coxa e o quadril, no ponto mais baixo; na descida, quatro quadros antes, são 27 mm. Pede uma correção no quadril, não no joelho.
2. **Barriga e quadril dobrados neles mesmos:** 57 mm. Eram 46 na pose anterior.
3. **Mãos:** encostam, mas ainda não abraçam o joelho.
4. **Visto de longe, a diferença é discreta:** o joelho muda bastante de perto, mas o corpo inteiro parece pouco mais baixo que no passo 2.
5. **Marca escura no quadril esquerdo,** perto da cauda: já existe no oficial e diminuiu, mas ainda aparece.
6. **KQ:** continuam com o joelho dobrando para o lado errado. As formas novas não resolvem isso; é preciso refazer essas ações.

O agachamento **não** está finalizado. A pose existe só como estudo, em `poses.json`: ela não virou animação do modelo.

## O que mudou na cópia

- **6 formas novas,** 3 por perna (`Corr_joelho_redondo_1` a `3`), em 191 pontos na esquerda e 180 na direita. Cada uma é movida só pela dobra do joelho, vale zero até 40° e só aparece quando ele dobra para o lado certo.

Não mudaram: pesos, malha, ossos, formas antigas, curvas das 43 animações, cauda e os 15 vértices de `thigh.L`.

## Um erro que corrigi no caminho

Na primeira versão, 4 pontos da perna esquerda pulavam até 45 mm nos últimos 4° da dobra. As animações não mostravam, mas a descida do agachar mostraria. Suavizei as formas e refiz a cópia e as medidas. Agora, a cada 5° de dobra, elas andam no máximo 14 mm.

## Conferência

- Do passo 2 para o 3, 5.645 itens comparados um a um: nenhum antigo mudou (`medidas/conferir.json`).
- No arquivo inteiro, 20.736 itens: só as formas e os drivers do Kumo (`medidas/integridade.json`).
- Godot 4.4.1: as 43 animações tocam igual ao Blender, com diferença de até 0,08 mm. Misturas entre animações e IK do jogo continuam sem teste.
- Trancos: nenhuma ação piora (`medidas/trancos.json`).

## Arquivos

Scripts em `kumo-3d-rodin/v9-novo/src/joelho/`, com o uso no topo de cada um.

| Script | Faz | Resultado |
|---|---|---|
| `joelho_redondo.py` | Calcula as formas | `passo3.json` |
| `aplicar_passo3.py` | Grava a cópia | o `.blend` |
| `conferir.py` | Só mudou o autorizado? | `medidas/conferir.json` |
| `medir.py` | 43 animações | `medidas/oficial_x_passo3.json` e `passo2_x_passo3.json` |
| `trancos.py`, `comparar_godot.py` | Trancos e Godot | `medidas/trancos.json` e `godot.json` |
| `malhas_passo3.py`, `montar_passo3.py` | Vídeos e imagens | nesta pasta |

`src/agachar/poses.py` ganhou a opção `gira`; as poses antigas dão o mesmo resultado. As medidas da pose estão em `medidas/poses_deforma.json`.

**Sobre a régua:** as tabelas usam as partes do corpo do oficial, como nos passos 1 e 2. O `passo2_x_passo3.json` usa as do passo 2, e lá o joelho dá números mais altos (96% e 72%). Não compare um com o outro.
