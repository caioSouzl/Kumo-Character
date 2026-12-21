# Referências de vídeo analisadas com o rea-video

Pasta por vídeo, com o `VIDEO.md` (visão geral), `storyboard.jpg` e `video/` (linha do tempo, ritmo, legendas, som, plano de refazer).
Não guardamos o vídeo, o áudio nem os frames originais: são de terceiros.

## Como foi gerado (teste de 21/12/2026)

Ferramenta: rea-video (JuneYaooo/rea-video, Apache-2.0). Modo offline, sem modelo de visão.

```bash
git clone --depth 1 https://github.com/JuneYaooo/rea-video.git && cd rea-video
python3 -m venv venv && ./venv/bin/pip install -e ".[ocr]"
./venv/bin/pip uninstall -y opencv-python; ./venv/bin/pip install --force-reinstall --no-deps "opencv-python-headless>=4.8,<5"
./venv/bin/rea-video prefs lang en
./venv/bin/rea-video decompose video.mp4 -o out/nome --lang en
```

Um vídeo de 97 s levou ~7 min em CPU. Baixa ~220 MB de modelos de áudio na primeira vez.

## Limites (ler antes de confiar)

- Sem modelo de visão a confiança foi 58%. Os rótulos "3D render / code render / screen capture" são palpite por estatística de pixel. Exemplo: o plano #3 saiu como "screen capture 31%", mas é um efeito de digitação sobre fundo texturizado.
- A voz saiu como "TTS feminina": errado. O autor diz que é a própria voz clonada.
- OCR leu "米" onde há o logo da Claude. Conferir texto sempre a olho.
- Os números de timing (cortes, transições, quantidade de legendas e efeitos) são medidos e confiáveis.
- O detector de rosto não baixou (403 no proxy); não afetou este vídeo.
