# Diagnóstico do alinhamento da cauda (14/12) — só inspeção, nada foi modificado

Modelo analisado: `estudo/boca/v9_cunha_alinhado.blend` (o publicado) e `estudo/boca/v9_antes_da_boca.blend` (a cauda original, sem o deslocamento de 4 cm). Medidas com `ferramentas/` (dump.py → an.py → fig*.py). Figuras: `diag_vistas.png`, `diag_aramado.png`.

## 1. Orientação real e transformações
- Kumo olha para −Y, o alto é +Z, a esquerda do Kumo é +X (focinho, olhos e dedos dos pés conferidos).
- `Kumo` e `Kumo_Rig`: posição 0, rotação 0, escala 1, sem delta, sem pai além do rig, só o modificador de armadura, rig em repouso. **Transformações e origem não causam o desalinhamento.**
- Mas os eixos globais não são a anatomia: a origem está em x = 0 e o corpo está ~13 cm à esquerda dela e girado.

## 2. Eixo longitudinal e plano de simetria
- Ajuste de simetria por parte (giro do plano em volta de Z): cabeça +1,6°, pés −6,6°, pernas −8,4°, tronco −14°, bacia −15°. O corpo é torcido ~10–15° da cabeça para a bacia.
- Eixo adotado (pernas + pés, a base onde a cauda se apoia): plano `x·cos(−9,7°) + y·sin(−9,7°) = −0,127`. Em y = 0,22 (altura da raiz) ele passa em x ≈ −0,10. Para trás, aponta +9,7° para o lado +X.
- Conferência independente: a crista mais atrás das costas, na altura do quadril (z 0,55–0,70), cai a 0,0 cm desse plano.
- Incerteza: o giro muda ±5° conforme a parte escolhida; isso não altera nenhuma conclusão abaixo (o desvio é de ~50°).

## 3. Raiz da cauda
| | Posição (x, y, z) | Lado do eixo |
|---|---|---|
| Borda no quadril (14 vértices, `sv=0`) | (−0,057; 0,220; 0,628) | +3,4 cm |
| 1º anel do tubo (12 vértices) — atual | (+0,003; 0,254; 0,435) | +8,8 cm |
| 1º anel do tubo — original | (+0,028; 0,254; 0,435) | +11,2 cm |
| Anel a 25 cm — atual / original | x +0,140 / +0,162 | +22 / +24 cm |

## 4. Direção inicial (vista de cima, 0° = reto para trás, + = para a esquerda do Kumo)
- Eixo do corpo: +9,7°. Linha central da cauda: **+63°** (original +62°), inclinação −26° (para baixo). Desvio ≈ 53°.
- Os ossos `tail_01`…`tail_05` seguem o mesmo rumo (+61° a +65°). O osso só acompanha o tubo.
- A reta diagonal dura ~0,65 m (até o anel `sv` ≈ 0,64) e só então a espiral começa.
- Junção: da borda ao 1º anel o rumo é +60° e a inclinação −70°; do 1º ao 2º anel, −26°. Isso é uma **dobra de 42°** (original: 37°), 19 cm abaixo da borda.

## 5. Causa
1. **O tubo foi encaixado pela espiral, não pela raiz.** `src/encaixe_cauda.py` ajusta uma rotação rígida única (e escala) da linha da peça separada à superfície da cauda gerada, minimizando a distância entre as duas inteiras. O ajuste põe a espiral ao lado da perna esquerda; a direção de saída (+62°) é efeito colateral dessa rotação, ninguém a escolheu.
2. **A cauda original já saía torta.** No corpo gerado pela IA ela nascia 2,8 cm à esquerda do eixo, descia quase vertical (−75°) e derivava para a esquerda (+6,6 cm aos 24 cm). O ajuste copiou essa origem.
3. **A emenda é um funil.** A borda (z 0,63, nas costas) vem da cauda antiga e o tubo só começa em z 0,435: 39 vértices de pele fazem a ligação, descendo 19 cm e indo 6 cm para o lado.
4. **A correção de 4 cm que fiz antes foi só deslocamento.** Ela moveu os ossos e os vértices do tubo, mas não a borda (pesos do quadril): a emenda ficou cisalhada. É o tipo de arrumação visual que você pediu para não repetir. Ela será desfeita.

