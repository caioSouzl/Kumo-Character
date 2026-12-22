# Teste 2D no Stretchy Studio · camaleão "para, balança, estala"

Mesmo personagem (camadas de `../estilo-camaleao-2d/camadas/`) e mesmas curvas de tempo do teste de rig (`poses.json`, gerado de `../estilo-camaleao-2d/src/teste_camaleao.py`). Repositório usado: `caiosouzl/stretchystudio`, lido e rodado sem alterações.

Arquivos:
- `build.mjs`: monta `kumo_camaleao.stretch` (ZIP com `project.json` e as 6 camadas). Hierarquia: `tronco` (corpo, com a cauda) → `braço E`, `braço D` e `cabeça` (com as íris), cada um com pivô no ombro/pescoço.
- `render.cjs`: abre o editor do Stretchy (dev server local, `npx vite --port 5180` dentro de `stretchystudio`), carrega o `.stretch` pelo input de arquivo e captura um quadro por vez do canvas.
- `kumo_stretch_2d.mp4`: 96 quadros, 24 qps, 4 s. `folha.png`: 16 quadros.

O que o teste tem: cabeça com as viradas do teste, braços em oposição à cabeça, corpo subindo, esticando e achatando no bote, e íris se mexendo com o olhar.

O que não tem (limites do rig neste teste):
- Piscadas: não há pálpebra nas camadas, então não entram.
- Cauda: a ponta se move só junto com o corpo. Não tem o gesto curvo do teste de rig.
- Íris: deslocar a íris pode deixá-la fora do olho, porque o Stretchy não tem máscara como o `rig2d`.
- Os quadros foram gerados com uma curva por quadro, sem a amostragem em 2 quadros do teste de rig.

Para refazer: `node build.mjs` (com `jszip` instalado), depois `node render.cjs <caminho>/kumo_camaleao.stretch <pasta> all` com o Stretchy rodando em `localhost:5180`, e `ffmpeg -framerate 24 -i <pasta>/f%03d.png -c:v libx264 -pix_fmt yuv420p -crf 18 kumo_stretch_2d.mp4`.
