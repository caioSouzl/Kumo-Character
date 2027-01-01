# Decisões sobre o Kumo

Só entra em "aprovado" o que o Caio respondeu. Proposta sem resposta fica em "em aberto".

## Aprovado pelo Caio

| Decisão | Data |
|---|---|
| A aparência do Kumo parado não muda, e nenhuma animação a altera | 12/11 |
| Produção no Blender, com exportação para motor de jogo: só ossos e Shape Keys, até 4 ossos por vértice | 11/11 |
| Nada de mexer nos pesos da cauda nem nos 15 vértices de `thigh.L` | dezembro |
| Corretiva da cabeça a 75% | 19/12 |
| `kumo_v9_O_corrigido_e1e6.blend` é a referência oficial (até 24/12, quando passou a ser o e1e7) | 21/12 |
| G25 é a candidata preferida, **sem** entrar na oficial (até 24/12, quando a pele dela entrou no e1e8) | 22/12 |
| Dois volumes do corpo não ocupam o mesmo lugar | 22/12 |
| Não é preciso corrigir todo comportamento matematicamente imperfeito: ele precisa se mover bem e continuar bonito | 22/12 |
| Cada correção numa cópia, julgada no corpo inteiro, antes da próxima | 22/12 |
| O manual é a especificação de referência e não autoriza mudanças | 24/12 |
| Ordem de correção: pose, pivô, peso, osso auxiliar, corretiva | 24/12 |
| O manual 1.1 segue como documentação técnica, com três coisas separadas: regras aprovadas, medidas observadas e propostas pendentes | 24/12 |
| Depois da [validação final](../kumo-3d-rodin/v9-novo/V9-O/correcao/giro_bracos/validacao_final/VALIDACAO_FINAL.md), a cópia com os braços corrigidos (passo 1) **não foi aprovada** como candidata preferida. Fica preservada como variante experimental, e a G25 continua a preferida | 24/12 |
| Quatro critérios **obrigatórios** para qualquer nova candidata (abaixo). Não é preciso repetir a trajetória exata do original | 24/12 |
| Antes de qualquer correção, uma avaliação visual desses quatro critérios entre a G25 e a corrigida | 24/12 |
| As regressões do passo 1 não se corrigem agora: nenhum ajuste de pose, peso, pivô, geometria, rig, Shape Key ou animação | 24/12 |
| Modelo oficial e passo 2 (dos braços) congelados | 24/12 |
| Uma rotação que ajuda numa pose não se aplica às outras: a palma do aceno é daquela ação, não do corpo inteiro | 24/12 |
| Silhueta se lê pela intenção: a mão parcialmente escondida (como perto do queixo em O_Pensando) não é defeito por si; atravessar a cabeça é | 24/12 |
| [Piloto](../kumo-3d-rodin/v9-novo/V9-O/correcao/piloto_acenar/PILOTO.md) só em O_Acenar, numa cópia da corrigida, mexendo só nas poses dos braços. O método só vai para outras animações depois da avaliação dele | 24/12 |
| O tranco das trocas se investiga à parte, no Godot | 24/12 |
| Teste com o ChatGPT (Codex) como revisor pelo GitHub: regras em [`AGENTS.md`](../AGENTS.md) e um pull request que não se junta à `main` | 24/12 |
| [Correções da revisão do Codex](../kumo-3d-rodin/v9-novo/V9-O/correcao/piloto_acenar/REVISAO-CODEX.md) nos scripts, no relatório e nos textos das imagens do piloto, sem mexer no modelo. Palma vira estimativa com método documentado, e `aplicar.py` ganha travas | 24/12 |
| O aceno do piloto está **aprovado** e entra no oficial. A nova referência oficial é `kumo_v9_O_corrigido_e1e7.blend`: o e1e6 com só `O_Acenar` trocada ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/piloto_acenar/incorporacao/REGISTRO_E1E7.md)) | 24/12 |
| Fazer uma **cópia** do e1e7 com só a pele da G25, com um vídeo comparando os dois ([relatório](../kumo-3d-rodin/v9-novo/V9-O/correcao/pele_oficial/PELE.md)), e registrar no `AGENTS.md`. O oficial não muda sem nova aprovação | 24/12 |
| A pele da G25 está **aprovada** e entra no oficial. A nova referência oficial é `kumo_v9_O_corrigido_e1e8.blend`: o e1e7 com só os pesos de 105 vértices ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/pele_oficial/incorporacao/REGISTRO_E1E8.md)). Ele foi avisado antes de que a axila também muda um pouco na animação `Parado` | 24/12 |
| Abrir um pull request em rascunho para o Codex revisar essa mudança, sem juntar nada à `main` | 24/12 |
| No agachar, esquecer a distância entre os pés e seguir as referências que ele enviou: o agachar fundo, com atenção aos joelhos | 25/12 |
| Criar uma **cópia experimental** para desenvolver o joelho novo, uma etapa de cada vez, comparando antes e depois, sem alterar o oficial. O Kumo parado, os pesos da cauda e os 15 vértices de `thigh.L` ficam como estão (texto do Codex que ele repassou como resposta). **Nenhuma incorporação ao oficial está autorizada** ([passo 1](../kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/JOELHO.md)) | 25/12 |
| A solução técnica do joelho e o visual do agachar são aprovados separadamente | 25/12 |
| O agachar com o **tronco mais ereto** é a referência visual dos próximos testes. O agachamento **não** está finalizado (texto do Codex que ele repassou como resposta) | 26/12 |
| Seguir para o passo 2 do joelho (peito do pé) em outra cópia, com o osso extra como base e o oficial intacto. Buscar o volume dos joelhos, suavizar a dobra do tornozelo e preservar as demais animações ([passo 2](../kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/passo2/PEITO_DO_PE.md)) | 26/12 |
| O passo 2 do joelho serve como **base experimental**. Avançar para o passo 3 em outra cópia, com o oficial intacto: joelhos mais altos, redondos e definidos, quadril baixo com a barriga entre as coxas, tronco mais ereto, canela esquerda menos tombada, espaço para as mãos nos joelhos e atenção às KQ. Conferir os ossos antes das formas. O agachamento continua em avaliação (texto do Codex que ele repassou como resposta) | 26/12 |
| O joelho novo (passos 1, 2 e 3) está **aprovado** e entra no oficial. A nova referência é `kumo_v9_O_corrigido_e1e9.blend` ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/incorporacao/REGISTRO_E1E9.md)). Ele foi avisado antes do que não passa e do que piorou. Esta decisão substitui a de 25/12, que não autorizava incorporar | 26/12 |
| Atualizar o estúdio (Central do Kumo) com o oficial novo | 26/12 |
| Corrigir a virilha direita **numa cópia** do e1e9, com o oficial intacto ([resultado](../kumo-3d-rodin/v9-novo/V9-O/correcao/virilha/VIRILHA.md)) | 26/12 |
| A virilha corrigida está **aprovada** e entra no oficial. A nova referência é `kumo_v9_O_corrigido_e1e10.blend`, com o e1e9 guardado ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/virilha/incorporacao/REGISTRO_E1E10.md)), e o estúdio passa a mostrá-la | 27/12 |
| Fazer a animação do agachar numa **cópia experimental**: tronco ereto, joelhos arredondados, quadril baixo e mãos apoiadas naturalmente. O Caio aprova as **poses principais antes de animar**. Na validação final, conferir também os quadros ímpares das transições e apresentar o vídeo | 27/12 |
| O agachar novo (`O_Agachar_2`) está **aprovado** e entra no oficial. A nova referência é `kumo_v9_O_corrigido_e1e11.blend`, com o e1e10 guardado ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/animar/incorporacao/REGISTRO_E1E11.md)), e o estúdio passa a mostrá-la | 28/12 |
| Seguir para as próximas animações | 28/12 |
| Animar as seis poses do Comemorar numa **cópia experimental** do e1e11, sem mexer no oficial, e apresentar o vídeo ([poses](../kumo-3d-rodin/v9-novo/V9-O/correcao/comemorar/POSES.md)) | 28/12 |
| O Kumo tem **3 dedos e um polegar** em cada mão, como na versão antiga. A mão de 4 dedos e polegar foi descartada | 29/12 |
| A mão esquerda nova e o braço esquerdo corrigido no `Comemorar` e no `Cair` estão **aprovados** e entram no oficial. A nova referência é `kumo_v9_O_corrigido_e1e12.blend`, com o e1e11 guardado ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/braco_espelho/incorporacao/REGISTRO_E1E12.md)), e o estúdio passa a mostrá-la. A cor da emenda da mão fica para depois | 29/12 |
| Acertar a cor da emenda da mão esquerda numa **cópia experimental** do e1e12 e corrigir, no estúdio, o controle "Abrir" da mão direita ([cor](../kumo-3d-rodin/v9-novo/V9-O/correcao/cor_emenda/COR.md)) | 30/12 |
| A cor da mão esquerda está **aprovada** e entra no oficial. A nova referência é `kumo_v9_O_corrigido_e1e13.blend`, com o e1e12 guardado ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/cor_emenda/incorporacao/REGISTRO_E1E13.md)), e o estúdio passa a mostrá-la | 30/12 |
| Trabalhar nos olhos: a pupila e a íris se movem por todo o globo sem mudar de forma, e a pontinha branca é o reflexo da luz. O Codex é chamado para criticar e ajudar a achar a solução | 30/12 |
| Os olhos que se movem, com reflexo seguindo 30% e olhar na velocidade humana, estão **aprovados**: o oficial é o `kumo_v9_O_corrigido_e1e14.blend`, com o e1e13 guardado, e o estúdio foi atualizado ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/olhos_giro/incorporacao/REGISTRO_E1E14.md)) | 30/12 |
| A cabeça acompanha os olhos, do jeito do [teste](../kumo-3d-rodin/v9-novo/V9-O/correcao/olhar_vivo/CABECA.md), e vai para o estúdio | 30/12 |
| O contorno de desenho e a troca de cor ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/estilo/ESTILO.md)) vão para o estúdio, como botões que começam desligados | 30/12 |
| Corrigir os pontos do [julgamento](../julgamento/SENTENCA.md) antes de começar qualquer vídeo. O Claude lista, faz o que não depende dele e pergunta quando precisar | 31/12 |
| Tirar a torção à toa do braço em `O_Apontar`, `O_Duvida`, `O_Mostrar` e `O_Pensando` numa **cópia experimental** do e1e14, com as mesmas poses ([relatório](../kumo-3d-rodin/v9-novo/V9-O/correcao/braco_reto/BRACO_RETO.md)). A cópia ainda não está aprovada | 31/12 |
| Tirar os saltos da cauda em `Cauda_Contracao`, `Cauda_Curva` e `Cauda_Extensao` numa **cópia experimental** do e1e14 ([relatório](../kumo-3d-rodin/v9-novo/V9-O/correcao/cauda_salto/CAUDA_SALTO.md)). A cópia ainda não está aprovada | 31/12 |
| A cauda sem saltos está **aprovada**, agora em cinco animações (entram `Cauda_Irritada` e `Cauda_Alegre`): o oficial é o `kumo_v9_O_corrigido_e1e15.blend`, com o e1e14 guardado, e o estúdio é atualizado ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/cauda_salto/incorporacao/REGISTRO_E1E15.md)). O Claude segue corrigindo os outros problemas da auditoria, em cópias | 31/12 |
| A língua nova está **aprovada**: o oficial é o `kumo_v9_O_corrigido_e1e16.blend`, com o e1e15 guardado, e o estúdio é atualizado ([registro](../kumo-3d-rodin/v9-novo/V9-O/correcao/lingua/incorporacao/REGISTRO_E1E16.md)). O Claude começa a refazer as KQ numa cópia | 01/01 |

