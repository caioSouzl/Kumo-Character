# Auditoria de deformação do Kumo V9-O

Data: 17/12. Arquivo auditado: `V9-O/kumo_v9_O.blend`, aberto só para leitura. Nada foi alterado: o md5 do arquivo é o mesmo antes e depois.

Para refazer a auditoria:

```
blender -b V9-O/kumo_v9_O.blend --python src/auditoria_deformacao.py -- <pasta>
```

Os números estão em `auditoria.json`. As imagens:

- `teste_*.png`: cada teste dobrado a 0°, 45°, 90° e 120°.
- `pesos_por_osso.png`: Weight Paint convencional, em que azul é peso 0 e vermelho é peso 1.
- `mapa_combinado.png`: uma cor por osso, misturada onde os pesos se misturam. A cauda sai cinza nesse mapa porque 26 cores misturadas viram cinza, e não porque falte peso.

Antes de cada teste, a pose foi zerada e as constraints (IK, estabilizador da cabeça, limites) foram desligadas, para medir só os pesos.

## Resumo por gravidade

| # | Problema | Gravidade | Evidência |
|---|---|---|---|
| 1 | O ombro rasga ao levantar o braço acima de 90° | **Crítico** | `teste_ombro.R.png`: a 90° e a 120° aparecem pontas saindo do tronco, com 228 pares de faces se cruzando |
| 2 | Os corretivos estão desligados: os 10 ossos `corr_*` e os 2 `metacarpo` deformam, mas não têm nenhum vértice | **Crítico** | `auditoria.json` → `ossos_deform_sem_vertice` |
| 3 | O pescoço praticamente não existe nos pesos | **Crítico** | `pesos_por_osso.png` (neck, head) e `teste_pescoco.png` |
| 4 | Joelho e tornozelo têm uma transição larga demais, e a perna dobra como uma mangueira | Alto | `teste_joelho.*`, `teste_agachar.png` |
| 5 | Há vazamentos: ossos movem regiões que não são deles | Alto | `teste_tronco_torcao.png`, `teste_quadril.L.png` |
| 6 | Os lados esquerdo e direito não são espelhados, nem nos eixos de dobra nem nos comprimentos | Alto | `auditoria.json` → `espelho_LR` |
| 7 | A malha é 85% triângulos e tem pouca geometria nas juntas | Médio | `auditoria.json` → `topologia` |
| 8 | Joelho, cotovelo e quadril perdem volume, como é normal no skinning linear | Médio | `encolhe_junta` nos testes |
| ✔ | A cauda tem degradê contínuo e curva progressiva, sem torção | Bom | `teste_cauda.png`, `pesos_por_osso.png` (cauda_indice) |
| ✔ | A soma dos pesos é 1,0 em todos os vértices; só 1 vértice passa de 4 ossos | Bom | `auditoria.json` → `pesos` |

## 1. Esqueleto

- **Ombro mal posicionado.**
  - O pivô do braço fica longe do centro da articulação: 0,77 do raio no lado esquerdo e 0,48 no direito. Nas outras juntas esse valor fica entre 0,1 e 0,3.
  - Com o pivô perto da pele, levantar o braço arrasta a malha do tronco junto.
- **Lados diferentes.** O braço direito aponta 33° fora do espelho do esquerdo e é 28 mm mais longo.
  - Comprimentos (esquerdo / direito):

    | Osso | Esquerdo | Direito |
    |---|---|---|
    | `upper_arm` | 188 mm | 216 mm |
    | `shoulder` | 152 mm | 175 mm |
    | `thigh` | 202 mm | 216 mm |

  - Eixos de dobra fora do espelho: cotovelo 47°, mão 59°, pé 55°.
  - Por isso o mesmo ângulo dobra cada lado de um jeito. "Copiar para o outro lado" na Central e o retarget de animações erram.
  - Parte disso vem da própria malha do Rodin, que é assimétrica.
- **Pernas curtas.** A canela tem 13 cm e a coxa 20 cm, e o joelho fica a 22 cm do chão. O "joelho" fica quase dentro do pé.
- **Hierarquia sem erro.** hips → spine → chest → neck → head; ombros no chest; coxas e `tail_01` no hips.
- **Ossos de deformação sem nenhum vértice:**
  - `olho.L/R` e todos os `lingua_*`. O V9-O não tem malha de língua.
  - `labio_costura`.
  - Os 2 `metacarpo`.
  - Os 10 corretivos: `corr_trapezio`, `corr_nuca`, `corr_garganta`, `corr_lombar` e `corr_borda`.

  Esses ossos mexem, mas não deformam nada.

## 2. Pesos

**Transição nas juntas.** A tabela mostra a largura da faixa em que dois ossos dividem o vértice (entre 10% e 90%), comparada ao raio da junta.

| Junta | Faixa | Raio | Faixa ÷ raio | Leitura |
|---|---|---|---|---|
| Joelho | 176–186 mm | 81–89 mm | 2,1–2,2 | Larga demais: é maior que a própria canela (131 mm) |
| Tornozelo | 291–366 mm | 111–138 mm | 2,1–3,3 | Larga demais |
| Cotovelo | 169–186 mm | 68–69 mm | 2,5–2,7 | Larga demais |
| Quadril | 158–224 mm | 91 mm | 1,7–2,5 | Larga, e o lado direito está deslocado 4 cm |
| Ombro | 159–222 mm | 104–162 mm | 1,4–1,5 | Centro deslocado 3–4 cm da junta |
| Pescoço | 58 mm | 162 mm | **0,36** | Estreita demais: a dobra fica dura |
| Base da cauda | 0 | 89 mm | — | `tail_01` não domina nenhum vértice; a cauda começa no `tail_02` |

