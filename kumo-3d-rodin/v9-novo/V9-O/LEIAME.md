# Kumo V9-O (Oficial, mídia social)

Versão do Kumo v9 para imagens e vídeos (Instagram, TikTok, posts). Arquivo: `kumo_v9_O.blend`.

## Regras
- **Sem os limites do Roblox**: pode usar restrições e drivers ao vivo (IK, cabeça estável, Spline IK da cauda), shape keys, ossos de controle extras, mais de 4 ossos por vértice e render em Cycles.
- **A aparência do Kumo parado não muda** (mesma regra de sempre). Única mudança de malha, aprovada pelo Caio em 17/12: a mão esquerda tinha 4 dedos + polegar e passou a ter 3 + polegar, como a direita (ver abaixo). Outras mudanças de visual, como suavizar a malha, só com a aprovação do Caio.
- Nunca vai para o Roblox: `src/exportar_roblox.py` recusa este arquivo.
- Animações são julgadas pelas regras do repositório (**[manual de animação](../../../estudos-animacao/MANUAL-KUMO.md)**, skill `animacao-blender`, `estudos-animacao/02-TEMPO.md`) antes de irem para o Caio.

## Ponto de partida (17/12)
Mesma malha, esqueleto e animações do V9-R. A lista de trabalho do Caio para esta versão:
Andar, Correr, Agachar, Acenar, Dúvida, Pensando, Apontar, Mostrar.

Refazer o arquivo: `blender -b estudo/animacoes_rapidas/kumo_v9_animacoes.blend --python src/separar_versoes.py -- V9-O V9-O/kumo_v9_O.blend`

## Animações da lista (17/12)
Feitas por `src/animacoes_v9o.py`, com as regras de `estudos-animacao/03-GESTOS.md` (pesquisa com fontes). As ações antigas continuam no arquivo; as novas têm o prefixo `O_`.

| Ação | Quadros (24 qps) | O que faz |
|---|---|---|
| O_Andar | 24, loop | Passo de 12 quadros, sempre um pé no chão, joelho macio, braços opostos às pernas |
| O_Correr | 16, loop | Passo de 8 quadros, com quadros no ar, tronco inclinado |
| O_Agachar | 48 | Prepara, desce passando do ponto, assenta, segura e sobe (quadril desce 0,185 m, tronco inclina 35°; ver o esqueleto novo abaixo) |
| O_Acenar | 48, loop | Braço direito para fora, ao lado da cabeça, três acenos com a mão atrasada |
| O_Duvida | 48 | Ombros sobem bem (28° e 21°, um atrasado), palmas para cima, cabeça inclinada |
| O_Pensando | 60 | Olha para cima, mão no queixo, dedo bate na bochecha, olhar de lado |
| O_Apontar | 36 | Prepara, aponta passando do ponto e assenta; olhos e cabeça vão junto |
| O_Mostrar | 44 | Mão esquerda aberta apresenta ao lado; olha para a mão e volta para a câmera |

Todas: olhos 2 quadros antes da cabeça, piscada igual à ação Piscar, os dois lados nunca iguais ao mesmo tempo.

**Conferidor** (`src/conferir_animacao.py`): nenhum alerta nas 8 (`conferencia/depois.json`). Os 27 arquivos oficiais estão intactos.

Refazer tudo (mão, esqueleto e animações), a partir do V9-O separado do V9:
```
blender -b <V9-O> --python src/mao_esquerda_v9o.py -- m.blend V9-O/conferencia/mao_esquerda.json
blender -b m.blend --python src/esqueleto_v9o.py -- e.blend V9-O/conferencia/esqueleto.json
blender -b e.blend --python src/animacoes_v9o.py -- V9-O/kumo_v9_O.blend
```
Vídeos em `V9-O/videos/`.

## Esqueleto refeito (17/12)
Pedido do Caio: "O calcanhar falha. O braço parece grudado ao corpo em algumas. [...] somente o esqueleto, braços, pernas, pés, dedos das mãos. Assim como fizemos no V8. Não mexa na cauda."

