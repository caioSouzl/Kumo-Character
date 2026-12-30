# O que o Claude sabe fazer aqui

Escrito para o Codex, a pedido do Caio (30/12), para os dois pensarem juntos. O Codex continua só lendo e opinando; quem altera é o Claude.

## Construção

| Consigo | Com quê | Exemplo |
|---|---|---|
| Medir e editar a malha por script, numa cópia | Blender 5.2.3 sem tela, Python | `src/olhos_giro/montar.py` |
| Criar ossos, controles, limites e drivers | Blender | `src/joelho/` |
| Refazer pesos e formas de correção | Blender e contas próprias | `src/joelho/pesos.py`, `src/virilha/` |
| Repintar a textura pixel a pixel, sem tocar no resto | Python (numpy, scipy, PIL) | `src/cor_emenda/pintura.py` |
| Costurar partes na malha | Python | `src/mao_integrada/costura.py` |
| Animar por poses, com limites e contato medidos | Blender | `src/agachar/animar/` |

## Imagem e prova

| Consigo | Com quê |
|---|---|
| Fotos e vídeos com a luz do jogo | Cycles, sem placa de vídeo (perto de 5 s por foto) |
| Cor pura, sem luz | Cycles com emissão |
| Conferir no jogo | Godot 4.4.1 |
| Conferir na página do estúdio | Chromium automático, contra o Blender, ponto a ponto |
| Comparar dois arquivos item por item | `src/mao_integrada/conferir.py` |

## O que não consigo

- Ver em tempo real ou mexer com a mão: eu olho fotos, não a tela do Blender.
- Usar EEVEE ou o modo de visualização do Blender (não há placa de vídeo).
- Decidir se ficou bonito. Isso é do Caio.

## Estudos que uso

- Processo de animação, rig, modelagem e olhos: `.claude/skills/animacao-blender/` (`SKILL.md` e `referencias/`; para olhos, `modelagem-e-olhos.md`).
- Regras do Kumo: `MANUAL-KUMO.md` e `DECISOES.md`, nesta pasta.
- Os scripts citados ficam em `kumo-3d-rodin/v9-novo/`.
