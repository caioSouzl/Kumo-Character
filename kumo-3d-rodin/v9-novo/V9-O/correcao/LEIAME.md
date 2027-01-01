# Correção do V9-O, etapas 1 a 6 (cópia experimental)

**Referência atual: `kumo_v9_O_corrigido_e1e16.blend`** (o e1e15 com a língua, aprovado em 01/01: `lingua/incorporacao/REGISTRO_E1E16.md`). As anteriores ficam guardadas. Detalhes no fim deste arquivo.

**G25: `experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20_G25.blend`** (candidata preferida de 22/12 até 24/12, quando a pele dela entrou no oficial). Fica guardada. Resumo da parte superior: `fechamento_superior/RELATORIO.md`.

**Diagnóstico das pernas** (22/12, só leitura): `pernas/diagnostico/RELATORIO.md`. **Etapa 1 das pernas** (joelhos das KQ, cópia experimental, não incorporada): `pernas/etapa1/RELATORIO.md`. As medições das 43 animações anteriores a ele não zeravam a pose entre as ações; os números corrigidos estão em `fechamento_superior/RELATORIO.md`.

O original `V9-O/kumo_v9_O.blend` não foi alterado. A cópia aprovada é `kumo_v9_O_corrigido_e1e3c.blend` (etapas 1 a 3c). A etapa 4a, em avaliação, está em `kumo_v9_O_corrigido_e1e4a.blend`.

Regras seguidas: geometria idêntica, aparência em repouso idêntica, pesos da cauda idênticos, soma dos pesos = 1, no máximo 4 ossos por vértice. As 29 animações só foram reajustadas na etapa 1, e cada pose continua igual (erro 0,0°).

> **Correção (auditoria do corpo):** o "erro 0,0°" vale para a direção dos ossos, não para a pele. Como o repouso dos ossos dos braços mudou, a pele dos braços ficou com um giro extra constante nas 29 animações com braços, do e1e3c até a G25 (até 28° no braço, 38° no antebraço e 47° na mão). Corrigido só na cópia experimental `kumo_v9_O_exp_G25_giro_bracos.blend`; o oficial e a G25 continuam com ele, menos em `O_Acenar` do e1e7 e do e1e8. Ver `giro_bracos/RELATORIO.md`.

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

## Etapa 4a: cotovelo direito (`kumo_v9_O_corrigido_e1e4a.blend`)
Parte de `kumo_v9_O_corrigido_e1e3c.blend` (etapas 1, 2, 3b e 3c aprovadas). Script: `src/correcao_e4_cotovelo_R.py`, com largura 3,2 e deslocamento 0,25 (em raios do braço).

### O que mudou
- Só a divisão entre `upper_arm.R` e `forearm.R` nos vértices da peça do braço direito perto do cotovelo. A soma dos dois em cada vértice continua a mesma, e nenhum outro osso mudou.
- A transição entre braço e antebraço agora é uma faixa centrada no pivô novo, na direção da dobra. Antes ela tinha 232 mm e começava no pivô antigo; agora tem 141 mm (na métrica da auditoria, 2,58 → 1,69 raios).
- 192 vértices na zona e 190 mudaram (`e4a_vertices.json`). Nas bordas da zona o salto de peso aumentou só 0,021.

### Integridade (`integridade_e4a.json`, comparado ao V9-O original)
- Posições, faces e UVs: iguais. Normais: no máximo 0,046°. Repouso: no máximo 0,00015 mm.
- Cauda e os 15 vértices de `thigh.L`: iguais.
- Pesos dos ossos da mão: iguais. No máximo 4 ossos por vértice.
- Cotovelo E, joelhos, tornozelos e quadril: não mexidos.

### Números (`investigacao_e3c.json` → `investigacao_e4a.json`)
Formato: dobra local + dobra larga / contato; v = volume dentro da junta (1 = igual ao repouso).

| Teste | 45° | 90° | 120° |
|---|---|---|---|
| Cotovelo D, mesmo movimento no mundo | v 0,88 → 0,91 | 0/0, v 0,58 → 0/0, v 0,65 | 2+24/65, v 0,36 → 0+10/67, v 0,45 |
| Cotovelo D, eixo do osso | v 0,88 → 0,91 | 0/37 → 0/35, v 0,58 → 0,64 | 5+12/173 → 4+8/179, v 0,36 → 0,45 |
| Cotovelo D, braço erguido | v 0,88 → 0,91 | 0/0, v 0,58 → 0,64 | 5+12/70 → 4+8/67, v 0,36 → 0,45 |
| Antebraço D, torção | v 0,91 → 0,92 | 0/0, v 0,69 → 0,71 | 0/0, v 0,51 → 0,54 |
| Cotovelo E, mesmo movimento (sem mudança) | v 0,89 | 0/0, v 0,59 | 1+19/16, v 0,38 |
| Cotovelo E, eixo do osso (sem mudança) | v 0,88 | 0/0, v 0,58 | 6+14/26, v 0,37 |

- **Dobras do cotovelo D a 120°:** 26 → 10 (mesmo movimento) e 17 → 12 (eixo do osso). O E tem 20.
- **Perda de volume na junta:** a 120° o D perdia 64%; agora perde 55%. O E perde 62%.
- **Contatos:** são a mão e o antebraço encostando no peito e no braço. Dependem da pose, não dos pesos, e quase não mudaram.
- **Sem mudança:** ombro D e E, ombro automático, torção do tronco (20+5 / 19+5 / 24+2 e 33 contatos, iguais), pescoço.
- **Auditoria completa (`auditoria_e4a.json`):** igual à `auditoria_final.json` fora do braço D. Joelhos, quadris, agachamento, tronco à frente e cauda continuam iguais.
  - Cotovelo D na auditoria: 37 → 35 cruzamentos a 90° e 190 → 191 a 120° (quase todos contato).
  - Pulso D: a faixa mudou de 128,7 para 127,0 mm porque o antebraço ganhou peso perto da mão. Os pesos da mão não mudaram.
  - 8% do braço D agora segue um osso só (o antebraço inteiro, longe do cotovelo); antes era 0%. Vértices com 4 ossos: 1.538 → 1.518.

### Variantes testadas
Faixas mais estreitas (0,8 a 2,0 raios) guardavam mais volume a 90° (0,73), mas criavam 13 a 21 dobras já a 90°. A de 3,2 com deslocamento 0,25 teve menos dobras em todos os ângulos.

## Pescoço a 120°: origem dos 11 cruzamentos (sem alterar)
- São 11 pares de dobra pequena (as faces esticam 6%) entre pescoço e tronco, só a 120°. Nesse teste o pescoço inclina 42°. A 45° e 90°, igual ao original.
- Ficam em 14 vértices na frente da base do pescoço, a garganta (`pescoco_vertices_120.json`).
- **Causa:** a etapa 3 tirou o peso de `head` desses vértices (0,08 a 0,27) e passou para `chest`. Exemplo, vértice 958: chest 0,52 → 0,75, neck 0,22 → 0,07, head 0,08 → 0. A pele da garganta fica presa ao peito enquanto a cabeça vai para a frente, e dobra embaixo do queixo.
- Imagem: `pescoco_origem_120.jpg` (original × depois da etapa 3).
- Correção possível, só com aprovação: devolver parte do peso de `head` e `neck` a esses 14 vértices.