**Mão esquerda** (`src/mao_esquerda_v9o.py`): o modelo do Rodin veio com 4 dedos + polegar nessa mão. O Kumo tem 3 + polegar; o Caio escolheu juntar os dois do meio. Os dois andam inteiros (sem amassar) para o meio do vão e viram um dedo só. 54 vértices da mão mudam (até 20 mm); nada fora da mão se move (0 mm). Nenhum vértice é apagado: UV e textura continuam.

**Esqueleto e pesos** (`src/esqueleto_v9o.py`), do jeito do V8 (peso pela posição ao longo do membro, juntas com largura pela espessura, suavização pelas arestas, até 4 ossos por vértice):
| Problema no V9 | Causa | Agora |
|---|---|---|
| Calcanhar afundava até 16 mm no andar e na corrida | Peso da canela no calcanhar (pesos automáticos) | Tudo abaixo do tornozelo e o peito do pé são do pé. Andar e correr: 0 mm abaixo do chão |
| Braço grudado no corpo | Pesos automáticos ligavam o lado de dentro do braço ao tronco | Cada vértice fica com o osso que ele enxerga; a mão encostada no quadril não puxa mais o quadril |
| Dedos quase não fechavam | Ossos dos dedos fora dos dedos da malha | Ossos no meio de cada dedo (pontas achadas na malha), 2 por dedo, peso pela distância na superfície |
| Juntas fora do centro (cotovelo até 89 mm, joelho até 41 mm) | Esqueleto do V8 encaixado por semelhança | Cotovelo, punho, joelho e tornozelo no meio do membro; joelho 2 cm à frente da linha quadril-tornozelo, para dobrar para a frente |

- **Cauda**: ossos, pesos e chaves não mudam. As 8 ações O_ agora usam a cauda aprovada, copiada quadro a quadro (O_Andar ← Caminhar, O_Correr ← Correr, O_Acenar ← Acenar, O_Apontar ← Apontar, as outras ← Parado). Diferença medida: 0,0°.
- **Agachar**: com a cauda aprovada, que não acompanha o agachar, a base dela entrava 27 mm no chão com o quadril descendo 0,215 m. Desce agora 0,185 m e fica rente ao chão.
- **Andar**: antes de pousar, a ponta do pé descia (sinal trocado no giro do pé) e entrava 9 mm no chão; agora sobe.
- **Limites dos braços**: com as juntas novas, os mesmos gestos dão outros ângulos locais. As faixas de ombro e cotovelo foram alargadas só o que os gestos O_ usam, mais 5°.
- **Parado**: igual à malha modelada (0,08 mm). Comparado com o `kumo_v9.blend` oficial há até 6,5 mm, porque o esqueleto antigo já entortava um pouco a perna e o braço no repouso.
- As ações antigas (Caminhar, KQ_ e outras) também rodam no esqueleto novo dentro do V9-O: o conferidor mostra menos cortes de limite nelas, e a mão entra 18 mm no tronco em um quadro do Pular.

Conferir: `blender -b V9-O/kumo_v9_O.blend --python src/conferir_animacao.py -- saida.json [Acao1,Acao2]`.

## Clipes novos do KinemIQ testados no V9-O (17/12)
Passados com `src/retarget_kinemiq.py` numa cópia e julgados pelo conferidor (`conferencia/kinemiq_novos.json`). Não entraram no V9-O:

| Clipe | Resultado |
|---|---|
| Idle_crouching | Mão afunda 95 mm na barriga (braço curto). Serviu de medida para o O_Agachar |
| Walk_crouched_forwards | Mão na barriga, braços em espelho, pé escorrega |
| Run_sprint | Mão no tronco e cotovelo passando 32° do limite |
| Walk_formal | Só emenda do loop e pé escorregando (os mesmos do KQ_Andar) |
| Idle_arms_folded_waiting | Braços curtos não cruzam: mão 85 mm dentro do tronco, cotovelo 46° além do limite |

## Teste com clipes Quaternius UAL (17/12)

