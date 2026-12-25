# Agachar fundo e o joelho novo

**Em avaliação**, 25/12/2026. Só estudo: nenhum modelo, rig, peso ou animação mudou. **O joelho novo é uma simulação e ainda não existe no modelo.**

O Caio pediu para esquecer a [distância entre os pés](../abertura/ABERTURA.md) e olhar o agachar de verdade. Ele enviou duas imagens de manequins, um texto sobre a pose e um [vídeo sobre joelhos](https://www.instagram.com/reel/C9IwOtHBIsW/) ("Perfect Squat !", de Ramón Arango). A pergunta: o Kumo faz essa pose? O que falta?

![Hoje e a simulação](1_hoje_e_simulacao.jpg)

Em movimento: [`agachar_hoje_e_simulacao.mp4`](agachar_hoje_e_simulacao.mp4)

## Resposta

**A pose funciona nele. A perna de hoje é que não aguenta:** lá embaixo, os joelhos ficam com 46% e 41% do volume, e a coxa entra na panturrilha. Com o joelho novo, simulado aqui, ficam com 82% e 83%.

**O que o vídeo ensina, e o Kumo não tem:**

- **A coxa se afasta da canela** conforme o joelho dobra. Assim sobra lugar para a carne.
- **Ossos extras** seguram a forma do joelho.

No Kumo, os dois ossos se encontram num ponto só, e fora do meio da perna.

![Por dentro da perna](2_pernas_por_dentro.jpg)

## A pose contra as referências

| A referência pede | No Kumo |
|---|---|
| "Z" de perfil: tronco para a frente, quadril para trás | Sim. O quadril desce 25 cm e recua 16; o tronco inclina 23° |
| Peso no meio dos pés | Sim. Fica de 6 a 14 cm para dentro da borda, conforme o peso que se dá à cabeça |
| Joelhos abrindo junto com os pés | Sim, os dois a 25°. A distância entre os pés é a de sempre |
| Tronco encaixado entre as coxas | Sim. A barriga fica 11 cm abaixo dos joelhos |
| De frente, joelho e canela cobrindo a coxa | Sim |
| Mãos nos joelhos | Quase: ficam por cima, a 1 ou 2 cm da pele. Os cotovelos não alcançam |
| Coxa amassada contra a panturrilha | Só com o joelho novo |
| Calcanhar levantado | Não. O pé é uma peça só, e isso pediria um osso na ponta |

A cabeça baixa 32 cm e avança 17. No `O_Agachar` de hoje, baixa 25 e avança 10, com os joelhos a menos de 30% do volume.

## Hoje contra a simulação

| No fundo da pose | Perna de hoje | Joelho novo | Corte (proposta) |
|---|---|---|---|
| Volume que sobra no joelho (esq. / dir.) | 46 / 41% | **82 / 83%** | 70% ou mais |
| Canela que mais deita para o lado | 36° | 30°, no limite | até 30° |
| Pele entrando, na régua do manual | 72 mm | 62 mm, **ainda passa** | até 40 mm |
| Pele entrando, só até a outra face da dobra (pior / média) | 36 / 12 mm | 33 / 10 mm | |
| Perna cortada ao meio: uma parte dentro da outra (esq. / dir.) | 31 / 6 cm² | 1 / 1 cm² | |
| Volume da bacia | 83% | 90% | |

## O que o joelho novo precisa ter

Proposta, para testar numa cópia, um passo de cada vez, na ordem já aprovada:

1. **Eixo** (pivô): no meio da perna, quase 2 cm à frente do centro. No centro exato, o joelho dobraria para trás.
2. **Pesos** refeitos em volta do eixo novo, com até 4 ossos por ponto.
3. **Um osso extra por joelho**, e a coxa se afastando até 5 cm da canela.
4. **Duas formas corretivas por perna:** uma no meio da dobra e outra no fundo.

Isso cabe nas regras do jogo. Refiz a simulação só com essas peças: ela fica a 3 mm da original, em média (4 cm no pior ponto). Sem as formas corretivas, 5 mm (7 cm no pior), e os joelhos ficam com 67% e 72%.

> **Correção (25/12):** esse ajuste só vale com o pé plantado. Ele dava muito peso do osso do pé à canela e ao joelho, o que quebra a perna em ações como Correr. Com o osso extra que serve para todas as animações, os joelhos chegam a 59% e 54%. Além disso, mudar o eixo sozinho não ajudou. Ver [`joelho/JOELHO.md`](../../joelho/JOELHO.md).

![A dobra em passos](3_dobra_em_passos.jpg)

## O que ainda não está resolvido

- **A pele ainda se cruza por dentro.** Na régua do manual, são 62 mm atrás do joelho e 40 na virilha. Essa régua mede até a pele visível, então numa dobra fechada conta também a pele que só encosta. Até a outra face da dobra, o pior ponto fica na virilha, com 33 mm. Por fora, não aparece nestas fotos.
- **A causa provável é a malha grossa**, com quadrados de 4 a 5 cm. Na carne simulada, bem mais fina, o pior ponto entra 3 mm.
- **Em pé, este ajuste mudaria a perna** 3 mm em média e 2 cm no pior ponto. Na cópia tem de ser zero, porque a aparência do Kumo parado não muda.
- **Base da cauda:** a cauda em si não muda. Mas uns 110 pontos da base, onde a pele se mistura com o quadril, acompanham a carne até 6 cm. Na cópia, os pesos da cauda e os 15 vértices de `thigh.L` continuam intocados, então ali o resultado pode sair diferente.
- **Só este movimento foi testado.** Trocar o eixo mexe nas animações que já usam o joelho. Todas precisam ser conferidas na cópia.
- **Ainda é uma pose.** Para virar animação, falta o tempo, e as pontas dos pés precisam girar antes de ele descer (15° no esquerdo e 5° no direito).
- **Mais quadrados no joelho?** Só se a cópia mostrar que precisa. Mudar a malha é outra decisão.
- **É carne de computador, não anatomia.** Escolhi a maciez para ela amassar sem atravessar. Se ficou bonito, quem diz é o Caio.

## Como foi feito

1. A região das pernas e do quadril foi preenchida com uns 100 mil bloquinhos de carne macia.
2. Os ossos foram de em pé até o fundo em 24 passos, com o eixo novo. A carne amassa, e uma parte empurra a outra em vez de entrar nela.
3. O resultado foi refeito só com ossos, pesos e formas corretivas, e é essa versão que aparece nas imagens e no vídeo.

## Conferência

- A pose virou chave numa cópia temporária, salva e reaberta. O corpo voltou igual (diferença de até 0,001 mm).
- Por outro caminho, a altura e o avanço da cabeça dão o mesmo número, a folga do peso muda 2 mm e o tronco, 0,9°.
- A simulação refeita do zero deu diferença zero.
- As poses dos dois estudos anteriores dão os mesmos números com os scripts de agora.
- O oficial e os outros arquivos congelados têm o mesmo md5 de antes, e os antigos deram 27 OK.

## Arquivos

Pose: `poses.json`. Números: `medidas/`. Scripts: `kumo-3d-rodin/v9-novo/src/agachar/fundo/`, com o uso no topo de cada um.

| Números | Script |
|---|---|
| `medidas.json`, `ossos.json` | `poses.py` (perna de hoje) |
| `deforma.json` (volume e régua do manual) | `medir.py` |
| `silhueta.json` | `silhueta.py` |
| `atravessa.json` (até a outra face da dobra; mão até a perna) | `fundo/atravessa.py` |
| `corte.json` | `fundo/folhas.py` |
| `resumo.json` (junta tudo, com a canela e o ajuste ao jogo) | `fundo/resumo.py` |
| `conferencia.json` | `chaves.py` e `conferir.py` |

Ordem para refazer: `poses.py`, `malha.py`, `caminho.py`, `simula.py` (usa `carne.c`), `ajuste.py`, `passos.py`, as medidas, as fotos com `poses.py malha=`, `folhas.py` e `video.py`.

## Próximo passo, se o Caio autorizar

**Autorizado em 25/12; o passo 1 está em [`joelho/JOELHO.md`](../../joelho/JOELHO.md).** A proposta era: criar uma cópia experimental e montar o joelho novo nela, começando pelo eixo. A cada passo, as mesmas poses e as animações atuais, com imagens para o Caio julgar antes do próximo. O oficial não muda.