## Imagens da etapa 4a
- `e4a_cotovelo_R.jpg`: cotovelo D antes × depois, 90° e 120°, de frente e de lado.
- `e4a_cotovelo_R_erguido_torcao.jpg`: braço erguido e torção do antebraço.
- `e4a_R_vs_L.jpg`: cotovelo D corrigido × cotovelo E (espelhado), mesmas poses.
- `e4a_tronco_torcao.jpg`: torção do tronco antes × depois (igual).
- Cores: azul = contato, laranja = dobra larga, vermelho = dobra da pele.

## Etapa 4a aprovada
O Caio aprovou a etapa 4a. `kumo_v9_O_corrigido_e1e4a.blend` é a nova referência.

## Garganta: três simulações (nada aplicado)
Pasta `garganta/`. Scripts: `src/simular_garganta.py` (gera as cópias de teste) e `src/medir_garganta.py`. As cópias simuladas ficaram fora do repositório; o script as refaz a partir do e1e4a.

### As três opções
- **A, gradual entre chest, neck e head:** na frente do pescoço, chest vai a zero entre z 1,03 e 1,10, head sobe entre 1,12 e 1,19 e neck fica com o resto. 161 vértices.
- **B, parcial:** chest volta à proporção do V9-O original. O que sai do chest vai todo para neck e head fica como está. 60 vértices.
- **C, corretivo:** os pesos não mudam. Uma shape key `corr_garganta`, ligada ao giro do pescoço para a frente (1 = 42°), leva a garganta para onde B a levaria. Ela mexe em 190 vértices, no máximo 12,4 mm. Em repouso vale 0 e não muda nada (conferido: diferença 0,0 mm). No jogo, a shape key precisa ser ligada ao osso por código.

Nas três: malha, UVs e cauda iguais. Só chest, neck e head mudam (A e B). No máximo 4 ossos por vértice.

### Vazamento da cabeça
| | original | e1e4a | A | B | C |
|---|---|---|---|---|---|
| Vértices com head abaixo do pescoço (z < 1,06) | 28 | 0 | 0 | 0 | 0 |
| Head nos 14 pontos da garganta (média) | 0,15 | 0 | 0 | 0 | 0 |
| A garganta segue a cabeça sozinha (0 = não segue) | 0,15 | 0 | 0 | 0 | 0 |

Nenhuma opção traz o vazamento de volta.

### Correção das medidas
A primeira versão de `src/medir_garganta.py` deixou ligado o estabilizador da cabeça. Esse estabilizador faz `head` copiar 80% da rotação de `MCH_cabeca_mundo`, como acontece nas animações. A investigação dos cruzamentos e a auditoria desligam todas as constraints.
- Com isso, as medidas da primeira versão foram feitas com a cabeça quase parada no mundo.
- No teste da cabeça sozinha, a cabeça girou só 20% do pedido.
- A versão atual mede nos dois modos, numa região maior (477 vértices do pescoço, `garganta/regiao_pescoco.json`): **livre**, sem constraints, e **estabilizada**, como nas animações.
- Os números da primeira versão (63/52%, 116%, 69%) foram trocados pelos de baixo.

### Pescoço e cabeça a 42° (`garganta/medidas_*.json`)
Maior encolhimento / maior esticamento de aresta na região do pescoço.

| Pose a 42° | original | e1e4a | B |
|---|---|---|---|
| Pescoço frente, livre | 48 / 111% | 63 / 160% | 52 / 160% |
| Pescoço frente, estabilizada | 37 / 62% | 63 / 147% | 52 / 147% |
| Pescoço trás, livre | 77 / 50% | 62 / 81% | 62 / 67% |
| Pescoço trás, estabilizada | 43 / 40% | 60 / 101% | 60 / 101% |
| Cabeça sozinha frente | 70 / 118% | 68 / 135% | 68 / 135% |
| Cabeça sozinha trás | 70 / 58% | 82 / 98% | 82 / 98% |

- B só mexe na frente da garganta. O encolhimento cai de 63% para 52% (original: 37 a 48%). Com o pescoço para trás no modo livre, o esticamento da frente cai de 81% para 67%.
- O que B não resolve é a nuca e a junção do pescoço com a cabeça.

## Esticamento atrás do pescoço e embaixo do queixo: causa (não mexido)
- **Onde:** na nuca, dos dois lados, entre z 1,11 e 1,15, e embaixo do queixo, em z 1,14 a 1,15. É onde `head` começa.
- **Causa:** a etapa 3 estreitou demais a passagem de `neck` para `head`. A altura em que `head` vai de 0,1 a 0,9 ficou assim:

| Lado | original | e1e4a |
|---|---|---|
| Frente | z 1,075 a 1,206 (13 cm) | z 1,140 a 1,170 (3 cm) |
| Trás | z 1,029 a 1,160 (13 cm) | z 1,138 a 1,157 (2 cm) |
| Lado E | z 1,087 a 1,169 (8 cm) | z 1,143 a 1,155 (1 cm) |
| Lado D | z 1,082 a 1,179 (10 cm) | z 1,136 a 1,169 (3 cm) |

- Quando pescoço e cabeça giram de forma diferente (cabeça estabilizada ou cabeça sozinha), a pele estica toda numa faixa de 1 a 3 cm. No original, o mesmo giro se espalhava por 8 a 13 cm.
- **Correção possível, só com aprovação:** alargar a passagem de `neck` para `head` (por exemplo, de z 1,08 a 1,19), sem pôr `head` abaixo de z 1,06. Isso muda os pesos da cabeça, que hoje estão preservados.
- Imagem: `garganta/esticamento_pescoco_42.jpg` (vermelho = estica, azul = encolhe; cabeça estabilizada).

## Garganta B: cópia experimental
`experimental/kumo_v9_O_exp_garganta_B.blend`: o e1e4a com a opção B, feito por `src/simular_garganta.py B`. Não substitui o e1e4a e não está aprovado.
- 60 vértices mudaram, só entre `chest` e `neck`. Os pesos de `head` estão iguais aos do e1e4a, e não há `head` abaixo de z 1,06.
- Malha, UVs, repouso e cauda iguais. No máximo 4 ossos por vértice.

### Imagens
- `garganta/garganta_mapa_pesos.jpg`: pesos (vermelho = chest, verde = neck, azul = head) no original, e1e4a, A e B.
- `garganta/garganta_simulacoes.jpg`: pescoço e cabeça a 120° nas quatro versões (cruzamentos, constraints desligadas).
- `garganta/garganta_simulacoes_ombro_tronco.jpg`: ombro, tronco à frente e torção (iguais).
- `garganta/esticamento_pescoco_42.jpg`: esticamento no original, e1e4a e B.

## Etapa 4b: cotovelo esquerdo (`kumo_v9_O_corrigido_e1e4b.blend`)
Parte do e1e4a. A garganta B não entra: as duas intervenções ficam separadas. Script: `src/correcao_e4b_cotovelo_L.py`.

