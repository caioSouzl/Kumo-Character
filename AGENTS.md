# Kumo: instruções para agentes

Este repositório guarda o Kumo, um camaleão 3D: modelo, esqueleto (rig), animações e estudos. O dono é o Caio, e a aprovação visual é sempre dele.

## Quem faz o quê

| Quem | Papel |
|---|---|
| Caio | Decide e aprova |
| Claude | Altera os arquivos, em cópias experimentais |
| Codex | Só revisa: lê, comenta e aponta erros |

Codex: não altere arquivos, não crie commits, não abra pull requests e não junte nada à `main`. Se achar um erro, explique onde está e como corrigir. Quem corrige é o Claude, depois que o Caio concordar.

Escreva em português do Brasil, curto e direto, em linguagem simples. O Caio não é programador.

## O que está congelado

- **Modelo oficial (e1e16):** `kumo-3d-rodin/v9-novo/V9-O/correcao/kumo_v9_O_corrigido_e1e16.blend`, md5 `204a2a11f01582d9503b059a08f03f85`.
- **Oficiais anteriores, guardados na mesma pasta:** `kumo_v9_O_corrigido_e1e15.blend`, md5 `0d7dd5117c98a1a1c3565a873ab77d3c`, `kumo_v9_O_corrigido_e1e14.blend`, md5 `5c1208c54dfe2f7e180f1fe8d1bbd63b`, `kumo_v9_O_corrigido_e1e13.blend`, md5 `2576ec09f8ea9a7f8c27df78012a42f7`, `kumo_v9_O_corrigido_e1e12.blend`, md5 `ce9a97271215d00563063fc59b770e76`, `kumo_v9_O_corrigido_e1e11.blend`, md5 `227e64d64007f1b7341c12524e50d42b`, `kumo_v9_O_corrigido_e1e10.blend`, md5 `ba29a7ba9d5db93b85820846bfa25f55`, `kumo_v9_O_corrigido_e1e9.blend`, md5 `3a3a5c2a5788f7e0ff32855234b162c0`, `kumo_v9_O_corrigido_e1e8.blend`, md5 `fe19bb85ae2c7acc3795669e5ae68849`, `kumo_v9_O_corrigido_e1e7.blend`, md5 `6eb22982257fb59bd491c80fd5915682`, e `kumo_v9_O_corrigido_e1e6.blend`, md5 `9ab48cd424d56030b1ed147b5b597e55`.
- **G25, guardada:** `kumo-3d-rodin/v9-novo/V9-O/correcao/experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20_G25.blend`, md5 `ef2085e72428a078dbb2b30ddf81e57c`. A pele dela entrou no e1e8, mas o arquivo **não** é o oficial.
- **Cópia do vídeo, guardada:** `kumo_v9_O_exp_e1e7_pele_G25.blend`, na pasta da G25. É idêntica ao e1e8 e tem o mesmo md5.
- **Arquivos antigos:** na raiz, `sha256sum -c kumo-3d-rodin/auditoria/hashes-antes.sha256` precisa dar 27 OK.
- **Cauda:** os pesos da cauda e os 15 vértices de `thigh.L` não são alterados.
- **Aparência:** nenhuma animação muda o Kumo parado.
- **Passo 2 dos braços:** não começou e só começa com autorização do Caio. Não confundir com o passo 2 do joelho, que já está no oficial.
- **Cópias do joelho, guardadas na pasta `experimental`:** a do passo 1, `kumo_v9_O_exp_e1e8_joelho_1_osso.blend`, md5 `6b20a2539733378d22e1c8d7c16762d2`, a do passo 2, `kumo_v9_O_exp_e1e8_joelho_2_pe.blend`, md5 `0dded8bd6f58fdaf569669d8e955131d`, e a do passo 3, `kumo_v9_O_exp_e1e8_joelho_3_redondo.blend`, idêntica ao e1e9. **Cópia da virilha, guardada na mesma pasta:** `kumo_v9_O_exp_e1e9_virilha.blend`, idêntica ao e1e10. **Cópia do agachar, guardada na mesma pasta:** `kumo_v9_O_exp_e1e10_agachar.blend`, idêntica ao e1e11. **Cópias da mão e do braço, guardadas na mesma pasta:** `kumo_v9_O_exp_e1e11_mao_tres.blend`, md5 `619965a9c82818570d38747944a8ba40`, e `kumo_v9_O_exp_e1e11_mao_tres_braco.blend`, idêntica ao e1e12. **Cópia da cor da mão, guardada na mesma pasta:** `kumo_v9_O_exp_e1e12_cor_mao.blend`, idêntica ao e1e13. Cada passo novo grava outro arquivo.

## Onde ler antes de opinar

1. `estudos-animacao/DECISOES.md`: o que o Caio aprovou e o que está em aberto.
2. `estudos-animacao/MANUAL-KUMO.md`: o padrão técnico. O manual não autoriza nenhuma mudança.
3. `kumo-3d-rodin/v9-novo/V9-O/correcao/LEIAME.md`: o histórico das correções.
4. `estudos-animacao/FERRAMENTAS-CLAUDE.md`: o que o Claude consegue construir, fotografar e medir.

## Antes de construir

Vale para qualquer mudança de forma, pele ou animação do Kumo. Nasceu do julgamento de 31/12.

1. **Desenho fechado:** o Claude escreve em uma ou duas frases o que vai mudar e mostra uma imagem de referência. Só constrói depois do "sim" do Caio.
2. **Uma frente visual por vez:** não abre outra enquanto a anterior espera a resposta dele, a não ser que ele peça.
3. **Antes de entrar no oficial:** `src/conferir_tudo.py` passa, incluindo as trocas da animação que mudou.

## Registro de mudanças

O que o Claude fez, para o Codex acompanhar. A mais nova fica em cima. "Em avaliação" quer dizer que o Caio ainda não aprovou.

### 02/01: o Kumo para o Roblox, numa pasta separada (em avaliação)

- **O que o Caio autorizou:** fazer a versão para usar como skin no Roblox, em pasta própria, e chamar o Codex. As animações de sentar esperam.
- **O que foi feito:** primeira versão pronta, em `projetos/kumo-roblox/entrega/`: corpo simplificado e espelhado, rosto com 17 expressões e a cauda como acessório à parte.
- **O que mudou:** só `projetos/kumo-roblox/`. O oficial é apenas lido.
- **O que não foi testado:** o Roblox Studio, que só roda no computador do Caio.
- **Suas revisões do `c33e3ab` e do `93c236e`:** os cinco pontos foram atendidos. O modelo não mudou. Resultado, medidas e perguntas novas: `projetos/kumo-roblox/PLANO.md`.

### 01/01: duas poses para refazer o sentar (em avaliação)

- **O que o Caio autorizou:** começar a refazer as KQ numa cópia ("sim aprovado").
- **O que foi feito:** duas poses sentadas, num banquinho e no chão, para ele escolher antes da animação. Nenhum `.blend` mudou. Estudo: `kumo-3d-rodin/v9-novo/V9-O/correcao/kq/sentar/SENTAR.md`.

### 01/01: a língua entrou no oficial (e1e16)

- **O que o Caio autorizou:** "sim aprovado", em resposta à pergunta sobre a língua, o oficial, o estúdio e começar as KQ numa cópia.
- **O que mudou:** peça `Kumo_Lingua`, 14 ossos `lingua_*` e a mira. No estúdio, os controles de língua valem no v9 e o contorno passa por ela.
- **Conferência:** Blender, Godot e página iguais (0,0 mm), e `conferir_tudo.py` passou inteiro. Registro: `kumo-3d-rodin/v9-novo/V9-O/correcao/lingua/incorporacao/REGISTRO_E1E16.md`.

### 31/12: a língua que faltava, numa cópia (aprovada depois, entrada acima)

