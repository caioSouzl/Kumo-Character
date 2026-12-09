# Correções de boca e língua do Kumo (09/12, versão aprovada)

O modelo corrigido **já está na branch do modelo** (`ccr-effd73df-g3h6ol`, commit `e597f0d`):
`kumo-3d-rodin/v6-dev/movimento/kumo_v8_movimento.blend`, refeito a partir da versão com
dedos arredondados e limites das juntas (648d79d). Os arquivos do jogo (`jogo/`) e da
Central (`central/kumo_central.glb`) foram regerados com ele. Esta pasta guarda só o script
que aplica as correções; os módulos ficam em `blender/finish/`.

1. **Boca (a que o Caio aprovou).** A costura dos lábios fica: fechada, a boca é a do modelo
   original, sem fresta escura. Ela está presa ao osso `labio_costura`, que encolhe a zero
   quando a mandíbula abre mais de 1,5°, então aberta não vira parede de pele. Funciona no
   glTF/FBX (gravado nas animações) e na Central (mesma conta no código).
2. **Língua.** Engrossa até 1,5x ao esticar, a ponta vira um bulbo (até 1,9x) e o meio faz
   um arco leve. Em repouso nada muda.
3. **Boca aberta sem pedaços verdes.** O verso das pálpebras, visto pelo oco da cabeça,
   passa a usar a cor do interior da boca. Só as faces que nunca aparecem com a boca fechada
   (em qualquer piscada) mudam: a boca fechada fica idêntica.

Refazer a partir do modelo original (use um `--out` diferente do arquivo de entrada):

```bash
blender kumo_v8_movimento.blend -b --python kumo-modelo-corrigido/aplicar_correcoes.py -- \
    --out novo.blend
```

Depois, para gerar o jogo e a Central, rode o `src/exportar.py` da branch do modelo.