### Análise própria do lado E (não copiada do D)
| | Cotovelo E | Cotovelo D |
|---|---|---|
| Pivô movido na etapa 1 | 32 mm | 46 mm |
| Faixa antes (auditoria) | 160 mm, 2,1 × o raio | 188 mm, 2,6 × o raio |
| Raio do braço no cotovelo | 75 mm | 73 mm |
| Dobra do braço em repouso | 14,5° | 6,3° |
| Posição do cotovelo (y) | −0,085, à frente | +0,090, atrás |
| Separação do tronco | só abaixo de z 0,915 | abaixo de z 0,912 |

- No lado E, abaixo de z 0,917 a peça do braço ainda encosta no tronco. A peça usada é a que fica abaixo de z 0,915 (412 vértices), e a semente é o vértice com mais `forearm.L`.
- O método é o mesmo do D (faixa em volta do plano bissetor do pivô novo, só a partilha `upper_arm.L` × `forearm.L` muda). Largura e deslocamento foram escolhidos pelos testes do lado E: 15 variantes, em `e4b_variantes.json`.
- Faixas mais estreitas (1,6 a 2,4 raios) guardavam mais volume, mas criavam 9 a 32 dobras já a 90°.
- Escolhida: largura 3,0 raios, deslocamento 0,15. Resultado: zero dobras a 90° e mais volume. A faixa ficou com 110 mm (1,47 × o raio) e 216 vértices mudaram.

### Integridade (`integridade_e4b.json`)
- Posições, faces e UVs iguais ao original. Repouso igual ao e1e4a.
- Cauda: todos os pesos dos vértices da cauda iguais ao original, incluindo os 15 de `thigh.L`.
- Só `upper_arm.L` e `forearm.L` mudaram. Mão E igual, lado D e todo o resto iguais ao e1e4a. No máximo 4 ossos por vértice.

### Números (e1e4a → e4b)
Formato: dobra local + dobra larga / contato; v = volume dentro da junta.

| Teste E | 45° | 90° | 120° |
|---|---|---|---|
| Mesmo movimento no mundo | v 0,89 → 0,91 | 0/0, v 0,59 → 0,66 | 1+19/16 → 2+14/26, v 0,38 → 0,47 |
| Eixo do osso | v 0,88 → 0,90 | 0/0, v 0,58 → 0,64 | 6+14/26 → 3+17/28, v 0,37 → 0,46 |
| Braço erguido | v 0,88 → 0,90 | 0/0, v 0,58 → 0,64 | 6+14/26 → 3+17/28, v 0,37 → 0,46 |
| Torção do antebraço | v 0,92 | 0/64 → 0/65, v 0,70 → 0,72 | 0/56, v 0,51 → 0,54 |

- **Dobras a 120°:** 20 → 16 (mesmo movimento) e 20 → 20 (eixo do osso). As dobras locais caíram (6 → 3); as largas subiram um pouco.
- **Volume:** a 120°, de 0,37–0,38 para 0,46–0,47. O D ficou em 0,45.
- **Contatos:** todos entre antebraço e braço (16 → 26 a 120°). O braço agora guarda mais volume, então as duas partes se encostam mais. Nenhum contato novo com o tronco ou a mão.
- **Sem mudança:** cotovelo D, ombros, ombro automático, pescoço, cabeça, tronco à frente, torção do tronco. A auditoria completa só muda no cotovelo E: 46 → 48 cruzamentos a 120°, todos braço com braço.

### E × D depois das duas etapas
| A 120° | E (e4b) | D (e4a) |
|---|---|---|
| Dobras, mesmo movimento | 16 | 10 |
| Dobras, eixo do osso | 20 | 12 |
| Volume na junta | 0,46–0,47 | 0,45 |
| A 90° | 0 dobras | 0 dobras |

- O volume ficou equivalente. O E ainda tem mais dobras largas a 120°, sobretudo com o braço erguido (imagem `e4b_L_vs_R.jpg`).
- Na pose do eixo do osso, a mão D encosta no peito e a E não. A causa é a geometria do modelo, não os pesos: o cotovelo D fica 17 cm mais para trás (y +0,09) que o E (y −0,085).

### Imagens
- `e4b_cotovelo_L.jpg`: cotovelo E antes × depois, 90° e 120°.
- `e4b_cotovelo_L_erguido_torcao.jpg`: braço erguido e torção do antebraço.
- `e4b_L_vs_R.jpg`: E corrigido × D corrigido (espelhado).

## Etapa 4b aprovada
O Caio aprovou o cotovelo esquerdo. `kumo_v9_O_corrigido_e1e4b.blend` é a referência aprovada (etapas 1 a 4b). As dobras restantes a 120° só serão mexidas se forem defeito visual.

## Passagem neck → head mais larga: simulação (nada aplicado)
Cópias de e1e4b, fora do repositório (refeitas por `src/simular_transicao_cabeca.py <Z0> 1.17`). Só os pesos de neck e head trocam entre si, dentro da coluna do pescoço. Head não desce abaixo de z 1,06, não entra onde o ombro domina, a cauda fica igual, no máximo 4 ossos por vértice. A aparência parada não muda (só pesos).

Medidas: `src/medir_pescoco.py`, 8 movimentos a 16, 32 e 42°, com o estabilizador desligado (livre) e ligado. Para não depender de uma aresta só, além do máximo há o p95 (95% das arestas esticam menos que isso) e a contagem de arestas esticadas mais de 50%.

| 42° (p95 nuca / garganta, volume) | Original | e1e4b | 1,13 | 1,11 | 1,09 | 1,07 |
|---|---|---|---|---|---|---|
| Cabeça p/ frente, livre | 39/2, 0,74 | 42/7, 0,72 | 51/6, 0,75 | 81/2, 0,86 | 112/2, 0,88 | 114/2, 0,88 |
| Cabeça p/ trás, livre | 0/23, 1,07 | 2/27, 1,22 | 2/25, 1,19 | 4/39, 1,06 | 8/44, 1,01 | 13/49, 1,01 |
| Cabeça girando, livre | 22/11, 0,88 | 29/23, 0,96 | 26/29, 0,96 | 55/24, 0,96 | 68/30, 0,97 | 71/25, 0,98 |
| Cabeça p/ frente, estab. | 34/2, 0,79 | 33/4, 0,77 | 40/3, 0,80 | 65/2, 0,89 | 90/1, 0,91 | 91/1, 0,91 |
| Pescoço p/ frente, estab. | 20/12, 0,83 | 68/20, 1,08 | 72/19, 1,05 | 65/26, 0,93 | 61/30, 0,87 | 49/25, 0,85 |
| Pescoço p/ trás, estab. | 10/20, 0,98 | 33/42, 1,04 | 34/43, 1,07 | 49/36, 1,14 | 53/32, 1,14 | 53/29, 1,11 |
| Pescoço p/ o lado, estab. | 18/10, 0,94 | 36/21, 1,25 | 40/21, 1,22 | 54/21, 1,16 | 45/20, 1,12 | 39/16, 1,10 |
| Arestas > 50%, soma de tudo a 42° | 24 | 160 | 176 | 225 | 228 | 239 |
| Tronco/ombros mexendo com a cabeça sozinha | 23 mm | 0 | 0 | 0 | 0 | 0 |

Com o estabilizador desligado, o pescoço sozinho dá números iguais em todas (pescoço e cabeça giram juntos). 1,09 + garganta B só muda a garganta.

