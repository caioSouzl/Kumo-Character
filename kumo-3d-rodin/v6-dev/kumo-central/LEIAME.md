# Central do Kumo (página de teste)

Evolução do Estúdio do Kumo para uma central de desenvolvimento, feita em fases. O Estúdio original (`../kumo-studio/`) continua intacto até o Caio aprovar esta página.

O modelo é o GLB do Kumo em movimento (`../movimento/central/kumo_central.glb`, publicado como `kumo.wasm`), com os olhos em calota, a cauda nova, os corretivos e as animações. Sem ele, a página usa o do Estúdio (`../kumo-studio/kumo.glb`), com os olhos antigos.

## O v9 oficial (e1e16)
O e1e16 é o e1e15 com a língua (peça `Kumo_Lingua`). Os controles de língua da aba Rosto agora valem no v9, e o contorno de desenho passa por ela (`../../v9-novo/V9-O/correcao/lingua/incorporacao/REGISTRO_E1E16.md`).
O e1e15 é o e1e14 com o giro da cauda corrigido em cinco animações (`../../v9-novo/V9-O/correcao/cauda_salto/incorporacao/REGISTRO_E1E15.md`).
Os olhos giram por dentro e o olhar salta como o humano (`olharV9`, mesmas contas de `v9-novo/src/olhar_vivo/olhar.gd`). Se os limites dos olhos mudarem no `.blend`, atualizar `OLHAR9` na página.
A cabeça acompanha os olhos (`cabecaPara`, mesmos números de `v9-novo/src/olhar_vivo/cabeca.py`): o giro entra só na hora de desenhar, e o botão "Cabeça acompanha" desliga.
Contorno e troca de cor (aba Pose, `ESTILO`): camadas por cima do modelo, com `estilo_v9.json`, gerado por `v9-novo/src/estilo/exportar_estilo.py`. Se a malha do v9 mudar, refazer o arquivo.

## Fase 1 (feita): reorganização visual e navegação
- **Barra de visualização:**
  - vistas (padrão, frente, lado, costas, cima);
  - perspectiva ou ortográfica;
  - modo de exibição (material, sólido, aramado);
  - enquadrar;
  - tema (sistema, claro, escuro).
- **Abas por assunto:** Pose, Mãos, Rosto (olhos, boca e língua), Animação, Projeto (troca com o Blender e opções).
- **Novo:** controles de boca e língua, com a animação "Lançar a língua". A língua segue as mesmas contas do `.blend`.
- **Mantido:** tudo o que o Estúdio fazia (pose, puxar mão ou pé, mãos, cauda, olhos, losangos, ombro automático, linha do tempo, copiar para o Blender).

## Testes da Fase 1
Navegador automático, em tela de computador e de celular:
- sem erros de script;
- vistas, ortográfica, sólido, aramado e tema trocam;
- boca e língua entram na pose copiada;
- ombro automático, losangos e pontos de articulação continuam funcionando.

## Problemas conhecidos
- Com a boca aberta, o contorno marrom aparece esticado em volta da abertura: o contorno do modelo ainda não foi cortado na boca.
- (09/12) A costura dos lábios agora é o osso `labio_costura`: a página o encolhe a zero com a boca aberta (mesma conta do `.blend`). A língua segue as contas novas (engrossa, bulbo, arco).

## Fase 2 (feita): componentes e versões
- **Aba Componentes:** as peças reais do modelo, em 7 grupos.
  - Corpo: uma malha só, dividida em 12 regiões pelos ossos.
  - Olho esquerdo e olho direito: 9 camadas cada.
  - Boca e língua.
  - Contorno.
  - Esqueleto.
  - Materiais e texturas.
  - Ações: selecionar (mostra a ficha e foca a câmera), ocultar ou exibir (só as peças de verdade), e travar.
  - As cristas aparecem como pintura na textura, porque não são peças.
- **Aba Versões:** 20 versões registradas, cada uma com situação, data, descrição, alterações, testes, arquivos e relatório. Duas versões podem ser comparadas lado a lado pela imagem.
  - A lista vem de `versoes.json`, gerado por `gerar_versoes.py` a partir das pastas reais.
  - Para atualizar: editar a lista no script, rodar e publicar de novo.
- **Correção:** o painel agora rola por dentro, sem empurrar o palco.
- **Testes:** em tela de celular, sem erros de script:
  - seleção, ficha, trava (a cauda travada recusa a seleção) e ocultar o contorno;
  - 20 versões carregadas;
  - comparação de duas versões.
