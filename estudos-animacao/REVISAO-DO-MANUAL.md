# Revisão técnica do manual

Da versão 1.0 (commit `cd71a8b`) para a 1.1, em 24/12/2026, e para a 1.2 e a 1.3, em 25/12/2026. Nenhum modelo, rig, peso ou animação mudou.

## O que mudou da 1.2 para a 1.3

| 1.2 | 1.3 | Por quê |
|---|---|---|
| A cabeça baixa até 12 cm; mais que isso, só com o rig da perna | **16 cm, com os pés 45% mais abertos** | A 1.2 só testou com os pés no lugar ([pés mais abertos](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/abertura/ABERTURA.md)) |

## O que estava errado na 1.1

| 1.1 | 1.2 | Por quê |
|---|---|---|
| O_Agachar com o peso até 41 mm fora dos pés | **Nenhuma ação parada passa da tolerância de 1 cm.** A menor folga do O_Agachar é de 15 mm | Erro meu: a sola sobe até 6 mm quando ele se estica, e o calcanhar saía da conta do apoio |
| O quadril desce 8 cm antes de o joelho esquerdo estragar | **5 cm** | Erro meu: medi o joelho com o pé acompanhando a canela, não plantado no chão |

Com a regra nova do apoio, só o O_Agachar mudou na triagem. Os números vêm do [estudo do agachar](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/AGACHAR.md).

## O que estava errado na 1.0

| 1.0 | 1.1 | Por quê |
|---|---|---|
| Cabeça com 75% do volume | **69%** | Erro meu: a conta tropeçava no interior da boca, que tem 230 triângulos virados ao contrário |
| Folga para trás de 2 cm; 4° já tiravam o peso dos pés | **4 cm; uns 10°** | Mesmo erro |
| Folga para a esquerda de 5 cm | **11 cm** | Mesmo erro |
| Pular com 75% da gravidade, Comemorar com 56% | **69% e 49%** | Mesmo erro |
| O_Acenar, O_Duvida e KQ_Conversar com peso fora dos pés | Só O_Agachar (na 1.2, nenhuma além de 1 cm) | Mesmo erro |
| O_Apontar limpa | Antebraço entra no tronco em 1 quadro | O conferidor só olhava a mão |
| A partir de 45°, a mão entra na cabeça "em qualquer direção" | Depende da cabeça | Só tinha medido em repouso |

## O que a mensagem contestou, e o teste

| Ponto | Resultado |
|---|---|
| 75% do volume não é 75% da massa | **Certo.** Testei a cabeça de 1 a 5 vezes mais leve que o corpo. O limite para trás vai de 10° a 20°, e nenhuma ação parada passa da tolerância de 1 cm fora dos pés (corrigido na 1.2). O número muda; a conclusão, não |
| 30° do braço não é universal | **Certo.** Com a cabeça inclinada 15°, o teto vai de 0° a 50° |
| Limites das juntas são empíricos | **Certo em parte.** Mudam com o rig, mas não com a pose: nas combinações que testei, o volume cai sempre no mesmo ângulo |
| 70% de gravidade é proposta artística | **Certo.** Já estava como proposta |
| Transição de 2 vezes o raio é heurística | **Certo.** Agora está escrito |
| 85% de volume não garante beleza | **Certo.** Agora está escrito |
| Separar colisão, contato, proximidade e dobra | **Certo.** Virou o [módulo 07](07-CONTATO-ENTRE-SUPERFICIES.md) |

**Um ponto em que discordo:** "olhos, cabeça, corpo" não vale sempre. Vale quando a ideia manda (olhar, apontar). Quando o corpo manda (pulo, susto, parada), o quadril começa e a cabeça chega depois.

## As regras, por tipo

### 1. Medidas no Kumo (diagnóstico)

| Regra | Confiança | Conferir com |
|---|---|---|
| K1. Cabeça com 69% do volume | Alta | `peso.py` |
| K2. Folga dos pés: 4, 11, 21 e 28 cm | Média: depende da densidade | `peso.py` |
| K3. Zona livre dos braços em repouso | Alta | `zona_braco.py` |
| K4. Teto do braço conforme a cabeça | Média: passos de 10° | `bracos_inclinado.py` |
| K5. Ângulo em que cada junta perde volume | Alta, com 5° de erro | `amplitude.py`, `combinadas.py`, `joelho_pe_plantado.py` |
| K6. Quadril desce reto 4 cm antes de estragar o joelho; indo para trás, a cabeça baixa 12, ou 16 com os pés 45% mais abertos | Alta: medido no corpo inteiro, com o pé plantado | `src/agachar/varrer.py`, `abertura.py` |
| K7. Estado das 28 ações de corpo | Média: depende dos cortes | `triagem.py` |
| K8. Começo e fim de cada ação | Alta | `transicoes.py` |

