# Animações rápidas do Kumo v9 (Roblox e Instagram)

Cópia de trabalho: `kumo_v9_animacoes.blend` = `kumo_v9.blend` oficial + 5 ações novas + biblioteca da cauda e movimento secundário (`../cauda_biblioteca/LEIAME.md`). O oficial não foi alterado.

| Ação | Quadros (24 fps) | O que faz |
|---|---|---|
| Parado | 48, loop | respira, cauda balança, pisca |
| Acenar | 48, loop | braço direito aberto ao lado, antebraço para cima, mão fora da cabeça |
| Comemorar | 36 | agacha, pula 22 cm com os braços para cima e boca aberta, pousa |
| Apontar | 30 | aponta para o lado com o indicador e segura |
| Cair | 24, loop | no ar, braços se debatendo, boca aberta, cauda enrolada para cima |

Conferências (`relatorio_animacoes.json`): pés sem deslizar (0,0 mm), cauda sempre acima do chão, loops fecham.

## Refazer
```sh
blender -b ../../kumo_v9.blend --python ../../src/animacoes_rapidas.py -- kumo_v9_animacoes.blend relatorio_animacoes.json
blender -b kumo_v9_animacoes.blend --python ferramentas/folha.py -- /tmp/f Parado,Acenar 6 && python3 ferramentas/montar.py /tmp/f Parado,Acenar
blender -b kumo_v9_animacoes.blend --python ../../src/exportar_roblox.py -- ../../roblox
blender -b kumo_v9_animacoes.blend --python ../../src/poses_instagram.py -- instagram && python3 ../../src/poses_fundo.py instagram
```

## Roblox (`../../roblox/`)
- `kumo_v9_roblox.fbx`: personagem (malha + esqueleto, textura embutida).
- `anim/Kumo_<Ação>.fbx`: uma animação por arquivo, já "assada" nos ossos (IK, cabeça estável e corretivos viram chaves).
- `roblox.json`: 10.696 triângulos, no máximo 4 ossos por vértice, 99 ossos no arquivo; reimportado no Blender, cada FBX
  volta igual ao original (erro 0,0 mm no quadro do meio). Ainda não testado dentro do Roblox Studio.

## Instagram (`instagram/`)
1080×1350 (4:5), luz de três pontos, fundo liso. `*_alfa.png` tem fundo transparente para compor arte 2D por cima.

Referências usadas: `blender-agent-studio` (fases, âncoras de contato, medir deriva, renderizar quadros-chave),
`blender-skills` (animation: ciclos e loops; export-pipeline: FBX; lighting/rendering: três pontos).
