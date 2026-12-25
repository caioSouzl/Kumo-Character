# Passagem pescoço → peito: diagnóstico (nada aplicado)

Investigação isolada, como o Caio pediu. Todas as medidas foram feitas em cópias do e1e5, e nenhuma alteração foi aplicada. O e1e5 continua sendo a referência oficial (md5 `9541e8ea5656e540a45e4884a37c1bb0`).

Para comparar, medi também uma cópia do V9-O original. Garganta, cabeça, joelhos, tornozelos e quadril não foram mexidos.

## Resumo
1. **Por que estica:** o pescoço do Kumo é curto e grosso. No e1e5, a passagem entre o que gira com o pescoço e o que fica com o peito ficou baixa e com pesos em degrau.
2. **Onde:** atrás e dos lados, a 1–5 cm da base da cabeça. Os grupos envolvidos são chest, neck e shoulder.R.
3. **Causa principal:** a distribuição dos pesos. O pivô e a malha pesam menos.
4. **Os pesos resolvem?** Só em parte. Uma redistribuição suave entre chest e neck (o "teste hc") deixa o pescoço girando sozinho perto do original. Ela não mexe na garganta, na cabeça, nos braços nem nos ombros. Nas animações reais o ganho é pequeno, porque o pior ponto do trote está preso ao ombro direito.

## 1. Por que a pele estica
- O osso `neck` tem só 8 cm, de z 1,06 a 1,14, e o pescoço tem raio de 13 a 19 cm.
- Quando o pescoço gira, a pele de trás anda um arco de raio × ângulo. A 24° (o máximo das animações) isso dá uns 6 cm.
- Esse arco precisa caber na faixa em que o peso passa do que fica parado (chest e ombros) para o que gira (neck e head).

| Altura dessa faixa (peso que gira de 0,1 a 0,9) | Original | e1e5 | Teste hc |
|---|---|---|---|
| Frente | 10,4 cm | 3,9 cm | 3,9 cm (não mexida) |
| Frente E | 6,4 | 3,2 | 5,6 |
| Lado E | 7,3 | 3,9 | 5,9 |
| Trás E | 13,5 | 5,9 | 9,0 |
| Trás | 14,3 | 10,0 | 10,0 |
| Trás D | 12,7 | 8,0 | 9,8 |
| Lado D | 9,3 | 7,2 | 9,1 |

- **Por que a faixa encolheu:** a etapa 3 tirou o peso de `head` que vazava para o tronco (103 vértices). Esse vazamento era o que alongava a faixa no original.
- **Degraus entre vizinhos:** além de baixa, a faixa ficou irregular. A diferença de peso por centímetro entre vértices vizinhos (p95) é 0,13 no e1e5 contra 0,07 no original. O máximo é 0,26 contra 0,12.
- **Conferência da explicação:** um modelo simples (salto de peso × distância ao pivô × ângulo ÷ comprimento da aresta) acompanha 75 a 85% do esticamento medido.

## 2. Vértices e grupos envolvidos
Os que mais esticam, somando as poses a 24° (`diagnostico_e1e5.json`, campo `quentes`):

| Vértice | z | Lado | Pesos |
|---|---|---|---|
| 2662 | 1,127 | trás E | chest 0,16 · neck 0,70 · shoulder.L 0,14 |
| 922 | 1,120 | trás E | chest 0,38 · neck 0,44 · shoulder.L 0,18 |
| 1038 | 1,108 | lado D | chest 0,18 · neck 0,36 · shoulder.R 0,46 |
| 2628 | 1,117 | lado D | chest 0,07 · neck 0,55 · shoulder.R 0,38 |
| 2329 | 1,119 | trás D | chest 0,12 · neck 0,42 · shoulder.R 0,46 |
| 995 | 1,116 | trás D | chest 0,25 · neck 0,22 · shoulder.R 0,53 |