### 2. Princípios gerais

| Regra | Fonte |
|---|---|
| P1. Pose sólida e silhueta clara | Lasseter |
| P2. Peso sobre os pés quando parado | Conhecida; não li a fonte inteira |
| P3. Arcos, antecipação, continuação e sobreposição | Lasseter, Cooper |
| P4. No ar, só a gravidade muda a velocidade | Física |
| P5. Olhos 2 quadros antes da cabeça; tempos de piscar | [02-TEMPO](02-TEMPO.md) |
| P6. Pose antes do rig, rig antes do remendo | Experiência deste projeto; ordem confirmada em 24/12 |

### 3. Propostas e heurísticas, à espera de aprovação

| Regra | O que é |
|---|---|
| H1. Cortes de 5, 15, 20 e 40 mm | Escolha minha |
| H2. Cortes de 85% e 70% do volume | Escolha minha |
| H3. Gravidade única de 70% | Escolha artística |
| H4. Transição de peso de 2 vezes o raio | Tirada de outros personagens |
| H5. Segurar a pose 8 a 12 quadros | Ponto de partida |
| H6. A cabeça nunca achata | Estilo |
| H7. O jeito dele (seção 5) | Personalidade |
| H8. Caio vê as poses antes da animação | Método |
| H9. Refazer as `KQ_` | Plano |
| H10. Regras dos módulos 06 a 09 | Em avaliação |

### 4. Limitações do rig atual

| Limitação | Efeito na animação |
|---|---|
| L1. Joelhos fora do centro (51 e 82 mm) | Agachar, sentar e correr murcham |
| L2. Dobrar o joelho puxa 70% da coxa | A perna parece mole |
| L3. Tornozelo direito com transição larga demais | O pé amassa com a ponta para baixo |
| L4. Antebraço sem miolo firme | Torção vira "papel de bala" |
| L5. Cabeça travada em 80% | Impacto sem peso, se não for animado à parte |
| L6. Limites de `forearm.L` e `upper_arm.R` cortam 90 quadros | A pose no arquivo não é a que aparece |
| L7. A espiral da cauda entra em si mesma em 253 quadros | Os pesos não mudam (decisão do Caio). Se incomodar, resolve-se na pose |

### 5. O que medir de novo depois de cada correção

| Se mudar… | Medir de novo |
|---|---|
| Pivô ou peso da perna | K5, K6, K7, L1 a L3, módulo 06, poses do agachar |
| Peso do cotovelo ou antebraço | K3, K4, K5, L4 |
| Pescoço, peito ou ombro | K3, K4, limites da cabeça |
| Trava da cabeça | Seção 4 do manual, P5 |
| Qualquer animação | K7, K8 e o módulo 09 |
| Motor ou versão do Godot | Módulo 09 inteiro |

Depois de uma correção aprovada, estas regras ficam **suspensas** até a nova medida: não vale aprovar uma animação com número do rig antigo.

## Os quatro módulos propostos

| Módulo | Prioridade | O que já traz | O que falta |
|---|---|---|---|
| [06 Anatomia funcional](06-ANATOMIA-FUNCIONAL.md) | Alta | Juntas combinadas, quem puxa quem e o agachamento | Antebraço torcido; coxa aberta e para a frente |
| [07 Contato](07-CONTATO-ENTRE-SUPERFICIES.md) | Alta | Escala única e detector conferido | Acertar os cortes com o olho do Caio |
| [08 Mecânica](08-MECANICA-DE-ANIMACAO.md) | Média | Gravidade, loop e trocas entre ações | Curvas de aceleração |
| [09 Blender e Godot](09-BLENDER-E-GODOT.md) | Média | O que já foi provado no Godot, inclusive com a cópia atual | Testar dentro do jogo |

## Registro de versões

| Versão | Data | Mudança |
|---|---|---|
| 1.0 | 24/12/2026 | Primeira versão, commit `cd71a8b` |
| 1.1 | 24/12/2026 | Correção do peso, teto do braço conforme a cabeça, etiquetas por tipo, módulos 06 a 09. Commit `61f3afd` |
| 1.2 | 25/12/2026 | Peso do O_Agachar, descida do joelho esquerdo, joelho com o pé plantado. Commit `22d3c70` |
| 1.3 | 25/12/2026 | Agachar com os pés mais abertos: 16 cm em vez de 12 |
