# Correção do V9-O, etapas 1 a 3c (cópia experimental)

O original `V9-O/kumo_v9_O.blend` não foi alterado. A cópia corrigida é `kumo_v9_O_corrigido_e1e3c.blend`.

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
A malha do braço **não** está colada no corpo:
- `cortes_braco_tronco.jpg` mostra braço e tronco separados até o fundo da axila. Eles se unem só a partir de z 0,912 (D) e 0,917 (E).
- O defeito eram 24 vértices do lado do corpo com peso de `upper_arm.R` (até 0,98) e `forearm.R`. Isso já vinha do original e causava a "barbatana".
- Esses vértices passaram a seguir o tronco (`regiao_corrigida_e3b.jpg`). Nenhum outro mudou. Detalhes: `e3b.json`.

## Etapa 3c: torção do tronco (`src/correcao_e3c_torcao_axila.py`)
Depois da 3b, a torção piorou (60 → 83 a 122 cruzamentos a 120°).
- Causa: o braço gira com o peito (`chest`), mas o lado do corpo sob a axila direita seguia a coluna (`spine`, 0,7 a 0,8). O braço direito fica a 0–1 cm do corpo, então os dois se atravessavam.
- Correção: perto da axila direita (raio de 12 cm), o peso de `spine` passou para `chest`, com transição suave. São 43 vértices (`regiao_corrigida_e3c.jpg`).
- O lado esquerdo não tem o problema e não foi mexido. Detalhes: `e3c.json`.

## Integridade (`integridade.json`, comparado ao original)
| Item | Resultado |
|---|---|
| Vértices, posições, faces, UVs, material | idênticos |
| Normais | diferença máx. 0,05° (arredondamento) |
| Repouso deformado pelo esqueleto | diferença máx. 0,0002 mm |
| Pesos da cauda | idênticos ao original |
| 76 vértices com cauda + `thigh.L` (inclui os 15) | idênticos ao original |
| Ossos por vértice / soma dos pesos | máx. 4 / 1,000 |

## Investigação dos cruzamentos (`src/investigar_cruzamentos.py`)
Cada par de faces que se cruza é classificado pela distância entre elas na superfície, em repouso:
- **dobra** (< 15 cm): a pele da própria junta dobra sobre si mesma. É defeito de deformação.
- **contato** (> 15 cm): duas partes diferentes do corpo se encostam, como a mão na cabeça. É limite de pose.

O teste extra "ombro automático" levanta o braço como nas animações: o ombro leva parte do giro (`v6-dev/ombros/ferramentas/ombro_automatico.py`).

Original → corrigido (`investigacao_orig.json`, `investigacao_final.json`). Cada célula: dobra / contato.

| Teste | 90° | 120° |
|---|---|---|
| Ombro D, como nas animações | 0/56 → 0/0 | 0/189 → 22/231 |
| Ombro E, como nas animações | 6/0 → 0/0 | 47/50 → 0/221 |
| Ombro D, só o braço | 8/0 → 3/0 | 40/188 → 44/138 |
| Ombro E, só o braço | 0/0 → 0/0 | 0/46 → 4/93 |
| Cotovelo D, mesmo movimento no mundo | 0/0 → 0/0 | 0/29 → 26/65 |
| Cotovelo E, mesmo movimento no mundo | 0/0 → 0/0 | 16/35 → 20/16 |
| Torção do tronco | 24/0 → 24/0 | 27/33 → 26/33 |

A torção tem 24 a 27 dobras já no original e no corrigido: são da própria cabeça e da perna. Os 33 contatos são a mão esquerda na cauda.

### Cotovelo direito
- **Direção:** pelo eixo do osso, a ponta do antebraço D ia para a frente e um pouco para fora (−0,12; −0,86; 0,49). Agora vai para a frente e para dentro (0,44; −0,76; 0,47), quase espelhando o esquerdo (−0,32; −0,77; 0,55). No original, o esquerdo ia bem mais para dentro (−0,54) que o direito.
- **Por que o teste antigo dava 0:** o cotovelo D dobrava para o lado e a mão passava fora da barriga. Agora dobra para a frente: dos 190 cruzamentos a 120°, 173 são a mão e o antebraço encostando na barriga e no peito (contato). As faces quase não esticam (6%).
- **Com o mesmo movimento nos dois arquivos:** a 90° não há nada. A 120° surgem 26 pares de dobra na parte de dentro do cotovelo, como no esquerdo (20).
- **Causa:** a etapa 1 pôs o pivô do cotovelo no centro do braço (antes ficava 46 mm fora). Os pesos do cotovelo, que não foram mexidos, foram pintados para o pivô antigo. A correção é refazer os pesos do cotovelo, que é a etapa 4.

### Ombro direito
- **Como nas animações:** a 90° não há nada (o original tinha 56 contatos). A 120° restam 22 pares de dobra atrás do ombro; os 231 contatos são braço e mão entrando na cabeça.
- **Só o braço, a 120°:** 138 contatos com a cabeça e 44 pares de dobra no alto do ombro (braço com ombro; original 40). É a pele comprimida entre o braço erguido e o ombro, que o ombro automático resolve na maior parte.

### Pescoço (aviso)
- Desde a etapa 3, o pescoço a 120° tem 11 cruzamentos novos entre pescoço e tronco (`auditoria_final.json`). A 45° e 90°, igual ao original.

## Auditoria completa (`auditoria_final.json`)
- Sem mudança em joelhos, quadris, agachamento, tronco à frente e cauda.
- Mudanças: as do ombro e do cotovelo, explicadas acima, e o pescoço a 120° (+11).

## Imagens
- `inv_ombro_R_automatico.jpg`, `inv_ombro_R.jpg`, `inv_cotovelos.jpg`, `inv_torcao.jpg`: original × corrigido.
  - Cores: azul = contato, laranja = dobra larga, vermelho = dobra da pele.
- `cortes_braco_tronco.jpg`, `regiao_corrigida_e3b.jpg`, `regiao_corrigida_e3c.jpg`, `cmp_repouso.jpg`.
- `ombro_R_e3_vs_e3b.jpg`: a barbatana antes e depois.
- `cmp_ombro.R.jpg`, `cmp_ombro.L.jpg`, `cmp_pescoco.jpg`: etapas 1 a 3.

## Pendente
- Aprovação do Caio. A etapa 4 não começou.
- Cotovelo D a 120° (26 dobras): pesos do cotovelo, etapa 4.
- Pescoço a 120° (+11).
- 15 vértices de `thigh.L` na base da cauda: sem resposta, não mexidos.
- A Central continua com o V9-O original.