- **Limites:**
  - ocultar e travar valem só na tela, e voltam ao normal ao recarregar;
  - a comparação é por imagem, não por modelo 3D;
  - a situação de cada versão foi tirada dos relatórios e do `DECISOES.md`, e o Caio deve corrigir o que estiver errado.


## Fase 3 (feita): etapas e tarefas
- **Aba Etapas:** 9 etapas do projeto (Modelagem até Exportação) com 46 tarefas.
  - Situações: pendente, em andamento, aguardando aprovação e feita. Um toque na tarefa troca a situação.
  - Cada etapa mostra o percentual (tarefas feitas sobre o total); o resumo mostra 4 números.
  - Formulários para criar tarefa e etapa nova.
- **Dados salvos de verdade:** ficam no banco da própria página (coleções `etapas` e `tarefas`) e atualizam ao vivo.
  - Só o dono (Caio) pode escrever; quem só vê o link pode ler, mas não altera.
  - Situação inicial: 26 feitas, 1 em andamento, 19 pendentes.
- **Testes:**
  - página testada no celular com banco de teste: contagens e troca de situação certas, sem erros de script;
  - banco real conferido: 9 etapas e 46 tarefas lidas como visitante;
  - escrita como visitante recusada pelo banco (regra de dono funcionando).
- **Limites:** a lista de tarefas não se atualiza sozinha a partir do repositório; quem muda é o Caio na página (ou eu, quando ele pedir).

## Fase 4 (feita): assistente e fila de pedidos
- **Aba Assistente:** conversa com o Claude dentro da Central.
  - A cada mensagem ele recebe o estado da tela: aba aberta, componente escolhido, articulações fora do repouso, rosto, quadros da animação, etapas e tarefas, versões e a fila.
  - Pode mexer na pose, no rosto e nas poses prontas **só na tela** (tudo volta com Desfazer). Abaixo da resposta aparece o que ele mexeu.
  - Não abre arquivos, não usa o Blender e não altera o projeto. Quando o pedido exige isso, ele mostra um **rascunho de pedido**; só entra na fila quando o Caio toca em "Adicionar à fila".
  - Usa a conta do claude.ai de quem está vendo (sem chave de API na página). Na primeira pergunta o claude.ai pede permissão.
- **Fila de pedidos** (coleção `pedidos` no banco da página):
  - situações: novo, lido, em andamento, feito, recusado;
  - pedido que mexeria nos arquivos oficiais tem a caixa "Autorizo…", desmarcada por padrão;
  - o Claude Code lê a fila quando o Caio pede na conversa e escreve a resposta no pedido. A página não chama o Claude Code sozinha.
  - só o dono escreve; quem só vê, lê.
- **Testes:** no celular, com um Claude simulado: o contexto chegou completo; girar o braço, abrir a boca, articulação inexistente recusada, rascunho com aviso de arquivo oficial, adicionar à fila, autorizar, trocar situação, pedido escrito à mão, Desfazer, sem rolagem lateral e sem erros. No banco real: escrita de visitante recusada.
- **Limites:** a conversa some ao recarregar a página; o assistente não vê as imagens do palco; cada pergunta gasta o uso do claude.ai de quem pergunta.

## Fase 5 (feita): botões próprios, layouts e atalhos
- **Aba Personalizar:**
  - **Meus botões:** cada botão guarda a pose atual (corpo, mãos e rosto), a vista atual (câmera e modo) ou a animação atual. Tem nome, cor, tecla opcional e pode ficar na barra do palco. Dá para usar, mudar a ordem, regravar, renomear, tirar da barra e apagar.
  - **Layouts:** escolhem as abas que aparecem, a aba que abre, o tamanho do palco no celular, o lado do painel no computador e quais barras aparecem. São 4 prontos (Completo, Rosto, Animação, Revisão), e o Caio pode salvar os dele. O layout em uso fica lembrado em cada aparelho. A aba Personalizar nunca some.
  - **Atalhos de teclado:** Esc, Espaço, K, Ctrl+Z e Ctrl+Y, F (enquadrar), O (ortográfica), M (modo), 1 a 5 (vistas), L (próximo layout) e as teclas dos botões.
