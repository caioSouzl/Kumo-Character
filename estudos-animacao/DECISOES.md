# Decisões sobre o Kumo

Só entra em "aprovado" o que o Caio respondeu. Proposta sem resposta fica em "em aberto".

## Aprovado pelo Caio

| Decisão | Data |
|---|---|
| A aparência do Kumo parado não muda, e nenhuma animação a altera | 12/11 |
| Produção no Blender, com exportação para motor de jogo: só ossos e Shape Keys, até 4 ossos por vértice | 11/11 |
| Nada de mexer nos pesos da cauda nem nos 15 vértices de `thigh.L` | dezembro |
| Corretiva da cabeça a 75% | 19/12 |
| `kumo_v9_O_corrigido_e1e6.blend` é a referência oficial | 21/12 |
| G25 é a candidata preferida, **sem** entrar na oficial | 22/12 |
| Dois volumes do corpo não ocupam o mesmo lugar | 22/12 |
| Não é preciso corrigir todo comportamento matematicamente imperfeito: ele precisa se mover bem e continuar bonito | 22/12 |
| Cada correção numa cópia, julgada no corpo inteiro, antes da próxima | 22/12 |
| O manual é a especificação de referência e não autoriza mudanças | 24/12 |
| Ordem de correção: pose, pivô, peso, osso auxiliar, corretiva | 24/12 |
| O manual 1.1 segue como documentação técnica, com três coisas separadas: regras aprovadas, medidas observadas e propostas pendentes | 24/12 |
| Depois da [validação final](../kumo-3d-rodin/v9-novo/V9-O/correcao/giro_bracos/validacao_final/VALIDACAO_FINAL.md), a cópia com os braços corrigidos (passo 1) **não foi aprovada** como candidata preferida. Fica preservada como variante experimental, e a G25 continua a preferida | 24/12 |
| Critério para a próxima versão: preservar a intenção do gesto, a silhueta, a distância natural entre os membros e a consistência das transições. Não é preciso repetir a trajetória exata do original | 24/12 |
| As regressões do passo 1 não se corrigem agora: nenhum ajuste de pose, peso, pivô, geometria, rig, Shape Key ou animação | 24/12 |
| Modelo oficial e passo 2 congelados | 24/12 |

As de 24/12 vieram nas mensagens que o Caio enviou nesse dia. Aceitar o manual como documentação não aprova os números de corte nem os módulos 06 a 09: eles continuam propostas.

## Em aberto

| Pergunta | Minha recomendação |
|---|---|
| O jeito dele (manual, seção 5) | Aprovar os quatro itens como ponto de partida |
| Ver as poses antes da animação completa | Sim, sempre |
| Gravidade única de 70% | Testar num pulo e decidir no olho |
| Escala de contato do módulo 07 | Usar em todas as ferramentas |
| Refazer as 12 ações `KQ_` | Sim, em vez de remendar |
| Alargar os limites de `forearm.L` (6,4°) e `upper_arm.R` (8,2°), que cortam 90 quadros | Decidir ao refazer essas ações |
| Kumo no jogo em 3D ou em sprites | Definir antes de validar no Godot |

O passo 2 não começou e só começa com autorização.
