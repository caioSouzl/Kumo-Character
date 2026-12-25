# Diagnóstico das pernas do Kumo (base: G25)

22/12. Só leitura. Nenhum arquivo de modelo, peso, osso, pivô, animação ou malha mudou. As correções mostradas são simulações na memória.
A G25 continua candidata experimental; a referência oficial é o e1e6.

## Conclusão
1. **Joelhos: o defeito principal é da animação.** Em 8 das 12 ações `KQ_*`, o joelho dobra para trás (imagem 1).
2. **Pés: o defeito principal é de peso.** O peito do pé segue a canela, e não o pé; por isso ele afunda (imagens 2 e 3). O direito é o pior. No esquerdo, boa parte também vem das KQ.
3. **Pivôs: não mexer.**
4. **Pesos dos joelhos: não mexer.** A minha recomendação antiga, de estreitar a faixa do joelho, estava errada: piora.
5. **Quadril: quase não mexer.** Os 15 vértices de `thigh.L` ficam como estão.
6. **As correções da parte superior não criaram nada disto.** As pernas são iguais no original, no e1e6 e na G25.

## Correção de medidas que eu já tinha entregue
Meu medidor não zerava a pose entre uma ação e outra. Um osso sem chaves herdava o giro da ação anterior. **O defeito era da medição, não do modelo**; as fotos já zeravam a pose e estavam certas.
- **Pé direito:** a borda tem 9 888 arestas >100%, e não 24 421. É 1,5 vez a axila direita, e não 3 vezes.
- **Lingua_Lancar** não tem problema nas pernas. Aparecia na lista por engano.
- **Parte superior:** os números caem, mas a ordem é a mesma e a G25 continua a melhor. Tabela corrigida em `../../fechamento_superior/RELATORIO.md`.

O mesmo efeito aparece no Blender ao trocar de ação à mão sem zerar a pose (Pose → Clear Transform).

## Causa por junta
Arestas somadas nos 1 546 quadros. "Peso" e "animação" mostram quanto sobra ao corrigir só aquela causa.

| Região | >100% hoje | Só peso do pé | Só animação KQ | As duas | Causa principal |
|---|---|---|---|---|---|
| Tornozelo e pé D | **9 888** | 3 933 | 7 293 | **2 606** | Peso |
| Tornozelo e pé E | **6 150** | 1 618 | 2 419 | **1 683** | Peso e animação |
| Joelho D | 41 | 474 | 8 | 4 | Animação |
| Joelho E | 529 | 1 401 | 16 | 0 | Animação |
| Quadril D | 0 | 0 | 0 | 0 | Nenhuma ação necessária |
| Quadril E | 112 | 112 | 292 | 292 | Transição natural |

**Corrigir o pé antes das KQ piora os joelhos** (41 → 474 e 529 → 1 401). Por isso proponho as KQ primeiro, mesmo que a ordem combinada comece pelo tornozelo.

### Animação
- **Joelho para trás**, em quadros (E / D): KQ_No_Ar 61 / 61 de 61; KQ_Sentado 41 / 0 de 41; KQ_Sentar 23 / 5 de 32; KQ_Levantar 17 / 3 de 26; KQ_Pousar 16 / 17 de 31; KQ_Trotar 9 / 12 de 22; KQ_Andar 7 / 8 de 32; KQ_Dancar 4 / 0 de 25. Nas outras 35 ações: zero.
- **Causa:** essas ações têm chaves de giro na coxa e na canela. Elas fazem o IK (que leva o pé ao alvo) começar com o joelho dobrado para o lado errado. Sem elas, o joelho dobra para a frente em todos os quadros.
- O defeito vem do V9-O original e está nos glb exportados: **chega ao jogo**.
- **Outros problemas das KQ**, que essa correção não resolve:
  - pé longe do alvo: KQ_Trotar até 109 mm, KQ_Levantar 78, KQ_Andar 65, KQ_Dancar 64, KQ_Sentado 59;
  - pé abaixo do chão: KQ_Trotar 94 mm, KQ_Andar 79, KQ_Pousar 60, KQ_Dancar 58, KQ_Levantar 53;
  - pé muito inclinado: KQ_Trotar até 90° e KQ_Andar até 78°.
