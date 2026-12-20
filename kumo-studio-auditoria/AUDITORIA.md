# Kumo Studio · P1 Auditoria (20/12/2026)

Levantamento do que já existe antes de construir a central de produção. Nada foi alterado nos repositórios.

## 1. Onde está o Kumo hoje

Um repositório só, **caioSouzl/Kumo-Character**, dividido em 8 branches. Não existem repos `kumo-3d-rodin` nem `kumo-3d-toon` separados: são pastas.

| Branch | Conteúdo | Situação |
|---|---|---|
| `ccr-effd73df-g3h6ol` | Modelo oficial: `kumo-3d-rodin/` (v6-dev, v8 movimento, **v9-novo**), Central, Estúdio, `animacao-2d/`, `character-model-sheet/`, `estudos-animacao/`, `projetos/`, skills `.claude/` | **Principal e ativo** (último commit 19/12, V9-O etapa 6) |
| `ccr-867b61b8-yk8y8d` | Chromatic Shift, `render_kumo.py`, `poses.py` (IK), teste de gestos HyperFrames | Pronto, testado (sessão atual) |
| `ccr-00a2fb44-4wynbs` | `conteudo/`: marca, cartilha, formatos, carrosséis, **regras de vídeo vertical** (`video.md`), `igslides.sh` | Pronto, referência de direção |
| `ccr-fadad29d-k2zr16` | `brand/`: lettering e assinatura | Pronto |
| `ccr-ce4a4ada-3zk57f` | Jogo Godot "Ciberespaço" | Experimental |
| `ccr-98a3697c-37bozi` | Kumo Pizzaria (removida; cópia em `projetos/jogo/`) | Arquivado |
| `ccr-60e745b2-8vy9y7` | Versão antiga de rodin/toon + skill `compactar` | Superado pelo effd73df |
| `main` | Jogo base Godot + docs | Desatualizado |

### Versões do modelo (ponto de atenção)
- **v8** (`kumo_v8_movimento.blend`, jogo `kumo_v8_jogo.*`): boca aprovada, Chromatic Shift, gestos com IK.
- **v9-novo**: `V9-R` (Roblox) e **`V9-O` (oficial para mídia social)**, com referência protegida `e1e5`.
- O Chromatic Shift e os gestos foram feitos no v8. Para vídeos novos, falta decidir se migram para o V9-O.

## 2. Ferramentas do Kumo que já existem

| Peça | O que faz | Situação |
|---|---|---|
| **Central** (artifact, `kumo-central/`) | Pose, mãos, rosto, animação, componentes, 20 versões, **9 etapas / 46 tarefas**, fila de pedidos para o Claude, assistente | Pronta no celular. Versão publicada ainda sem a costura dos lábios |
| Estúdio (artifact antigo, `kumo-studio/`) | Posar e animar no navegador | Substituído pela Central |
| `render_kumo.py` | Render headless: ação, quadro, closeup, Chromatic Shift, gestos | Pronto |
| `poses.py` | 6 poses + 2 gestos com IK (cotovelo correto) | Pronto |
| `chromatic_shift.py` + `exportar_godot.py` + shader Godot | Efeito de cor, vídeo e jogo | Blender pronto; Godot sem teste |
| Skills `.claude/`: `animacao-blender`, `hyper3d-rodin`, `compactar` | Regras de boca, cauda, olhos, rig, posts | Prontas |
| `conteudo/video.md`, `formatos.md`, `marca.md` | Zona segura, legenda, olhos a 21% da altura | Prontas |
| `estudos-animacao/` (pesquisa, tempo, gestos) | Base teórica de animação | Pronta |

## 3. Ferramentas externas, por módulo da proposta

| Módulo do Kumo Studio | Ferramenta | Testada com o Kumo? |
|---|---|---|
| Direção criativa e roteiro | **lemo-opuscar** (método `DIRECTOR.md`, tratamento com 3 estruturas, 66 estilos), **cinetic** (3 conceitos, 273 técnicas com tempos) | Não |
| Biblioteca de transições e movimentos | **cinetic** (14 categorias), **motion-prompt** (nomes de movimentos com exemplo), GSAP | Não |
| Animação 3D | Blender 5.2.3 headless + scripts acima; blender-mcp / claude-blender (precisam de Blender com interface) | Sim (headless) |
| Composição e edição | **HyperFrames** (HTML → vídeo), **Remotion**, **OpenMontage** (13 pipelines, incluindo `character-animation`) | HyperFrames sim; os outros não |
| Voz | ElevenLabs (conector disponível, gasta créditos), chatterbox, OmniVoice, VoiceStudio | Não. Os locais pedem GPU, e aqui não há |
| Legendas | faster-whisper | Não |
| Revisão | watch-skill (análise de vídeo), `hyperframes check` | Parcial |
| Finalização | FFmpeg | Sim |
| 2D | stretchystudio, coa_tools, DrawingSpinUp, `animacao-2d/` | Só o `animacao-2d/` |
| Mocap | SysMocap (app desktop com webcam) | Não; precisa de computador |
| Publicação | Canva (conector), `igslides.sh` | Fica para depois (Instagram) |

## 4. Sobreposições

- A **Central já é metade do Kumo Studio**: etapas/tarefas = fluxo de produção; versões = memória; fila de pedidos = ponte com o Claude; banco salvo = histórico.
- **cinetic e lemo-opuscar** fazem o "diretor criativo" e o "tratamento antes da produção". Não precisa reinventar.
- **HyperFrames, Remotion e OpenMontage** se sobrepõem na composição. Proposta: HyperFrames como padrão (já testado); OpenMontage só quando precisar do pipeline completo com checkpoints.
- O nome `kumo-studio` já existe (o Estúdio antigo, em `v6-dev/kumo-studio/`).

## 5. Riscos e bloqueios

1. **Branches espalhados**: o trabalho de vídeo (867b61b8) e o de conteúdo (00a2fb44) não estão no branch principal.
2. **Duas versões de modelo** (v8 e V9-O) em uso ao mesmo tempo.
3. **Outra sessão trabalha no V9-O** (commits de 19/12). Mexer no mesmo branch pode dar conflito.
4. Sem GPU aqui: voz e imagem locais (ComfyUI, TTS) ficam de fora. ElevenLabs funciona, mas cobra créditos.
5. Sem Godot aqui: o shader do jogo não foi rodado.
6. O Caio usa só o celular, então a interface tem de ser a Central (artifact), não apps de desktop.

## 6. Recomendação para a P2 (arquitetura)

- **Não criar um repo novo agora.** Montar o Kumo Studio como uma **nova área "Produção" dentro da Central**, que já roda no celular e já tem banco, etapas e fila.
- No repositório, uma pasta `producao/`, com:
  - o modelo do Prompt Master (7 módulos, em JSON e MD);
  - o esquema de cena (narrativa, personagem, câmera, ambiente, técnica, pose inicial e final, continuidade da cauda);
  - o catálogo de transições, tirado de cinetic e motion-prompt;
  - um tradutor de prompt por ferramenta: `render_kumo.py`, HyperFrames, OpenMontage, ElevenLabs.
- Fluxo de cada vídeo:
  1. Perguntas na Central;
  2. Prompt Master no banco;
  3. Claude lê na fila;
  4. Blender (poses, gestos, Chromatic Shift);
  5. HyperFrames (legenda, zona segura do `video.md`);
  6. revisão;
  7. MP4.
- Antes disso: juntar `867b61b8` e `00a2fb44` ao branch principal, e definir v8 ou V9-O para vídeo.
