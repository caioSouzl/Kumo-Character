# Kumo v8 com as correções de 04/12

`kumo_v8_movimento.blend` é uma cópia do arquivo da branch `ccr-effd73df-g3h6ol`
(`kumo-3d-rodin/v6-dev/movimento/kumo_v8_movimento.blend`), com duas correções
aprovadas pelo Caio. O original não foi alterado.

1. **Boca colada.** Na linha do lábio havia ~53 faces sem largura que esticavam de 10
   a 23 vezes quando a boca abria e viravam uma parede de pele na frente do focinho.
   Foram apagadas, e os vértices da borda seguem só um lábio. Pele: 6668 → 6615 faces.
2. **Língua.** Antes os drivers a afinavam até 60% ao esticar (~2,5 m em linha reta).
   Agora ela engrossa até 1,5x, a ponta vira um bulbo (até 1,9x) e o meio faz um arco
   leve. Em repouso nada muda: ela continua cabendo na boca.

Refazer a partir do original:

```bash
blender kumo_v8_movimento.blend -b --python kumo-modelo-corrigido/aplicar_correcoes.py -- \
    --out kumo-modelo-corrigido/kumo_v8_movimento.blend
```

Falta: os arquivos do jogo (`jogo/kumo_v8_jogo.*` e `central/kumo_central.glb`) são
gerados pelo `src/exportar.py` da branch do modelo e ainda não foram refeitos.