Pacote grátis Universal Animation Library [Standard] (Quaternius, CC0 1.0, `License.txt` guardado em `teste_quaternius/`). Tem 43 clipes; **não tem Acenar**.
Clipes testados no V9-O: Walk_Loop → UAL_Andar, Jog_Fwd_Loop → UAL_Correr, Crouch_Idle_Loop → UAL_Agachar, Dance_Loop → UAL_Dancar, Idle_Talking_Loop → UAL_Conversar.

- Passo a passo: `retarget_kinemiq.py` → `chao_pes.py` → `cauda_secundaria.py` (nesta ordem; a mola da cauda lê o quadril).
- Problema achado: o pé do Kumo é ~2,4 vezes mais comprido que o humano na mesma escala. Quando o humano apoia só a ponta (pé a 85 graus) a ponta do Kumo entrava 5 a 10 cm no chão e entortava a perna.
- Correção 1 (`limitar_inclinacao` no retarget): a inclinação do pé fica limitada a 12 graus do repouso (`LIM_PE`, variável de ambiente). Os outros giros do pé continuam copiados do clipe.
- Correção 2 (`chao_pes.py`): sobra de poucos mm no chão sobe o alvo do pé; coxa, joelho e tronco no chão sobem o quadril (Agachar é quase ajoelhado).
- Resultado (ponto mais baixo da malha, sem a cauda): Andar 0,0 mm, Correr 0,0 mm, Agachar −3,3 mm (canela), Dançar 0,3 mm, Conversar 0,0 mm.
- Cauda: nada do rig da cauda foi mexido; a mola aprovada foi aplicada por cima.
- O `kumo_v9_O.blend` e o oficial não foram alterados. Arquivo de teste: `teste_quaternius/kumo_v9_O_UAL.blend`. Vídeos em `teste_quaternius/videos/`.

## Nomes humanoides padrão (17/12)

`V9-O/kumo_v9_O_humanoide.blend` é uma **cópia** do V9-O (com as ações O_, as antigas e as 5 UAL) com os ossos humanoides renomeados no estilo Mixamo, sem prefixo, para bibliotecas de animação que reconhecem o esqueleto pelo nome (Cinevva, Mixamo, Ready Player Me).

- Script: `src/renomear_humanoide.py`. Mapa completo: `V9-O/conferencia/nomes_humanoides.json`.
- Troca: hips→Hips, spine→Spine, chest→Chest, neck→Neck, head→Head, shoulder→LeftShoulder/RightShoulder, upper_arm→LeftArm, forearm→LeftForeArm, hand→LeftHand, thigh→LeftUpLeg, shin→LeftLeg, foot→LeftFoot (e o lado R). Dedos: polegar→HandThumb, dedo1/2/3→HandIndex/Middle/Ring (3 dedos + polegar; dedos são opcionais, e a ordem Index/Middle/Ring é só convenção).
- Não mudaram de nome: cauda, olhos, língua, pálpebras, mandíbula, correções (`corr_*`) e controles (`pe_ik`, `joelho`, `MCH_*`).
- Conferido: as 21 articulações humanoides existem e a hierarquia é Hips → coxa → perna → pé e Chest → ombro → braço → antebraço → mão; IK, restrições, drivers e grupos de vértices acompanharam os nomes; a malha avaliada em 3 quadros de cada uma das 48 ações ficou idêntica (diferença 0,0 mm). Os 27 hashes oficiais continuam OK.
- Os scripts `retarget_kinemiq.py`, `cauda_secundaria.py` e `chao_pes.py` ainda usam os nomes antigos: rodam no `kumo_v9_O.blend`. Para rodar neles na cópia humanoide, é preciso trocar os nomes lá.
- Ainda não testado: se a ferramenta da Cinevva realmente aceita este arquivo (ela roda no navegador).

## Rig Rigify

`kumo_v9_O_rigify.blend`: corpo no Rigify + ossos do Kumo (cauda, olhos, língua, mandíbula, pálpebras, dedos, corretivos). Detalhes e números em `../estudo_rigify/LEIAME.md`.
