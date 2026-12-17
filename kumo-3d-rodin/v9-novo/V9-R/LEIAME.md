# Kumo V9-R (Roblox)

Versão do Kumo v9 para o jogo no Roblox. Arquivo: `kumo_v9_R.blend`.

## Regras (limites do Roblox)
- No máximo **10.742 triângulos** (hoje: 10.696).
- No máximo **4 ossos por vértice**.
- Só **ossos deformadores e chaves** vão para o jogo. Restrições (IK, cabeça estável), drivers e Spline IK são assados nas chaves na exportação.
- Nada de shape keys, ossos de controle novos ou efeitos que só existem no Blender.
- Toda animação nova é conferida por reimportação do FBX (erro em milímetros no relatório).

## Exportar
```
blender -b V9-R/kumo_v9_R.blend --python src/exportar_roblox.py -- roblox
```
Saída em `../roblox/` (modelo + `anim/Kumo_<Ação>.fbx` + `roblox.json`).

## Animações
As mesmas do arquivo de estudo `estudo/animacoes_rapidas/kumo_v9_animacoes.blend`, de onde esta versão foi tirada em 17/12:
- Corpo: Parado, Acenar, Comemorar, Apontar, Cair, Caminhar, Correr, Pular.
- Rosto: Piscar, Boca_Abrir.
- Cauda (só os 26 ossos da cauda, tocam por cima do corpo): Cauda_Repouso, Cauda_Extensao, Cauda_Balanco, Cauda_Contracao, Cauda_Curiosa, Cauda_Alegre, Cauda_Medo, Cauda_Irritada.
- Biblioteca KinemIQ (CC0): KQ_Parado, KQ_Conversar, KQ_Dancar, KQ_Mexer, KQ_Levar_Golpe, KQ_Andar, KQ_Trotar, KQ_No_Ar, KQ_Pousar, KQ_Sentar, KQ_Sentado, KQ_Levantar.

Uma animação feita no V9-O só entra aqui se for refeita dentro destas regras.

Refazer o arquivo: `blender -b estudo/animacoes_rapidas/kumo_v9_animacoes.blend --python src/separar_versoes.py -- V9-R V9-R/kumo_v9_R.blend`