**Rigidez.** Percentual de vértices de cada região presos a um osso só:

| Região | Um osso só |
|---|---|
| Cabeça | 76% |
| Pés | 86% |
| Pálpebras | 100% |
| Braços, pernas e cauda | 0% |

**Vazamentos** (ossos que puxam vértices de outra região):

| Osso | O que ele puxa | Efeito no teste |
|---|---|---|
| `spine` | 39 vértices da perna direita, da cauda e dos ombros, a até 34 cm de distância | Torcer o tronco move a perna direita 8 cm e a cauda 7 cm |
| `thigh.L` | 15 vértices da base da cauda | Levantar a perna esquerda puxa a cauda 10 cm |
| `head` | 103 vértices do tronco e dos ombros | Inclinar o pescoço move o ombro direito 5 cm e o tronco 6 cm |
| `hips` | 38 vértices da perna direita e da cauda | — |

## 3. Topologia

- 9.287 faces, das quais 7.878 são triângulos (85%) e 1.409 são quads. A aresta média tem 4 cm.
- Joelho direito: 45 vértices (2,8 por cm). Cotovelo direito: 44 vértices (3,2 por cm). Os lados esquerdos têm o dobro.
- Triângulos espalhados dobram em facetas, sem formar um vinco limpo. Isso é herança da malha do Rodin.

## 4. Testes de deformação

Cada teste dobra um osso por vez. Os valores medidos:

- **Junta**: quanto a malha encolhe perto da junta. 1,0 significa que não encolheu; abaixo de 0,6 a junta afunda.
- **Cruzamentos novos**: pares de faces que passam a se atravessar.

| Teste | 45° | 90° | 120° | Observação |
|---|---|---|---|---|
| Joelho esquerdo | 0,94 | 0,78 / 27 cruzamentos | 0,63 / 77 cruzamentos | O pé atravessa a canela |
| Joelho direito | 0,94 | 0,78 / 57 cruzamentos | 0,65 / 125 cruzamentos | — |
| Levantar perna esquerda | 0,93 | 0,73 | 0,54 / 192 cruzamentos | Puxa a cauda 10 cm e o tronco 6 cm |
| Levantar perna direita | 0,93 | 0,75 | 0,58 / 112 cruzamentos | Puxa o tronco 6 cm |
| Agachar | 0,96 | 0,85 / 91 cruzamentos | 0,74 / 269 cruzamentos | Coxas e barriga viram uma massa só |
| Cotovelo esquerdo | 0,93 | 0,72 | 0,53 / 55 cruzamentos | O antebraço entra na barriga: braço curto encostado no corpo |
| Cotovelo direito | 0,93 | 0,75 | 0,59 | — |
| Ombro esquerdo | 0,94 | 0,77 | 0,62 / 46 cruzamentos | — |
| Ombro direito | 0,95 | 0,83 / 8 cruzamentos | 0,74 / **228 cruzamentos** | **Rasga o tronco em pontas** |
| Torção do tronco | — | — | 34 cruzamentos | Move a perna direita 8 cm |
| Tronco para a frente | — | — | 15 cruzamentos | Move as duas pernas e a cauda |
| Pescoço | 0,99 | 0,97 | 0,93 | Dobra dura; a cabeça puxa o peito e os ombros |
| Cauda | 0,97 | 0,95 | 0,93 | Curva limpa. Os cruzamentos a 90° e a 120° vêm da espiral fechando sobre si mesma |

## 5. Plano de correção recomendado (não executado)

A ordem segue o que mais aparece nas animações. Cada passo será feito numa cópia, conferido com esta mesma auditoria e mostrado em vídeo antes de seguir.

1. **Ombros:**
   - Mover a cabeça do `upper_arm` para o centro da junta.
   - Alargar e centralizar a faixa do ombro.
   - Dar pesos ao `corr_trapezio`.
2. **Pescoço:**
   - Alargar a faixa entre `neck` e `head` para pelo menos 0,8 do raio.
   - Tirar o peso de `head` do tronco e dos ombros.
3. **Joelho, tornozelo e cotovelo:**
   - Estreitar as faixas para 0,6 a 1,0 do raio, centradas na junta.
   - Avaliar um osso de dedos do pé, para o pé não ser um bloco.
4. **Vazamentos:** tirar o `spine` da perna e da cauda, o `hips` da perna direita e o `thigh.L` da base da cauda.
   - **Este último toca vértices da cauda. Preciso da sua aprovação antes, porque a regra é não mexer na cauda.**
5. **Espelhamento:** alinhar o roll dos eixos de dobra entre os lados esquerdo e direito, sem mudar a malha.
6. **Corretivos:** dar pesos aos 10 ossos `corr_*`, ou tirar a deformação deles.
7. **Topologia:** refazer a malha em quads só nas juntas, e só se os passos 1 a 6 não bastarem. Isso muda a malha e precisa da sua aprovação, porque a aparência parado não pode mudar.

A cauda continua aprovada, e o plano não muda os pesos dela, com a única exceção do passo 4.
