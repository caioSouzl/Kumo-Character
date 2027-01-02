# Trocas com o braço novo do Comemorar e do Cair

31/12. Cobrança do Codex no julgamento: o braço esquerdo corrigido entrou no oficial sem medir as passagens para as outras animações. Agora foi medido, no e1e14. Nada mudou no modelo.

## Resultado

**O braço novo melhorou as passagens.** São 744 trocas entre animações de corpo, sem contar as `KQ_`.

| Trocas em que a mistura enterra o braço | Braço antigo (e1e11) | Braço novo (e1e14) |
|---|---|---|
| Comemorar, braço esquerdo, em 384 trocas | 59 | 6 |
| Cair, braço esquerdo, em 384 trocas | 4 | 6 |
| Cair, braço direito, em 384 trocas | 5 | 5 |
| Comemorar, braço direito, em 384 trocas | 0 | 0 |

As trocas entre `Comemorar` e `Cair` contam nas duas linhas. Sobraram cinco pares:

- **`O_Acenar` → `Cair`:** a mão direita passa por dentro da bochecha. É o pior caso, e já era assim antes do braço novo.
- **`Correr` e `O_Apontar` → `Comemorar` ou `Cair`:** o braço já sai encostado no corpo por causa da animação de partida.

![As piores passagens](piores.jpg)

O vermelho é a pele que está dentro de outra parte. Na última linha, `Correr` → `Comemorar`, não se vê nada de fora.

As `KQ_` também foram medidas e são bem piores, porque os braços já começam dentro do corpo. Elas estão marcadas para refazer.

## Como foi medido

- **No Godot 4.4.1:** cada animação sai em 1/4, 1/2, 3/4 e no fim, com misturas de 0,1, 0,2 e 0,4 s, nos dois sentidos.
- **Conta como ruim** quando mais de 100 cm² do antebraço ou da mão estão dentro do corpo **e** isso é pelo menos 25 cm² pior que nas duas pontas. Os dois cortes são escolha nossa.
- **Por que a área:** a profundidade engana. `O_Andar` tem um ponto com 35 mm, e na foto não aparece nada.

## Achado novo: o conferidor só media a mão

O `conferir_animacao.py` não mede o antebraço. Com ele na conta, cinco animações sem alerta têm o braço esquerdo entrando na lateral do corpo:

| Animação | Área no pior quadro |
|---|---|
| Pular | 270 cm² |
| O_Agachar (a antiga) | 154 cm² |
| O_Mostrar | 142 cm² |
| O_Apontar | 129 cm² |
| O_Duvida | 114 cm² |

De fora se vê pouco. A que mais aparece é `Pular`.

## O que isto não cobre

- Só as trocas do `Comemorar` e do `Cair`, e só os braços.
- Tranco e postura não foram medidos aqui.

Números em `trocas.json`. Scripts em `src/trocas/`; o comando `src/conferir_tudo.py` repete tudo.