- **Fora das KQ:** Correr entra 44 mm no chão, Caminhar 36 e Pular 14. O_Correr e Pular passam do alcance da perna em poucos quadros.

### Giros acima de 130°
| Junta | Hoje | Sem as chaves das KQ | Leitura |
|---|---|---|---|
| Joelho E | 167°, 10 quadros | 137°, 3 quadros | Os 3 são o pouso fundo de KQ_Pousar (q4): intencional |
| Joelho D | 145°, 7 quadros | 117°, nenhum | Era defeito |
| Tornozelo E | 155°, 6 quadros | 88°, nenhum | Era defeito |
| Tornozelo D | 137°, 5 quadros | 104°, nenhum | Era defeito |

O_Agachar dobra os joelhos de 105° a 120° e está certo.

### Pesos
- A divisão entre canela e pé segue só a altura. No peito do pé, a canela tem cerca de 44% (D) e 38% (E). A sola acompanha o pé e o topo fica para trás.
- O topo do pé sai do lugar até 50 mm (D) e 31 mm (E). Com o pé inteiro seguindo o osso do pé: 9 a 12 mm.
- Também acontece fora das KQ: O_Agachar, Pular, Comemorar, Correr, Caminhar, O_Correr e O_Andar.
- **Joelhos:** estreitar a faixa multiplica as arestas >100% e triplica as dobras.

### Pivôs
- **Joelho:** está 8 cm (D) e 4 cm (E) à frente do centro da perna. No meio, perderia menos volume, mas esticaria mais e mudaria todas as animações.
- **Tornozelo D:** 5 cm à frente do eixo da canela. Mover ajuda num sentido e atrapalha no outro.

### Geometria
Poucas voltas de malha (arestas de 3 a 4 cm) e canela curta (13 cm) para um pé de 40 cm. Dobras fundas sempre terão algum vinco. Não proponho mudar a malha.

### Quadril e cauda
- **Vazamentos:** `spine` e `hips` puxam alguns vértices das coxas. Simulei as duas limpezas, com os 15 travados:
  - `spine` → `hips`: ganho pequeno (quadril D >30%: 2 765 → 2 219; virilha >100%: 1 428 → 1 374);
  - `hips` → coxa: **piora a virilha** (1 428 → 2 351). Não usar.
- **Efeito de corrigir as KQ (imagem 6):** com a perna para a frente, 12 dos 15 vértices travados também se movem, **sem mudar de peso**, porque seguem a coxa.
  - Neles, as arestas >100% caem de 389 para 178.
  - Melhora em KQ_No_Ar e KQ_Trotar. **Piora ao sentar e levantar:** a lateral da cauda estica e aparece um beliscão na virilha esquerda.

## Quadros críticos
Arestas >100% na ação toda; o quadro é o pior, contado do primeiro da ação (q0). As 43 ações estão em `medidas.json`; 26 não têm nenhuma aresta >100% nas pernas.

| Ação | Pé D | Pé E | Joelhos e quadril |
|---|---|---|---|
| KQ_No_Ar | 3 157 (q23) | 812 (q0) | Joelho E 122, quadril E 57 (q0) |
| KQ_Sentado | 1 107 (q0) | 1 845 (q0) | Joelho E 164 (q0) |
| KQ_Trotar | 1 017 (q3) | 277 (q12) | Joelho D 19 (q1), E 30 (q12) |
| KQ_Andar | 812 (q8) | 160 (q24) | Joelho D 13 (q6), E 19 (q24) |
| KQ_Pousar | 658 (q4) | 592 (q4) | Joelho E 65 (q2) |
| KQ_Sentar | 517 (q23) | 812 (q21) | Joelho E 77 (q21) |
| O_Agachar | 493 (q12) | 317 (q14) | Quadril E 45 (q13) |
| KQ_Levantar | 449 (q0) | 575 (q0) | Joelho E 52 (q0) |
| Pular | 349 (q18) | 165 (q16) | |
| Comemorar | 248 (q15) | 113 (q6) | |
| Correr | 228 (q1) | 82 (q10) | Quadril E 5 (q0) |
| Caminhar | 194 (q1) | 71 (q14) | |
| O_Correr | 177 (q1) | 68 (q9) | |
| O_Andar | 173 (q5) | 69 (q18) | |
| KQ_Dancar | 141 (q12) | 1 (q24) | |
| Cair | 134 (q16) | 191 (q0) | |
| Parado | 34 (q29) | | |

