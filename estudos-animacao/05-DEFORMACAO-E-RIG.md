# Biblioteca 2 · Deformação e rig

O que o rig precisa garantir para o movimento existir sem destruir a anatomia. Medidas da [auditoria do corpo](../kumo-3d-rodin/v9-novo/V9-O/correcao/auditoria_corpo/RELATORIO.md); técnicas de rig em [princípios das referências](../kumo-3d-rodin/estudos/PRINCIPIOS-DAS-REFERENCIAS.md).

## 1. Dois volumes não ocupam o mesmo lugar
- **Regra:** até 5 mm é contato normal; acima de 15 mm é defeito visível; acima de 40 mm é grave. Cortes escolhidos por mim (proposta); a escala completa está no [módulo 07](07-CONTATO-ENTRE-SUPERFICIES.md).
- **No Kumo:** o maior caso é braço e mão no tronco, e a causa é **pose**.
- **Conferir:** `src/auditoria_corpo/corpo.py`. Aresta esticada não mostra corpo dentro de corpo; já nos enganou uma vez.

## 2. A junta mantém o volume
- **Regra:** 85% ou mais é bom sinal; abaixo de 70% é defeito (proposta). Volume guardado não garante que a dobra fique bonita: o olho confirma.
- **Por que murcha:** a pele segue uma média dos ossos (*linear blend skinning*), e a média encurta caminho pelo meio da dobra. Na torção, vira "papel de bala" [1].
- **No Kumo:** joelho direito perde 30% aos 45°, o esquerdo aos 70° e os cotovelos aos 85–90°.

## 3. O pivô fica no meio do membro
- **Regra:** osso fora do centro dobra um lado demais e o outro de menos.
- **No Kumo:** joelhos 51 mm (esquerdo) e 82 mm (direito) fora do centro, numa perna de uns 100 mm de raio. É a causa principal do joelho murcho.
- **Cuidado:** no centro exato o joelho passaria para trás da linha quadril–tornozelo e o IK dobraria ao contrário. Precisa ficar um pouco à frente. Na [simulação do agachar fundo](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/fundo/FUNDO.md), 18 mm bastaram.

## 4. A transição de peso tem a largura do membro
- **Ponto de partida (proposta):** cerca de duas vezes o raio, tirado de rigs de outros personagens. Estreita quebra; larga amolece e invade o vizinho. Quem decide a largura é o teste no Kumo.
- **No Kumo:** tornozelo direito com 257 mm invade o pé; os antebraços quase não têm miolo firme.

## 5. Dobra funda pede ajuda
- **Osso auxiliar:** gira metade da dobra e segura o volume.
- **Corretiva (Shape Key):** devolve a forma num ângulo certo.
- **Afastar os ossos:** conforme o joelho dobra, a coxa se separa da canela, e sobra lugar para a carne [2]. Com os dois ossos presos no mesmo ponto, a coxa entra na panturrilha.
- **Teste no joelho a 90°:** o esquerdo foi de 55% para 80%; o direito, de 32% para 61% (simulação).
- **Teste no agachar fundo:** com eixo no centro, osso extra, coxa afastada até 5 cm e duas corretivas por perna, os joelhos vão de 46 e 41% para 82 e 83% ([simulação](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/fundo/FUNDO.md)).
- **Na cópia experimental (25/12):** mudar só o eixo do joelho não ajudou. Um osso extra com metade do giro da canela, no eixo de hoje, levou os joelhos de 46 e 41% para 59 e 54% no agachar fundo, e melhorou também Pular, Correr e Caminhar ([passo 1](../kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/JOELHO.md)).
- **Pesos ajustados numa pose só enganam:** o que serve com o pé plantado pode quebrar quando o pé gira. Conferir sempre em todas as animações.
- **Peito do pé segue o pé, não a canela (26/12, na cópia):** foi o que tirou o vinco do agachar e reduziu a pele muito esticada para menos da metade ([passo 2](../kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/passo2/PEITO_DO_PE.md)). Pesos calculados em todas as ações ao mesmo tempo, com a trava de que o pé só ganha pele. Sem ela, o calcanhar vira uma cunha.
- **Joelho redondo por formas (26/12, na cópia):** cada ponto gira em arco em volta do joelho, a frente cresce e o que entra recua até encostar. Resumido em 3 formas por perna, movidas pela dobra, levou os joelhos do agachar de 47 e 44% para 83 e 72% ([passo 3](../kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/passo3/JOELHO_REDONDO.md)).
- **Forma tirada de um caminho precisa de curva suave:** as 43 animações podem não mostrar um salto que aparece na descida lenta. Conferir quanto cada ponto anda a cada 5° de dobra.
- **Volume e altura são coisas diferentes:** a altura do joelho vem do comprimento da canela e da pose. Antes de criar formas, conferir se o quadril está centrado entre os pés.
- **Quaternion duplo:** guarda volume, mas estufa a dobra [1] e nem todo motor aceita.

## 6. A cauda
- **Não se mexe** em pesos, forma nem nos 15 vértices de `thigh.L`. É ordem do Caio.
- Perna que entra na cauda se resolve na pose da perna ou da cauda.
- No movimento: ponta uns 6 quadros depois da raiz, e nunca abaixo do chão.

## 7. O repouso é sagrado
- Nenhuma correção muda o Kumo parado, e nenhuma animação muda a aparência dele.
- Mudou um pivô? Confira a **pele**, não só os ossos. Foi assim que os braços giraram até 47° sem ninguém ver.

## 8. Ordem de correção
Pose → pivô → peso → osso auxiliar → corretiva.

Cada passo numa cópia, julgado no corpo inteiro, aprovado pelo Caio antes do próximo. Corretiva por cima de pivô errado esconde o erro e trava os passos seguintes.

## Fonte
1. Le e Hodgins, Disney Research, [*Real-time Skeletal Skinning with Optimized Centers of Rotation*](https://la.disneyresearch.com/wp-content/uploads/Real-time-Skeletal-Skinning-with-Optimized-Centers-of-Rotation-Paper.pdf).
2. Ramón Arango, [*Perfect Squat !*](https://www.instagram.com/reel/C9IwOtHBIsW/), Instagram. Enviado pelo Caio em 25/12.
