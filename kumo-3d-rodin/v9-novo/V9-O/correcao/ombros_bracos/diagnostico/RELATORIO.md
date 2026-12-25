# Etapa 7: ombros e braços, diagnóstico (nada alterado)

**Só leitura.** O e1e6 continua sendo a referência. Nenhum peso foi mudado.

**Como foi medido:**
- As 43 animações, quadro a quadro (1546 quadros), no e1e6 e no V9-O original.
- As poses são as mesmas nos dois arquivos: a etapa 1 reajustou as ações sem mudar as poses.
- A medida é o esticamento das arestas de cada região, em relação ao repouso.
- Arestas com menos de 5 mm ficam fora: nelas, a porcentagem exagera.

## O achado principal: costuras novas onde braço e corpo se unem

**Crônico** aqui quer dizer uma aresta que estica mais de 100% em mais da metade dos quadros, inclusive parado.
- **No V9-O original:** nenhuma.
- **No e1e6:** 17 arestas, em quatro pontos.

| Foco | Onde | Arestas | Quadros com mais de 100% (original → e1e6) | Pior esticamento (original → e1e6) |
|---|---|---|---|---|
| **A** | Axila D, por trás, na junção braço–corpo (z 0,91) | 12 | 0% → 89% | 131% → 801% |
| **B** | Axila E, pela frente (z 0,91 a 0,93) | 3 | 2 a 7% → 53 a 96% | 152% → 979% |
| **C** | Alto do ombro D (z 1,01) | 2 | 0% → 93% | 11% → 500% |
| **D** | Frente da axila D (z 0,96) | 1 | 0% → 54% | 23% → 266% |

**A causa é a mesma nos quatro:** vértices vizinhos seguem ossos diferentes, sem uma passagem entre eles. Assim, a aresta entre os dois estica sempre que o braço sai do repouso.

**A, axila D atrás (etapas 3b e 3c):**
- A 3b tirou do lado do corpo o peso do braço que causava a "barbatana". Isso estava certo.
- Na fileira em que braço e corpo se unem, porém, o corpo ficou com `chest` 0,46 a 0,69, e o vizinho do braço ficou com `upper_arm.R` 0,98 a 0,99.
- **Exemplo:** o vértice 2283 era `upper_arm.R` 0,95 e agora é `chest` 0,63. Seu vizinho, o 2287, é `upper_arm.R` 0,99.

**B, axila E na frente (etapa 2):**
- A etapa 2 pôs `upper_arm.L` (0,17 a 0,66) em alguns vértices do ombro E que eram `shoulder.L` mais `chest`.
- O vizinho não recebeu esse peso: o vértice 591 tem `upper_arm.L` 0,56, ao lado do 592, que tem 0,17.

**C, alto do ombro D (etapa 2):**
- Os vértices 972 e 975 passaram de `shoulder.R` 0,98 para 0,57 a 0,59, com `upper_arm.R` 0,41.
- O vizinho, o 974, ficou com `shoulder.R` 0,99.

**Nas imagens** (`2_axila_D_atras.jpg` e `3_axila_E_frente.jpg`):
- **No original:** o esticamento é largo, uma mancha vermelha grande (a "barbatana").
- **No e1e6:** é estreito e concentrado na junção.
  - Parado: aparece um beliscão pequeno.
  - O_Agachar e Pular: um vinco fundo e escuro atrás da axila D, e pontas na frente da axila E.

**O e1e6 não está pior em tudo.** No braço E, por exemplo, as arestas com mais de 100% caem de 5064 para 4916. O que piorou foi a junção: o esticamento ficou concentrado numa linha só.

## Outros focos

| Foco | O que é | Efeito |
|---|---|---|
| **E** | Costas da axila E (z 0,95) | Ocasional: até 405% em 27% dos quadros (original: 79%) |
| **F** | `shoulder.R` no pescoço | 78 vértices do pescoço e da base com `shoulder.R` (até 0,89). Do lado E, `shoulder.L` está em 28. É o pico do trote: 66 arestas no ombro D, quadro 0 |
| **G** | `upper_arm.L` no alto do ombro E (vértices 2589, 2590, 646 e 660; 0,20 a 0,49) | Estica a base do pescoço em O_Duvida, O_Mostrar e KQ_Pousar (já medido na etapa do pescoço) |
| Axila a 150° | Amassado com o braço erguido | Igual no original e no e1e6 |

**Animações com mais esticamento por região** (pico de arestas com mais de 30% num quadro):

| Região | Animações |
|---|---|
| Ombro D | KQ_Trotar e Lingua_Lancar (66), KQ_Pousar (45), KQ_Levantar (43) |
| Ombro E | KQ_Pousar (53), KQ_Mexer (43), O_Apontar (42), Pular (42) |
| Braço D | O_Agachar (34), O_Acenar e O_Apontar (32) |
| Braço E | Comemorar (43), Cair (42), O_Mostrar (32) |

## Proposta de correção (em cópias experimentais do e1e6, para sua aprovação)

**1. Passagem nas junções A, B, C e D (prioridade):**
- Mesmo método do hc: um campo suave entre os dois ossos, só na faixa de 3 a 4 cm em volta de cada junção.
- Na axila D, manter o que a 3b corrigiu: o fundo da axila continua seguindo o corpo, para a barbatana não voltar.
- **Não mudam:** a cabeça, o pescoço do e1e6, a garganta, a cauda, `thigh.L`, os cotovelos e as mãos.
- **Testes, contra o e1e6 e contra o original:**
  - quadros crônicos;
  - barbatana;
  - cruzamentos (a torção da 3c);
  - as 43 animações;
  - fotos dos mesmos quadros.

**2. F e G, depois e separado:**
- Reduzir `shoulder.R` no pescoço, usando o lado E como referência.
- Tirar ou suavizar o `upper_arm.L` do alto do ombro E.
- Esses dois mexem no pescoço, por isso vêm separados do item 1.

**3. Axila a 150°:** é igual ao original; só mexer se aparecer como defeito visível numa animação real.

## Arquivos

| Arquivo | O que tem |
|---|---|
| `1_focos.jpg` | Os focos marcados no repouso |
| `2_axila_D_atras.jpg` | Axila D por trás, original × e1e6, em 6 quadros, com mapa |
| `3_axila_E_frente.jpg` | Axila E pela frente, mesmos quadros |
| `4_costas.jpg` | Costas, mesmos quadros |
| `focos_cronicos.json` | Cada foco, com vértices e pesos (original × e1e6) |
| `focos_vertices.json` | Vértices usados nas marcas |
| `original_x_e1e6.json` | Totais por região e por animação |
| `regioes_por_animacao_e1e6.json` | Por animação e região: picos, quadros e máximos |

**Scripts:**
- `src/diag_ombros/regioes.py`, `cronicos.py` e `comparar_original.py`: as medidas.
- `src/fotos_ombros.py`, `src/marcar_ombros.py` e `src/compor_diag_ombros.py`: as imagens.
- Os dados por quadro vêm de `src/conferir_pescoco_peito.py -- poses`.