## Onde mexer e onde preservar
| Mexer | Preservar |
|---|---|
| Chaves de coxa e canela nas 8 ações KQ com defeito | Pivôs de quadril, joelho e tornozelo |
| Peso do peito do pé D, depois E | Pesos dos joelhos |
| | Malha, cauda e os 15 vértices de `thigh.L` |
| | As ações sem defeito |

## Plano por etapas (nada começa sem autorização)
Cada etapa sai em uma cópia nova, e só avança com aprovação visual. Em todas: repouso igual, parte superior igual, cauda e 15 vértices com os mesmos pesos, no máximo 4 ossos por vértice.

**Etapa 1. Joelhos das KQ (só animação).** Tirar as chaves de coxa e canela das 8 ações com defeito.
- Aprovar se: nenhum quadro com joelho para trás; pés e tronco no mesmo lugar (até 0,1 mm); as outras 35 ações idênticas; pesos idênticos.
- Risco: a cauda e a virilha esquerda ao sentar e levantar. Se incomodar, essas ações podem ficar de fora ou ganhar uma pose mais aberta.

**Etapa 2. Peso do pé direito.** O peito do pé e os dedos passam a seguir o pé.
- Aprovar se: arestas >100% de cerca de 7 300 para até 2 700; topo do pé fora do lugar no máximo 12 mm; joelho D sem novas arestas >100%.
- Risco: as dobras do joelho D sobem na simulação (1 838 → 2 682). Conferir por foto.

**Etapa 3. Peso do pé esquerdo.** Mesma receita.
- Aprovar se: de cerca de 2 400 para até 1 700, e joelho E sem novas arestas >100%.
- Risco: dobras do joelho E (3 924 → 4 273).

**Etapa 4. Reavaliar joelhos e quadril.** Só leitura. A limpeza `spine` → `hips` só entra se a melhora aparecer nas fotos.

**Etapa 5. Animação dos pés (opcional).** Pé no chão, inclinação e alcance em KQ_Trotar, KQ_Andar, KQ_Pousar, KQ_Dancar, KQ_Levantar, Correr e Caminhar. Uma ação por vez.

**Prioridade:** etapas 1 e 2 resolvem o que mais aparece; a 3 completa o par; a 4 e a 5 só se fizerem diferença visível.

## Limites deste diagnóstico
- Os pesos simulados servem para achar a causa. A versão final precisa ser ajustada e conferida.
- Não testei no Godot.
- Os cruzamentos abaixo de z 0,62 (dobra larga) caem de 20 889 para 9 463 com a etapa 1. Os pesos do pé quase não os mudam.

## Imagens e scripts
`1_joelho_invertido_KQ.jpg`, `2_pe_direito.jpg`, `3_pe_esquerdo.jpg`, `4_joelhos.jpg`, `5_quadril_cauda.jpg`, `6_cauda_apos_joelho_KQ.jpg`.
Scripts em `src/pernas/`: `matrizes_limpas.py` (substitui `juntas_ombro/matrizes.py`), `simular.py`, `pivos.py`, `quadril_cauda.py`, `cruzamentos_pernas.py`, `alcance_ik.py`, `tabela_animacoes.py`, `fotos_pernas.py`, `compor_pernas.py`.
