# Registro da referência e1e10 (virilha direita no oficial)

**Aprovação:** em 27/12, à pergunta se podia salvar a correção no oficial como e1e10, guardando o e1e9, e atualizar o estúdio, o Caio enviou a revisão do Codex com esta resposta: "Pode salvar a correção como e1e10, preservar o e1e9 e atualizar o estúdio."

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e10.blend` (nova referência) | `ba29a7ba9d5db93b85820846bfa25f55` | `79d9ed8e3485132cb53990a160740bbe9078524d24430d9d87d04f4b1f8d3cf3` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e9.blend` (guardado, sem mudança) | `3a3a5c2a5788f7e0ff32855234b162c0` | `31b75b477b2349a7fffe2a2e471e050ba1e3b7dc95b9d106fef5966348ab12b3` |

O e1e10 é idêntico, byte a byte, à cópia que o Caio viu nas imagens (`experimental/kumo_v9_O_exp_e1e9_virilha.blend`). Para voltar atrás, basta usar o e1e9.

## O que entrou

Uma forma, `Corr_virilha.R`, que deixa a dobra da virilha direita mais rasa no agachar fundo ([relatório](../VIRILHA.md)).

## O que não entrou

A animação do agachar. As 43 animações são as mesmas do e1e9.

## Conferência (`conferencia.json`)

| Item | Resultado |
|---|---|
| Diferença para o e1e9 | 2 de 20.736 itens: as formas e os drivers do Kumo |
| Curvas das 43 animações | 10.337 comparadas, nenhuma diferente |
| Pele nas 43 animações e no Kumo parado | Diferença zero |
| 15 vértices de `thigh.L` | Pesos iguais |
| Ossos por vértice | No máximo 4 |
| Oficiais antigos e cópias | 11 arquivos intactos |

## Estúdio (Central do Kumo)

Mostra o e1e10. Na aba Pose, o botão **Agachado** já usa a virilha corrigida. Testado contra o Blender: 4 poses e 4 quadros de animação, com até 0,03 mm de diferença; os 43 botões tocam, sem erros, no computador e em tela de celular; o v8 não mudou.

## O que continua

- Entre as pernas, perto da cauda, a pele ainda entra 50 mm no agachar.
- Ao entrar e sair do agachar no Godot, 2 de 3.870 quadros passam de 40 mm; o pior tem 47.
- KQ: o joelho ainda dobra para o lado errado.
- O projeto do jogo (`projetos/jogo`) e os arquivos do Roblox não foram alterados.
