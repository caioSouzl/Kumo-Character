# Cor da emenda na mão esquerda

30/12. **Aprovado:** entrou no oficial como e1e13 ([registro](incorporacao/REGISTRO_E1E13.md)). O texto abaixo é o do teste. Tudo está na cópia `experimental/kumo_v9_O_exp_e1e12_cor_mao.blend` (md5 `2576ec09f8ea9a7f8c27df78012a42f7`), feita do e1e12. O oficial não mudou, e o estúdio ainda mostra a cor antiga.

![Antes e depois](1_antes_depois.jpg)

## A causa

A mão esquerda é um espelho da direita e usava a mesma pintura dela. As manchas da mão não combinavam com as do braço esquerdo, e aparecia uma linha perto dos nós dos dedos.

## O que foi feito

- **Pintura própria:** a mão esquerda ganhou uma cópia da pintura num espaço livre da textura. Agora dá para mudar uma mão sem mudar a outra.
- **Cor na emenda:** ali, a cor da mão vira a do braço, e a diferença some aos poucos pela pele. O brilho e o relevo foram só copiados.

| Diferença de cor na emenda (0 a 255) | Antes | Depois |
|---|---|---|
| Média | 17,7 | 2,1 |
| Pior trecho | 49,9 | 7,8 |
| Emenda com diferença acima de 10 | 528 mm | 0 |

## O que foi conferido

- **Só a pintura mudou:** forma, ossos, pesos e animações são iguais (50.537 itens comparados; mudaram só as três imagens).
- **O resto do corpo:** nenhum pixel usado por ele mudou, nem os da mão direita.
- **No jogo:** o arquivo exportado tem as mesmas 44 animações, com curvas iguais, e a emenda não aparece no Godot 4.4.1.

## O que ficou diferente

Perto da emenda, as manchas da mão esquerda não são mais idênticas às da direita. É o preço de combinar com o braço.

## Estúdio: controle "Abrir" da mão direita

Na aba Mãos, "Abrir" juntava os dedos da direita. Corrigido no v9: as duas mãos abrem igual (de 105,8 para 137,1 mm entre o primeiro e o terceiro dedo). A pose pronta "Acenar" usa o mesmo controle. O v8 tem o mesmo defeito e ficou como estava.

## Arquivos

- Números em `medidas/`: `pintura.json`, `conferencia.json`, `jogo.json` e `estudio.json`.
- Scripts em `kumo-3d-rodin/v9-novo/src/cor_emenda/`: `aplicar.py` (lê e grava a cópia), `pintura.py` (contas), `conferir.py` e `folha.py`.