Resultado:
- Alargar melhora o volume (cabeça p/ frente: 0,72 → 0,88) e um pouco a nuca com o pescoço p/ frente estabilizado (68 → 49).
- Mas piora a nuca quando a cabeça mexe sozinha: 42 → 112 p/ frente, 29 → 68 girando. O esticamento se concentra num ponto atrás (`transicao_cabeca_sozinha.jpg`).
- No total, as arestas muito esticadas aumentam: 160 → 176 a 239. Nenhuma largura melhora o conjunto.
- O original estica pouco porque a head pegava o tronco (23 mm de vazamento). Sem esse vazamento, alargar só dentro do pescoço não resolve.
- Nenhum vazamento novo: 0 mm em todas.

Recomendação: não aplicar. Caminhos possíveis, se o Caio quiser seguir: alargar a passagem neck → chest (em vez de neck → head), ou uma correção por shape key ativada pela rotação da cabeça.

Arquivos em `garganta/transicao/`: `medidas_<variante>.json` e `simulacao_<variante>.json`. Imagens: `garganta/transicao_cabeca_sozinha.jpg`, `garganta/transicao_pescoco_estabilizado.jpg` (vermelho estica, azul encolhe).

## Shape key corretiva da cabeça: investigação (nada aplicado)
Cópia experimental: `experimental/kumo_v9_O_exp_corretiva_cabeca.blend` (e1e4b + 6 shape keys, intensidade 100%). O e1e4b não mudou.

Como foi feita (`src/corretiva_dump.py` → `src/corretiva_arap.py` → `src/corretiva_aplicar.py`):
- Seis shape keys `Corr_cabeca_<frente|tras|lado_E|lado_D|giro_E|giro_D>`, uma por direção da cabeça em relação ao pescoço.
- Cada uma é calculada com a cabeça a 40°: a pele do pescoço volta o mais perto possível da forma de repouso, só girando (ARAP), presa por uma mola à pose atual. Só se movem 247 vértices: coluna do pescoço e base da casca da cabeça, de z 1,06 a 1,21 e até 24 cm do eixo. O tronco (z < 1,06) nunca se move.
- Cada uma é acionada por driver na rotação de `head` em relação a `neck`: 0 parado, sobe em linha reta até 1 a 40° (limite 1,25). Funciona com o estabilizador ligado e desligado. No Blender 5.2 o espaço que lê a rotação com o estabilizador é `LOCAL_SPACE` (`TRANSFORM_SPACE` lê 0).
- Pesos, geometria, faces, UVs, materiais e rig: iguais ao e1e4b (hash). Cauda e os 15 de `thigh.L` iguais. Em repouso o desvio é 0,0002 mm.
- Grupos dos vértices corrigidos: neck, head, chest, ombros, 9 de upper_arm.R e 1 com pouco jaw (embaixo do queixo). Nenhum da pálpebra.

Tamanho da correção a 100%: até 17,6 mm (frente), 15,9 (trás), 13,7 / 10,7 (lados), 23 / 24 (giros). Para fora ou para dentro da superfície: p95 de 5 a 9 mm; o resto é a pele deslizando no lugar.

| 42° (p95 estica nuca / garganta / base da cabeça / tórax / região toda) | e1e4b | 50% | 75% | 100% |
|---|---|---|---|---|
| Cabeça p/ frente, livre | 42/7/30/0/23 | 39/5/25/1/20 | 39/4/23/1/21 | 38/3/22/2/20 |
| Cabeça p/ trás, livre | 2/27/16/0/10 | 3/22/11/0/8 | 4/20/9/0/8 | 4/21/9/0/9 |
| Cabeça girando, livre | 29/23/38/0/26 | 28/19/31/1/22 | 25/16/27/1/21 | 24/15/22/1/20 |
| Pescoço p/ frente, estab. | 68/20/7/41/36 | 67/18/4/41/32 | 67/16/4/41/28 | 68/14/3/41/27 |
| Pescoço girando, estab. | 60/22/26/18/39 | 50/19/21/18/32 | 45/18/18/18/28 | 40/17/15/18/26 |
| Arestas > 50%, soma dos 16 testes a 42° | 334 | 255 | 226 | 202 |
| Arestas > 50%, soma a 32° | 169 | 126 | 115 | 109 |
| Maior aresta, cabeça p/ frente livre | 135% | 107% | 94% | 83% |
| Tronco mexendo com a cabeça sozinha | 0 | 0 | 0 | 0 |

- A shape key desligada dá exatamente os números do e1e4b.
- Nenhuma região piora: base da cabeça e garganta melhoram junto com a nuca; o tórax sobe no máximo 2 pontos (arestas que cruzam z 1,06).
- O volume quase não muda (cabeça p/ frente 0,72 → 0,73).
- Na nuca com a cabeça p/ frente, o p95 cai pouco (42 → 38). A pele precisa ficar mais comprida ali; a correção só reparte. O que cai bem são os picos (135% → 83%) e a quantidade de arestas muito esticadas.
- Movimentos só do pescoço sem estabilizador não mudam: a shape key não é acionada. O maior esticamento que sobra é na passagem pescoço → tronco (nuca 83, tórax 41 no pescoço p/ frente), que é outro problema.
- Cruzamentos (`corretiva/cruzamentos.json`): nenhum novo. Cabeça p/ trás a 90°: 104 → 81; a 120°: 144 → 131. Os outros testes ficam iguais.
- No jogo (Godot) os drivers não vão junto: o peso da shape key teria de ser calculado no script a partir da rotação da cabeça.

Arquivos em `garganta/corretiva/`: `medidas_<e1e4b|desligada|0.5|0.75|1.0>.json`, `cruzamentos.json` e `shape_keys.json`. Imagens: `garganta/corretiva_frente_tras.jpg` e `garganta/corretiva_giro.jpg` (vermelho estica, azul encolhe).

## Candidata a 75%: auditoria (não incorporada)
O Caio aprovou tecnicamente a correção a 75%. A incorporação definitiva ainda não foi aprovada.

Arquivo candidato: `experimental/kumo_v9_O_cand_corretiva_75.blend`. É o e1e4b mais as 6 shape keys a 75%, gerado por `src/corretiva_aplicar.py ... 0.75`. O e1e4b não mudou (md5 `18406293c5dfbe265bbd1e5e96956987`). Auditoria: `src/auditar_corretiva.py`, rodada igual no e1e4b e na candidata.

Preservação (hash, candidata = e1e4b):
- Posições, faces, UVs, materiais, grupos e rig: iguais.
- Todos os pesos: iguais. Isso inclui os 26 grupos da cauda e os 15 vértices de `thigh.L`.

Repouso:
- Deslocamento 0 mm.
- As 6 shape keys valem 0.
- Render de frente, lado e costas: 0 pixels diferentes (`garganta/cand75_repouso.jpg`).

As 6 shape keys:
- Drivers válidos, 247 vértices cada.
- Deslocamento máximo: frente 13,2 mm, trás 11,9, lado E 10,3, lado D 8,1, giro E 17,5, giro D 18,1.
- Cada uma chega a 1 só na sua direção.

