# Olhos que se movem, segunda versão

30/12. **Aprovado pelo Caio: a versão do reflexo a 30% entrou no oficial como e1e14** ([registro](../incorporacao/REGISTRO_E1E14.md)). O texto abaixo é o de antes da aprovação. Esta versão segue a crítica do Codex à [primeira](../OLHOS.md). São duas cópias, feitas do e1e13, na pasta `experimental`:

| Cópia | Reflexo | md5 |
|---|---|---|
| `kumo_v9_O_exp_e1e13_olhos_giro_2.blend` | Peça que segue 30% do olho | `5c1208c54dfe2f7e180f1fe8d1bbd63b` |
| `kumo_v9_O_exp_e1e13_olhos_giro_2_cornea.blend` | Película transparente que reflete a luz | `27200da2a798797b1d0f9636f30660a9` |

![Dez posições, de frente e de três quartos](1_olhar_2.jpg)

O vídeo `olhar_2.mp4` mostra a frente e três quartos. Esquerda e direita são sempre as do Kumo.

## O que o Codex pediu e o que foi feito

| Pedido | O que foi feito |
|---|---|
| Borda arredondada, com mais pontos só ali | A malha foi cortada numa linha lisa em volta de cada olho (632 pontos a mais). O recorte da pupila ficou liso |
| Limite por olho, com freio no fim | Cada olho tem o seu limite em 8 direções. Os últimos 20% freiam aos poucos |
| Controle separado, com opção de passar do limite | `controle_olho.L` e `controle_olho.R`, somados ao `controle_olhar`. A opção `sem_limite` de cada um desliga o freio |
| Kumo parado igual ao de hoje | Anel dourado com a largura e as cores de hoje; borda do anel e do reflexo suaves |
| Reflexo em 30% contra córnea transparente | As duas versões, no Blender e no Godot |
| Conferir as nove animações com olhar | Passaram (tabela abaixo) |

## Limites

É até onde a pupila fica com 60% à mostra, com teto de 44°. Os 60% são a sugestão do Codex; falta o Caio julgar o visual.

| Olho | Para o nariz | Para fora | Cima | Baixo |
|---|---|---|---|---|
| Esquerdo | 12° | 44° | 26° | 27° |
| Direito | 15° | 44° | 28° | 31° |

As diagonais estão em `medidas/limites.json`. Nas diagonais para fora, o olho para um pouco antes do medido (cerca de 34° no esquerdo e de 35 a 39° no direito), para a curva do limite não ter bicos.

## Medidas

| Medida | Resultado |
|---|---|
| Pupila à mostra com o Kumo parado | 100% nos dois olhos (a primeira versão tinha 95% no esquerdo) |
| Mudança na forma da íris ao girar | 0,0005 mm |
| Íris ou reflexo furando a pálpebra na piscada (15 olhares, 7 quadros) | 0 pontos |
| Nove animações: íris ou reflexo furando a pálpebra | 0 pontos |
| Nove animações: maior giro | 8,9°, antes de o freio começar |
| Nove animações: menor parte da pupila fora da pele | 84% (`O_Mostrar`, olho esquerdo) |
| Pesos, ossos fora dos olhos, curvas das animações e formas corretivas que mudaram | 0 |

**Na malha:** 124 pontos de volta dos olhos mudaram de lugar, no máximo 9,1 mm. Nas fotos, o contorno da cabeça é igual de frente; de três quartos mudam 26 pixels de 152.978. A pintura fora dos olhos só ganhou o quadradinho da linha da pálpebra (abaixo).

## Reflexo ou córnea?

![Comparação no Blender e no Godot](2_reflexo_ou_cornea.jpg)

| | Reflexo seguindo 30% | Córnea transparente |
|---|---|---|
| Aparece nos dois olhos | Sempre | Só no olho virado para a luz (na luz do teste) |
| Kumo parado | Igual ao de hoje | Perde a pontinha branca de um olho e muda a do outro |
| Piscada | Fica embaixo da pálpebra | Fura a pálpebra em até 1,3 mm |
| Godot | Funciona com um ajuste: desenhar o reflexo depois da íris | O material não passa na exportação e precisa ser refeito lá |

**Recomendação do Claude:** o reflexo seguindo 30%. Na dúvida que o Codex deixou, a córnea perde no critério dele mesmo (complicar no Godot, no estúdio ou no Roblox).

## Erro da primeira versão, corrigido aqui

Com os olhos fechados, o Kumo de hoje tem uma linha escura na pálpebra. Ela usava a tinta da pupila antiga, e por isso ficou amarela na primeira versão. Agora a linha tem um quadradinho de tinta só dela, num espaço vazio da textura, e voltou a ser escura (16 faces). A cópia da primeira versão continua com o defeito.

## O que ainda incomoda

- **Bem de perto,** no canto de baixo do olho esquerdo, perto do nariz, sobram uma pequena lasca clara e uns pontinhos esverdeados na borda.
- **O brilho largo da pupila** esquerda, que vem da luz, mudou um pouco de lugar, porque a pupila agora é mais redonda.
- **Olhar muito para baixo ou para cima** corta a pupila na borda. É o efeito dos 60%.
- **No Godot,** sem o ajuste da ordem, o reflexo quase some dentro da pupila. O jeito mais seguro para levar também ao Roblox é juntar íris e reflexo numa peça só, com a mesma imagem. Não foi feito.
- **Não testado:** a página do estúdio e o Roblox. No Godot foram vistas sete poses, e não as nove animações.

## Arquivos

- Números em `medidas/`: `alcance`, `limites`, `borda`, `piscada`, `piscada_cornea`, `animacoes` e `conferencia` (`.json`).
- Scripts em `kumo-3d-rodin/v9-novo/src/olhos_giro/v2/`: `pecas.py`, `borda.py`, `cilios.py`, `montar.py`, `limites.py`, `animacoes.py`, `conferir.py`, `freio.py`, `folha.py`, `exportar_teste.py` e `foto_olho.gd`.