- **O que o Caio autorizou:** "Sim, pode seguir corrigindo os outros problemas". A língua entra só numa cópia até ele aprovar o vídeo.
- **Causa:** o v9 tinha os ossos da língua, mas não a peça. Os ossos estavam abaixo do chão da boca e fora do meio, e a mira não tinha efeito.
- **O que mudou na cópia:** peça `Kumo_Lingua`, 14 ossos `lingua_*` recolocados e `lingua_mira` em Euler. Pele, pesos, outros ossos e animações iguais.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/lingua/LINGUA.md`.

### 31/12: a cauda sem saltos entrou no oficial (e1e15)

- **O que o Caio autorizou:** "Sim, pode seguir corrigindo os outros problemas", em resposta à pergunta sobre aprovar a cauda nas três animações, incluir `Cauda_Irritada` e `Cauda_Alegre`, salvar no oficial e atualizar o estúdio.
- **O que mudou:** 520 curvas de giro da cauda, nessas cinco animações. O resto dos 21.763 itens é igual ao e1e14.
- **Conferência:** `conferir_tudo.py` passou inteiro, com Godot e estúdio. Registro: `kumo-3d-rodin/v9-novo/V9-O/correcao/cauda_salto/incorporacao/REGISTRO_E1E15.md`.
- **Fora do oficial:** o braço reto, ainda sem aprovação.

### 31/12: cauda sem saltos em três animações, numa cópia (aprovada depois, entrada acima)

- **O que o Caio autorizou:** "Sim, pode corrigir a cauda numa cópia", em resposta à pergunta sobre `Cauda_Contracao`, `Cauda_Curva` e `Cauda_Extensao`.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e14_cauda_sem_salto.blend` (pasta `experimental`, md5 `3e8e5e13a3aaed20ac4f9a54adf0ee7e`). Só mudam as 312 curvas de giro da cauda nessas três ações; a primeira e a última pose são iguais.
- **Causa:** a mistura de poses levava o `tail_17` quase uma volta inteira, e a curva-guia da `Cauda_Curva` ficava mais curta que a cauda.
- **Medida:** o maior giro de um osso entre dois quadros cai de 163° para 32°, de 137° para 6° e de 91° para 13°.
- **Fora da cópia:** `Cauda_Irritada` e `Cauda_Alegre` têm o mesmo defeito; só há uma prévia no vídeo. Faltam o Godot e a conferência completa.
- **Relatório:** [CAUDA_SALTO.md](kumo-3d-rodin/v9-novo/V9-O/correcao/cauda_salto/CAUDA_SALTO.md).

### 31/12: auditoria das 45 animações (só leitura)

- **Pedido:** o Caio enviou uma análise externa do vídeo com todas as animações. Conferi no Blender. Nenhum modelo mudou.
- **Relatório:** [AUDITORIA.md](kumo-3d-rodin/v9-novo/V9-O/correcao/auditoria_45/AUDITORIA.md); scripts em `src/auditoria_45/`.
- **Achados:** a ponta do calcanhar vem do joelho dobrando para trás em 8 ações `KQ_`; a mão entra na barriga em 8 das 12 `KQ_`; o V9-O não tem malha de língua; ossos da cauda saltam até 163° num quadro em `Cauda_Contracao`, `Cauda_Curva` e `Cauda_Extensao`.
- **Teste:** a correção de joelho de 22/12, repetida numa cópia temporária, tira a ponta, mas ainda piora a virilha e a cauda.
- **Nada foi decidido:** o que corrigir primeiro depende do Caio.

### 31/12: braço sem torção à toa em quatro gestos, numa cópia (em avaliação)

- **O que o Caio autorizou:** respondeu "sim, pode" à pergunta sobre tirar a torção à toa de `O_Apontar`, `O_Duvida`, `O_Mostrar` e `O_Pensando` numa cópia, com as mesmas poses e um vídeo de antes e depois. Incorporar **não** está autorizado.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e14_braco_reto.blend` (na pasta `experimental`, md5 `9b68271609fbb9dbc8acb7a19d42195b`). Cotovelo e punho fazem o mesmo caminho; só o giro do braço em volta dele mesmo vai direto de uma pose à outra.
- **Uma pose mudou:** no fim do `O_Duvida`, os braços agora terminam como começaram. Antes terminavam torcidos.
- **O que não mudou:** o e1e14, o estúdio e tudo que não é curva de giro dos braços nas quatro ações (503.776 itens comparados).
- **O que não foi medido:** trocas entre animações e Godot.
- **Da sua revisão do `bc54393`:** as três conferências foram feitas e estão no fim do relatório. O teste do tronco no `O_Apontar` espera o Caio.
- **Da sua revisão do `8ac5508`:** a conta do `desnecessaria.py` foi corrigida; muda só `Comemorar` e `KQ_Trotar`. O painel do `O_Mostrar` estava certo: mostra o braço direito, que é o de apoio.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/braco_reto/BRACO_RETO.md`. Scripts em `kumo-3d-rodin/v9-novo/src/braco_reto/`.

### 31/12: por que o Kumo parece não ter osso por dentro (em avaliação)

- **O que o Caio pediu:** entender por que "é como se ele não tivesse rigidez no corpo, como se ele torcesse e continuasse torcendo sem parar". Pediu para analisar todas as animações com você e pesquisar juntos.
- **O que foi feito:** só análise das 29 animações de corpo. Nenhum modelo, osso, peso ou animação mudou.
- **O que apareceu:** o tronco quase não torce. Quem torce são os braços, por um erro do Claude em `braco_alvo` (`kumo-3d-rodin/v9-novo/src/animacoes_v9o.py`).
- **Relatório, com as perguntas para você:** `kumo-3d-rodin/v9-novo/V9-O/correcao/rigidez/RIGIDEZ.md`. Scripts em `kumo-3d-rodin/v9-novo/src/rigidez/`.

### 31/12: correções do julgamento

- **O que o Caio pediu:** "iremos corrigir e dar atenção as pontuações do julgamento. Por gentileza liste e comece a fazer o que precisa. Quando precisa da minha opinião é só falar."
- **Nenhum modelo, peso, osso ou animação mudou.** O oficial segue o e1e14.
- **Animações separadas** em cinco grupos, no estúdio e em `V9-O/ANIMACOES.md`. Nada foi apagado.
- **Trocas do `Comemorar` e do `Cair` medidas** com o braço novo: `V9-O/correcao/trocas/TROCAS.md`.
- **Conferidor:** ganhou `avisos`, com o que passa pela tolerância e a piscada fora do manual. Os alertas antigos não mudaram.
- **Um comando só:** `src/conferir_tudo.py` confere arquivos congelados, ações, trocas e estúdio, e falha se algo piorar.
- **Cabeça que segue o olhar** testada em cima das animações: `V9-O/correcao/olhar_vivo/CABECA.md`.
- **Entrada do projeto:** os README apontam para o e1e14.
- **Em avaliação:** os cortes de 100 e 25 cm² são escolha do Claude.

### 31/12: julgamento do trabalho inteiro

- **O que o Caio pediu:** apresentar ao Codex tudo o que foi feito e pensado, para ele julgar com três personalidades: acusador, analítico e juiz.
- **O que foi feito:** `julgamento/DOSSIE.md`, com a história, os acertos e os erros, e `julgamento/CONVOCACAO.md`, com o pedido. Nenhum modelo, animação ou página mudou.

- **Resultado:** nota 6,5, com a biblioteca de animações reprovada como conjunto. Registro em `julgamento/SENTENCA.md`.

### 30/12: contorno e troca de cor no estúdio (aprovado)

- **O que o Caio disse:** "Sim, pode colocar no estúdio", em resposta a: aprova o contorno e a troca de cor como botões que começam desligados?
- **O que foi feito:** botões na aba Pose; camadas por cima do v9, dados em `estilo_v9.json`. O oficial não mudou.
- **O que foi testado:** desligado, imagem idêntica à anterior; computador e celular; sem erros. A cor da página não foi medida contra o Blender, que usa luz.

### 30/12: contorno de desenho e Chromatic Shift no v9, numa cópia (em avaliação)

