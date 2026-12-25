# Foco G: `upper_arm.L` no alto do ombro esquerdo

Investigação só em cópias da C_r20. A C_r20, a ABCD e o e1e6 não mudaram. Nada foi incorporado.

> **Nota (22/12):** as contagens abaixo foram feitas sem zerar a pose entre as ações. A decisão não muda. Números corrigidos: `../../fechamento_superior/RELATORIO.md`.

## Decisão do Caio (22/12): foco encerrado
- **A G25 é a candidata experimental preferida**, no lugar da C_r20. **Não é a versão oficial:** a referência continua sendo o e1e6, e a G25 não foi incorporada.
- Arquivo: `V9-O/correcao/experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20_G25.blend`, exatamente como foi testado.
  - md5 `ef2085e72428a078dbb2b30ddf81e57c`
  - sha256 `4e21d1590edffec82cb91409c710259143ca632e8a5d1b417cd41d7f81cb8991`
- A C_r20 fica guardada sem alterações. Não haverá novas tentativas em F e G.

### Dobras a mais, registradas para avaliações futuras
Lista completa em `dobras_a_mais_G25.json` (quadros contados do primeiro de cada ação).

| Animação | Quadros | O que é |
|---|---|---|
| KQ_Pousar | q6 a q15 (10) | Dobras novas atrás do ombro E, dentro do vinco da axila |
| KQ_Mexer | q10 a q13 e q26 a q31 (10) | Iguais às do KQ_Pousar |
| O_Agachar | q14 a q35 (22) | Uma aresta nova na frente (2591–2592, até 90°). O total de dobras do quadro não aumenta, por isso não entra nos 54 |
| O_Mostrar | q11 e q14 a q44 (32) | Uma aresta só (660–3841), em volta do limite de 60° |
| O_Apontar | q9 e q11 (2) | Uma aresta só (3838–3841), em volta do limite (59° → 65°) |

## Conclusão
- **A G25 traz um ganho pequeno e consistente.** Ela passa 25% do peso de `upper_arm.L` para `shoulder.L`, só nos vértices 646, 660, 2589 e 2590.
- Nenhuma das 43 animações ganha arestas acima de 100%; seis perdem.
- **O que se vê:** em KQ_No_Ar some um dentinho no contorno do ombro (imagem 4), e em O_Acenar o ombro fica um pouco mais liso (imagem 3). Nas outras poses, a diferença só aparece no mapa.
- **O lado ruim:** em 54 dos 1 546 quadros a malha dobra mais que na C_r20 (em 224 dobra menos). São O_Mostrar (32), KQ_Pousar (10), KQ_Mexer (10) e O_Apontar (2). Nas fotos dos piores quadros, isso fica dentro do vinco que a axila já tem (imagem 4).
- **Recomendação (aceita):** usar a G25 como candidata experimental.
- De 50% para cima piora: não usar.

## Variantes
Só os 4 vértices mudam, e nenhum deles tinha sido tocado por A, B, C ou D.

| Variante | O que faz |
|---|---|
| G25, G50, G75, G100 | 25% a 100% de `upper_arm.L` vai para `shoulder.L` |
| G50c, G100c | igual, mas dividindo com `chest`. Esses vértices quase não têm `chest`, então o resultado é o mesmo de G50 e G100 |
| Gviz | iguala `upper_arm.L` à média dos vizinhos. Quase não muda nada |

## 43 animações
Corpo inteiro:

| Caso | Crônicas | Quadros >100% | Arestas >30% | Animações que pioram acima de 100% |
|---|---|---|---|---|
| C_r20 | 2 | 14 297 | 116 437 | – |
| **G25** | 2 | **14 249** | **115 877** | **0** |
| G50 | 2 | 14 326 | 115 771 | 3 |
| G75 | 2 | 14 410 | 116 525 | 8 |
| G100 | 2 | 14 476 | 118 429 | 10 |
| Gviz | 2 | 14 293 | 116 372 | 0 |

Perto dos 4 vértices (arestas >30% / >100% / encolhendo >25%):

| Caso | Base do pescoço E | Alto do ombro E |
|---|---|---|
| C_r20 | 4 218 / 81 / 2 713 | 2 913 / 51 / 5 979 |
| **G25** | 3 265 / 33 / 2 629 | 2 875 / 9 / 6 255 |
| G50 | 2 738 / 33 / 2 034 | 3 042 / 86 / 6 583 |
| G100 | 3 182 / 43 / 1 571 | 5 665 / 236 / 5 890 |

