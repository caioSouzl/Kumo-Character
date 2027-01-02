# Registro da referência e1e11 (agachar novo no oficial)

**Aprovação:** em 28/12, depois de receber o vídeo com a cor da pálpebra corrigida e a pergunta se o movimento parecia natural, o Caio respondeu: "Está natural, pode salvar no oficial e atualizar no estúdio."

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e11.blend` (nova referência) | `227e64d64007f1b7341c12524e50d42b` | `544f2095f714244e755e05624a86f87de250463ef89513fb4de600f21d1dfedc` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e10.blend` (guardado, sem mudança) | `ba29a7ba9d5db93b85820846bfa25f55` | `79d9ed8e3485132cb53990a160740bbe9078524d24430d9d87d04f4b1f8d3cf3` |

O e1e11 é idêntico, byte a byte, à cópia do vídeo (`experimental/kumo_v9_O_exp_e1e10_agachar.blend`). Para voltar atrás, basta usar o e1e10.

## O que entrou

Uma animação, `O_Agachar_2`, de 0 a 60 ([relatório](../ANIMACAO.md)). Agora são 44.

## O que não mudou

O corpo, os ossos, os pesos, as formas e as 43 animações de antes. A `O_Agachar` antiga continua no arquivo.

## Conferência (`conferencia.json`)

| Item | Resultado |
|---|---|
| Diferença para o e1e10 | Nenhum dos 20.736 itens mudou; 1.009 novos, todos da `O_Agachar_2` |
| Curvas das 43 animações | 10.337 comparadas, nenhuma diferente |
| Ossos por vértice | No máximo 4 |
| Oficiais antigos e cópias | 13 arquivos intactos |

## Estúdio (Central do Kumo)

Mostra o e1e11. A animação está na aba Animação, no botão **O_Agachar_2 · novo**. Testado contra o Blender: 4 poses e 6 quadros de animação, com até 0,03 mm de diferença; os 44 botões tocam, sem erros; a página abre sem erros em tela de celular; o v8 não mudou.

## O que continua

- Entre as pernas, perto da cauda, a pele entra até 54 mm no agachar (corte 40).
- Nas trocas no Godot, 2 de 3.870 quadros passam de 40 mm; o pior tem 47.
- O projeto do jogo (`projetos/jogo`) e os arquivos do Roblox não foram alterados.