## 6. Região a corrigir
- Borda do quadril (14 vértices) e zona de transição (39 vértices).
- Tubo do 1º anel até o fim da reta diagonal (~0,65 m, ~22 anéis), com os ossos `tail_01`…`tail_0N` correspondentes.
- Espiral (a partir de `sv` ≈ 0,64), comprimento total (1,46 m), cabeça, tronco, membros, materiais e textura: preservados. A topologia fica a mesma (mesmos vértices e faces; só mudam as posições).

## 7. Plano
1. Partir da cauda original (sem o deslocamento de 4 cm).
2. Nova linha central do trecho proximal: nasce no eixo (lado = 0) na altura da raiz, sai com rumo ≈ +10° e inclinação suave, e curva aos poucos para a esquerda (raio ≥ ~40 cm) até encontrar a espiral. A curva mantém o comprimento do trecho.
3. Reposicionar os anéis (cada um girado e centrado na nova linha) e a zona de transição; a borda do quadril vai para o eixo, com queda suave nos vértices vizinhos.
4. Recalcular os ossos `tail_01`…`tail_0N` sobre a nova linha e os pesos nos anéis movidos; refazer as ações `Cauda_*` (as chaves dependem da orientação de repouso desses ossos).
5. Conferir: lado da raiz ≈ 0 (±0,5 cm), rumo inicial = eixo (±3°), curvatura sem dobra (< 15° entre anéis consecutivos), comprimento igual, folga ≥ 3 cm entre a espiral e a perna esquerda, 10.742 triângulos no máximo, 4 ossos por vértice.
6. Imagens antes/depois: superior, frontal, lateral, perspectiva e aramado.

**Compromisso a decidir:** com a raiz no eixo e uma curva suave, o trecho proximal avança menos para o lado do que a diagonal de hoje (+0,39 m aos 0,49 m de arco). Para manter comprimento e forma da espiral, a espiral inteira (sem girar, sem deformar) é transladada cerca de 15–20 cm na direção do corpo. A folga atual para a perna esquerda é de 0,26 m (x da perna ≤ 0,25), então ela cabe.

## Execução (corrigido)

Causa real: a cauda nascia do lado esquerdo do quadril (anel 0 a 19,3 cm do eixo) e saía a ~62° do eixo do corpo; a emenda era uma "língua" de pele (vértices R/O/Y) ligada a um laço de 26 vértices no glúteo esquerdo.

Correção (`src/alinhar_cauda.py`, só raiz e porção proximal, sem girar o objeto):
- direção da tangente girada em torno da vertical por δ(s): 52,5° até s=0,16 m, voltando a 0 em s=0,45 m (suave);
- depois disso a espiral só é transladada, sem girar nem deformar; comprimento preservado (1,147 → 1,149 m);
- laço e pele em volta acompanham, com 4 passos de Laplaciano só na emenda;
- ossos tail_01..26 refeitos na nova linha e as ações Cauda_Esticar/Onda/Curva reassadas.

Medidas (base `estudo/boca/v9_antes_da_boca.blend`):
| | antes | depois |
|---|---|---|
| desvio lateral da raiz | 19,3 cm | 0,0 cm |
| direção inicial vs. eixo (+9,7°) | 61,8° | 12,9° |
| comprimento | 1,147 m | 1,149 m |
| folga espiral–corpo | 14,6 cm | 14,5 cm |
| triângulos | 10.716 | 10.716 |
| ossos por vértice | 4 | 4 |

Atenção: a espiral foi transladada ~27–31 cm (não 15–20 cm como eu havia dito antes) e fica atrás do corpo.
Resultado em `resultado/` (comparações ANTES/DEPOIS, aramado da raiz, .blend e relatório).
