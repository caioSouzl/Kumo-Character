# Registro da referência e1e12 (mão esquerda nova e braço corrigido no oficial)

**Aprovação:** em 29/12, depois de receber o vídeo do braço e a pergunta se podia salvar a mão nova e o braço corrigido no oficial e atualizar o estúdio, deixando a cor da emenda para depois, o Caio respondeu: "Sim, pode salvar no oficial e atualizar no estúdio".

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e12.blend` (nova referência) | `ce9a97271215d00563063fc59b770e76` | `20631ff1daac3a889eaefd0f2ade6d5db729f3f42013b177aaa14e34b12b20a0` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e11.blend` (guardado, sem mudança) | `227e64d64007f1b7341c12524e50d42b` | `544f2095f714244e755e05624a86f87de250463ef89513fb4de600f21d1dfedc` |

O e1e12 é idêntico, byte a byte, à cópia aprovada (`experimental/kumo_v9_O_exp_e1e11_mao_tres_braco.blend`). Para voltar atrás, basta usar o e1e11.

## O que entrou

- **Mão esquerda:** 3 dedos e polegar, espelho da direita ([relatório](../../mao_tres/MAO.md)). Os 8 ossos dos dedos esquerdos acompanham.
- **Braço esquerdo:** no `Comemorar` e no `Cair`, faz o mesmo gesto do direito ([relatório](../BRACO.md)).

## O que não mudou

O resto do corpo, os pesos fora da mão, as formas, os outros ossos e as curvas das outras 42 animações.

## Conferência (`conferencia.json`)

| Item | Resultado |
|---|---|
| Diferença para o e1e11, fora da mão esquerda | 50.537 itens comparados; mudaram 8 ossos dos dedos e 96 curvas do braço e da mão, e mais nada |
| Ossos por vértice | No máximo 4 |
| Oficiais antigos e cópias | 20 arquivos intactos |

## Estúdio (Central do Kumo)

Mostra o e1e12. Os botões **Comemorar** e **Cair** ganharam a marca "corrigido". Testado contra o Blender (`estudio.json`): 9 quadros de animação e 5 poses, com até 0,012 mm de diferença. Os 44 botões tocam, a página abre em tela de celular e o v8 não mudou, tudo sem erros.

## O que continua

- **Cor:** de perto, a emenda aparece na mão esquerda. O Caio deixou para depois.
- **KQ_Sentado:** a mão esquerda entra mais no corpo do que antes (87 → 93 mm).
- **Trocas:** a entrada e a saída do Comemorar e do Cair não foram medidas com o braço novo.
- **Estúdio, aba Mãos:** o controle "Abrir" da mão direita junta os dedos em vez de afastar (105,8 → 67,0 mm entre o dedo 1 e o dedo 3; na esquerda, 105,8 → 137,1). Já era assim, e não foi alterado.
- **Jogo:** o projeto do jogo (`projetos/jogo`) e os arquivos do Roblox não foram alterados.