As de 24/12 vieram nas mensagens que o Caio enviou nesse dia. Aceitar o manual como documentação não aprova os números de corte nem os módulos 06 a 09: eles continuam propostas.

### Os quatro critérios obrigatórios

| Critério | O que exige |
|---|---|
| Intenção do gesto | O movimento comunica a mesma ação e a mesma personalidade |
| Silhueta | O Kumo continua legível em diferentes ângulos e poses |
| Distância entre os membros | Sem um entrar no outro, e também sem afastamento artificial |
| Transições | Entrar e sair de uma animação sem tranco, mudança brusca ou perda de postura |

Reduzir interseções não basta para aprovar uma candidata.

## Em aberto

| Pergunta | Minha recomendação |
|---|---|
| Joelho acima de 22 cm no agachar: pede calcanhar erguido ou canela mais comprida | Só se a altura de hoje não agradar |
| Qual agachar, enquanto o joelho não muda? Na perna de hoje cabem o Leve, com 5 cm, e o Médio A, com 12 ([poses](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/AGACHAR.md)), além dos [pés mais abertos](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/abertura/ABERTURA.md), que ficaram de lado a pedido dele | Esperar o joelho novo |
| Regra visual do agachar, da orientação que o Caio enviou: ele fica mais baixinho, sem parecer que cai para a frente | Adotar |
| Usar o método do aceno em outra animação? | Sim, em Comemorar, Cair e O_Pensando, uma de cada vez e com vídeo antes de salvar |
| O Comemorar novo entra no oficial? ([animação](../kumo-3d-rodin/v9-novo/V9-O/correcao/comemorar/ANIMACAO.md)) | Sim, se o vídeo agradar |
| O jeito dele (manual, seção 5) | Aprovar os quatro itens como ponto de partida |
| Ver as poses antes da animação completa | Sim, sempre |
| Gravidade única de 70% | Testar num pulo e decidir no olho |
| Escala de contato do módulo 07 | Usar em todas as ferramentas |
| Acertar a piscada de nove animações para 2/1/3, como pede o manual | Sim, numa cópia, com comparação |
| Refazer as 12 ações `KQ_` | Sim, em vez de remendar |
| Alargar os limites de `forearm.L` (6,4°) e `upper_arm.R` (8,2°), que cortam 90 quadros | Decidir ao refazer essas ações |
| Kumo no jogo em 3D ou em sprites | Definir antes de validar no Godot |

O passo 2 dos braços não começou e só começa com autorização.
