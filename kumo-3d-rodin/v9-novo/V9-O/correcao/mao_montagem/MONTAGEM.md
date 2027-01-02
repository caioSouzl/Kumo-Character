# Mão de cinco dedos: montagem visual

29/12. **Em avaliação.** É só uma montagem para o Caio olhar. As mãos novas são objetos soltos, sem ossos, na cópia `experimental/kumo_v9_O_exp_e1e11_mao_montagem.blend` (md5 `69d24d30022dfdf66e0b09e1ca4a8903`). O oficial e o estúdio não mudaram.

"Cinco dedos" aqui quer dizer **4 dedos e o polegar**.

## De onde vem a mão

A mão esquerda original do Kumo tinha 4 dedos e polegar. Em 17/12, o Caio escolheu juntar os dois do meio, para ela ficar igual à direita (`V9-O/LEIAME.md`). A mão original continua em `kumo_v9.blend`, e a junção só mudou 52 pontos de lugar. Esta montagem usa a mão original e o espelho dela.

## Quantos dedos existem

| Mão | Pontas na malha | Dedos com ossos próprios |
|---|---|---|
| Esquerda original | 5, separadas | 4 (faltaria 1) |
| Esquerda de hoje | 5, com duas quase coladas (27 mm) | 4 |
| Direita de hoje | 4 | 4 |

![Contagem](4_contagem.jpg)

**Achado:** na mão esquerda de hoje, um dos dois dedos juntados (o rosa) não segue nenhum osso de dedo, só o da palma. Quando a mão fecha, ele não dobra com o outro.

## As mãos abertas

![Mãos abertas](1_maos_abertas.jpg)

As mãos foram abertas só para a foto, por uma conta que desdobra a palma e os dedos. Não é uma pose do esqueleto.

## No corpo

![No corpo](2_no_corpo.jpg)

![De perto](3_mao_direita_de_perto.jpg)

- **Emenda:** o corte no pulso direito aparece de propósito. Nada foi costurado.
- **Encaixe:** o centro do pulso coincide. A cópia fica 16% mais larga que o pulso de hoje (178 e 154 mm) e o antebraço dela sai até 29 mm da direção do atual.

## O que não mudou

- 11.238 itens do e1e11 comparados (malha, texturas, pesos, formas, ossos, restrições, drivers e as 44 animações): nenhum mudou.
- **Formas corretivas:** são 19, e nenhuma mexe nas mãos. Trocar a mão não obriga a refazer cabeça nem joelhos.

## O que faltaria para virar mão de verdade

1. Costurar a mão no pulso direito, ajustando a largura.
2. Criar os ossos do quarto dedo nas duas mãos (dois por mão) e os pesos.
3. Conferir as mãos nas 44 animações e no Godot.

## Correção do teste de 28/12

O `mao_espelho/TESTE.md` não testou uma cópia da mão. Ele só empurrou os pontos da mão direita, que tem um dedo a menos. O Codex apontou isso, e ele está certo.

## Arquivos

- Números: `medidas/montagem.json` e `medidas/integridade.json`.
- Scripts em `kumo-3d-rodin/v9-novo/src/mao_montagem/`: `mao5.py` (contas), `montar.py` (grava a cópia), `medir.py`, `fotos.py`, `contagem.py` e `folhas.py`.
