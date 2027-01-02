# Base de conhecimento do Kumo

Consulte antes de criar, refazer ou corrigir uma animação. **Nada aqui autoriza mudar modelo, rig, pesos ou animações.** Isso é decisão do Caio, caso a caso.

## As três camadas

| Camada | Responde | Onde |
|---|---|---|
| **1. Especificação** | O que vale para o Kumo | [Manual, versão 1.3](MANUAL-KUMO.md) · [Decisões](DECISOES.md) |
| **2. Conhecimento** | Por quê | [Princípios de animação](04-PRINCIPIOS-ANIMACAO.md) · [Deformação e rig](05-DEFORMACAO-E-RIG.md) · [Tempo](02-TEMPO.md) · [Gestos](03-GESTOS.md) · módulos propostos: [06 Anatomia](06-ANATOMIA-FUNCIONAL.md), [07 Contato](07-CONTATO-ENTRE-SUPERFICIES.md), [08 Mecânica](08-MECANICA-DE-ANIMACAO.md) |
| **3. Validação** | Como provar | Ferramentas (abaixo) · módulo proposto: [09 Blender e Godot](09-BLENDER-E-GODOT.md) |

A [revisão técnica](REVISAO-DO-MANUAL.md) diz o tipo de cada regra e o que medir de novo depois de cada correção.

## O que consultar em cada tarefa

| Vou… | Leia antes | Confira com |
|---|---|---|
| Criar um gesto | Manual 1, 2, 5 e 7 · Gestos | `conferir_animacao.py` e `contato.py` |
| Fazer andar ou correr | Manual 1, 3 e 4 · Mecânica | `conferir_animacao.py` (pé e loop) |
| Fazer pulo, queda ou susto | Manual 3 e 4 · Mecânica | `movimento.py` e a figura 4 |
| Mexer em cabeça ou olhar | Manual 1 e 4 · Tempo | `conferir_animacao.py` (olhos) |
| Decidir se o erro é pose ou rig | Manual 6 · Anatomia | `triagem.py` |
| Corrigir o rig | Decisões · Deformação e rig · Anatomia | `amplitude.py`, `combinadas.py` e os hashes |
| Ver corpo dentro de corpo | Contato | `contato.py` |
| Levar para o jogo | Blender e Godot | `godot/validacao/` |

## Três tipos de afirmação

- **Diagnóstico:** o que foi medido. Vale para o rig de hoje.
- **Proposta:** o que eu sugiro, inclusive os números de corte. Não vira regra sozinha.
- **Decisão do Caio:** só o que ele aprovou. Fica em [decisões](DECISOES.md).

## Como a base muda

1. Nova medida ou nova decisão gera uma versão nova do manual (1.1, 1.2, 1.3…), com uma linha na revisão.
2. Proposta só vira decisão com a resposta do Caio, anotada com a data.
3. Rig corrigido e aprovado: medir de novo o que a revisão lista antes de usar os números.
4. A versão 1.0 está no commit `cd71a8b`.

## Ferramentas

Todas só leem. Rodam em `kumo-3d-rodin/v9-novo`, e cada uma explica o uso no topo.

| Script | Mede |
|---|---|
| `src/conferir_animacao.py` | Braço, silhueta, pés, loop, olhos, piscada, arcos, limites |
| `src/manual_animacao/peso.py` | Centro do peso, com várias densidades da cabeça |
| `src/manual_animacao/zona_braco.py`, `bracos_inclinado.py` | Onde o braço pode ir, em repouso e com a cabeça inclinada |
| `src/manual_animacao/combinadas.py` | Limite da junta quando a vizinha dobra; quanto uma puxa a outra |
| `src/manual_animacao/contato.py` | Pele que cruza, profundidade e folga |
| `src/manual_animacao/movimento.py`, `transicoes.py` | Ritmo, gravidade, começo e fim de cada ação |
| `src/manual_animacao/triagem.py` | Pose ou rig, ação por ação |
| `src/agachar/poses.py`, `medir.py` | Uma pose nova: altura, tronco, peso, joelhos e pele, sem salvar nada |
| `src/agachar/varrer.py`, `abertura.py` | Até onde dá para agachar sem estragar o joelho, com os pés no lugar ou mais abertos |
| `src/agachar/silhueta.py` | Largura dos pés contra a altura, distância das mãos até as pernas |
| `src/agachar/fundo/` | Simula a perna com carne macia, refaz o resultado com ossos e corretivas e mede quanto a pele atravessa |
| `src/joelho/` | Osso extra do joelho numa cópia: calcula, grava, confere, mede nas 43 animações e compara com o Godot |
| `src/auditoria_corpo/amplitude.py` | Até onde cada junta aguenta |