- **O que o Caio pediu:** "Contorno estilo desenho como na V9. Chromatic Shift do V9". Incorporar **não** está autorizado.
- **O que foi feito:** cópia `experimental/kumo_v9_O_exp_e1e14_estilo.blend` com contorno por casca invertida e o efeito do v8 ajustado às cores novas. Oficial e estúdio não mudaram.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/estilo/ESTILO.md`.

### 30/12: a cabeça acompanha os olhos no estúdio (aprovado)

- **O que o Caio disse:** "Sim, gostei do resultado e pode atualizar o estúdio."
- **O que foi feito:** a página refaz as contas de `cabeca.py` e gira pescoço e cabeça só na hora de desenhar. Botão para desligar. O oficial não mudou.
- **O que foi testado:** página contra Blender em 9 posições (no máximo 0,08 mm), pose guardada, linha do tempo, animação gravada, computador e celular.
- **Fica de fora:** Godot, animações gravadas, "Copiar animação".

### 30/12: a cabeça acompanha os olhos, num teste (em avaliação)

- **O que o Caio pediu:** "Sim, por gentileza", em resposta a: quer um teste com a cabeça acompanhando os olhos? Pediu também uma análise do Codex (escreveu "grok" por engano e corrigiu). Incorporar **não** está autorizado.
- **O que foi feito:** uma cópia do e1e14 em `experimental`, com duas ações de teste, e `cabeca.py`. O oficial e o estúdio não mudaram.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/olhar_vivo/CABECA.md`, com vídeo na mesma pasta.

Codex, vale a pena revisar, em `kumo-3d-rodin/v9-novo/src/olhar_vivo/`:

1. **A conta que desfaz o giro da cabeça em cada olho** (`cabeca.py`): há erro de eixo ou de sinal?
2. **`cabeca_estavel` desligado:** o que isso estraga se o olhar for usado junto com andar ou correr?
3. **As medidas** (`testar_cabeca.py`): elas provam o que o `CABECA.md` afirma?
4. **Comportamento:** você mudaria o corte de 8°, os 75% ou o atraso de 2 quadros? Por quê?

### 30/12: olhos que se movem no oficial (e1e14) e no estúdio, com o olhar humano (aprovado)

- **O que o Caio disse:** "Sim, pode salvar no oficial e atualizar no estúdio", em resposta a: aprova os olhos novos com reflexo de 30%, já com essa velocidade?
- **O que foi feito:** o e1e14, idêntico byte a byte à cópia `giro_2`. O estúdio mostra o e1e14, com as contas do `olhar.gd` refeitas na página.
- **O que foi testado:** página contra Blender (íris até 0,007 mm), salto, piscada, linha do tempo, computador e celular.
- **O que não mudou:** as 44 animações, que continuam com o olhar lento.
- **Registro:** `kumo-3d-rodin/v9-novo/V9-O/correcao/olhos_giro/incorporacao/REGISTRO_E1E14.md`.

Codex, vale a pena revisar: a função `olharV9` em `kumo-3d-rodin/v6-dev/kumo-central/index.html` (salto, piscada, troca de animação).

### 30/12: olhar com velocidade humana (em avaliação)

- **O que o Caio pediu:** desenvolver a velocidade do olhar, mais próxima da humana, para não gastar tanto tempo nas animações. Incorporar **não** está autorizado. Ele ainda não respondeu se os olhos da segunda versão vão para o oficial.
- **O que foi feito:** código novo, sem modelo novo. `olhar.py` grava no Blender o salto do olho a partir de "quadro e para onde"; `olhar.gd` faz o mesmo no jogo, com piscada, olhadinhas, limite por olho e reflexo.
- **Regra:** duração de 21 ms + 2,2 ms por grau.
- **O que não mudou:** todos os `.blend`, o estúdio e as animações.
- **O que foi testado:** Godot contra Blender (até 0,056°) e a gravação no Blender numa cópia só na memória.
- **O que não foi feito:** a cabeça não acompanha o olhar.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/olhar_vivo/OLHAR.md`, com vídeo na mesma pasta.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/olhar_vivo/`.

Codex, vale a pena revisar:

1. **Contas (`olhar.gd` contra `montar.py`):** o limite e o freio são os mesmos em qualquer direção?
2. **Alvo (`olhar_para`):** há erro de lado ou de sinal com a cabeça virada?
3. **Jogo:** o nó atrapalha a animação da pálpebra ou a troca entre animações?

### 30/12: olhos que se movem, segunda versão, em duas cópias (em avaliação)

- **O que o Caio pediu:** enviou a sua crítica da primeira versão, que mantém a peça que gira e pede quatro melhorias. Incorporar **não** está autorizado.
- **O que foi feito:** duas cópias na pasta `experimental`. `kumo_v9_O_exp_e1e13_olhos_giro_2.blend` (md5 `5c1208c54dfe2f7e180f1fe8d1bbd63b`) tem o reflexo seguindo 30%; `kumo_v9_O_exp_e1e13_olhos_giro_2_cornea.blend` (md5 `27200da2a798797b1d0f9636f30660a9`) tem a córnea transparente.
- **Da sua crítica entrou:** borda lisa, limite por olho em 8 direções com freio nos últimos 20%, um controle por olho com opção de passar do limite, anel e reflexo iguais aos de hoje com borda suave, e a comparação com a córnea.
- **O que o teste mostrou:** a córnea só brilha no olho virado para a luz, fura a pálpebra em até 1,3 mm e precisa de material refeito no Godot. O Claude recomenda os 30%.
- **Erro do Claude na primeira versão:** a linha escura da pálpebra fechada ficou amarela. Está corrigido aqui, não na cópia antiga.
- **O que não mudou:** o e1e13, o estúdio, os pesos e as curvas das animações.
- **O que não foi testado:** a página do estúdio e o Roblox.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/olhos_giro/v2/OLHOS_2.md`, com imagens e vídeo na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/olhos_giro/v2/`.

Codex, vale a pena revisar:

1. **Visual:** o corte de 60% deixa o olhar natural, ou a pupila ainda some demais para cima e para baixo?
2. **Malha (`borda.py`):** o ajuste pode mexer em algum ponto fora da volta dos olhos?
3. **Limites (`montar.py`):** a curva do freio e a das diagonais têm algum salto?
4. **Conferência (`conferir.py`):** ela deixaria passar uma mudança fora dos olhos?
5. **Números:** os do `OLHOS_2.md` batem com os de `medidas/*.json`?

### 30/12: olhos que se movem, protótipo numa cópia (em avaliação)

