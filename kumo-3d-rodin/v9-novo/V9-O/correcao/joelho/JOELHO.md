# Joelho novo, passo 1: um osso extra em cada joelho

25/12. **Aceito como base em 26/12**, só na cópia; o agachar ainda não está pronto. Continua no [passo 2](passo2/PEITO_DO_PE.md). É uma cópia experimental. O oficial (e1e8) não mudou e nada foi incorporado.

Arquivo: `V9-O/correcao/experimental/kumo_v9_O_exp_e1e8_joelho_1_osso.blend`, md5 `6b20a2539733378d22e1c8d7c16762d2`.

São duas decisões separadas: a **técnica** (o joelho da cópia é melhor?) e a **visual** (qual jeito de agachar?).

## Resultado

- **O joelho ficou melhor em toda ação que dobra bem a perna, fora das KQ.** Ele perde menos volume e amassa menos.
- **O Kumo parado é o mesmo.** Em `Parado`, a maior diferença é de 0,01 mm.
- **Ainda não está pronto.** O volume não chega aos 70% do manual, e a pele entra mais que o corte de 40 mm.

![Corpo inteiro](1_corpo_inteiro.jpg)

![Pernas de perto](2_pernas_de_perto.jpg)

Vídeos: `agachar.mp4` (frente, perfil e três quartos) e `animacoes.mp4` (Caminhar, Correr e Pular, em metade da velocidade).

## Mudei a ordem que eu tinha proposto

Eu ia começar pelo **eixo** do joelho. Antes de gravar, comparei os caminhos na simulação, em todas as animações, e o eixo sozinho não ajuda:

| Caminho | Joelhos no agachar fundo (E / D) | Pele que entra |
|---|---|---|
| Hoje | 46% / 41% | 72 mm |
| Só o eixo do joelho | 45% / 41% | 74 mm |
| Só pesos novos | 45% / 47% | 58 mm |
| Eixo e pesos novos | 44% / 44% | 75 mm |
| **Osso extra e pesos, no eixo de hoje** | **59% / 54%** | **58 mm** |
| Eixo do joelho, osso extra e pesos | 57% / 54% | 58 mm |

Recuar também o tornozelo ajuda o joelho direito ao andar e correr, mas a pele entra 78 mm e as KQ pioram. O osso extra depende dos pesos dele, então os dois entram juntos.

**Correção:** o `FUNDO.md` diz que, só com ossos, os joelhos chegariam a 67% e 72%. Esse número era otimista. O ajuste dava à canela e ao joelho muito peso do osso do pé. Funciona com o pé plantado, mas quebra a perna quando o pé gira, como em Correr. Aqui, o peso do pé não muda.

## O que mudou na cópia

- **2 ossos novos**, `joelho_extra.L` e `.R`, que giram metade do que a canela gira.
- **Pesos de 276 vértices** do joelho e da canela, com até 4 ossos em cada um.
- **4 formas** (2 por perna) que seguram a perna em pé. Elas valem até 30° de dobra e somem aos 80°.

Não mudaram: malha, ossos antigos, curvas das 43 animações, pesos da cauda e os 15 vértices de `thigh.L`.

## Nas animações de hoje

Menor volume dos joelhos (esquerdo / direito), em todos os quadros:

| Ação | Oficial | Cópia | Pele que entra |
|---|---|---|---|
| O_Agachar | 29% / 25% | 38% / 39% | 105 → 72 mm |
| Pular | 49% / 43% | 59% / 57% | 35 → 27 mm |
| Correr | 51% / 45% | 59% / 59% | 62 → 37 mm |
| O_Correr | 43% / 35% | 52% / 50% | 55 → **64** mm |
| Caminhar | 66% / 63% | 72% / 71% | 14 → 0 mm |
| O_Andar | 64% / 58% | 70% / 69% | 15 → **23** mm |
| Comemorar | 53% / 48% | 63% / 61% | 29 → 14 mm |
| Cair | 53% / 63% | 62% / 71% | 24 → 14 mm |

