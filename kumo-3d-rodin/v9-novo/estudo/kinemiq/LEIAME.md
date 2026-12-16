# Biblioteca KinemIQ passada para o Kumo

12 animações humanas de domínio público adaptadas ao esqueleto do Kumo v9, para estudo e para o Roblox.

## Origem e licença

- Pacote: **KinemIQ Free Animation Pack** (kinemiq.itch.io/free-game-animations), 35 clipes em FBX e GLB.
- Movimento original: Universal Animation Library, da Quaternius. Esqueleto humano de 66 ossos, 30 quadros por segundo.
- Licença: **CC0 1.0** (domínio público). Pode usar, alterar e vender, inclusive no Roblox, sem pedir licença. O crédito é bem-vindo, mas não é obrigatório.
- Os arquivos GLB originais não estão no repositório. Para refazer, baixe o pacote no itch.io e aponte o script para a pasta `GLB/`.

## As 12 animações (ações `KQ_*`)

| Ação | Clipe original | Loop |
|---|---|---|
| KQ_Parado | Idle_relaxed | sim |
| KQ_Conversar | Idle_talking | sim |
| KQ_Dancar | Action_dance | sim |
| KQ_Mexer | Action_interact | não |
| KQ_Levar_Golpe | Hit_to_the_head | não |
| KQ_Andar | Walk_forwards | sim |
| KQ_Trotar | Run_jog_forwards | sim |
| KQ_No_Ar | Jump_in_the_air | não |
| KQ_Pousar | Jump_landing | não |
| KQ_Sentar | Action_sit_down | não |
| KQ_Sentado | Idle_sitting | sim |
| KQ_Levantar | Action_stand_up_from_sitting | não |

Estão em `../animacoes_rapidas/kumo_v9_animacoes.blend` (a cópia de estudo, não o modelo oficial) e em `../../roblox/anim/Kumo_KQ_*.fbx`.

## Como a conversão funciona (`src/retarget_kinemiq.py`)

O Kumo tem cabeça grande, pernas e braços curtos e cauda. Copiar os ângulos do humano osso a osso não serve, então:

1. **Pose de referência:** o 1º quadro de `Idle_relaxed` (humano de pé, braços soltos) vale como o repouso do Kumo.
2. **Tronco** (quadril, coluna, peito, pescoço, cabeça) e **pés:** copiam quanto cada parte girou em relação à referência, no espaço do mundo.
3. **Braços e pernas:** copiam a direção de cada osso, medida no espaço do osso pai e corrigida pela diferença de direção na referência. Assim os braços do Kumo, que já ficam um pouco abertos em repouso, continuam abertos quando os do humano estão colados no corpo.
4. **Quadril:** o deslocamento é escalado pela altura do quadril (Kumo 0,45 m ÷ humano). Nos ciclos (andar, trotar) tira-se o avanço médio: a animação fica no lugar, como o Roblox espera.
5. **Pés com IK:** o tornozelo segue o tornozelo humano em relação ao quadril, na mesma escala. Um pé que fica parado no humano fica parado no Kumo. O humano anda com os pés quase em linha; o Kumo, de quadril largo, cruzaria as pernas, então cada pé fica a pelo menos 70% da meia-largura de repouso. O controle do joelho é o do repouso, girado junto com a coxa.
6. **Limites das juntas** do Kumo continuam valendo: um movimento humano que o Kumo não consegue fazer para no limite (coluna `limite_cortou_ate_graus` no relatório).
7. **Cabeça estável** fica desligada nessas ações (a cabeça segue o pescoço do clipe). Dedos ficam como no repouso.
8. **Cauda:** os clipes humanos não têm cauda. Depois da conversão, `src/cauda_secundaria.py` dá à cauda o movimento secundário (mola que reage ao quadril).

## Resultado (`relatorio_kinemiq.json`)

- Pés no chão: tornozelo nunca abaixo de 9 cm, a altura de repouso.
- Pé apoiado escorrega no máximo 9 mm por quadro (Levantar); andar desliza 22 mm por quadro porque a animação é no lugar (no jogo o personagem anda).
- Cauda: pico de 20° no Pousar e 17° no Trotar; loops fecham com até 8 mm de diferença na ponta (Andar).
- Roblox: 12 FBX, 99 ossos com chaves, reimportação com erro de 0 mm.

Folhas de conferência em `folhas/` (3/4 pela frente e de lado). `kinemiq_no_kumo.gif` mostra Dançar, Trotar, Andar e Pousar.

## Limites conhecidos

- Sentar sem cadeira: o Kumo agacha, porque as pernas curtas não chegam à coxa na horizontal.
- KQ_Levantar e KQ_Sentar deslocam o Kumo uns 10 cm para a frente (o humano dá um passo).
- Os braços curtos do Kumo fazem gestos menores que os do humano.

## Refazer

```
blender -b estudo/animacoes_rapidas/kumo_v9_animacoes.blend --python src/retarget_kinemiq.py -- <pasta GLB> <saida.blend> <relatorio.json> [Clipe:Nome,...]
blender -b <saida.blend> --python src/cauda_secundaria.py -- <saida2.blend> <relatorio.json> KQ_Parado,KQ_Andar,...
blender -b <saida2.blend> --python src/exportar_roblox.py -- roblox
```

Para outro clipe do pacote: `Nome_do_clipe:KQ_Nome` na lista. Clipes com Idle, Walk, Run ou dance no nome viram loop.

## Outras bibliotecas recomendadas

- **Mixamo** (Adobe): precisa de login na conta Adobe, então o download é com o Caio. O script serve para o esqueleto do Mixamo trocando os nomes dos ossos na tabela do início.
- **Blender Studio** (personagens e animações dos filmes): bom para estudar peso e movimento secundário; conferir a licença de cada arquivo (a maioria é CC-BY, que pede crédito).
- **Cascadeur:** programa para animar com física; versão gratuita para uso não comercial.
