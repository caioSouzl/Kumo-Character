# Mão de cinco dedos, costurada e com ossos

29/12. **Descartada pelo Caio no mesmo dia:** o Kumo tem 3 dedos e polegar. A versão refeita está em [`mao_tres/MAO.md`](../mao_tres/MAO.md).

Tudo está na cópia `experimental/kumo_v9_O_exp_e1e11_mao_integrada.blend` (md5 `67dd8ee759986191fab5ce99bd5ef69b`), feita do e1e11. O oficial e o estúdio não mudaram.

"Cinco dedos" quer dizer **4 dedos e o polegar**, iguais nas duas mãos.

## O que foi feito

- **Esquerda:** os dois dedos juntados em 17/12 se separaram. São 52 pontos de volta ao lugar original.
- **Direita:** a mão antiga saiu. Entrou a esquerda, espelhada e costurada no antebraço, 11 a 14 cm acima do pulso. A borda foi moldada na pele que já estava ali.
- **Ossos:** entrou o `dedo4`, com duas partes em cada mão. Ele fica entre o `dedo2` e o `dedo3`, porque os nomes antigos não podiam mudar.
- **Animações:** nas 14 que mexem os dedos, o `dedo4` ganhou curvas próprias, iguais às do `dedo2`. Nenhuma curva antiga mudou.

![Corpo](1_corpo.jpg)

![Mão direita](2_mao_direita.jpg)

O vídeo `maos.mp4` mostra os dedos fechando um de cada vez e o aceno, de hoje e com a mão nova.

## O que foi conferido

- **Só as mãos mudaram:** 50.751 itens do e1e11 comparados. Mudaram 10 ossos de dedos: os 8 da mão direita e os 2 do `dedo2` esquerdo. O resto é igual, inclusive cauda, texturas, formas e as 10.841 curvas.
- **Costura fechada:** a malha não ganhou nenhum buraco.
- **Godot 4.4.1:** as 44 animações batem com o Blender em até 0,08 mm.
- **Peso no jogo:** 104 faces e 4 ossos a mais.

## Mãos entrando no corpo, nas 44 animações

| Animação | Mão | Hoje | Nova |
|---|---|---|---|
| O_Pensando | direita | 33 mm | 13 mm |
| O_Agachar_2 | direita | 10 mm | 17 mm |
| O_Agachar_2 | esquerda | 11 mm | 13 mm |
| Cair | direita | 0 mm | 18 mm |
| Pose_Apresentacao | direita | 17 mm | 37 mm |

Nas KQ, que já atravessavam muito, a mão direita piora até 17 mm em `KQ_Dancar`, e melhora em `KQ_No_Ar`. A lista completa está em `medidas/animacoes.json`.

![Animações](4_animacoes.jpg)

## O que ainda incomoda

![Punho fechado](3_punho_fechado.jpg)

- **Emenda de cor:** na mão direita dá para ver, de perto, onde a pintura do braço encontra a da mão. A forma não tem degrau. Corrigir pede pintar a textura.
- **Punho bem fechado:** o primeiro dedo faz uma ponta na dobra. A mão esquerda já fazia isso; a direita herdou.
- **Polegar:** segue um pouco o antebraço, como hoje. Não mexi nisso.
- **Agachar novo:** pede um retoque nas mãos, por causa dos 17 mm.
- **Comemorar novo:** está em outra cópia e não foi testado com esta mão.

## Arquivos

- Números em `medidas/`: `integrar.json`, `conferencia.json`, `animacoes.json` e `godot.json`.
- Scripts em `kumo-3d-rodin/v9-novo/src/mao_integrada/`: `costura.py` (contas), `integrar.py` (grava a cópia), `conferir.py`, `medir.py`, `fotos.py` e `folhas.py`.