- **Barra do palco:** troca de layout e os botões marcados. No celular, faz o papel dos atalhos.
- **Assistente:** vê os botões e o layout em uso e pode apertar um botão com `usar_botao`, só na tela.
- **Dados:** coleções `botoes` e `layouts` no banco da página. Só o dono escreve; quem só vê, lê.
- **Correções:** os losangos da linha do tempo ficavam enormes no celular; a aba aberta agora rola para a vista; o sublinhado deixou de ficar preso na aba tocada.
- **Testes:** no celular (Pixel 7) com banco simulado, sem erros de script:
  - criar botão de pose, de vista e de animação;
  - recusa de tecla reservada e de animação sem quadros;
  - usar pela barra;
  - trocar a ordem;
  - os 4 layouts prontos, salvar um layout próprio;
  - sem rolagem lateral.
- **Limites:** os ajustes no editor de layout valem só na tela até serem salvos; um botão de animação aceita até cerca de 200 mil caracteres de dados.

## Olhos novos (22/11)
- **O modelo da página tem os olhos novos:** a arte do Caio, numa superfície só por olho, com íris e pupila por decal.
- **Olhar:** a página refaz a conta do rig do Blender:
  - o alvo anda com `controle_olhar`;
  - o osso do olho mira o alvo;
  - o decal gira com o osso.
  - Conferido contra o Blender em 3 direções do olhar: diferença de 0,000001 nas matrizes.
- **Losangos do olhar:** ficam no ponto em que a íris descansa e seguem a cabeça.
- **Sólido e aramado:** os olhos agora também trocam (antes ficavam com o material).
- **Componentes:** cada olho aparece como uma peça só, mais as pálpebras.
- **Versões:** entrou "Olhos novos (arte do Caio)" como atual.
- **Testes:** no celular (Pixel 7) e no computador, sem erros de script e sem rolagem lateral.


## Olhos em calota (25/11)
- **O modelo da página tem os olhos em calota:** o globo é uma esfera presa ao osso do olho e gira inteiro.
- **Olhar:** a página faz a conta do rig do Blender:
  - o alvo anda com `controle_olhar`;
  - o osso `olho.L/.R` gira para mirar o alvo.
  - Números de `../olhos-novos/calota/central/olhar.json`.
- **Losangos do olhar:** ficam no centro da pupila e acompanham a pupila até o olhar máximo.
- **Decal:** o shader do decal saiu da página; não há mais texturas separadas em `olhos/`.
- **Componentes:** cada olho mostra globo, pele em volta, faixa da borda, tampa da boca e pálpebras.
- **Versões:** entrou "Olhos em calota" como atual; "Olhos novos (decal)" passou a substituída.

## Kumo em movimento (26/11)
- **Modelo:** `../movimento/central/kumo_central.glb`. Relatório em `../movimento/RELATORIO.md`.
- **Losangos de piscar:** em cima de cada olho. Arrastar para baixo fecha a pálpebra; dois toques abrem ou fecham de uma vez.
- **Animações do Kumo** (aba Animação): Caminhar, Correr, Pular, Abrir a boca e Lançar a língua, tocadas direto do arquivo do jogo. "Parar e voltar à pose" devolve a pose de antes.
- **Cauda:** 26 ossos. "Enrolar" para a esquerda estica até a reta; para a direita, enrola mais. "Abanar" balança de lado.
- **Corretivos:** os ossos `corr_*` andam sozinhos conforme a cabeça e o tronco giram. A conta é a mesma do Blender (diferença de 0 mm contra o pulo gravado).
- **Pontos:** os ossos mecânicos (`corr_*`, `pe_ik`, `joelho`, `MCH_*`) não têm ponto no palco.
- **Pálpebras embaixo da mandíbula (26/11):**
  - a página ainda tinha uma regra dos olhos antigos em camadas, que desenhava as peças "Palpebra" e "Iris" por cima de tudo, atravessando a pele;
  - agora essa regra vale só para o modelo antigo do Estúdio;
  - os olhos em calota usam a profundidade normal, e vistos de baixo não aparecem mais.

## Aba Kumo v9 e marcação da boca (13/12)
- **Aba Kumo v9:** com ela aberta, o palco mostra o modelo novo (`kumo_v9_O.wasm` = `../../v9-novo/central/kumo_v9_O.glb`, o V9-O exportado de `v9-novo/V9-O/kumo_v9_O.blend` por `v9-novo/central/exportar_central.py`; o `kumo_v9.glb` anterior fica como cópia). Nas outras abas volta o Kumo antigo, sem mudança.
  - réguas de abrir a boca e piscar (tiradas das ações `Boca_Abrir` e `Piscar` do arquivo);
  - as 10 ações do v9 (piscar, boca, língua, cauda, caminhar, correr, pular, apresentação);
  - "Ver o rosto" e "Ver o corpo".