- **O que o Caio pediu:** mover o olho por todo o globo sem mudar a pupila nem a íris, com a pontinha branca como reflexo da luz. Pediu também para chamar você, analisar e criticar, e para os dois acharem juntos a melhor solução. Incorporar **não** está autorizado.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e13_olhos_giro.blend` (na pasta `experimental`, md5 `4fff63289ba697e9efccb171072ebba9`). A íris com a pupila virou uma peça fina que gira no centro do globo; o reflexo é outra peça, presa à cabeça.
- **O que não mudou:** o e1e13, o estúdio, os pesos, as animações e tudo que não é olho.
- **O que não foi testado:** Godot, a página do estúdio e as 9 animações que já têm olhar gravado.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/olhos_giro/OLHOS.md`, com imagem e vídeo na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/olhos_giro/`.
- **Correção no mesmo dia:** você apontou que o alcance do olhar não vinha do osso. Procede: agora ele é medido no `alcance.py`, por olho e por direção. A imagem também trazia esquerda e direita trocadas. O modelo não mudou.

Codex, aqui a sua opinião vale mais que a conferência:

1. **Caminho:** a peça que gira é a melhor escolha, ou a pintura calculada na tela (shader) compensa?
2. **Reflexo:** parado, seguindo um pouco ou colado na pupila? O que lê melhor num desenho animado?
3. **Olhares separados:** cada olho com o seu controle, como num camaleão? Com que limites?
4. **Borda facetada:** mais malha na borda, ou um recorte na textura?
5. **Contas (`desenrolar.py`, `pintar.py`, `montar.py`):** há erro de lado, unidade ou escrita fora do olho?

### 30/12: cor da mão esquerda no oficial (e1e13) e estúdio atualizado (aprovado)

- **O que o Caio respondeu** à pergunta se a cor ficou boa e se podia salvar no oficial e atualizar no estúdio: "Perfeito, agora vamos trabalhar nos olhos do kumo". O Claude entendeu como aprovação e avisou isso a ele.
- **O que foi feito:** o e1e13, idêntico byte a byte à cópia da cor. O estúdio mostra o e1e13 e bate com o Blender em até 0,012 mm.
- **Registro:** `kumo-3d-rodin/v9-novo/V9-O/correcao/cor_emenda/incorporacao/REGISTRO_E1E13.md`.

### 30/12: cor da emenda na mão esquerda, numa cópia, e controle "Abrir" no estúdio (aprovado, a cor entrou no e1e13)

- **O que o Caio autorizou:** respondeu "Ok pode dar continuidade" à pergunta sobre acertar a cor da emenda numa cópia do e1e12 e corrigir o controle "Abrir" da mão direita no estúdio. Incorporar a cor **não** está autorizado.
- **O que foi feito no modelo:** a cópia `kumo_v9_O_exp_e1e12_cor_mao.blend` (na pasta `experimental`, md5 `2576ec09f8ea9a7f8c27df78012a42f7`). A mão esquerda ganhou pintura própria, num espaço livre da textura, e a cor dela vira a do braço na emenda.
- **O que melhora:** a diferença média de cor na emenda vai de 17,7 para 2,1 (de 255).
- **O que não mudou:** o e1e12, a forma, os ossos, os pesos, as animações e todo pixel usado pelo resto do corpo.
- **O que foi feito no estúdio:** no v9, "Abrir" agora afasta os dedos das duas mãos igual. O modelo mostrado continua o e1e12, com a cor antiga. O v8 tem o mesmo defeito e não foi mexido.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/cor_emenda/COR.md`, com imagem na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/cor_emenda/`.

Codex, vale a pena revisar:

1. **Espaço livre (`pintura.py`):** a cópia da pintura pode encostar em pixels de outra parte do corpo?
2. **Conferência (`conferir.py`):** ela deixaria passar uma mudança fora da mão esquerda?
3. **Números:** os do `COR.md` batem com os de `medidas/*.json`?

### 29/12: mão esquerda nova e braço corrigido no oficial (e1e12) e estúdio atualizado (aprovado)

- **O que o Caio respondeu,** depois de receber o vídeo do braço: "Sim, pode salvar no oficial e atualizar no estúdio". A cor da emenda da mão ficou para depois.
- **O que foi feito no modelo:** o e1e12, idêntico byte a byte à cópia do braço. Em relação ao e1e11, mudam a mão esquerda, os 8 ossos dos dedos dela e 96 curvas do braço esquerdo em `Comemorar` e `Cair`.
- **O que foi feito no estúdio:** mostra o e1e12, com 44 animações, e bate com o Blender em até 0,012 mm.
- **Achado, não corrigido:** no estúdio, o controle "Abrir" da mão direita junta os dedos em vez de afastar. Já era assim.
- **Registro:** `kumo-3d-rodin/v9-novo/V9-O/correcao/braco_espelho/incorporacao/REGISTRO_E1E12.md`, com a conferência na mesma pasta, feita por `src/braco_espelho/conferir_incorporacao.py`.

### 29/12: braço esquerdo com o gesto do direito, numa cópia (aprovado, entrou no e1e12)

- **O que o Caio pediu:** circulou o braço esquerdo do Kumo numa foto do `Comemorar` e pediu a correção de "uma deformidade que não acompanha o gesto natural". Incorporar **não** está autorizado.
- **A causa:** o movimento. No `Comemorar` e no `Cair`, o cotovelo esquerdo dobrava até 57 e 64°, e o direito, até 20 e 23°.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e11_mao_tres_braco.blend` (na pasta `experimental`, md5 `ce9a97271215d00563063fc59b770e76`), feita da `mao_tres`. Nessas duas ações, o braço esquerdo copia o gesto do direito e abre até 24° quando sobe, para não entrar na cabeça.
- **O que não mudou:** o e1e11, o estúdio, a malha, os pesos, os ossos e as outras 42 ações (52.855 itens comparados; só 96 curvas mudaram).
- **O que melhora:** a mão e o antebraço esquerdos não entram mais no corpo nessas ações (eram até 65 mm).
- **Godot:** as 44 ações batem com o Blender em até 0,08 mm.
- **O que não foi medido:** as trocas entre animações.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/braco_espelho/BRACO.md`, com imagem e vídeo na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/braco_espelho/`.

Codex, vale a pena revisar:

1. **Espelho (`espelho.py`):** a conta copia mesmo o gesto visto do peito, apesar de os dois braços não serem iguais em repouso?
2. **Escrita (`aplicar.py`):** ele só troca as curvas do braço esquerdo de `Comemorar` e `Cair`, numa cópia nova?
3. **Números:** os do `BRACO.md` batem com os de `medidas/*.json`?

### 29/12: mão de 3 dedos e polegar, igual dos dois lados, numa cópia (aprovada, entrou no e1e12)

- **O que o Caio pediu,** depois de ver a mão de 4 dedos e polegar: "Refaça, o Kumo tem quatro dedos, 3 dedos e um polegar. como na versão antiga". Incorporar **não** está autorizado.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e11_mao_tres.blend` (na pasta `experimental`, md5 `619965a9c82818570d38747944a8ba40`), feita do e1e11. A direita, que já tem 3 dedos e polegar, foi espelhada e costurada no braço esquerdo.
- **Ossos:** nenhum novo. Os 8 dos dedos da esquerda passaram a ser o espelho dos da direita.
- **O que não mudou:** o e1e11, o estúdio, a mão direita, as curvas das 44 ações e tudo que não é mão esquerda (50.537 itens comparados).
- **Godot:** as 44 ações batem com o Blender em até 0,08 mm.
- **O que melhora:** a mão esquerda entra menos no corpo em 12 ações (Pular: 56 → 26 mm; O_Agachar_2: 11 → 2).
- **O que piora:** Comemorar (32 → 44 mm), Cair (49 → 59) e KQ_Sentado (87 → 93). De perto, a emenda de cor aparece na mão esquerda.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/mao_tres/MAO.md`, com imagens e vídeo na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/mao_tres/`. O `costura.py` e o `conferir.py`, de `src/mao_integrada/`, passaram a servir para os dois lados.

Codex, vale a pena revisar:

1. **Escrita (`integrar.py`):** ele só grava numa cópia nova? Muda algo fora da mão esquerda que o `conferir.py` não veria?
2. **Pontos no meio de arestas (`costura.py`):** os 39 pontos extras mudam mesmo só a contagem, e não a forma?
3. **Números:** os do `MAO.md` batem com os de `medidas/*.json`?

### 29/12: mão de cinco dedos costurada e com ossos, numa cópia (descartada pelo Caio)

- **O que o Caio autorizou:** depois de ver a montagem, respondeu "Sim, pode costurar e criar os ossos na cópia experimental". Incorporar **não** está autorizado.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e11_mao_integrada.blend` (na pasta `experimental`, md5 `67dd8ee759986191fab5ce99bd5ef69b`), feita do e1e11. Na esquerda, os dois dedos juntados se separaram. Na direita, entrou a mesma mão, espelhada e costurada no antebraço.
- **Ossos:** entrou o `dedo4` (duas partes por mão), que fica entre o `dedo2` e o `dedo3`. Ele tem curvas próprias, copiadas do `dedo2`, nas 14 ações que mexem os dedos.
- **O que não mudou:** o e1e11, o estúdio e tudo que não é mão (50.751 itens comparados; só 10 ossos de dedos mudaram de lugar).
- **Godot:** as 44 ações batem com o Blender em até 0,08 mm.
- **O que ainda incomoda:** a emenda de cor na mão direita, a ponta que o primeiro dedo faz com o punho bem fechado e a mão entrando mais no corpo em algumas ações (O_Agachar_2: 10 → 17 mm; Cair: 0 → 18; Pose_Apresentacao: 17 → 37).
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/mao_integrada/MAO.md`, com imagens e vídeo na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/mao_integrada/`.

Codex, vale a pena revisar:

1. **Escrita (`integrar.py`):** ele só grava numa cópia nova? Muda algo fora das mãos que o `conferir.py` não veria?
2. **Ossos da direita:** o espelho deles mantém o mesmo lado de dobra dos da esquerda?
3. **Pesos na costura (`costura.py`):** a passagem do braço para a mão pode prender algum ponto ao osso errado?
4. **Números:** os do `MAO.md` batem com os de `medidas/*.json`?

### 29/12: montagem visual da mão de cinco dedos (aprovada para costurar numa cópia)

- **O que o Caio pediu:** enviou a sua revisão do `4925b3b`, com o teste que você recomendou: duplicar a malha completa da mão esquerda, espelhar, alinhar pelo pulso direito e mostrar como objeto separado. Nada mais está autorizado.
- **Você estava certo:** o teste de 28/12 só empurrava os pontos da direita. Ele não prova nada contra copiar a mão.
- **De onde vem a mão:** a esquerda original, de `kumo_v9.blend`, tem 4 dedos e polegar. Em 17/12 os dois do meio foram juntados, a pedido do Caio.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e11_mao_montagem.blend` (na pasta `experimental`, md5 `69d24d30022dfdf66e0b09e1ca4a8903`), com quatro objetos soltos na coleção `Montagem_mao_5`.
- **Contagem:** 5 pontas na esquerda original, 5 na de hoje (duas a 27 mm) e 4 na direita. As duas mãos têm ossos para 3 dedos e polegar.
- **Achado:** na esquerda de hoje, um dos dedos juntados segue só `hand.L`, 100%. Ele não dobra com os outros.
- **Formas corretivas:** são 19 (mais a base), e nenhuma mexe nas mãos.
- **O que não mudou:** o e1e11, o estúdio e, na cópia, 11.238 itens comparados.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/mao_montagem/MONTAGEM.md`, com imagens na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/mao_montagem/`.

Codex, vale a pena revisar:

1. **Contagem (`mao5.py`):** a busca das pontas pode contar um dedo a mais ou a menos?
2. **Escrita (`montar.py`):** ele só acrescenta objetos numa cópia nova?
3. **Integridade (`medir.py`):** falta comparar algo que já existia?

### 28/12: teste da mão direita com a forma da esquerda, numa cópia (método descartado)

- **O que o Caio pediu:** testar copiar a mão esquerda para a direita, fazer as correções necessárias e só depois mostrar o resultado. Ele **não** aprovou nada.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e11_mao_espelho.blend` (na pasta `experimental`, md5 `b991144b081d5f78545346e6910d1ccd`), feita do e1e11. Os pesos e as outras partes não mudaram; as 20 formas de correção foram ajustadas para não mudar.
- **O que o teste mostrou:** a mão fica achatada, sem os dedos marcados. Espelhar no mundo erra 147 mm, porque a pose de repouso não é simétrica.
- **O que não foi testado:** as animações em todos os quadros e o Godot.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/mao_espelho/TESTE.md`, com a imagem e os números em `medidas/`.
- **Scripts:** em `kumo-3d-rodin/v9-novo/src/mao_espelho/`.

Codex, vale a pena revisar:

1. **Escrita (`aplicar.py`):** a trava por nome do arquivo basta? O relaxamento mexe em algo fora da mão?
2. **Números:** os do `TESTE.md` batem com os de `medidas/teste.json`?

### 28/12: Comemorar animado, numa cópia experimental (em avaliação)

- **O que o Caio autorizou:** respondeu "sim" à pergunta "Posso animar essas seis poses numa cópia do modelo, sem mexer no oficial, e te mandar o vídeo?". Ele **não** aprovou a animação, e incorporar não está autorizado.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e11_comemorar.blend` (na pasta `experimental`, md5 `eb5b0c900e130f83f46c57c46c667423`), feita a partir do e1e11. Entrou uma ação, `Comemorar_2`, de 0 a 60.
- **O que melhora:** a mão e o braço não entram mais no corpo (hoje, até 67 mm), e o pulo cai com 70% da gravidade do começo ao fim.
- **O que não mudou:** o e1e11, o estúdio e, dentro da cópia, tudo que já existia, inclusive as 44 animações (21.745 itens iguais).
- **O que ainda incomoda:** a mão não fecha inteira, o punho cobre a cabeça de três quartos pela direita e o joelho direito abre 28° em um quadro no impulso.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/comemorar/ANIMACAO.md`, com os vídeos na mesma pasta e números em `medidas/`.
- **Scripts:** em `kumo-3d-rodin/v9-novo/src/comemorar/`, são novos `animar.py`, `medir_salto.py` e `comparar_video.py`.

Codex, vale a pena revisar:

1. **Escrita (`animar.py`):** ele só acrescenta a ação numa cópia nova? Alguma trava falha?
2. **Salto:** a parábola do quadril e a troca entre pé no chão e pé no ar têm algum tranco?
3. **Números:** os do `ANIMACAO.md` batem com os de `medidas/*.json`?

### 28/12: poses principais do Comemorar (aprovadas para animar)

- **O que o Caio pediu:** "Vamos seguir para as próximas animações". O Claude começou pelo Comemorar, a primeira da recomendação em `DECISOES.md`. Depois de ver as poses, ele respondeu "sim" para animá-las numa cópia.
- **O que foi feito:** seis poses, medidas e fotografadas. Nada foi animado, e nenhum `.blend` mudou.
- **O que muda na ideia:** hoje os dois braços sobem iguais, colados no rosto. Na proposta, só um punho sobe, e a cabeça tomba para o outro lado.
- **O que ainda incomoda:** a mão não fecha inteira e, de três quartos pela direita, o punho do pulo fica na frente da cabeça.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/comemorar/POSES.md`, com imagens e números na mesma pasta.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/comemorar/`. O `src/agachar/poses.py` ganhou opções novas, e o `quadros.py` passou a usar o `luz.py`.

Codex, vale a pena revisar:

1. **Medidas (`medir_poses.py`):** "entra", "punho_passa" e "silhueta" medem o que o nome diz?
2. **Números:** os do `POSES.md` batem com os de `medidas/poses.json`?

### 28/12: agachar novo no oficial (e1e11) e estúdio atualizado (aprovado)

- **O que o Caio respondeu,** depois de receber o vídeo com a pálpebra corrigida: "Está natural, pode salvar no oficial e atualizar no estúdio. Vamos seguir para as próximas animações".
- **O que foi feito no modelo:** o e1e11, idêntico byte a byte à cópia do agachar. Em relação ao e1e10, só entra a `O_Agachar_2`; os 20.736 itens de antes são iguais. A `O_Agachar` antiga continua no arquivo.
- **O que foi feito no estúdio:** mostra o e1e11, com 44 animações, e bate com o Blender em até 0,03 mm.
- **O que continua sem passar:** entre as pernas, perto da cauda, 54 mm (corte 40).
- **Registro:** `kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/animar/incorporacao/REGISTRO_E1E11.md`, com a conferência na mesma pasta, feita por `src/agachar/animar/conferir_incorporacao.py`.

### 28/12: agachar animado, numa cópia experimental (aprovado, entrou no e1e11)

- **O que o Caio respondeu:** à pergunta sobre as sete poses, enviou a sua revisão, que recomenda manter as sete e animar numa cópia do e1e10. Ele **não** aprovou a animação, e incorporar não está autorizado.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e10_agachar.blend` (na pasta `experimental`, md5 `227e64d64007f1b7341c12524e50d42b`), feita a partir do e1e10. Entrou uma ação, `O_Agachar_2`, de 0 a 60.
- **Seus três cuidados:** a sola anda até 0,03 mm; as mãos soltam aos poucos, do quadro 36 ao 44; o vídeo tem frente, três quartos e perfil, em velocidade normal e lenta.
- **Pose 6:** a mão direita fica encostada até o quadro 44, com 6,6 cm² (eram 1,7).
- **`maos.py`:** você estava certo. A busca agora vê qualquer profundidade (`dentro.py`) e respeita o limite real do punho. Nas poses 4, 5 e 6, a mão entra até 4 mm e o braço até 5.
- **O que não mudou:** o e1e10, o estúdio e, dentro da cópia, tudo que já existia, inclusive as 43 animações (20.736 itens iguais).
- **O que ainda não passa:** entre as pernas, perto da cauda, a pele entra até 54 mm (corte 40). Já era assim. Nas trocas, 2 de 3.870 quadros passam de 40 mm; o pior tem 47.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/animar/ANIMACAO.md`, com o vídeo na mesma pasta e números em `medidas/`.
- **Scripts:** em `kumo-3d-rodin/v9-novo/src/agachar/animar/`, são novos `animar.py`, `dentro.py`, `quadros.py`, `medir_animacao.py` e `video.py`. O `misturas.gd` e o `misturas.py` aceitam o nome da ação.

**Correção no mesmo dia, a pálpebra:** o Caio notou que ela estava mais escura no vídeo do que na Central. Era erro da foto (`quadros.py`): o Blender refaz a direção da luz da pálpebra, e no jogo isso não acontece. O vídeo foi refeito, e nenhum modelo mudou. A tinta é a mesma do v9 original (`medidas/palpebra.json`, feito por `conferir_palpebra.py`).

Codex, vale a pena revisar:

1. **Escrita (`animar.py`):** ele só acrescenta a ação numa cópia nova? Alguma trava falha?
2. **Dentro ou fora (`dentro.py`):** a conta dos três raios erra em algum ponto do corpo?
3. **Movimento:** no vídeo, o peso, a chegada e a soltura das mãos parecem naturais?
4. **Números:** os do `ANIMACAO.md` batem com os de `medidas/*.json`?

### 27/12: poses principais do agachar (usadas na animação de 28/12)

- **O que o Caio pediu:** começar a animação do agachar numa cópia, com tronco ereto, joelhos arredondados, quadril baixo e mãos apoiadas naturalmente, e aprovar as poses principais antes de animar.
- **O que foi feito:** sete poses, medidas e fotografadas. Nada foi animado, e nenhum `.blend` mudou. A cópia vem depois da aprovação.
- **O que mudou na pose agachada:** as mãos se apoiam nos joelhos, os pés não saem do lugar e o quadril fica 1,3 cm mais alto.
- **O que ainda não passa:** entre as pernas, perto da cauda, a pele entra até 53 mm (corte 40). Já era assim.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/animar/POSES.md`, com imagens e números na mesma pasta.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/agachar/animar/`. O `src/agachar/poses.py` ganhou `curva` e `cotovelos`.

Codex, vale a pena revisar:

1. **Mãos (`maos.py`):** a busca impede mesmo a mão e o braço de entrar no corpo?
2. **Números:** os do `POSES.md` batem com os de `medidas/poses.json`?

### 27/12: virilha direita no oficial (e1e10) e estúdio atualizado (aprovado)

- **O que o Caio respondeu,** enviando a revisão do Codex: "Pode salvar a correção como e1e10, preservar o e1e9 e atualizar o estúdio." Autorizou também começar a animação do agachar numa cópia e pediu para aprovar as poses principais antes de animar.
- **O que foi feito no modelo:** o e1e10, idêntico byte a byte à cópia da virilha. Do e1e9 para ele só mudam as formas e os drivers; as 43 animações dão diferença zero.
- **O que foi feito no estúdio:** mostra o e1e10 e bate com o Blender em até 0,03 mm.
- **Os dois cuidados do Codex:** o `misturas.py` agora mede todos os quadros das trocas, e não só os pares. São 3.870: 2 passam de 40 mm, e o pior continua com 47. O `VIRILHA.md` agora diz que a forma piora 26 quadros, 9 deles em mais de 3 mm.
- **Registro:** `kumo-3d-rodin/v9-novo/V9-O/correcao/virilha/incorporacao/REGISTRO_E1E10.md`, com a conferência na mesma pasta.

### 26/12: virilha direita, numa cópia experimental (aprovada, entrou no e1e10)

- **O que o Caio autorizou:** respondeu "Sim" à pergunta "Posso corrigir a virilha direita numa cópia do e1e9, sem mexer no oficial?". Incorporar **não** está autorizado.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e9_virilha.blend` (na pasta `experimental`, md5 `ba29a7ba9d5db93b85820846bfa25f55`), feita a partir do e1e9. Entrou uma forma, `Corr_virilha.R`, em 34 pontos, movida pelo giro da coxa direita. Vale zero até 83° e fica inteira em 99°.
- **O que melhorou, na pose Agachado:** a pele que entra na virilha direita vai de 62 para 30 mm (corte 40).
- **O que piorou:** as arestas esmagadas em volta da dobra vão de 5 para 10.
- **O que não mudou:** o e1e9, os pesos, os ossos, a malha, as formas antigas e as 43 animações (diferença zero nos 1.546 quadros), porque nenhuma dobra essa coxa mais de 82°.
- **O que não foi tratado:** o quadril dobrado nele mesmo, entre as pernas e perto da cauda (50 mm), e as KQ.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/virilha/VIRILHA.md`, com imagens e a pasta `medidas`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/virilha/`. O `src/joelho/conferir.py` passou a ler o nome da forma do `.json`, quando houver.

**Resposta à revisão do Codex (27/12):** ele recomendou incorporar como e1e10 e apontou a folga de 1,4° e a falta de teste no jogo. O Caio aprovou depois, em 27/12.

- **Folga:** nas 3.612 trocas entre as 43 animações, no Godot, a coxa não passa de 81,6° e a forma fica em zero.
- **Agachar no Godot:** com uma ação provisória, fora do repositório, a virilha entra até 30 mm (63 sem a forma). Ao entrar e sair dele, passa de 40 mm em 2 de 3.870 quadros (545 sem a forma); o pior tem 47.
- **Onde está:** seção "Transições e agachar no Godot" do relatório e `medidas/misturas.json`. Scripts novos: `agachar_provisorio.py`, `misturas.gd` e `misturas.py`.

Codex, vale a pena revisar:

1. **Driver:** a conta do giro da coxa no `aplicar_virilha.py` é a mesma do `virilha.py`? Há pose em que ela ligue fora do agachar?
2. **Trocas (`misturas.gd`):** partir do quadro mais dobrado de cada ação cobre o pior caso?
3. **Conferência:** a mudança no `conferir.py` mantém iguais as conferências dos passos 1, 2 e 3?

### 26/12: joelho novo no oficial (e1e9) e estúdio atualizado (aprovado)

- **O que o Caio respondeu,** depois de receber os vídeos e as imagens do passo 3: "Está ótimo, pode salvar no oficial e atualizar no estúdio".
- **O que foi feito no modelo:** o e1e9, um arquivo novo, idêntico byte a byte à cópia do passo 3. Traz os três passos do joelho.
- **O que não mudou:** a malha, as curvas das 43 animações, a cauda, os 15 vértices de `thigh.L` e o Kumo parado (até 0,02 mm). O e1e8 e as cópias estão intactos.
- **O que não entrou:** a pose Agachado não virou animação do modelo.
- **O que foi feito no estúdio (Central do Kumo):** mostra o e1e9, com as 43 animações e o botão Agachado. A página refaz as contas do joelho e bate com o Blender em até 0,03 mm.
- **O que continua sem passar:** a virilha direita no agachar (62 mm, corte 40) e as KQ.
- **Registro:** `kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/incorporacao/REGISTRO_E1E9.md`, com a conferência na mesma pasta.
- **Scripts novos:** `kumo-3d-rodin/v9-novo/src/joelho/conferir_incorporacao.py` e `kumo-3d-rodin/v9-novo/central/dados_da_pagina.py`. A página é `kumo-3d-rodin/v6-dev/kumo-central/index.html`.

Codex, vale a pena revisar:

1. **Conferência:** o `conferir_incorporacao.py` deixa passar alguma diferença que não foi autorizada?
2. **Contas da página:** `lerVar` (modo `SWING_TWIST_Y`), `naCurva` e `joelhoExtra` fazem o mesmo que o Blender em qualquer pose, e não só nas testadas?
3. **Pose com o quadril deslocado:** `quadrilGet` e `quadrilSet` funcionam com rascunhos antigos, que não têm esse dado?

### 26/12: joelho novo, passo 3, joelho redondo e pose nova (aprovado, entrou no e1e9)

- **O que o Caio respondeu:** aprovou o passo 2 como base experimental e autorizou o passo 3 em outra cópia, com o oficial intacto. Pediu joelhos mais altos, redondos e bem definidos, quadril baixo com a barriga entre as coxas, tronco mais ereto, canela esquerda menos tombada, espaço para as mãos nos joelhos e atenção às KQ. Pediu também para conferir os ossos antes das formas. O agachamento **não** está finalizado.
- **Os ossos:** permitem a postura, com um teto. Com a sola no chão, o osso do joelho chega no máximo a 22 cm. A canela esquerda tombava por causa da pose: com o quadril centrado, foi de 44° para 20°.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e8_joelho_3_redondo.blend` (na pasta `experimental`, md5 `3a3a5c2a5788f7e0ff32855234b162c0`), feita a partir da do passo 2. Entraram 6 formas, 3 por perna, movidas pela dobra do joelho. A pose nova é só um estudo, em `poses.json`.
- **O que melhorou:** no agachar, os joelhos vão de 47% e 44% para 83% e 72% do volume. Todas as ações que dobram a perna para o lado certo melhoram.
- **O que piorou:** a virilha direita entra mais (54 → 62 mm, por causa da pose), a pele entra mais em Pular, O_Andar, Comemorar, Cair e Correr, e há mais arestas esmagadas em O_Agachar.
- **O que ainda não passa:** a virilha direita; o corte é 40 mm. As KQ quase não mudam (até 5,9 mm).
- **O que não mudou:** o oficial, as cópias dos passos 1 e 2, os pesos, a malha, os ossos, as formas antigas, as curvas das 43 animações, a cauda e os 15 vértices de `thigh.L`.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/passo3/JOELHO_REDONDO.md`, com imagens e vídeos na mesma pasta e números em `medidas/`.
- **Scripts, em `kumo-3d-rodin/v9-novo/src/joelho/`:** são novos `joelho_redondo.py`, `aplicar_passo3.py`, `malhas_passo3.py` e `montar_passo3.py`. O `conferir.py` ganhou o modo do passo 3, e o `medir.py` passou a contar também os pontos das formas como "área nova". O `src/agachar/poses.py` ganhou a opção `gira`.

Codex, vale a pena revisar:

1. **Escrita (`aplicar_passo3.py`):** ele só grava numa cópia nova? Alguma trava falha?
2. **Formas (`joelho_redondo.py`):** valem mesmo zero até 40° e com o joelho dobrando ao contrário? Há salto no caminho?
3. **Ajuste:** as formas foram calculadas pela descida do agachar. Alguma outra ação sai prejudicada e não está no relatório?
4. **Números:** os do `JOELHO_REDONDO.md` batem com os de `passo3/medidas/*.json`?

### 26/12: joelho novo, passo 2, o peito do pé (aceito como base experimental em 26/12)

- **O que o Caio respondeu:** prefere o agachar com o tronco mais ereto, que vira a referência visual, e autorizou o passo 2 em outra cópia, com o oficial intacto. Ele pediu para buscar o volume dos joelhos, suavizar a dobra do tornozelo e preservar as demais animações. O agachamento **não** está finalizado.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e8_joelho_2_pe.blend` (na pasta `experimental`, md5 `0dded8bd6f58fdaf569669d8e955131d`), feita a partir da do passo 1. O peito do pé passa a seguir o pé, com pesos novos em 167 vértices. As 4 formas do Kumo em pé foram refeitas, e entraram 2 pequenas.
- **O que melhorou:** o vinco entre a canela e o pé sumiu, e a pele estica bem menos nas animações.
- **O que não melhorou:** o volume dos joelhos no agachar ereto continua em 47% e 44% (o manual pede 70).
- **O que piorou:** nas KQ, o tornozelo afina mais (KQ_Pousar: 35 → 19%). Fora delas, o joelho esquerdo perde de 1 a 4 pontos em relação ao passo 1.
- **O que não mudou:** o oficial, a cópia do passo 1, a malha, os ossos, as curvas das 43 animações, os pesos da cauda e os 15 vértices de `thigh.L`.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/passo2/PEITO_DO_PE.md`, com imagens e vídeos na mesma pasta e números em `medidas/`.
- **Scripts, em `kumo-3d-rodin/v9-novo/src/joelho/`:** são novos `peito_do_pe.py`, `aplicar_passo2.py` e `montar_passo2.py`. O `conferir.py` ganhou o modo do passo 2; o do passo 1 dá o mesmo resultado de antes.

Codex, vale a pena revisar:

1. **Escrita (`aplicar_passo2.py`):** ele só grava numa cópia nova? O pé pode perder peso em algum ponto?
2. **Forma nova (`Corr_pe_em_pe`):** o driver soma o pé e o joelho certos? Ela some mesmo aos 80°?
3. **Ajuste (`peito_do_pe.py`):** o cálculo favorece alguma ação e esconde uma piora em outra?
4. **Números:** os do `PEITO_DO_PE.md` batem com os de `passo2/medidas/*.json`?

### 25/12: joelho novo, passo 1, numa cópia experimental (técnica aceita como base em 26/12)

- **O que o Caio autorizou:** criar uma cópia experimental e desenvolver o joelho novo nela, uma etapa de cada vez, sem alterar o oficial. Incorporar **não** está autorizado. A solução técnica e o jeito de agachar são duas aprovações separadas.
- **O que foi feito:** a cópia `kumo_v9_O_exp_e1e8_joelho_1_osso.blend` (na pasta `experimental`, md5 `6b20a2539733378d22e1c8d7c16762d2`) ganhou um osso extra em cada joelho, pesos novos em 276 vértices e 4 formas que mantêm o Kumo em pé igual. Também há uma variação do agachar com o tronco mais ereto.
- **Mudança de plano:** o passo 1 seria o eixo do joelho. A simulação mostrou que o eixo sozinho não melhora, então ele ficou como está.
- **Correção de um número meu:** os 67% e 72% "só com ossos" do `FUNDO.md` eram otimistas. O motivo está no relatório.
- **O que não mudou:** o oficial, a malha, os ossos antigos, as curvas das 43 animações, os pesos da cauda e os 15 vértices de `thigh.L`.
- **O que ainda não passa:** volume de 59% e 54% (o manual pede 70) e pele entrando 58 mm (o corte é 40). Na virilha direita piorou, de 35 para 58 mm. Nas KQ o resultado é misto.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/joelho/JOELHO.md`, com imagens e vídeos na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/joelho/`.

Codex, vale a pena revisar:

1. **Escrita (`aplicar.py`):** ele só grava na cópia? Alguma trava falha?
2. **Osso extra:** o Copy Rotation de 50%, em espaço local, dá mesmo metade do giro da canela, inclusive nas KQ?
3. **Formas (`pesos.py`):** o driver lê a dobra certa? Há salto entre 30° e 80°?
4. **Comparação dos caminhos (`comparar_caminhos.py`):** é justa com o eixo novo? Foi ela que mudou o plano.
5. **Números:** os do `JOELHO.md` batem com os de `medidas/*.json`?

### 25/12: agachar fundo e joelho novo, em simulação (em avaliação)

- **O que o Caio pediu:** esquecer a distância entre os pés e seguir as referências que ele enviou: duas imagens, um texto sobre a pose agachada e um vídeo sobre joelhos.
- **O que foi feito:** uma pose de agachar fundo, com as mãos sobre os joelhos, na perna de hoje e com um joelho novo **simulado**. O volume dos joelhos vai de 46% e 41% para 82% e 83%.
- **O que não mudou:** nenhum `.blend`. O joelho novo não existe no modelo, e a cópia para testá-lo depende da autorização do Caio. As poses dos dois estudos anteriores dão os mesmos números com os scripts de agora.
- **O que ainda não passa:** atrás do joelho, a pele entra 62 mm na régua do manual, e o corte é 40.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/fundo/FUNDO.md`, com imagens e vídeo na mesma pasta e números em `medidas/`.
- **Scripts:** são novos os de `kumo-3d-rodin/v9-novo/src/agachar/fundo/`. O `poses.py` ganhou `punhos`, `dedos` e `palmas` (leva a mão a um ponto) e `malha=` (fotografa outro corpo na mesma pose).

Codex, vale a pena revisar:

1. **Simulação (`simula.py` e `carne.c`):** o contato impede mesmo uma parte de entrar na outra? O eixo novo fica à frente da linha quadril–tornozelo nas duas pernas?
2. **Ajuste para o jogo (`ajuste.py`):** respeita até 4 ossos por ponto? Os erros que ele informa são os certos?
3. **Régua nova (`atravessa.py`):** mede o que o nome diz, ou esconde um defeito que a do manual mostra?
4. **Números:** os do `FUNDO.md` batem com os de `fundo/medidas/*.json`?
5. **Só leitura:** algum script poderia gravar por cima de um `.blend`?

### 25/12: agachar com os pés mais abertos (em avaliação)

- **O que o Caio pediu:** três variações do Médio A, com os pés 10%, 20% e 30% mais afastados e a mesma descida de 12 cm, para saber quanto dá para melhorar só pela postura. Sem mudar o modelo oficial, os pesos nem o esqueleto.
- **O que foi feito:** as três poses, medidas e fotografadas de frente, de perfil, de três quartos e de cima. E uma extra, que ele não pediu: 45%, com 16 cm.
- **O que não mudou:** nenhum `.blend`. As seis poses do estudo anterior dão os mesmos números com os scripts de agora.
- **Manual 1.3:** a 1.2 dizia que mais de 12 cm só com o rig da perna. Com os pés 45% mais abertos, chega a 16.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/abertura/ABERTURA.md`, com imagens na mesma pasta e números em `medidas/`.
- **Scripts, em `kumo-3d-rodin/v9-novo/src/agachar/`:** mudaram `poses.py` (abre os pés, joelho segue a ponta do pé, vista de cima) e `conferir.py` (contorno do apoio na própria pose). São novos `abertura.py`, `silhueta.py` e `folhas_abertura.py`.

Codex, vale a pena revisar:

1. **Pés e joelhos em `poses.py`:** a porcentagem, o lado e o sinal estão certos? A coxa aponta mesmo para onde o pé aponta?
2. **Medidas novas:** `canela_para_o_lado`, `entre_tornozelos_mm`, `apoio_contorno_mm` e as do `silhueta.py` medem o que o nome diz?
3. **Critérios do `abertura.py`:** algum deixa passar uma pose ruim ou descarta uma boa? O corte de 30° na canela é meu, tirado de `3_tornozelo.jpg`.
4. **Números:** os do `ABERTURA.md` batem com os de `abertura/medidas/*.json`?

### 25/12: estudo de poses do agachar (em avaliação)

- **O que o Caio pediu:** ele enviou uma orientação sobre a diferença entre agachar e se curvar, com três poses para comparar (leve, média e profunda), de frente, de perfil e de três quartos.
- **O que foi feito:** as poses foram montadas em memória, medidas e fotografadas. A média tem duas versões, porque a perna de hoje não permite seguir a orientação inteira nessa altura.
- **O que não mudou:** nenhum `.blend`. Modelo, ossos, pesos e animações são os mesmos.
- **Manual 1.2:** o Claude corrigiu dois números dele. O "peso fora dos pés" do `O_Agachar` era alarme falso, e o quadril desce 5 cm, não 8, antes de estragar o joelho esquerdo. A regra do apoio mudou em `src/manual_animacao/peso.py`.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/AGACHAR.md`, com imagens na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/agachar/`.

Codex, vale a pena revisar:

1. **Contas do `poses.py` e do `medir.py`:** cada medida mede o que o nome diz? Lado, unidade e sinal estão certos?
2. **Regra nova do apoio em `peso.py`:** ela esconde algum caso real de peso fora dos pés?
3. **Números:** os do `AGACHAR.md` batem com os de `medidas/*.json`? E os do manual com os de `estudos-animacao/manual/medidas/`?
4. **Só leitura:** algum script poderia gravar por cima de um `.blend`?

### 24/12: pele da G25 no oficial (aprovada)

- **O que o Caio aprovou:** primeiro, uma cópia do e1e7 com só a pele da G25 e um vídeo comparando os dois. Depois de receber o vídeo, levar essa pele para o oficial e abrir um pull request em rascunho para o Codex, sem juntar nada à `main`.
- **O que foi feito:** o e1e8, um arquivo novo. É o e1e7 com os pesos de 105 vértices das axilas e dos ombros copiados da G25, em 6 grupos (`chest`, `spine`, `shoulder.L/R`, `upper_arm.L/R`).
- **O que não mudou:** malha, ossos, Shape Keys, animações, cauda e os 15 vértices de `thigh.L`. O e1e7, o e1e6 e a G25 estão intactos.
- **Registro:** `kumo-3d-rodin/v9-novo/V9-O/correcao/pele_oficial/incorporacao/REGISTRO_E1E8.md`, com a conferência na mesma pasta.
- **Relatório:** `kumo-3d-rodin/v9-novo/V9-O/correcao/pele_oficial/PELE.md`, com vídeo e imagens na mesma pasta e números em `medidas/`.
- **Scripts:** `kumo-3d-rodin/v9-novo/src/pele_oficial/`.
- **Defeitos já conhecidos:** estão no relatório, em "O que não melhora ou piora".
- **Kumo parado:** em repouso ele é idêntico, mas na animação `Parado` a pele da axila muda um pouco. O Caio foi avisado disso antes de aprovar.

Codex, vale a pena revisar:

1. **Travas do `trocar_pele.py`:** existe algum jeito de ele gravar por cima de um arquivo que já existe, ou de mudar algo fora dos 105 vértices e dos 6 grupos?
2. **Contas do `medir_pele.py`, `medir_corpo.py` e `medir_trocas.py`:** cada medida mede o que o nome diz? Lado, unidade e quadros estão certos?
3. **Conferência do oficial novo (`conferir_incorporacao.py`):** ela deixaria passar alguma diferença que não foi aprovada?
4. **Números:** os do `PELE.md` batem com os de `medidas/*.json`? E os do `REGISTRO_E1E8.md` com os de `incorporacao/conferencia.json`?
5. **Arquivos congelados:** os md5 acima continuam iguais?

### 24/12: aceno novo no oficial (aprovado)

O e1e7 virou o oficial, até o e1e8 entrar: é o e1e6 com só `O_Acenar` trocada. Registro em `kumo-3d-rodin/v9-novo/V9-O/correcao/piloto_acenar/incorporacao/REGISTRO_E1E7.md`.

## Code Review Rules

- **Escopo:** revise só os arquivos citados na descrição do pull request. A `main` está muito atrás, então quase tudo aparece como novo. Isso não é defeito.
- **Arquivo congelado alterado é P0.** Compare pelo md5 ou pelo sha256 acima, não pelo diff com a `main`.
- **Escrita fora do autorizado é P1.** Um script grava só na cópia experimental, nunca por cima do arquivo de base, e só muda o que a descrição autoriza.
- **Conta errada é P1.** Procure unidade trocada (metro e milímetro), lado trocado (a direita do Kumo é o −x e ele olha para −y), quadro pulado, média ou porcentagem calculada errado e medida que não mede o que o nome diz.
- **Relatório diferente da medida é P1.** Os números do `.md` precisam bater com os `.json` da pasta `medidas/`.
- **Proposta apresentada como decisão é P1.** Só é "aprovado" o que está assim em `DECISOES.md`. Números de corte são propostas.
- **Braço reto:** quando o pedido citar o braço reto, o escopo é `kumo-3d-rodin/v9-novo/V9-O/correcao/braco_reto/` e `kumo-3d-rodin/v9-novo/src/braco_reto/`. Responda às cinco perguntas do `BRACO_RETO.md`, em comentários de linha nele, mesmo quando concordar.
- **Rigidez:** quando o pedido citar a rigidez, o escopo é `kumo-3d-rodin/v9-novo/V9-O/correcao/rigidez/`, `kumo-3d-rodin/v9-novo/src/rigidez/` e a função `braco_alvo`. Responda às cinco perguntas do `RIGIDEZ.md`, em comentários de linha nele, mesmo quando concordar.
- **Julgamento:** quando o pedido citar o julgamento, o escopo é o projeto inteiro e vale o `julgamento/CONVOCACAO.md`. Se só puder comentar em linhas, comente no `julgamento/DOSSIE.md` e comece cada comentário com "Acusador:", "Analítico:" ou "Juiz:".

Para cada problema, diga o arquivo e a linha, o que acontece de errado e como conferir. Se não conseguiu conferir, diga isso.

Não aponte estilo de código: os scripts são ferramentas internas, compactas de propósito. Caminhos para uma pasta temporária também são esperados, porque os dados intermediários não vão para o repositório.

Não julgue a aparência do Kumo só pelo código. Isso pede ver as imagens e os vídeos, e a decisão é do Caio.
