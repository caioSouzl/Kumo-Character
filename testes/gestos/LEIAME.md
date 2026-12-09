# Gestos do Kumo (09/12)

**Cotovelo corrigido.** O gesto antigo dobrava o antebraço em Z, que o rig trava em ±25°,
e o braço ficava reto. `blender/finish/poses.py` leva a mão até um alvo com o IK do
Blender (respeitando os limites de cada osso) e grava o resultado como chaves, sem
constraint: exporta para o jogo como qualquer ação.

- `poses.png`: Pensando, Oi, Apontar, Comemorar, Ombros, Surpresa (ações `Pose_*`)
- `gesto_oi.mp4` (2 s) e `gesto_pensando.mp4` (2,5 s): ações `Gesto_Oi` e `Gesto_Pensando`
- `kumo_gestos_hyperframes.mp4`: teste de composição no HyperFrames (oi → pensando →
  troca de cor), projeto em `hyperframes/` (`npx hyperframes render`)

```bash
blender -b kumo_v8_movimento.blend --python blender/finish/render_kumo.py -- \
    --out <pasta> --repo <clone do modelo> --gestos --action Gesto_Oi --anim
```

Braço curto: a mão alcança o queixo e a frente do rosto, mas o topo da cabeça não.
Braço apontado para a câmera some em escorço; as poses miram para o lado da câmera.
