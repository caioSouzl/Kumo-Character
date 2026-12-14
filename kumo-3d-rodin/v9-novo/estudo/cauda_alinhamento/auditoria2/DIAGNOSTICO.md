# Segunda auditoria da cauda (v9)

Nada foi alterado: as medidas saem de `ferramentas/auditar.py`, que desliga a deformação só na sessão (modificador Armature fora, rig em REST, sem ação) e lê a malha crua.
Arquivos medidos: oficial `kumo_v9.blend`, base `estudo/boca/v9_antes_da_boca.blend` (igual ao oficial na cauda) e v27 (`resultado/v9_cauda_cabeca_boca.blend`).

## Eixo do corpo
Plano vertical x = −0,09 m, rumo 0° (para trás = +y). Vem do meio dos pares do rig: pés −0,095, canelas −0,09, coxas −0,08, ombros −0,07, todos com rumo 0°.
O centro da região posterior do tronco (metade de trás, z 0,55–0,70) fica em x = −0,109: a 2 cm do eixo.

## Medidas
| | oficial | v27 |
|---|---|---|
| centro da raiz (anel 0) até o eixo | 19,7 cm à esquerda | 1,5 cm |
| raiz até o centro posterior do tronco (x) | 21,6 cm | 3,5 cm |
| direção inicial (primeiros 10 cm) | 62° | 9–14° |
| direção a 26 cm da raiz | 63° | 59° |
| plano da espiral (vertical) | 62,8° | 62,8° |
| centro da espiral até o eixo | 47,6 cm | 19,8 cm |

## Verificações
1. Deformações: 1 modificador (Armature), sem shape keys; rig com 50 restrições, que não agem no repouso. A malha em repouso é igual à malha crua: a deformação não explica o desvio.
2. Peça independente: não há. A cauda e o tronco são a mesma peça; as outras 4 peças soltas são as pálpebras. Nenhum vértice duplicado na cauda e nenhuma pele do corpo dentro do tubo.
3. Origem e transformações: Kumo e rig com location/rotation/scale zerados, mesma matriz. A origem fica em x = 0, 9 cm à direita do eixo do corpo (x = −0,09). Não muda a cauda, mas qualquer vista centrada na origem mostra o Kumo deslocado.
4. Eixos locais: hips/spine/chest verticais em x = −0,07; tail_01..03 apontam no mesmo rumo da malha (62° no oficial). O rig acompanha a malha; não há osso torto escondendo o erro.

## Causa
A cauda foi montada (perfil de `perfil_cauda_enrolada.json` colocado por `encaixe_cauda.json`) inteira num plano vertical girado 62,8° em relação ao plano do corpo. Não é um erro só da raiz: a raiz, o trecho reto e a espiral estão todos nesse plano oblíquo.
A correção anterior (v27) girou só os primeiros 16 cm e voltou ao rumo antigo até 45 cm, para não mexer na espiral. Por isso a raiz ficou no eixo, mas a cauda faz um "J" e 75% dela continua no plano oblíquo.

## Plano (aguarda autorização)
Numa cópia de `estudo/boca/v9_antes_da_boca.blend`:
1. Girar o plano de construção da cauda de 62,8° para 0°, em volta da vertical que passa pela raiz. O tubo inteiro se move como peça rígida: mesmo perfil, comprimento, espessura e espiral, sem esticar nada.
2. Levar o centro da raiz ao eixo (x = −0,09) e refazer só a emenda (língua e laço do glúteo) no meio da garupa, como na v27.
3. Ossos tail_01..26 seguem o mesmo giro. Cauda_Onda e Cauda_Curva continuam valendo (são relativas ao repouso); Cauda_Esticar é reassada.
4. Conferir: raiz a até 0,5 cm do eixo, rumo inicial e plano da espiral a até 3°, comprimento igual, folga da espiral, ≤ 10.742 triângulos, ≤ 4 ossos por vértice, 27 hashes.
5. Depois, cabeça → boca → simplificação → Central.
Prévia (só simulação): espiral atrás do corpo, vista de lado de costas; folga de 16,9 cm do corpo; y máx 0,73 m; ponto mais baixo z 0,20 m.
