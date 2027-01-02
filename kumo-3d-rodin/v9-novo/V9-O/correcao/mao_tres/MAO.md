# Mão de 3 dedos e polegar, igual dos dois lados

29/12. **Aprovada:** entrou no oficial como e1e12, junto com o braço ([registro](../braco_espelho/incorporacao/REGISTRO_E1E12.md)). O texto abaixo é o do teste. Tudo está na cópia `experimental/kumo_v9_O_exp_e1e11_mao_tres.blend` (md5 `619965a9c82818570d38747944a8ba40`), feita do e1e11. O oficial e o estúdio não mudaram.

O Caio viu a mão de 4 dedos e polegar e pediu: "Refaça, o Kumo tem quatro dedos, 3 dedos e um polegar. como na versão antiga". A cópia `mao_integrada` fica guardada, mas foi **descartada**.

## O que foi feito

- **Direita:** não mudou. Ela já tem 3 dedos e polegar, cada um com seus ossos.
- **Esquerda:** a mão antiga saiu. Ela tinha dois dedos colados em 17/12, e um deles não tinha osso. Entrou a direita, espelhada e costurada no antebraço, 11 a 14 cm acima do pulso.
- **Ossos:** nenhum novo. Os dos dedos da esquerda passaram a ser o espelho dos da direita.
- **Animações:** nenhuma curva mudou.
- **Pontos:** o total é o mesmo. A mão nova tem 39 pontos a menos, que foram postos no meio de arestas compridas e não mudam a forma.

![Corpo](1_corpo.jpg)

![Mãos](2_maos.jpg)

O vídeo `maos.mp4` mostra os dedos fechando um de cada vez e o Comemorar, de hoje e com a mão nova.

## O que foi conferido

- **Só a mão esquerda mudou:** 50.537 itens do e1e11 comparados. Mudaram só os 8 ossos de dedos da esquerda.
- **Costura fechada:** a malha não ganhou nenhum buraco.
- **Godot 4.4.1:** as 44 animações batem com o Blender em até 0,08 mm.

## Mão esquerda entrando no corpo, nas 44 animações

| Animação | Hoje | Nova |
|---|---|---|
| Pular | 56 mm | 26 mm |
| KQ_Andar | 47 mm | 20 mm |
| Caminhar | 14 mm | 0 mm |
| O_Agachar | 14 mm | 0 mm |
| O_Agachar_2 | 11 mm | 2 mm |
| KQ_Sentado | 87 mm | 93 mm |
| Cair | 49 mm | 59 mm |
| Comemorar | 32 mm | 44 mm |

Das 44, 12 melhoram e 6 pioram: as três últimas da tabela e outras três, em até 0,3 mm. A lista completa está em `medidas/animacoes.json`.

![Animações](3_animacoes.jpg)

## O que ainda incomoda

- **Emenda de cor:** na mão esquerda dá para ver, de perto, onde a pintura do braço encontra a da mão. Corrigir pede pintar a textura.
- **Mão bem fechada:** os dedos ficam com dobras duras. A direita já é assim; a esquerda herdou.
- **Comemorar novo:** está em outra cópia e não foi testado com esta mão.

## Arquivos

- Números em `medidas/`: `integrar.json`, `conferencia.json`, `animacoes.json` e `godot.json`.
- Scripts: `src/mao_tres/integrar.py` (grava a cópia) e `src/mao_tres/folhas.py`. As contas da costura, a conferência, as medidas e as fotos usam os de `src/mao_integrada/`.