Transições (cabeça de −60 a 60° em cada eixo, de 1 em 1°, com e sem estabilizador; pescoço com estabilizador e com todas as constraints):
- Valores sobem em linha reta: no máximo 0,025 por grau, ou 1/40.
- Sem saltos: a pele anda no máximo 0,45 mm por grau de cabeça.
- Duas quinas, onde a velocidade muda (não a posição):
  - em 0°, onde troca o lado da correção;
  - em ±50°, onde o valor para em 1,25.
  - Aceleração da correção: até 0,43 mm por grau²; no resto da faixa, 0,01.
- Gráfico: `garganta/cand75_ativacao.png`. Quadros de 0 a 50°: `garganta/cand75_transicao.jpg`.

Animações (as 43, quadro a quadro, com todas as constraints):
- Nenhum valor muda sem a cabeça girar: no máximo 0,031 por grau de cabeça.
- As inversões de sentido acompanham as da cabeça.
- Maiores valores: O_Agachar trás 1,02; KQ_Trotar giro D 0,81.
- Correção máxima por quadro: 4,4 mm, em KQ_Trotar, com a cabeça girando 10° naquele quadro.

Conferência dos resultados:
- `medir_pescoco.py`: igual à investigação a 75%.
- Cruzamentos, 19 testes: 17 iguais ao e1e4b; cabeça p/ trás 90° 104 → 89, 120° 144 → 140.
- `auditoria_deformacao.py`: idêntica ao e1e4b.

Godot (`godot/LEIAME_corretiva_cabeca.md`, `godot/corretiva_cabeca.gd`, `godot/referencia_corretiva_cabeca.json`):
- Exportado em glTF com `export_morph=True` e `export_morph_animation=True`, o Blender grava os 6 pesos em todas as 43 animações, iguais aos do Blender.
- `central/exportar_central.py` hoje usa `export_morph=False`; com isso as shape keys não vão.
- Para misturas de animação e movimentos feitos no jogo, o script calcula os valores pela rotação de head em relação a neck, depois do estabilizador.
- Fórmula conferida: erro 0,0001 contra o driver (450 poses aleatórias) e contra as rotações do `.glb` exportado.
- O script não foi rodado no Godot: o ambiente não tem o Godot.

Relatórios: `garganta/cand75/` (`resumo.json`, `auditoria_corretiva.json`, `medidas.json`, `investigacao.json`, `auditoria_deformacao.json`). Imagens: `garganta/cand75_*.jpg` e `.png`.

## Etapa 5 aprovada: nova referência `kumo_v9_O_corrigido_e1e5.blend`
O Caio aprovou a incorporação da shape key corretiva da cabeça a 75%. A referência aprovada agora é a das etapas 1 a 5.

| | Arquivo | md5 |
|---|---|---|
| Referência atual | `kumo_v9_O_corrigido_e1e5.blend` | `9541e8ea5656e540a45e4884a37c1bb0` |
| Referência anterior (mantida para voltar) | `kumo_v9_O_corrigido_e1e4b.blend` | `18406293c5dfbe265bbd1e5e96956987` |

- O e1e5 é cópia byte a byte da candidata auditada (`experimental/kumo_v9_O_cand_corretiva_75.blend`, mesmo md5). Toda a auditoria da seção anterior vale para ele. sha256: `8d53c623a7d034bd15d75bd3f074716dd52834e1f8c078172d37e9f3cafa5660`.
- e1e5 = e1e4b + 6 shape keys `Corr_cabeca_*` a 75%, acionadas por driver pela rotação de head em relação a neck.
- Pesos, geometria, UVs, materiais, rig, cauda e os 15 de `thigh.L`: iguais ao e1e4b.
- O e1e4b não foi alterado nem apagado.

Ressalvas registradas:
- **Mudanças de velocidade.** A correção muda de velocidade em 0° (troca de lado) e em ±50° (o valor para em 1,25). Não são saltos. Se aparecer tranco em animação real, investigar estes dois pontos primeiro.
- **Godot ainda não testado.** A fórmula foi validada no Blender e nos dados glTF, mas não rodou dentro do Godot.
- **Exportador.** `central/exportar_central.py` ainda usa `export_morph=False`. Nada foi mudado nele nesta etapa.

**Regra:** o e1e5 é a referência oficial. Nenhum experimento o altera; toda etapa nova parte de uma cópia dele, e o md5 `9541e8ea5656e540a45e4884a37c1bb0` é conferido antes de cada commit.

Guia de integração: `godot/LEIAME_corretiva_cabeca.md`, `godot/corretiva_cabeca.gd` e `godot/referencia_corretiva_cabeca.json`. Auditoria: `garganta/cand75/`. Imagens: `garganta/cand75_*`.

## Validação da exportação no Godot (cópia do exportador)
Feita no Godot 4.4.1 (download oficial, conferido pelo SHA-512), sobre uma cópia do e1e5, que não mudou (md5 `9541e8ea…`). O exportador central também não mudou.
- `godot/exportar_validacao.py`: cópia do exportador central, com `export_morph=True`.
- glb de teste: `godot/validacao/resultado/kumo_e1e5_com_shape_keys.glb`.
- As 6 shape keys chegam ao Godot.
- Nas 43 animações, com o estabilizador ligado e desligado, os valores no Godot batem com o Blender: erro de até 0,0001, tanto nos valores gravados nas animações quanto no script `corretiva_cabeca.gd`.
- A malha inteira bate em 203 poses: no máximo 0,06 mm.
- **Exige no Godot:** importar a 24 fps e desligar o otimizador de animação. Detalhes em `godot/LEIAME_corretiva_cabeca.md`.
- Imagens: `godot/validacao/resultado/godot_x_blender_{lado,tres_quartos,costas}.jpg`.
- Validação ampliada, aprovada pelo Caio para rodar em cópias:
  - o glb com shape keys é idêntico ao oficial, a não ser pelas shape keys;
  - misturas, trocas suaves, cabeça girada por código e LookAt: 1.024 amostras;
  - o script bate com o Blender (≤ 0,00008), a malha também (≤ 0,035 mm), sem saltos nem oscilações;
  - nas misturas, os valores gravados nas animações erram até 0,07: no jogo, usar o script.
  - Detalhes em `godot/LEIAME_corretiva_cabeca.md`.

## Etapa 6: shape keys no exportador oficial
Aprovada pelo Caio, separada da etapa 5. Relatório completo em `etapa6/RELATORIO.md`.
- `central/exportar_central.py`: a única mudança é `export_morph=False` → `True`. A versão anterior está em `central/historico/exportar_central_antes_etapa6.py`; para voltar, basta copiá-la de volta.
- Exportação nova do e1e5: `etapa6/kumo_v9_O_e1e5.glb`, SHA-256 `75f434b5…`. É idêntica, byte a byte, ao glb validado no Godot.
- Contra a exportação anterior:
  - entram as 6 shape keys e 43 trilhas de valores, iguais ao Blender (erro 0,0000001);
  - malha, UVs, pesos, esqueleto, materiais e os 14.319 canais de ossos ficaram idênticos.
- `kumo_v9.blend` e `kumo_v9_O.blend` não têm shape keys: a exportação deles sai idêntica com os dois exportadores, e igual aos glb atuais da Central.
- O e1e5, os glb da Central e os arquivos oficiais não mudaram.
- Regras obrigatórias para o jogo: `godot/LEIAME_corretiva_cabeca.md` (seção "Regras obrigatórias").

