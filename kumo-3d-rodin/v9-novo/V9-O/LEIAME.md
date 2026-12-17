# Kumo V9-O (Oficial, mídia social)

Versão do Kumo v9 para imagens e vídeos (Instagram, TikTok, posts). Arquivo: `kumo_v9_O.blend`.

## Regras
- **Sem os limites do Roblox**: pode usar restrições e drivers ao vivo (IK, cabeça estável, Spline IK da cauda), shape keys, ossos de controle extras, mais de 4 ossos por vértice e render em Cycles.
- **A aparência do Kumo parado não muda** (mesma regra de sempre): a malha em repouso é idêntica à do `kumo_v9.blend` (conferido em 17/12: diferença de 0 mm). Mudanças de visual, como suavizar a malha, só com a aprovação do Caio.
- Nunca vai para o Roblox: `src/exportar_roblox.py` recusa este arquivo.
- Animações são julgadas pelas regras do repositório (skill `animacao-blender`, `estudos-animacao/02-TEMPO.md`) antes de irem para o Caio.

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
| O_Agachar | 48 | Prepara, desce passando do ponto, assenta, segura e sobe (profundidade tirada do Idle_crouching do KinemIQ: quadril desce 0,22 m, tronco inclina 35°) |
| O_Acenar | 48, loop | Braço direito para fora, ao lado da cabeça, três acenos com a mão atrasada |
| O_Duvida | 48 | Ombros sobem bem (28° e 21°, um atrasado), palmas para cima, cabeça inclinada |
| O_Pensando | 60 | Olha para cima, mão no queixo, dedo bate na bochecha, olhar de lado |
| O_Apontar | 36 | Prepara, aponta passando do ponto e assenta; olhos e cabeça vão junto |
| O_Mostrar | 44 | Mão esquerda aberta apresenta ao lado; olha para a mão e volta para a câmera |

Todas: olhos 2 quadros antes da cabeça, piscada igual à ação Piscar, os dois lados nunca iguais ao mesmo tempo.

**Conferidor** (`src/conferir_animacao.py`): nenhum alerta nas 8 (`conferencia/depois.json`). O antebraço chega a 3,6° (Pensando) e 4,0° (Apontar) do limite da junta, abaixo do alerta de 5°. A malha parada continua idêntica à oficial (0 mm) e os 27 arquivos oficiais estão intactos.

Refazer: `blender -b <V9-O sem as ações O_> --python src/animacoes_v9o.py -- V9-O/kumo_v9_O.blend`. Vídeos em `V9-O/videos/`.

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