- Entre os 25 mais esticados: 25 com chest, 25 com neck, 17 com shoulder.R, 8 com shoulder.L e 6 com head.
- **Ombro D mais alto que o E:** na coluna do pescoço (z acima de 1,08), o peso de `shoulder.R` soma 18,9, o dobro do `shoulder.L` (9,7).
  - O ombro D tem 23 vértices com peso acima de 0,3, e chega a z 1,136; o E tem 9 e chega a z 1,115.
  - Essa diferença já vinha do V9-O original; as correções não a criaram.

## 3. Pesos, pivô ou malha?
**Pesos: causa principal.** É a única das três que mudou do original para o e1e5, e é o que mais muda o resultado (seção 4).

**Pivô: pesa pouco.** Testei só a posição, com os pesos iguais, em cópias:

| 24°, cabeça estabilizada | Arestas > 30% | Na garganta | Maior esticamento |
|---|---|---|---|
| e1e5 (pivô no centro, z 1,06) | 68 | 9 | 99% |
| 5 cm para trás | 100 | 44 | 99% |
| 8 cm para trás | 100 | 61 | 99% |
| 4 cm para baixo | 94 | 18 | 131% |
| 3 cm para cima | 53 | 5 | 85% |

- Mover o pivô para trás tira o esticamento da nuca, mas passa o problema para a garganta.
- Subir 3 cm ajuda um pouco. Porém mudar o pivô muda o esqueleto e o jeito de todas as animações, então não é candidato a correção.

**Malha: limita, mas não causa.**
- A faixa entre z 0,96 e 1,14 tem 242 vértices e 400 faces, todas triângulos, sem nenhum quadrado. 229 vértices não têm 4 vizinhos.
- As arestas medem 3,5 cm em média, até 10,6 cm.
- Atrás há só umas 9 fileiras de vértices em 18 cm de altura. Por isso nenhuma faixa de pesos fica tão lisa quanto numa malha mais densa.
- Ainda assim, nenhuma aresta atravessa a passagem inteira sozinha. Mudar a malha não está autorizado.

## 4. Os pesos conseguem resolver?
Três famílias de teste, todas em cópias (`simulacoes/`, `variantes_tabela.txt`).

**Descer a passagem para as costas: pior.**
- Testei com o peso que gira começando em z 1,02, 0,98 e 0,94.
- Abaixo do pivô, a pele que segue o pescoço gira para o lado errado.
- O esticamento só desce, e as costas passam a se mexer até 27,6 mm com o pescoço a 24°.
- Pondo também os ombros nessa troca, ainda fica pior: a passagem com o braço estica.

**Suavizar dentro do pescoço: melhora muito o pescoço sozinho.**
- Na coluna do pescoço (z de 1,03 a 1,15, raio até 20 cm), o peso que gira foi refeito como média lisa dos vizinhos. Nas bordas, os valores atuais foram mantidos.
- Testei duas formas:
  - **h:** chest e ombros cedem peso;
  - **hc:** só chest e neck trocam entre si (124 vértices).
- Com o pescoço girando, as duas dão os mesmos números. Mas a h muda os ombros, e por isso mexe em toda animação com ombro posado: até 8 mm, e a base do pescoço fica pior parada (10 → 13 arestas). **A hc não tem esse efeito.**

Pescoço girando sozinho; soma das 6 direções; arestas que esticam mais de 30%:

| | Original | e1e5 | Teste hc |
|---|---|---|---|
| 16°, livre | 7 | 38 | 5 |
| 16°, estabilizada | 0 | 27 | 2 |
| 24°, livre | 28 | 92 | 44 |
| 24°, estabilizada | 7 | 68 | 22 |
| 42°, livre | 136 | 220 | 187 |
| 42°, estabilizada | 41 | 202 | 126 |
| Maior esticamento a 24°, livre | 64% | 104% | 65% |
| Tronco abaixo de z 1,02 se mexendo, 24° | 8,2 mm | 0,9 mm | 0,9 mm |

O que o teste hc não muda (`conferencia_teste_hc.json`):
- malha, UVs, shape keys, head, cauda e toda a frente do pescoço (a garganta). Continua no máximo 4 ossos por vértice, soma 1;
- cabeça girando sozinha: 0,000 mm de diferença nas 8 poses;
- braço de lado a 90° e 150°, braço à frente, ombro para cima e peito para a frente e girando: 0,00 mm.