- Pescoço, base direita e axila esquerda: iguais em todas. No peito, só G50 e acima mudam (até 9 dobras a mais).
- Na G25, o alto do ombro encolhe um pouco mais (+5%).
- Na faixa de 30% a 100%, a G25 melhora 20 animações e aumenta de leve 6 (no máximo +0,9%, em O_Mostrar).
- Pico de esticamento nos 4 vértices, C_r20 → G25: KQ_Mexer 118% → 74%, O_Duvida 108% → 79%, O_Mostrar 103% → 70%, Comemorar 103% → 72%, O_Acenar 94% → 58%, KQ_Pousar 90% → 68%.

## Dobras em volta dos 4 vértices (`dobras_G.json`)
Contagem sem corte de região: arestas em que o ângulo entre as faces cresce mais de 60°.

| Caso | Total | Quando piora |
|---|---|---|
| C_r20 | 1 276 | – |
| **G25** | **720** | só O_Mostrar soma mais (1 → 32) |
| G50 | 1 209 | 9 animações |
| G100 | 3 596 | 37 animações |

- O_Mostrar: é uma aresta só (660–3841), que fica em volta de 60°. O pico dela cai de 66° para 61°.
- Dobras novas da G25, atrás do ombro: KQ_Pousar (q6 a q15) e KQ_Mexer (q10 a q13 e q26 a q31). A aresta 644–645, por exemplo, vai a 101° (na C_r20, no máximo 31°).
- Uma dobra nova na frente, em 22 quadros do O_Agachar, com pico no q15 (aresta 2591–2592, até 90°).
- As que somem: O_Acenar (245 → 147), KQ_No_Ar, KQ_Conversar e outras.

## Poses de teste (`metricas_G.json`)
- **Repouso, inclinações (35°) e giros (60°) da cabeça:** iguais à C_r20. Os 4 vértices não têm peso de `neck` nem de `head`.
- **Braço esquerdo** (base do pescoço E e alto do ombro E, >30% / >100% / dobras):

| Pose | C_r20 | G25 |
|---|---|---|
| De lado 90° | 15 / 2 / 15 | 15 / 0 / 11 |
| De lado 150° | 29 / 4 / 24 | 25 / 0 / 22 |
| À frente 90° | 35 / 3 / 19 | 28 / 1 / 19 |
| Ombro para cima 15° | 0 / 0 / 0 | 0 / 0 / 0 |

- Braço de lado com a cabeça inclinada ou girada: a diferença entre as duas é a mesma do braço de lado sozinho (>100% de 2 para 0, dobras de 15 para 11).
- As duas regiões têm arestas em comum, então as somas servem para comparar, não como total.
- Os 21 testes de cruzamento dão resultado igual ao da C_r20, com a torção do tronco em 59.
- Cruzamentos nas 43 animações, pares de dobra local / dobra larga / contato: C_r20 30 167 / 24 846 / 16 454; G25 30 145 / 24 850 / 16 454.

## Integridade (`integridade_vs_C_r20.json`)
- Mudam 4 vértices, só em `shoulder.L` e `upper_arm.L` (no máximo 0,122).
- Iguais à C_r20: malha, UVs, materiais, ossos, drivers, ações, cauda, todo o `thigh.L` (inclui os 15 vértices) e as seis corretivas da cabeça.
- Cópia: `experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20_G25.blend` (sha256 `4e21d159…8991`).

## Correção sobre a contagem de dobras
`metricas_f.py` só conta uma dobra quando as duas faces estão inteiras nas regiões medidas. O foco G mede outras regiões, então as dobras por região daqui e do relatório F não se comparam entre si. A conclusão de F não muda, porque lá todas as variantes usam as mesmas regiões.

## Continua pendente
- Borda dura da boca da axila direita no O_Agachar q15 e faces achatadas (21 → 235). G não mexe nisso.

## Imagens
1. `1_repouso_e_duvida.jpg`  2. `2_mostrar_e_pousar.jpg`  3. `3_braco_erguido.jpg`  4. `4_onde_a_G25_dobra_mais.jpg`

## Como refazer
`matrizes_cabeca.py … E`, `variantes_g.py`, `metricas_f.py … regioes=E`, `dobras_g.py`, `cruzamentos.py`, `aplicar_pesos.py`, `fotos_ombros.py` (vistas `alto_E`, `pescoco_E`, `pescoco_E_tras`, `costas_E`) e `compor_g.py`.
