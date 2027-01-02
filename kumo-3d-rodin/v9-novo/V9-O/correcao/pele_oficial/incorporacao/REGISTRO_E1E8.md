# Registro da referência e1e8 (pele da G25 no oficial)

**Aprovação:** em 24/12, o Caio recebeu o vídeo e as imagens que comparam o e1e7 com a cópia, e aprovou levar a pele da G25 para o oficial. O e1e8 é o e1e7 com **só** os pesos de 105 vértices das axilas e dos ombros trocados pelos da G25.

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e8.blend` (nova referência) | `fe19bb85ae2c7acc3795669e5ae68849` | `ddbe73c97618bfef285d3d0081afb059c0b37b34c41d69dee820d5df8a70ffc6` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e7.blend` (guardado, sem mudança) | `6eb22982257fb59bd491c80fd5915682` | `e4ef5065a5fbe5bf90da563dba7025974a7fb51a5695f749fcd882d5b1edd166` |

O e1e8 é idêntico, byte a byte, à cópia que aparece no vídeo (`experimental/kumo_v9_O_exp_e1e7_pele_G25.blend`).

## O que entrou e o que não entrou

- **Entrou:** os pesos de 105 vértices, em `chest`, `spine`, `shoulder.L/R` e `upper_arm.L/R`.
- **Não entrou:** os braços corrigidos das outras animações e o passo 2. Malha, ossos, Shape Keys, as 43 animações, a cauda e os 15 vértices de `thigh.L` são iguais aos do e1e7.
- **G25:** a única diferença que sobra entre ela e o oficial é o aceno aprovado.

## Conferência (`conferencia.json`)

| Item | Resultado |
|---|---|
| Diferença para o e1e7 | 1 de 20.736 itens: os pesos do corpo |
| Diferença para a G25 | 32 itens, todos curvas de `O_Acenar` |
| Ossos por vértice | No máximo 4 com peso acima de 0,0001. Um vértice (974) tem um 5º osso quase nulo; no e1e7 eram três |
| Soma dos pesos | 0,9999 a 1,0007, como no e1e7. Os 3 vértices fora de 1 já existiam e não estão entre os 105 |
| Travas do script | 17 de 17 testes (`../medidas/travas.json`) |

Gesto, silhueta, distância, trocas e pele: `../PELE.md`. As medidas foram feitas na cópia, que é o mesmo arquivo.

## O que continua

- Os defeitos listados em `../PELE.md`, em "O que não melhora ou piora".
- Na animação `Parado`, a axila também muda um pouco. O Caio foi avisado disso antes de aprovar.
- O projeto do jogo (`projetos/jogo`) não foi alterado.
