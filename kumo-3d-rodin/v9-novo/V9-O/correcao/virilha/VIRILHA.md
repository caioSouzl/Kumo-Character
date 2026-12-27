# Virilha direita no agachar

26/12. **Em avaliação.** É uma cópia experimental do oficial (e1e9). O oficial não mudou, e nada foi incorporado.

**Cópia:** `V9-O/correcao/experimental/kumo_v9_O_exp_e1e9_virilha.blend`, md5 `ba29a7ba9d5db93b85820846bfa25f55`.

## Em resumo

- **A virilha direita agora passa:** a pele entrava 62 mm, agora entra 30. O corte é 40.
- **Nenhuma das 43 animações mudou:** diferença zero em todos os quadros.
- **Quase não se vê por fora:** a dobra fica escondida atrás do joelho e da mão.

![A dobra em corte](1_dobra_em_corte.png)

## O que acontecia

Quando ele agacha fundo, a coxa sobe 103° e encosta na barriga. A dobra ficava tão funda que as duas paredes se cruzavam. Com a coxa a 95°, ela entra 28 mm no tronco; a 99°, já são 63.

## O que foi feito

- **Uma forma nova,** `Corr_virilha.R`, em 34 pontos. Ela deixa a dobra mais rasa, e as paredes deixam de se cruzar.
- **Só liga no agachar fundo:** começa em 83° e fica inteira em 99°. Entre as animações, a que mais dobra essa coxa é KQ_Levantar, com 82°. Por isso nenhuma muda.
- **A pele à vista quase não anda:** numa primeira versão a virilha ia a 24 mm, mas aparecia uma quina em cima da coxa. Preferi 30 mm e a coxa lisa.

Não mudaram: pesos, ossos, malha, formas antigas, animações, cauda e os 15 vértices de `thigh.L`.

## Na pose Agachado

| | Oficial | Cópia | Corte |
|---|---|---|---|
| Virilha direita, pele que entra | 62 mm | **30 mm** | 40 |
| Área que entra | 283 cm² | **114 cm²** | |
| Arestas esticadas mais de 2 vezes, em volta | 2 | **0** | |
| Arestas esmagadas, em volta | 5 | 10 | |
| Volume da bacia | 78,9% | 78,6% | 70% |

**O que piorou:** 5 arestas a mais ficam esmagadas dentro da dobra.

![Corpo inteiro](2_corpo_inteiro.jpg)

![De perto](3_de_perto_sem_o_braco.jpg)

## O que ainda não passa

- **Entre as pernas, perto da cauda:** o quadril dobra nele mesmo, 50 mm (eram 57). Não é a virilha direita, e esta correção não trata disso.
- **Pular, O_Andar, Comemorar, Cair e Correr:** a pele que entra mais desde o joelho novo continua igual, porque a forma não liga nessas ações.
- **KQ:** o joelho ainda dobra para o lado errado.

## Transições e agachar no Godot (27/12)

O Codex revisou o commit `21a45fb` e apontou dois pontos sem teste. Testei no Godot 4.4.1 (`medidas/misturas.json`):

- **Trocas entre as 43 animações:** 3.612, sempre partindo do quadro em que a coxa está mais dobrada. Ela não passa de 81,6°, e a forma fica em zero. No jogo a forma vem gravada em cada animação, então uma mistura entre elas não tem como ligá-la.
- **Agachar provisório:** a pose virou uma ação só de teste, fora do repositório, com descida, permanência e subida. O Godot toca igual ao Blender (0,013 mm), e a virilha entra no máximo 30 mm; sem a forma, 63.
- **Entrar e sair do agachar:** 258 trocas com as 43, de 0,1, 0,2 e 0,4 segundo. A virilha passa de 40 mm em 2 dos 2.064 quadros medidos; sem a forma, seriam 333. O pior tem 47 mm (68 sem a forma), em KQ_Levantar → agachado.
- **Defeito pequeno:** nessas trocas o Godot liga a forma pelo tempo, e não pelo ângulo da coxa. Em 6 quadros, em trocas com KQ_Conversar, KQ_Sentado, KQ_Sentar e KQ_Trotar, a pele entra mais do que sem a forma, até 12 mm a mais. Nenhum passa de 40 mm.

## Limites

- O teste do Godot é um projeto de validação. O jogo (`projetos/jogo`) ainda não usa este modelo.
- As trocas foram medidas, mas não vistas em vídeo.

- A pose Agachado ainda não é uma animação do modelo. O ganho só aparece no jogo quando ela virar animação e a forma for gravada junto.
- O estúdio não tem esta forma: ele continua com o e1e9.
- Quando a coxa dobra mais de 83° em outra direção, não foi testado.

## Conferência

- 5.657 itens antigos comparados, nenhum mudou (`medidas/conferir.json`). No arquivo inteiro, 20.736 itens: só as formas e os drivers do Kumo (`medidas/integridade.json`).
- As 43 animações, 1.546 quadros, todos os pontos: diferença zero (`medidas/oficial_x_copia.json`, que também traz a descida passo a passo).
- Godot 4.4.1: as 43 tocam igual ao Blender, até 0,08 mm (`medidas/godot.json`). O GLB precisa ser importado a 24 quadros por segundo e sem a otimização de animação; com a configuração padrão do Godot, a diferença chegou a 102 mm.

## Arquivos

Scripts em `kumo-3d-rodin/v9-novo/src/virilha/`, com o uso no topo de cada um: `virilha.py` calcula a forma (`virilha.json`), `aplicar_virilha.py` grava a cópia, `medir.py`, `corte.py` e `fotos.py`. O `src/joelho/conferir.py` passou a aceitar o nome da forma pelo `.json`.
