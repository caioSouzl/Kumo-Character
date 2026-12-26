# Registro da referência e1e9 (joelho novo no oficial)

**Aprovação:** em 26/12, depois de receber os vídeos e as imagens do passo 3, o Caio respondeu: "Está ótimo, pode salvar no oficial e atualizar no estúdio".

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e9.blend` (nova referência) | `3a3a5c2a5788f7e0ff32855234b162c0` | `31b75b477b2349a7fffe2a2e471e050ba1e3b7dc95b9d106fef5966348ab12b3` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e8.blend` (guardado, sem mudança) | `fe19bb85ae2c7acc3795669e5ae68849` | `ddbe73c97618bfef285d3d0081afb059c0b37b34c41d69dee820d5df8a70ffc6` |

O e1e9 é idêntico, byte a byte, à cópia que aparece nos vídeos (`experimental/kumo_v9_O_exp_e1e8_joelho_3_redondo.blend`). Para voltar atrás, basta usar o e1e8.

## O que entrou

- **Passo 1:** um osso extra em cada joelho, com metade do giro da canela, e pesos novos em volta dele ([relatório](../JOELHO.md)).
- **Passo 2:** o peito do pé segue o pé ([relatório](../passo2/PEITO_DO_PE.md)).
- **Passo 3:** 6 formas que deixam o joelho redondo quando dobra ([relatório](../passo3/JOELHO_REDONDO.md)).

## O que não entrou

- **A pose Agachado não é uma animação do modelo.** As 43 animações são as mesmas do e1e8. A pose continua em `../passo3/poses.json`, e virou um botão no estúdio.
- A correção da virilha direita não foi feita.

## Conferência (`conferencia.json`)

| Item | Resultado |
|---|---|
| Diferença para o e1e8 | 6 de 20.736 itens: ossos, restrições, pose salva, pesos, formas e drivers do Kumo |
| Curvas das 43 animações | 10.337 comparadas, nenhuma diferente |
| Kumo parado (`Parado`, 13 quadros) | Até 0,02 mm de diferença |
| 15 vértices de `thigh.L` | Pesos iguais |
| Ossos por vértice | No máximo 4 com peso acima de 0,0001 |
| Oficiais antigos e cópias | 9 arquivos intactos |

Detalhe item a item, passo por passo: `medidas/conferir.json` de cada passo.

## Estúdio (Central do Kumo)

- **Antes:** a página no ar mostrava um v9 antigo, de 14/12, com 10 animações. A troca para o esqueleto novo estava pronta no repositório, mas não tinha sido publicada.
- **Agora:** mostra o e1e9, com as 43 animações em grupos e o botão **Agachado**, na aba Pose.
- **Joelho na página:** ela refaz as contas do osso extra, das formas e dos limites. Esses dados saem do `.blend` por `central/dados_da_pagina.py`. Os limites da canela e do pé não existem no `.blend`: foram medidos nas animações que dobram a perna para o lado certo.
- **Teste contra o Blender:** 4 poses e 4 quadros de animação, com até 0,03 mm de diferença na pele inteira. Os 43 botões tocam, sem erros, no computador e em tela de celular. O v8 deu resultado idêntico antes e depois.
- **Botão Agachado:** o "ombro automático" da página mudava as mãos de lugar em até 4 cm. Os braços foram acertados para as mãos voltarem aos joelhos, então ombro e cotovelo ficam um pouco diferentes dos do estudo.

## O que continua

- **Virilha direita:** a pele entra 62 mm no agachar, e o corte é 40.
- **A pele entra mais** em Pular, O_Andar, Comemorar, Cair e Correr, e há mais arestas esmagadas em O_Agachar.
- **KQ:** o joelho ainda dobra para o lado errado, e o tornozelo afina mais que no e1e8 (passo 2). Só refazendo essas ações.
- O projeto do jogo (`projetos/jogo`) e os arquivos do Roblox não foram alterados.
