# Biblioteca da cauda do Kumo (Kumo Tail Animation Library)

O Kumo continua com o rig humanoide. A cauda tem um sistema próprio, em duas camadas, e no fim vira
só ossos e chaves (vale para o Roblox).

| Comportamento | Como está feito |
|---|---|
| Movimento secundário | `src/cauda_secundaria.py`: mola amortecida (2 Hz, amortecimento 0,35) lendo o quadril; a ponta chega ~6 quadros depois da raiz |
| Equilíbrio | mesma mola: aceleração lateral, giro em torno de z e inclinação do corpo empurram a cauda para o lado oposto |
| Expressividade | ações Curiosa, Alegre, Medo, Irritada |
| Movimento voluntário | ações Repouso, Extensão, Balanço, Contração |

## Ações (`src/cauda_biblioteca.py`, só os 26 ossos `tail_XX`)
| Ação | Quadros | Forma |
|---|---|---|
| Cauda_Repouso | 48, loop | enrolada, "respira" e balança 3° |
| Cauda_Extensao | 24 | enrolada → reta; a ponta passa e volta |
| Cauda_Balanco | 48, loop | meia, onda lateral da raiz à ponta |
| Cauda_Contracao | 12 | reta → enrolada em 4 quadros; a ponta enrola primeiro, aperta e assenta |
| Cauda_Curiosa | 48, loop | erguida em ponto de interrogação, a ponta sobe e desce |
| Cauda_Alegre | 24, loop | meia e erguida, abana rápido |
| Cauda_Medo | 36 | enrola apertada, desce e treme |
| Cauda_Irritada | 24, loop | quase reta e dura, a ponta chicoteia |

As formas vêm da `Cauda_Curva` aprovada (Spline IK assado): enrolada, meia, reta e gancho. Cada ação
mistura essas formas osso a osso e soma ondas (Z local = para os lados, X local = para cima/baixo).
Os sinais dos eixos são medidos no próprio rig quando o script roda.

Conferências (`relatorio_biblioteca.json`, `relatorio_secundaria.json`): cauda sempre acima do chão
(mínimo 3,8 cm, no pouso do Pular), loops fecham (≤ 5 mm de diferença na ponta).

## Movimento secundário (`src/cauda_secundaria.py`)
Aplicado em Caminhar, Correr, Pular, Comemorar, Cair, Acenar, Apontar e Parado (na cópia
`../animacoes_rapidas/kumo_v9_animacoes.blend`; o oficial não muda). Os giros são feitos nos eixos do mundo
(o eixo local dos ossos torce ao longo da espiral) e concentrados na raiz (`PESO_BASE`), para a cauda girar
inteira a partir do corpo.

Pulo reforçado (15/12, `FORTE` no script): até 40°, a ponta desce 18 cm na subida, sobe 11 cm acima do
repouso no ar, cai de novo no pouso e assenta nos 4 últimos quadros (termina na pose do Pular). Cauda no
mínimo a 3,8 cm do chão. Comparação: `pular_antes_depois.gif` (sem, fraco, forte), `pular_forte_q10_q20.png`.
Ganhos gerais no topo do script (`K_VERT`, `K_LAT`, `K_GIRO`, `K_EQUIL`).

## No Roblox
`../../roblox/anim/Kumo_Cauda_*.fbx` têm chaves só nos 26 ossos da cauda (o exportador tira as curvas
paradas). Toque uma delas com prioridade maior que a do corpo para trocar a cauda de qualquer animação
(ex.: Caminhar + Cauda_Alegre). Reimportadas no Blender: erro ≤ 0,65 mm. Ainda não testado no Roblox Studio.

## Refazer
```sh
blender -b kumo_v9.blend --python src/animacoes_rapidas.py -- /tmp/a.blend /tmp/a.json
blender -b /tmp/a.blend --python src/cauda_biblioteca.py -- /tmp/b.blend estudo/cauda_biblioteca/relatorio_biblioteca.json
blender -b /tmp/b.blend --python src/cauda_secundaria.py -- estudo/animacoes_rapidas/kumo_v9_animacoes.blend estudo/cauda_biblioteca/relatorio_secundaria.json
blender -b estudo/animacoes_rapidas/kumo_v9_animacoes.blend --python src/exportar_roblox.py -- roblox
```
Folhas: `FOLHA_VISTAS=lado,costas` em `estudo/animacoes_rapidas/ferramentas/folha.py` e `montar.py`.

Referências: princípios de rigs de criaturas (Blender Studio) e de bibliotecas de animação animal; nada
foi copiado, as formas e os tempos são do Kumo.
