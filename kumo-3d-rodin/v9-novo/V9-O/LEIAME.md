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
