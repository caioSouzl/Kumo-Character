# Correções de boca e língua do Kumo (04/12)

O modelo corrigido **já está na branch do modelo** (`ccr-effd73df-g3h6ol`):
`kumo-3d-rodin/v6-dev/movimento/kumo_v8_movimento.blend` (commit `af044a6`), em cima da
versão com dedos arredondados e limites das juntas. Esta pasta só guarda o script que
aplica as correções; os módulos ficam em `blender/finish/`.

1. **Boca colada.** Na linha do lábio havia 53 faces sem largura que esticavam de 10 a 23
   vezes quando a boca abria e viravam uma parede de pele na frente do focinho. Foram
   apagadas e as duas fileiras de vértices da costura foram soldadas em repouso.
2. **Língua.** Antes os drivers a afinavam até 60% ao esticar (~2,5 m em linha reta).
   Agora ela engrossa até 1,5x, a ponta vira um bulbo (até 1,9x) e o meio faz um arco leve.
   Em repouso nada muda.

Refazer a partir de qualquer versão do modelo (use um `--out` diferente do arquivo de entrada):

```bash
blender kumo_v8_movimento.blend -b --python kumo-modelo-corrigido/aplicar_correcoes.py -- \
    --out novo.blend
```

Falta: os arquivos do jogo (`jogo/kumo_v8_jogo.*` e `central/kumo_central.glb`) são gerados
pelo `src/exportar.py` da branch do modelo e ainda não foram refeitos.