- **Marcar a boca:** o Caio toca no Kumo para marcar a **linha do corte** (de um canto ao outro) e a **área da boca** (contorno). A linha cinza é o corte atual do modelo. "Salvar marcação" grava em `boca_marcas/atual` (e uma cópia com a data) no banco da página; só o dono grava.
  - Coordenadas do Blender (x, y, z), em metros.
  - Para usar: baixar o documento como JSON e rodar `MARCAS=<json> blender -b v9-novo/estudo/boca/v9_antes_da_boca.blend --python v9-novo/src/boca.py -- <saida> <ficha>` (a linha marcada substitui a curva; fora da área nada é cortado nem vai para a mandíbula).
- **Testes:** celular (412 px), sem erros de script e sem rolagem lateral: troca de modelo, marcação de 3 pontos na linha (caíram em z ≈ 1,31, na linha do lábio), boca aberta pela régua, volta ao Kumo antigo. Banco: gravação de visitante recusada.

## Entrada com as versões (13/12)

A Central abre numa tela de entrada com as versões do Kumo (v9 novo e v8 em movimento). O modelo escolhido vale para todas as abas. "Trocar modelo", no alto do palco, recarrega a página e volta à entrada.

No v9: o piscar (régua e "Piscar os dois") mistura o repouso das pálpebras com a pose fechada tirada da ação Piscar; a boca usa a mandíbula como no v8; olhar e língua ficam escondidos (as contas são do v8). A aba "Marcar boca" só aparece no v9 e marca sobre o próprio modelo carregado.

## Oficial e1e9 no v9 (26/12)

- **Modelo:** `kumo_v9_O_e1e9.wasm` = `../../v9-novo/central/kumo_v9_O_e1e9.glb`, exportado de `kumo_v9_O_corrigido_e1e9.blend` por `v9-novo/central/exportar_central.py`. Até aqui a página no ar usava o `kumo_v9.wasm`, de 14/12.
- **Regras do v9 na página (`V9`):** formas, limites e ossos corretivos, gerados por `v9-novo/central/dados_da_pagina.py`. Ao trocar o oficial, exportar o GLB, rodar esse script e substituir o `V9` no `index.html`. As regras do v8 não mudaram.
- **Joelho:** a página gira o osso `joelho_extra` pela metade da canela e refaz as 18 formas. Nas animações do arquivo, tudo já vem gravado.
- **Animações:** as 43 aparecem, em grupos. O v8 continua com os mesmos botões de antes.
- **Botão Agachado (só no v9):** usa a pose do estudo `joelho/passo3/poses.json`. Para isso, as poses agora guardam também o deslocamento do quadril.
- **Testes:** contra o Blender, até 0,03 mm; detalhes em `v9-novo/V9-O/correcao/joelho/incorporacao/REGISTRO_E1E9.md`.

## Oficial e1e10 no v9 (27/12)

- **Modelo:** `kumo_v9_O_e1e10.wasm` = `../../v9-novo/central/kumo_v9_O_e1e10.glb`. O `V9` do `index.html` ganhou a forma `Corr_virilha.R`; o resto das regras é igual.
- **Testes:** os mesmos do e1e9, contra o Blender, até 0,03 mm.

## Oficial e1e11 no v9 (28/12)

- **Modelo:** `kumo_v9_O_e1e11.wasm` = `../../v9-novo/central/kumo_v9_O_e1e11.glb`. As regras do `V9` no `index.html` são as mesmas do e1e10.
- **Animação:** entrou a `O_Agachar_2`, com a marca "novo" no botão. A antiga continua na lista.
- **Testes:** os mesmos do e1e10, contra o Blender, até 0,03 mm.

## Oficial e1e12 no v9 (29/12)

- **Modelo:** `kumo_v9_O_e1e12.wasm` = `../../v9-novo/central/kumo_v9_O_e1e12.glb`. As regras do `V9` no `index.html` são as mesmas do e1e11.
- **Animações:** `Comemorar` e `Cair` têm a marca "corrigido" no botão.
- **Testes:** contra o Blender, até 0,012 mm.
- **Corrigido em 30/12:** na aba Mãos, "Abrir" juntava os dedos da mão direita. No v9, agora afasta igual nas duas mãos. O v8 continua como era.

## Oficial e1e13 no v9 (30/12)

- **Modelo:** `kumo_v9_O_e1e13.wasm` = `../../v9-novo/central/kumo_v9_O_e1e13.glb`. Só muda a pintura da mão esquerda.
- **Testes:** contra o Blender, até 0,012 mm.