## Passagem pescoço → peito: diagnóstico (nada aplicado)
Relatório completo: `pescoco_peito/RELATORIO.md`. Tudo foi feito em cópias do e1e5, que não mudou.

**Causa principal: os pesos.**
- No e1e5, a troca entre o que gira com o pescoço (neck e head) e o que fica (chest e ombros) acontece numa faixa de 3 a 10 cm, perto do alto do pescoço. No original, a faixa tinha de 6 a 14 cm.
- A etapa 3 tirou o vazamento de `head` que alongava essa faixa, e ela ficou em degraus.
- Os pontos que mais esticam ficam atrás e dos lados, em z 1,09 a 1,13, nos grupos chest, neck e shoulder.R.

**Pivô e malha pesam pouco.**
- Mover o pivô para trás passa o esticamento para a garganta. Subir 3 cm ajuda pouco e mudaria todas as animações.
- A malha só tem triângulos, com arestas de 3,5 cm em média. Isso limita quanto a faixa pode ficar lisa, mas não é a causa.

**Pesos: o melhor teste foi o "hc".**
- **Variantes descartadas:** descer a passagem para as costas piora. Pôr os ombros na troca muda todas as animações.
- **O teste hc:** suaviza só a troca chest ↔ neck dentro do pescoço (124 vértices). A garganta, a cabeça, os braços e os ombros ficam iguais.
- **Pescoço sozinho:** a 16°, as arestas que esticam mais de 30% vão de 38 para 5 (original: 7). A 24° estabilizado, de 68 para 22.
- **Nas animações:** o ganho é pequeno; no trote, a parte que vem do pescoço cai de 550 para 489. O pior ponto do trote está preso ao ombro D, que sobe pelo pescoço com o dobro do peso do E; isso já vinha do original.

**Outro achado:** em gestos com o braço E (O_Duvida, O_Mostrar, KQ_Pousar), a base do pescoço estica de 80 a 108% (original: 25 a 39%). A causa é o `upper_arm.L` que a etapa 2 pôs no alto do ombro E, não o pescoço.

## Etapa 6: passagem pescoço → peito (e1e6, referência até 24/12)
- **Nova referência aprovada:** `kumo_v9_O_corrigido_e1e6.blend`. É o e1e5 com o teste hc: só os pesos de `chest` e `neck` mudam, em 124 vértices.
- **O e1e5 fica guardado** sem mudança.
- Hashes e conferências: `pescoco_peito/incorporacao/REGISTRO_E1E6.md`.
- Relatório completo: `pescoco_peito/incorporacao/RELATORIO.md`.
- A correção do pescoço → peito está encerrada.
- O nome "etapa 6" também foi usado para a mudança do exportador (acima). As duas foram aprovadas.

**Regra:** o e1e10 é a referência oficial. Nenhum experimento o altera; toda etapa nova parte de uma cópia dele, e o md5 `ba29a7ba9d5db93b85820846bfa25f55` é conferido antes de cada commit. O e1e9 (md5 `3a3a5c2a5788f7e0ff32855234b162c0`), o e1e8 (md5 `fe19bb85ae2c7acc3795669e5ae68849`), o e1e7 (md5 `6eb22982257fb59bd491c80fd5915682`), o e1e6 (md5 `9ab48cd424d56030b1ed147b5b597e55`) e o e1e5 (md5 `9541e8ea5656e540a45e4884a37c1bb0`) também continuam conferidos.

## Etapa 7: ombros e braços, diagnóstico (nada alterado)
- Relatório e imagens: `ombros_bracos/diagnostico/RELATORIO.md`.
- **Achado principal:** nas junções braço–corpo das axilas e no alto do ombro D, as etapas 2 e 3b deixaram vizinhos com ossos diferentes, sem passagem entre eles. São 17 arestas que esticam mais de 100% em mais da metade dos quadros; no original, nenhuma.
- Proposta de correção em cópia experimental, aguardando aprovação.

## Etapa 7, item 1: junções A, B, C e D (cópia experimental, não incorporada)
- Relatório, números e imagens: `ombros_bracos/juncoes_AD/RELATORIO.md`.
- Cópia: `experimental/kumo_v9_O_exp_juncoes_ABCD.blend` (sha256 `12bb9f47…2c80`). É o e1e6 com 85 vértices de peso refeitos. O e1e6 não mudou.
- Arestas crônicas: 17 → 2. Quadros com aresta >100%: 39 381 → 14 738. Maior esticamento: 979% → 446%.
- Sem barbatana, sem piorar a torção 3c e com menos cruzamentos nas 43 animações.
- Ponto a conferir: no O_Agachar, a frente do ombro D passa de bico esticado a dobra escura.
- Aguardando avaliação do Caio. Os focos E, F e G não foram mexidos.

### Foco C: a dobra escura no O_Agachar
- Relatório e imagens: `ombros_bracos/juncoes_AD/foco_C/RELATORIO.md`.
- A "boca" na frente da axila direita vem de A e D, não de C. Nenhuma variante só de C a remove.
- A ABCD fica como está. C_r15 e C_r20 só melhoram números, sem mudança visível. Nada incorporado ao e1e6.

### ABCD × C_r20
- Relatório e imagens: `ombros_bracos/juncoes_AD/C_r20/RELATORIO.md`.
- Nova cópia: `experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20.blend` (sha256 `a5fab2c7…940e`). É a ABCD com 29 vértices de C refeitos. A ABCD não mudou.
- Visualmente iguais; C_r20 melhor nos números e sem piorar nenhuma animação. Recomendada como candidata preferida.
- A boca da axila é igual nas duas (vem de A e D) e não foi fechada. Só o close do O_Agachar q15 parece defeito.
- Caio aprovou a C_r20 como candidata experimental preferida, ainda não como referência definitiva.

## Etapa 7, item 2: foco F, `shoulder.R` no pescoço (nada alterado)
- Relatório e imagens: `ombros_bracos/foco_F/RELATORIO.md`.
- 9 variantes, só na base do pescoço direita, partindo da C_r20. Nenhuma melhorou: tirar `shoulder.R` do pescoço aumenta o esticamento na base do pescoço e no alto do ombro.
- O pico do trote que motivou F já caiu com C (alto do ombro D no KQ_Trotar, >100%: 93 → 23).
- Recomendação: manter a C_r20 como está. Torção do tronco em 59 em todas.
- Pendente para depois: a borda dura da boca da axila no O_Agachar q15 e as faces achatadas (21 → 235).

## Etapa 7, item 3: foco G, `upper_arm.L` no alto do ombro esquerdo (cópia experimental, não incorporada)
- Relatório e imagens: `ombros_bracos/foco_G/RELATORIO.md`.
- G25: 25% de `upper_arm.L` passa para `shoulder.L`, só nos vértices 646, 660, 2589 e 2590. Cópia: `experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20_G25.blend` (sha256 `4e21d159…8991`).
- Ganho pequeno e consistente: nenhuma animação piora acima de 100%, e as dobras em volta dos 4 vértices caem de 1 276 para 720. Em 54 quadros dobra mais (lista em `ombros_bracos/foco_G/dobras_a_mais_G25.json`).
- 50% ou mais piora. Repouso e poses da cabeça iguais à C_r20.
- **Caio aprovou a G25 como candidata experimental preferida, no lugar da C_r20.** A C_r20 fica guardada sem alterações. Nada foi incorporado ao e1e6.
- Focos F e G encerrados.

