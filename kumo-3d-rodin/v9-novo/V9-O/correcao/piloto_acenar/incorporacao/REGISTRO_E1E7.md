# Registro da referência e1e7 (aceno novo no oficial)

> **Substituído em 24/12 pelo e1e8**, que tem também a pele da G25: `../../pele_oficial/incorporacao/REGISTRO_E1E8.md`. O e1e7 fica guardado.

**Aprovação:** em 24/12, o Caio aprovou o aceno do piloto e mandou salvar no oficial. O e1e7 é o e1e6 com **só** a ação `O_Acenar` trocada pela do piloto.

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e7.blend` (nova referência) | `6eb22982257fb59bd491c80fd5915682` | `e4ef5065a5fbe5bf90da563dba7025974a7fb51a5695f749fcd882d5b1edd166` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e6.blend` (guardado, sem mudança) | `9ab48cd424d56030b1ed147b5b597e55` | `006fcc144feffc421214e3a9772584cf1a6798212c5908455bac0f3c665d57d0` |

## O que entrou e o que não entrou

- **Entrou:** 32 curvas de giro dos dois braços (ombro, braço, antebraço e mão), só em `O_Acenar`. São 32, e não 12, porque a ação aprovada já trazia a correção do giro dos braços feita na cópia corrigida.
- **Não entrou:** a pele da G25, os braços corrigidos das outras animações e o passo 2. Malha, pesos, ossos, Shape Keys e as outras 42 ações são iguais aos do e1e6.

## Conferência (`conferencia.json`, `quatro_criterios.json`, `travas.json`)

| Item | Resultado |
|---|---|
| Diferença para o e1e6 | 32 de 20.736 itens, todos em `O_Acenar` e iguais aos do piloto |
| Movimento nas outras 42 ações | Diferença zero |
| Movimento do aceno contra o piloto | Diferença zero |
| Mão ou antebraço dentro da cabeça, no Godot | Oficial anterior: até 6 cm. Novo: nunca, nem nas 8 trocas com Parado e O_Andar |
| Maior tranco da mão nas trocas | Oficial anterior: 6,9 cm. Novo: 6,2 cm |
| Travas do script | 8 de 8 testes |

## Diferença para o vídeo aprovado

O vídeo mostra o aceno com a pele da G25. O oficial tem a pele dele, então o ombro direito marca um pouco mais que no piloto:

| Pele do braço e do ombro no aceno | Oficial anterior | Piloto | Oficial novo |
|---|---|---|---|
| Aresta mais esticada | 7,9 vezes | 2,4 vezes | 5,3 vezes |
| Arestas acima de 2 vezes, por quadro | 32 | 4 | 23 |

O novo fica melhor que o anterior e pior que o piloto. Ver `comparacao.jpg`. Para igualar o piloto, seria preciso levar a pele da G25 para o oficial, o que não foi aprovado.

O braço esquerdo gira 23° a mais por dentro ao entrar no aceno, porque as outras ações ainda têm o giro antigo. A mão esquerda gira igual. Nas fotos da troca, não vi diferença.