- **Fora das KQ:** as arestas esmagadas caem de 2.804 para 1.805, e as que passam do dobro do tamanho, de 3.576 para 3.220.
- **KQ:** resultado misto. O joelho perde menos volume, mas a pele estica 12% mais e o tornozelo afina (KQ_Pousar: 49 → 35%). Oito delas já dobram o joelho para trás no oficial, e isso é defeito da animação.
- **Godot 4.4.1:** toca as 43 animações igual ao Blender (diferença de até 0,08 mm). Não testei misturas entre animações nem movimentos feitos pelo jogo, como IK. Para isso, as formas do joelho vão precisar de um script, como o da cabeça.

![Outras animações](3_outras_animacoes.jpg)

## O tronco mais ereto

| | Agachar fundo | Tronco ereto |
|---|---|---|
| Quadril desce | 25 cm | 25 cm |
| Tronco inclina | 23° | **12°** |
| Cabeça avança | 17 cm | **7 cm** |
| Cabeça desce | 32 cm | 27 cm |
| Folga do peso dentro dos pés, no pior caso | 56 mm | 28 mm |
| Joelhos na cópia (E / D) | 59% / 54% | 47% / 45% |
| Pele que entra, na cópia | 58 mm | 58 mm |

Ereto, ele parece ficar mais baixinho, sem cair para a frente. O custo é dobrar mais o joelho (131° contra 117° no esquerdo) e ter menos folga de equilíbrio. **Minha preferência é o ereto**, mas quem decide é o Caio. Nenhuma das duas poses virou animação.

## O que ainda não passa

1. **Volume:** 59% e 54%; o manual pede 70%.
2. **Pele que entra:** no agachar fundo, a canela contra a coxa caiu de 72 para 18 mm. Mas a coxa entra mais na barriga, na virilha direita: 35 → 58 mm.
3. **Peito do pé:** o vinco entre a canela e o pé ficou mais marcado (imagem 2). O peito do pé ainda segue a canela, um defeito que já estava no diagnóstico de 22/12.

## Próximo passo, se o Caio aprovar

**Passo 2: os pesos do peito do pé**, em outra cópia, feita a partir desta. Depois, a virilha. As formas que devolvem volume ficam por último.

## Conferência

- Oficial comparado à cópia em 20.736 itens: só mudaram os grupos autorizados. Dentro deles, 5.629 itens foram comparados um a um (`medidas/conferir.json` e `integridade.json`).
- Em todas as animações, os ossos antigos fazem exatamente o mesmo movimento, e a pele fora dos 276 vértices não muda.
- Trancos: em nenhuma ação a maior aceleração da pele piora mais de 10% (KQ_Trotar, a que mais sobe, 8%).
- `aplicar.py` se recusa a gravar por cima de um arquivo e a usar outra base (testado).

## Arquivos

Scripts em `kumo-3d-rodin/v9-novo/src/joelho/`, com o uso no topo de cada um.

| Script | Faz | Resultado |
|---|---|---|
| `comparar_caminhos.py` | Eixo, pesos ou osso extra | `medidas/caminhos.json` |
| `pesos.py` | Calcula os pesos e as formas | `passo1.json` |
| `aplicar.py` | Grava a cópia | o `.blend` |
| `conferir.py` | Só mudou o autorizado? | `medidas/conferir.json` |
| `medir.py` | Oficial e cópia nas 43 animações | `medidas/animacoes.json` |
| `trancos.py` | O movimento ganhou algum tranco? | `medidas/trancos.json` |
| `gravar_godot.gd`, `comparar_godot.py` | Godot igual ao Blender? | `medidas/godot.json` |
| `malhas_video.py`, `montar.py` | Vídeos e imagens | nesta pasta |

As poses estão em `poses.json`, e as medidas delas em `medidas/poses_postura.json` e `poses_deforma.json`.