## Fechamento da parte superior
- Relatório, números e imagens: `fechamento_superior/RELATORIO.md`.
- A G25 é bem melhor que o e1e6: crônicas 17 → 2, quadros com aresta >100% de 39 381 para 14 249. Nos números ainda fica atrás do original (12 310), que tinha a barbatana.
- **Correção dos números:** os da linha acima são de antes de zerar a pose entre as ações. Valem crônicas 13 → 0 e aresta >100% de 30 768 para 12 484 (original: 11 557), como em `fechamento_superior/RELATORIO.md`.
- O foco E, nas costas da axila esquerda, foi resolvido pela correção de B no esticamento. Sobram dobras.
- Próxima fase proposta, não iniciada: tornozelos, joelhos e quadril. O pior ponto é a borda do pé direito.

## Auditoria crítica do corpo (só leitura)
- Relatório, números e imagens: `auditoria_corpo/RELATORIO.md`.
- Causa maior: animação (giro extra dos braços e poses KQ). Depois, arquitetura: joelhos fora do centro da perna, sem ossos auxiliares nem corretivas.
- Nada foi alterado nem incorporado. A G25 continua a candidata preferida e o e1e6 a versão oficial.

## Passo 1 depois da auditoria: giro extra dos braços (cópia experimental, em avaliação)
- Relatório, vídeos e imagens: `giro_bracos/RELATORIO.md`. Cópia: `experimental/kumo_v9_O_exp_G25_giro_bracos.blend`.
- Só as chaves de rotação de 8 ossos em 29 ações. Pele dos braços igual ao original em todos os quadros, menos 90 em que um limite de rotação segura até 8,2°.
- Limites, repetição das curvas e poses não foram mexidos. Nada incorporado.
- Validação final, com Godot: `giro_bracos/validacao_final/VALIDACAO_FINAL.md`.
- Decisão do Caio (24/12): **não aprovada** como candidata preferida. Fica preservada como variante experimental; a G25 continua a candidata preferida.

## Avaliação visual dos quatro critérios (só leitura)
- Relatório, imagens e vídeos: `avaliacao_visual/AVALIACAO.md`. G25 × corrigida em gesto, silhueta, distância e transições.
- Nenhuma das duas atende os quatro. A corrigida ganha no corpo todo; a G25 ganha perto da cabeça.
- Nada foi alterado. O Caio escolheu começar por um piloto em O_Acenar (abaixo).

## Piloto de O_Acenar (aprovado em 24/12, entrou no oficial como e1e7)
- Relatório, imagens e vídeos: `piloto_acenar/PILOTO.md`. Cópia: `experimental/kumo_v9_O_exp_G25_giro_acenar.blend`, feita da corrigida.
- Só 12 curvas do braço direito, só em O_Acenar. A palma volta a aparecer e a mão não entra mais na cabeça. Ela fica 7 cm mais baixa.
- Revisado pelo Codex; medidas e textos corrigidos em `piloto_acenar/REVISAO-CODEX.md`. O modelo não mudou.
- O tranco da troca continua. As outras 42 animações não mudaram. O método não foi aplicado a mais nenhuma.

## Pele da G25 no e1e7 (aprovada em 24/12, entrou no oficial como e1e8)
- Registro e md5: `pele_oficial/incorporacao/REGISTRO_E1E8.md`.
- Relatório, vídeo e imagens: `pele_oficial/PELE.md`. Cópia, idêntica ao e1e8: `experimental/kumo_v9_O_exp_e1e7_pele_G25.blend` (md5 `fe19bb85ae2c7acc3795669e5ae68849`).
- Só os pesos de 105 vértices mudam contra o e1e7. Contra a G25, só as 32 curvas do aceno aprovado.
- Arestas esticadas a mais que o dobro: 30 465 → 11 536. Dobras: 29 830 → 16 330. Mãos, cabeça e movimento dos ossos não mudam, também nas trocas; os quadros com mão ou antebraço dentro do corpo são os mesmos. O contorno muda até 0,4%.
- Sobram a quina do ombro direito em O_Agachar e defeitos pequenos na axila direita em O_Duvida, KQ_Levantar e Comemorar.
- O e1e7 fica guardado, sem mudança.

## Estudo de poses do agachar (só leitura, em avaliação)
- Relatório e imagens: `agachar/AGACHAR.md`. Poses leve, média (duas versões) e profunda, contra o `O_Agachar` de hoje.
- A leve e a média A cabem na perna de hoje. A média B e a profunda esperam a correção da perna.
- Nenhum `.blend` mudou. O manual passou para a 1.2: o "peso fora dos pés" do `O_Agachar` era alarme falso.

## Agachar com os pés mais abertos (só leitura, em avaliação)
- Relatório e imagens: `agachar/abertura/ABERTURA.md`. Médio A com os pés 10%, 20% e 30% mais afastados, a pedido do Caio, e uma extra de 45%.
- Só com a postura, a descida vai de 12 para 16 cm. Mais que isso pede a correção do joelho.
- Nenhum `.blend` mudou. O manual passou para a 1.3.

## Agachar fundo e o joelho novo (só simulação, em avaliação)
- Relatório, imagens e vídeo: `agachar/fundo/FUNDO.md`. A pose segue as referências que o Caio enviou, com as mãos sobre os joelhos.
- Joelhos: 46 e 41% do volume com a perna de hoje, 82 e 83% com o joelho simulado. Atrás do joelho, a pele ainda entra 62 mm na régua do manual, e o corte é 40.
- Nenhum `.blend` mudou. O joelho novo não existe no modelo: falta o Caio autorizar a cópia.

## Pendente
- Garganta: B escolhida, só na cópia experimental. Não aprovada.
- Jogo (`projetos/jogo`): quando a integração for aprovada, importar o Kumo a 24 fps e com o otimizador de animação desligado. O projeto do jogo não foi alterado.
- Central: os glb atuais continuam sem shape keys. Para levar o e1e5 à Central, é preciso decidir à parte.
- Se aparecer tranco em animação real: conferir os pontos de 0° e 50° da corretiva da cabeça.
- Depois, separadamente e em cópias experimentais: acompanhar O_Agachar (+5% no pescoço com o e1e6).
- Joelhos, tornozelos e quadril não começaram.
- O e1e5 não inclui a garganta B: juntar as duas só depois de aprovar cada uma.
- 15 vértices de `thigh.L` na base da cauda: sem resposta, não mexidos.
- A Central continua com o V9-O original.

## Joelho novo, passo 1 (cópia experimental, aceita como base em 26/12)
- Relatório, imagens e vídeos: `joelho/JOELHO.md`. Cópia: `experimental/kumo_v9_O_exp_e1e8_joelho_1_osso.blend`, md5 `6b20a2539733378d22e1c8d7c16762d2`.
- Um osso extra em cada joelho, pesos de 276 vértices e 4 formas que mantêm o Kumo em pé igual ao oficial.
- No agachar fundo, os joelhos vão de 46 e 41% para 59 e 54%. Melhoram também as ações de andar, correr e pular; nas KQ o resultado é misto.
- O oficial continua sendo o e1e8. Incorporar não está autorizado.