E onde ele melhora:
- **Garganta, mesmo sem mudar a frente:** a 24° livre, as arestas que esticam mais de 30% caem de 15 para 7.
- **Correção da cabeça:** continua como estava. Ela depende só de head em relação a neck, e head não mudou.

**Nas animações reais o ganho é pequeno.**
- O pescoço gira no máximo 24°, no trote (`angulos_pescoco_animacoes.json`).
- Para separar o efeito do pescoço, cada quadro foi medido como está e com a rotação do `neck` zerada (`animacoes_contribuicao_pescoco.json`).

| Arestas > 30% que vêm do pescoço, somando os quadros | Original | e1e5 | Teste hc |
|---|---|---|---|
| KQ_Trotar | 314 | 550 | 489 |
| Lingua_Lancar | 1120 | 1568 | 1484 |
| Maior esticamento no trote | 117% | 116% | 108% |

- Nas outras animações, o pescoço quase não estica a pele.
- Somando as 43 animações na área mudada, as arestas acima de 30% caem 5% (8.274 → 7.837).
- **Por que o ganho é pequeno:** os piores pontos do trote ficam atrás, à direita, onde `shoulder.R` segura de 45 a 70% do peso. Só trocar chest por neck não alcança esses pontos.

## Outro achado (não é do pescoço)
**Gestos com o braço esquerdo esticam a base do pescoço.**
- Em O_Duvida, O_Mostrar e KQ_Pousar, a base do pescoço estica de 80 a 108%. No original, nas mesmas animações, eram 25 a 39%.
- Com o pescoço zerado, o número é o mesmo; a causa é o ombro esquerdo.
- **Causa:** a etapa 2 deu peso de `upper_arm.L` (0,26 a 0,49; antes 0,03 a 0,10) a vértices do alto do ombro E, junto da base do pescoço. São os vértices 2589, 2590, 646 e 660, entre z 1,00 e 1,04.
- Isso pertence ao ombro e não foi mexido.

## O que decidir
O teste hc é a única variante que melhora sem efeito colateral medido. Mas ele resolve bem só o pescoço girando sozinho, o que conta em LookAt, em movimentos feitos por código e nas poses de 16°. Caminhos possíveis, para o Caio escolher:
1. **Teste hc:** fazer uma cópia experimental do e1e5 com ele, para avaliar visualmente. Não altera o e1e5.
2. **Ombro D no pescoço:** estudar o peso de `shoulder.R` que sobe pelo pescoço (o dobro do E). Mexe nos braços e pede auditoria própria.
3. **Ombro E nos gestos:** estudar o `upper_arm.L` no alto do ombro E, que vem da etapa 2.
4. **Shape key corretiva:** uma corretiva para o giro do pescoço, como a da cabeça, só se 1 a 3 não bastarem.

## Imagem
`pescoco_peito_esticamento_24.jpg`: pescoço a 24° (giro, frente e inclinação para a direita), com a cabeça estabilizada, no original, no e1e5 e no teste hc. Vermelho = estica, azul = encolhe, cor cheia = 60%.

## Como refazer
As variantes simuladas ficaram fora do repositório. Os scripts as refazem a partir de uma cópia do e1e5:
- `src/diagnostico_pescoco_peito.py`: pesos, malha, poses do pescoço, vértices que mais esticam.
- `src/simular_pescoco_peito.py`: variantes (`pesos <Z0> <Z1> a|b`, `pesos <Zb> <Rmax> h|hc`, `pivo <dy> <dz>`). O teste hc é `pesos 1.03 0.20 hc`.
- `src/conferir_pescoco_peito.py`: integridade, braços, ombros, cabeça e as 43 animações contra o e1e5.
- `src/pescoco_angulos_animacoes.py` e `src/pescoco_contribuicao_animacoes.py`: ângulo do pescoço e a parte dele no esticamento das animações.
- `src/mapa_pescoco_peito.py` e `src/compor_mapa_pescoco_peito.py`: a imagem.
