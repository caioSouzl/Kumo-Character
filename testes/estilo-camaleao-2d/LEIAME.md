# Teste 2D · camaleão "para, balança, estala"

Vídeo: `teste_camaleao_2d.mp4` (96 quadros, 24 qps, 4 s, em loop). `folha.png` mostra a sequência; `planilha.png` mostra a curva de tempo.

Usa a mesma arte e o mesmo rig da animação 2 (`../../animacao-2d/`), copiados aqui para não tocar nela. Mesmo estilo do teste 3D (`../estilo-camaleao/`):
- o corpo anda em 2 quadros, e o bote (quadros 36 a 50) vai em 1;
- cabeça para e balança, e o bote é a virada de 14° com estalo;
- olhos chegam 2 quadros antes da cabeça em cada virada;
- piscada em cada virada;
- cauda serve de contrapeso, e o braço abre no bote.

Para refazer: `python3 src/teste_camaleao.py camadas <pasta>` (a planilha sai antes com `--so-planilha`). Depois `ffmpeg -framerate 24 -i <pasta>/quadros/q%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 teste.mp4`.

## Situação (primeira versão)
- A conferência da planilha (`planilha.py`) ainda acusa 14 pontos: piscadas de 1 quadro fechado (regra pede 2), olhadas de 1 quadro (a amostragem em 2 quadros não as deixa durar 3) e olhos que não lideram o bote de 42.
- A pálpebra fechada é uma elipse verde lisa, sem contorno. Lê como olho fechado, mas fica dura: falta desenhar a borda com as cores da folha de expressões.
- O quadro do bote (42) ainda não tem o arrasto de cabeça e braço da animação 2.

Nada disso foi corrigido nesta versão.
