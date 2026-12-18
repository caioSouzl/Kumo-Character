# Correção do V9-O, etapas 1 a 3b (cópia experimental)

O original `V9-O/kumo_v9_O.blend` não foi alterado. A cópia corrigida é `kumo_v9_O_corrigido_e1e3b.blend`.

Regras seguidas: geometria idêntica, aparência em repouso idêntica, pesos da cauda idênticos, soma dos pesos = 1, no máximo 4 ossos por vértice. As 29 animações só foram reajustadas na etapa 1, e cada pose continua igual (erro 0,0°).

## Etapa 1: ossos dos braços (`src/correcao_e1_ombros.py`)
- Ombro e braço passam pelo centro da malha do braço.
- Desvio até o centro da malha: E 20,1 → 3,3 mm; D 46,5 → 6,5 mm.
- Rolagens e limites do lado D espelhados do lado E.
- Detalhes: `e1.json`.

## Etapa 2: pesos do ombro (`src/correcao_e2_pesos_ombro.py`)
- Transição peito → ombro → braço refeita (286 vértices E, 325 D). Detalhes: `e2.json`.

## Etapa 3: pescoço (`src/correcao_e3_pescoco.py`)
- Transição peito → pescoço → cabeça refeita (785 vértices).
- Peso da cabeça no tronco: 103 → 0 vértices. Detalhes: `e3.json`.

## Etapa 3b: pesos do braço no lado do corpo (`src/correcao_e3b_vazamento_braco.py`)
O diagnóstico anterior estava errado: a malha do braço **não** está colada no corpo.
- Os cortes horizontais (`cortes_braco_tronco.jpg`) mostram braço e tronco como peças separadas abaixo da axila.
- As "mãos coladas no quadril" eram o polegar, que faltava na lista de ossos da mão.
- O defeito real: 14 vértices do lado do corpo, atrás e embaixo da axila direita (z 0,82 a 0,885), tinham peso de `upper_arm.R` (até 0,92) e `forearm.R`. Isso já existia no original.
- Ao levantar o braço, esses vértices iam junto e formavam a "barbatana" de pele.
- Correção: esses 14 vértices passaram a seguir o tronco, com os pesos dos vizinhos (`regiao_corrigida_e3b.jpg`). Nenhum outro vértice mudou.
- A geometria **não foi alterada**: nenhum corte, nenhum vértice novo.

## Integridade (`integridade.json`, comparado ao original)
| Item | Resultado |
|---|---|
| Vértices | 5.394 = 5.394 |
| Posições, faces, UVs, material | idênticos |
| Normais | diferença máx. 0,05° (arredondamento) |
| Repouso deformado pelo esqueleto | diferença máx. 0,0001 mm |
| Render em repouso (`cmp_repouso.jpg`) | diferença máx. 9/255 por pixel (ruído do render) |
| Pesos da cauda | idênticos ao original |
| 76 vértices com cauda + `thigh.L` (inclui os 15) | idênticos ao original |

## Cruzamentos de faces (auditoria, original → e3 → e3b)
| Teste | Original | e3 | e3b | O que são |
|---|---|---|---|---|
| Ombro D 90° | 8 | 3 | 3 | |
| Ombro D 120° | 228 | 183 | 189 | 138 são braço e mão entrando na cabeça; 51 no ombro |
| Ombro E 120° | 46 | 97 | 97 | todos são braço e mão entrando na cabeça |
| Cotovelo D 90° / 120° | 0 / 0 | 35 / 190 | 37 / 190 | mão na barriga e dobra do cotovelo |
| Torção do tronco 90° / 120° | 2 / 34 | 2 / 34 | 11 / 57 | +16 a 120°: braço D encostando no lado do corpo |

Observações:
- **Cotovelo D:** no original, o cotovelo direito dobrava para o lado, por isso dava 0. Agora dobra para a frente, como o esquerdo, e a mão encosta na barriga redonda.
- **Ombro D:** a barbatana de pele a 90° e 120° sumiu (`ombro_R_e3_vs_e3b.jpg`), mesmo com a contagem parecida.
- **Ombro a 120°:** com a cabeça grande, o braço entra na cabeça. É limite de pose, não defeito da malha.

## Imagens
- `cmp_repouso.jpg`: original e cópia em repouso (frente, lado, costas).
- `regiao_corrigida_e3b.jpg`: os 14 vértices corrigidos.
- `cortes_braco_tronco.jpg`: cortes horizontais mostrando braço e tronco separados.
- `ombro_R_e3_vs_e3b.jpg`: antes e depois da 3b, com a diferença.
- `ombro_R_original_vs_e3b.jpg`: ombro D a 0/45/90/120°, de frente e de costas.
- `cotovelo_R_e_torcao_original_vs_e3b.jpg`: cotovelo D e torção do tronco.
- `cmp_ombro.R.jpg`, `cmp_ombro.L.jpg`, `cmp_pescoco.jpg`: etapas 1 a 3.

## Pendente
- Aprovação desta etapa pelo Caio. A etapa 4 não começou.
- 15 vértices de `thigh.L` na base da cauda: sem resposta, não mexidos.
- A Central continua com o V9-O original.