## Joelho novo, passo 2: o peito do pé (cópia experimental, aceita como base em 26/12)
- Relatório, imagens e vídeos: `joelho/passo2/PEITO_DO_PE.md`. Cópia: `experimental/kumo_v9_O_exp_e1e8_joelho_2_pe.blend`, md5 `0dded8bd6f58fdaf569669d8e955131d`.
- O peito do pé segue o pé, e não mais a canela: pesos de 167 vértices. O vinco sumiu, e a pele estica menos da metade do passo 1 fora das KQ.
- O volume dos joelhos no agachar ereto não mudou (47 e 44%). Nas KQ, o tornozelo afina mais.
- O oficial continua sendo o e1e8. Incorporar não está autorizado.

## Joelho novo, passo 3: joelho redondo e pose nova (aprovado em 26/12, entrou no oficial como e1e9)
- Relatório, imagens e vídeos: `joelho/passo3/JOELHO_REDONDO.md`. Cópia: `experimental/kumo_v9_O_exp_e1e8_joelho_3_redondo.blend`, md5 `3a3a5c2a5788f7e0ff32855234b162c0`.
- 6 formas novas, movidas pela dobra do joelho. No agachar, com a pose nova, os joelhos vão de 47 e 44% para 83 e 72%.
- A canela esquerda tombava 44° por causa da pose; com o quadril centrado, são 20°. As mãos encostam nos joelhos.
- Ainda não passa a virilha direita: 62 mm, com corte de 40. As KQ quase não mudam.
- **Entrou no oficial:** `kumo_v9_O_corrigido_e1e9.blend`, idêntico à cópia. Registro: `joelho/incorporacao/REGISTRO_E1E9.md`. A pose Agachado não virou animação do modelo.

## Virilha direita no agachar (aprovada em 27/12, entrou no oficial como e1e10)
- Relatório e imagens: `virilha/VIRILHA.md`. Cópia: `experimental/kumo_v9_O_exp_e1e9_virilha.blend`, md5 `ba29a7ba9d5db93b85820846bfa25f55`.
- Uma forma nova deixa a dobra mais rasa: a pele que entra vai de 62 para 30 mm (corte 40). Só liga com a coxa acima de 83°, e nenhuma das 43 animações muda.
- **Entrou no oficial:** `kumo_v9_O_corrigido_e1e10.blend`, idêntico à cópia. Registro: `virilha/incorporacao/REGISTRO_E1E10.md`.

## Agachar animado (aprovado em 28/12, entrou no oficial como e1e11)

- **Cópia:** `experimental/kumo_v9_O_exp_e1e10_agachar.blend`, md5 `227e64d64007f1b7341c12524e50d42b`. É o e1e10 com uma ação a mais, `O_Agachar_2`.
- **Relatório e vídeo:** `agachar/animar/ANIMACAO.md`.
- **Entrou no oficial:** `kumo_v9_O_corrigido_e1e11.blend`, idêntico à cópia. Registro: `agachar/animar/incorporacao/REGISTRO_E1E11.md`.

## Poses do Comemorar (só leitura, em avaliação)
- Relatório e imagens: `comemorar/POSES.md`. Seis poses, com um punho no alto em vez dos dois braços iguais.
- Nenhum `.blend` mudou.

## Comemorar animado (em avaliação)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e11_comemorar.blend`, md5 `eb5b0c900e130f83f46c57c46c667423`. É o e1e11 com uma ação a mais, `Comemorar_2`.
- **Relatório e vídeos:** `comemorar/ANIMACAO.md`.

## Mão de cinco dedos, montagem visual (em avaliação)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e11_mao_montagem.blend`, md5 `69d24d30022dfdf66e0b09e1ca4a8903`. É o e1e11 com quatro objetos soltos a mais.
- **Relatório e imagens:** `mao_montagem/MONTAGEM.md`. O teste de 28/12, em `mao_espelho/`, foi descartado.

## Mão de cinco dedos, costurada e com ossos (descartada)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e11_mao_integrada.blend`, md5 `67dd8ee759986191fab5ce99bd5ef69b`.
- **Relatório, imagens e vídeo:** `mao_integrada/MAO.md`.

## Mão de 3 dedos e polegar, igual dos dois lados (aprovada em 29/12, entrou no oficial como e1e12)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e11_mao_tres.blend`, md5 `619965a9c82818570d38747944a8ba40`.
- **Relatório, imagens e vídeo:** `mao_tres/MAO.md`.

## Braço esquerdo com o gesto do direito, em Comemorar e Cair (aprovado em 29/12, entrou no oficial como e1e12)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e11_mao_tres_braco.blend`, md5 `ce9a97271215d00563063fc59b770e76`.
- **Relatório, imagem e vídeo:** `braco_espelho/BRACO.md`.
- **Entrou no oficial:** `kumo_v9_O_corrigido_e1e12.blend`, idêntico à cópia. Registro: `braco_espelho/incorporacao/REGISTRO_E1E12.md`.

## Cor da emenda na mão esquerda (aprovada em 30/12, entrou no oficial como e1e13)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e12_cor_mao.blend`, md5 `2576ec09f8ea9a7f8c27df78012a42f7`. É o e1e12 com pintura própria na mão esquerda.
- **Relatório e imagem:** `cor_emenda/COR.md`.

## Olhos que se movem (aprovados em 30/12, entraram no oficial como e1e14)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e13_olhos_giro.blend`, md5 `4fff63289ba697e9efccb171072ebba9`.
- **Relatório, imagem e vídeo:** `olhos_giro/OLHOS.md`.
- **Segunda versão, depois da crítica do Codex:** `experimental/kumo_v9_O_exp_e1e13_olhos_giro_2.blend`, md5 `5c1208c54dfe2f7e180f1fe8d1bbd63b`, e a da córnea, `experimental/kumo_v9_O_exp_e1e13_olhos_giro_2_cornea.blend`, md5 `27200da2a798797b1d0f9636f30660a9`. Relatório: `olhos_giro/v2/OLHOS_2.md`.

## A cabeça acompanha os olhos (teste, em avaliação)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e14_olhar_cabeca.blend`, md5 `b2bd1d89a0e4f12e61df75eb3f4e1fb4`.
- **Relatório e vídeo:** `olhar_vivo/CABECA.md`.

## Cauda sem saltos (aprovada em 31/12, entrou no oficial como e1e15)
- **Cópias:** `experimental/kumo_v9_O_exp_e1e14_cauda_sem_salto.blend` (três animações), md5 `3e8e5e13a3aaed20ac4f9a54adf0ee7e`, e `experimental/kumo_v9_O_exp_e1e14_cauda_5.blend` (cinco), md5 `0d7dd5117c98a1a1c3565a873ab77d3c`.
- **Relatório e vídeo:** `cauda_salto/CAUDA_SALTO.md`.

## Língua (aprovada em 01/01, entrou no oficial como e1e16)
- **Cópia:** `experimental/kumo_v9_O_exp_e1e15_lingua.blend`, md5 `204a2a11f01582d9503b059a08f03f85`.
- **Relatório e vídeo:** `lingua/LINGUA.md`.
