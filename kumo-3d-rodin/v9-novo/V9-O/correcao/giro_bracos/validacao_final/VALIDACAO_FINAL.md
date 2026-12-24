# Validação final do passo 1

**Situação: em avaliação.** A cópia corrigida não foi aprovada, não substitui a G25 e não entrou no modelo oficial. O passo 2 não começou. Nenhum `.blend` foi alterado nesta validação.

**Decisão do Caio (24/12): não aprovada como candidata preferida.** Veja a [conclusão técnica](#conclusão-técnica), no fim.

Versões comparadas: V9-O original, G25 e corrigida (`experimental/kumo_v9_O_exp_G25_giro_bracos.blend`). "Dentro" = as superfícies se cruzam e passam de 15 mm. Total: 43 animações, 1.546 quadros.

## Resultado

| Pergunta | Resposta |
|---|---|
| O giro extra saiu? | **Sim.** 0,0° de diferença para o original, menos em 90 quadros que um limite do rig segura (até 8,2°) |
| Mudou algo além do autorizado? | **Não.** Só rotação de 8 ossos, em 29 ações |
| Tempo e repouso foram preservados? | **Sim** |
| As trajetórias foram preservadas? | **Em parte.** O gesto é o mesmo, mas a mão passa por pontos diferentes do original, até 14 cm |
| O braço entra menos no corpo? | **Sim no total:** 675 → 469 quadros. **Não em todas:** 3 ações pioram e 8 melhoram num ponto e pioram em outro |
| O Godot mostra o mesmo que o Blender? | **Sim em todo quadro de animação** (até 0,08 mm). Entre quadros e nas trocas há diferenças, que já existiam na G25 |

## 1. O que mudou nas 43 animações

- **Mudaram 29 ações**, só em `rotation_quaternion` de clavícula, braço, antebraço e mão, dos dois lados: 928 curvas, 8.520 chaves. Tabela por ação e osso no fim e em `12_tabela_43_acoes.jpg`.
- **Não mudaram 14:** Boca_Abrir, Cauda_Alegre, Cauda_Balanco, Cauda_Contracao, Cauda_Curiosa, Cauda_Curva, Cauda_Esticar, Cauda_Extensao, Cauda_Irritada, Cauda_Medo, Cauda_Onda, Cauda_Repouso, Lingua_Lancar e Piscar.

| Osso | Giro extra removido da pele | Maior mudança na chave |
|---|---|---|
| Clavícula E / D | 1,8° / 16,0° | 1,8° / 16,0° |
| Braço E / D | 27,4° / 27,6° | 29,1° / 42,8° |
| Antebraço E / D | 14,4° / 38,0° | 41,8° / 52,3° |
| Mão E / D | 0,0° / 46,9° | 14,4° / 32,1° |

O giro removido é constante por osso. A chave muda mais porque cada osso também compensa o de cima.

## 2. O que não mudou

| Verificação | Resultado |
|---|---|
| 461.069 propriedades dos dois `.blend` | 3.648 diferentes, todas nas curvas de rotação dos 8 ossos |
| Pesos, pivôs, malha, UV, Shape Keys, drivers, limites, materiais, cauda, os 15 vértices de `thigh.L` | Idênticos |
| 14.362 canais dos dois `.glb` | Só a rotação dos mesmos 8 ossos |
| Os outros 48 ossos que deformam, nos 1.546 quadros | 0,0° de diferença |
| Tempo das chaves e duração | Idênticos |
| Kumo parado, sem ação | Idêntico nas três versões |

**Trajetória das mãos contra o original:**

| | G25 | Corrigida |
|---|---|---|
| Distância típica (mediana) | 34 mm | **21 mm** |
| Pior caso | **58 mm** | 142 mm (O_Agachar, mão direita) |

A causa são os pivôs dos braços, que já tinham mudado 28 a 61 mm antes do passo 1. O mesmo ângulo leva a mão a outro ponto. O caso mais visível depois de O_Agachar é a mão direita de O_Mostrar: 90 mm fora e percurso 44% mais longo.

## 3. Braço, antebraço e mão dentro do corpo

| Quadros | Original | G25 | Corrigida |
|---|---|---|---|
| Com braço dentro (>15 mm) | 449 | 675 | **469** |
| Muito dentro (>40 mm) | 352 | 562 | **414** |
| No tronco | 374 | 585 | **345** |
| Na cabeça ou no pescoço | 77 | 90 | **126 (pior)** |
| Na perna | 93 | 97 | **52** |
| No outro braço | 38 | 35 | **30** |

**O_Apontar e O_Duvida** (`7_O_Apontar_e_O_Duvida.jpg`):

| | Original | G25 | Corrigida | O que sobra |
|---|---|---|---|---|
| O_Apontar | 0 | 11 quadros, 65 mm | 1 quadro, 41 mm | Quadro 10, antebraço esquerdo no tronco |
| O_Duvida | 0 | 15 quadros, 65 mm | 3 quadros, 28 mm | Quadros 8 e 9 (esquerdo) e 43 (direito) |

**Pior que a G25** (`9_onde_a_corrigida_perde.jpg`):

| Ação | G25 | Corrigida | Onde |
|---|---|---|---|
| O_Acenar | 25 quadros, 60 mm | **48 quadros, 82 mm** | Mão direita na cabeça |
| Cair | 10 quadros, 64 mm | 12 quadros, 81 mm | Mão esquerda na cabeça |
| Comemorar | 9 quadros, 56 mm | 11 quadros, 72 mm | Mão esquerda na cabeça (no tronco melhora) |
| O_Agachar | 0 | 6 quadros, 49 mm | Braço na base da cabeça (no tronco melhora) |
| KQ_Dancar | 57 mm | 83 mm | Mão direita no tronco, em menos quadros |
| KQ_Levar_Golpe | 0 | 1 quadro, 35 mm | Braço no pescoço |
| KQ_Trotar | 0 | 2 quadros, 24 mm | Braço na cabeça |

Mãos atravessando a barriga nas ações `KQ_`, até 187 mm, existem nas três versões. O passo 1 não causa nem resolve.

## 4. Tipos de movimento e trocas

Quadros com o braço dentro (original / G25 / corrigida). Imagem: `8_repouso_e_tipos_de_movimento.jpg`.

| Movimento | Braço esquerdo | Braço direito |
|---|---|---|
| Perto do tronco | 203 / 470 / **199** | 232 / 202 / **234 (pior)** |
| Para o lado | 88 / 81 / 88 | 3 / 1 / 2 |
| À frente | – | 91 / 65 / 65 |
| Erguido | 22 / 23 / 27 | 67 / 71 / **94 (pior)** |

O ganho está quase todo no braço esquerdo.

**Trocas entre ações no Godot** (104 pares, 0,25 s, 832 amostras): braço dentro em 336 → **132** amostras. Pioram KQ_Andar > Parado (0 → 60 mm), O_Acenar > Parado (17 → 52 mm), Parado > Cair (48 → 74 mm), Cair > Parado (45 → 62 mm), Parado > O_Acenar e O_Andar > O_Acenar (0 → 31 mm), além de entradas e saídas de KQ_Sentar, KQ_Sentado, KQ_Dancar e KQ_Trotar (16 a 27 mm a mais).

## 5. Blender e Godot

Godot 4.4.1, `.glb` a 24 fps, otimizador de animação desligado.

| Situação | Diferença | É do passo 1? |
|---|---|---|
| Todos os 1.546 quadros | Até 0,08 mm na pele e 0,05° nos ossos | Não |
| Malha pronta no Godot, 108 poses | Até 0,5 mm, na cauda | Não |
| Silhueta em 6 poses | 0,4 a 0,5% dos pixels, na borda | Não |
| Meio do caminho entre dois quadros | Típico 1,3 mm. Braços até 6,7° (G25: 7,2°). Pernas até 43°, em KQ_Trotar | Não |
| Troca de ação, braços | Típico 20 mm, até 60 mm | Não |
| Troca de ação, pernas | Até 206 mm (KQ_Andar > KQ_Trotar) | Não |

- **Entre quadros:** o Godot liga um quadro ao outro em linha reta. O Blender recalcula a pose.
- **Pernas nas trocas:** o Blender recalcula o apoio do pé durante a mistura. O Godot mistura poses prontas.
- **Piscar, boca e cauda:** só têm chaves da própria parte. Tocadas sozinhas no jogo, levam os braços de volta ao repouso (até 176 mm). Precisam tocar por cima da ação principal.
- **Sete ações** (Boca_Abrir, Cauda_Curva, Cauda_Esticar, Cauda_Onda, Lingua_Lancar, Piscar e Pose_Apresentacao) começam 1 quadro atrasadas no `.glb`.
- **Repetição:** nenhuma animação chega ao Godot marcada para repetir. O jogo precisa marcar.

Imagens: `10_blender_x_godot.jpg` e `11_trocas_blender_x_godot.jpg`.

## Limites desta validação

- O teste rodou no motor Godot, não no jogo. O jogo desta branch ainda usa um Kumo provisório desenhado por código.
- As trocas usaram mistura de 0,25 s. Outro tempo dá outros números.
- "15 mm" e "40 mm" são cortes propostos por mim, ainda não aprovados.

## Correção do relatório anterior

O `RELATORIO.md` dizia que o caminho das mãos mudava até 18%. Está errado: chega a 44% na mão direita de O_Mostrar. Já corrigi lá.

## Recomendação

Aprovar a corrigida como candidata preferida, **sem** entrar na oficial. Ela tira um erro na origem e melhora o total. O que piora está na posição da mão, principalmente perto da cabeça, e só se resolve ajustando pose, o que continua congelado. Se O_Acenar, Cair e Comemorar precisarem estar limpas antes, o certo é manter em avaliação.

## Vídeos

Gravados no Godot, com original, G25 e corrigida lado a lado: `godot_1_perto_do_tronco.mp4`, `godot_2_apontar_duvida_mostrar.mp4` e `godot_3_maos_na_cabeca.mp4`.

Números em `medidas/`. Código em `src/validacao_passo1/`.

## Tabela das 29 ações

Maior mudança na chave, em graus, por osso (E = esquerdo, D = direito). "Dentro" em quadros / pior mm.

| Ação | clavícula E | braço E | antebraço E | mão E | clavícula D | braço D | antebraço D | mão D | Chaves | Mão até a G25 (mm) | Mão até o original (mm) | Dentro: original | G25 | corrigida |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Acenar | 1,8 | 27,7 | 41,5 | 14,4 | 16,0 | 16,9 | 18,2 | 16,8 | 392 | 39 | 43 | – | – | – |
| Apontar | 1,8 | 27,5 | 41,7 | 14,4 | 16,0 | 37,7 | 15,2 | 14,9 | 248 | 70 | 78 | – | 7 / 49 mm | – |
| Cair | 1,8 | 29,0 | 41,7 | 14,4 | 16,0 | 19,1 | 16,7 | 14,9 | 200 | 47 | 44 | 9 / 57 mm | 10 / 64 mm | 12 / 81 mm |
| Caminhar | 1,8 | 28,0 | 41,6 | 14,4 | 16,0 | 36,8 | 16,6 | 14,9 | 200 | 54 | 21 | – | 18 / 63 mm | – |
| Comemorar | 1,8 | 29,0 | 41,7 | 14,4 | 16,0 | 37,7 | 15,5 | 14,9 | 296 | 58 | 44 | 12 / 50 mm | 15 / 83 mm | 14 / 72 mm |
| Correr | 1,8 | 28,4 | 38,6 | 14,4 | 16,0 | 36,8 | 35,2 | 14,9 | 136 | 73 | 60 | 5 / 29 mm | 12 / 73 mm | 5 / 29 mm |
| KQ_Andar | 1,8 | 27,4 | 41,7 | 14,4 | 16,0 | 38,6 | 14,3 | 19,5 | 256 | 49 | 13 | 13 / 71 mm | 14 / 65 mm | 12 / 69 mm |
| KQ_Conversar | 1,8 | 27,0 | 39,0 | 14,4 | 16,0 | 39,9 | 36,0 | 20,8 | 568 | 61 | 38 | 71 / 185 mm | 71 / 186 mm | 71 / 187 mm |
| KQ_Dancar | 1,8 | 28,0 | 40,1 | 14,4 | 16,0 | 39,1 | 35,2 | 22,1 | 200 | 52 | 33 | 22 / 86 mm | 24 / 57 mm | 17 / 83 mm |
| KQ_Levantar | 1,8 | 27,4 | 41,7 | 14,4 | 16,0 | 42,8 | 38,6 | 26,7 | 208 | 51 | 46 | 22 / 185 mm | 26 / 183 mm | 22 / 186 mm |
| KQ_Levar_Golpe | 1,8 | 27,5 | 41,7 | 14,4 | 16,0 | 36,8 | 14,5 | 14,9 | 88 | 50 | 8 | 1 / 33 mm | 11 / 71 mm | 1 / 35 mm |
| KQ_Mexer | 1,8 | 27,5 | 41,7 | 14,4 | 16,0 | 36,6 | 14,5 | 14,9 | 392 | 50 | 37 | 26 / 186 mm | 49 / 186 mm | 27 / 186 mm |
| KQ_No_Ar | 1,8 | 27,2 | 41,8 | 14,4 | 16,0 | 42,7 | 13,6 | 13,9 | 488 | 74 | 58 | 61 / 139 mm | 61 / 152 mm | 61 / 137 mm |
| KQ_Parado | 1,8 | 27,5 | 41,7 | 14,4 | 16,0 | 36,7 | 14,5 | 14,9 | 488 | 50 | 4 | – | 61 / 63 mm | – |
| KQ_Pousar | 1,8 | 27,3 | 41,7 | 14,4 | 16,0 | 42,5 | 20,3 | 14,9 | 248 | 72 | 55 | 26 / 183 mm | 31 / 182 mm | 26 / 186 mm |
| KQ_Sentado | 1,8 | 27,3 | 39,9 | 14,4 | 16,0 | 38,2 | 25,5 | 11,1 | 328 | 43 | 26 | 41 / 95 mm | 41 / 87 mm | 41 / 97 mm |
| KQ_Sentar | 1,8 | 27,4 | 41,7 | 14,4 | 16,0 | 40,2 | 32,1 | 18,6 | 256 | 49 | 26 | 28 / 153 mm | 32 / 152 mm | 28 / 148 mm |
| KQ_Trotar | 1,8 | 27,4 | 39,6 | 14,4 | 16,0 | 41,2 | 42,0 | 12,6 | 176 | 66 | 58 | 22 / 160 mm | 22 / 167 mm | 22 / 165 mm |
| O_Acenar | 1,8 | 26,4 | 41,4 | 14,4 | 16,0 | 24,9 | 30,2 | 23,7 | 392 | 55 | 36 | 28 / 68 mm | 25 / 60 mm | 48 / 82 mm |
| O_Agachar | 1,8 | 27,5 | 41,7 | 14,4 | 16,0 | 38,6 | 17,4 | 14,9 | 392 | 90 | 142 | 29 / 57 mm | 18 / 51 mm | 6 / 49 mm |
| O_Andar | 1,8 | 27,9 | 41,7 | 14,4 | 16,0 | 36,6 | 22,8 | 20,7 | 200 | 53 | 26 | – | 11 / 37 mm | – |
| O_Apontar | 1,8 | 28,2 | 41,7 | 14,4 | 16,0 | 36,6 | 32,5 | 17,2 | 296 | 79 | 60 | – | 11 / 65 mm | 1 / 41 mm |
| O_Correr | 1,8 | 28,3 | 39,3 | 14,4 | 16,0 | 37,1 | 52,3 | 32,1 | 136 | 70 | 70 | – | 3 / 31 mm | – |
| O_Duvida | 1,8 | 28,2 | 41,7 | 14,4 | 16,0 | 38,1 | 23,7 | 25,8 | 392 | 98 | 84 | – | 15 / 65 mm | 3 / 28 mm |
| O_Mostrar | 1,8 | 28,9 | 41,7 | 14,4 | 16,0 | 36,6 | 26,7 | 14,9 | 360 | 98 | 90 | – | 8 / 63 mm | – |
| O_Pensando | 1,8 | 28,2 | 41,7 | 14,4 | 16,0 | 36,6 | 48,8 | 18,8 | 488 | 86 | 77 | 28 / 40 mm | 58 / 65 mm | 47 / 59 mm |
| Parado | 1,8 | 27,6 | 41,7 | 14,4 | 16,0 | 36,3 | 16,8 | 14,9 | 392 | 48 | 8 | – | – | – |
| Pose_Apresentacao | 1,8 | 27,4 | 41,7 | 14,4 | 16,0 | 39,8 | 14,5 | 14,9 | 8 | 44 | 20 | 1 / 67 mm | 1 / 84 mm | 1 / 58 mm |
| Pular | 1,8 | 29,1 | 41,7 | 14,4 | 16,0 | 36,6 | 24,2 | 14,9 | 296 | 82 | 68 | 4 / 39 mm | 20 / 74 mm | 4 / 40 mm |

## Conclusão técnica

**A correção do giro extra é válida como experimento. A variante ainda não está aprovada como candidata preferida, porque não preserva satisfatoriamente todas as trajetórias e interações corporais.**

A recomendação acima, de aprovar, era minha e fica só como registro. Vale a decisão do Caio.

**O que o experimento provou**

- O giro extra saiu sem tocar em pesos, pivôs, malha, Shape Keys, cauda ou estrutura do rig.
- O braço dentro do corpo caiu de 675 para 469 quadros. O_Apontar foi de 11 para 1 e O_Duvida, de 15 para 3.
- Todos os quadros aparecem no Godot como no Blender.

**Por que não foi aprovada**

| Motivo | Medida |
|---|---|
| O_Acenar piorou | 25 → 48 quadros com a mão direita na cabeça, até 82 mm. O original tinha 28 |
| Trajetória em O_Agachar | Mão direita até 142 mm fora do original |
| Trajetória em O_Mostrar | Percurso da mão direita 44% mais longo |
| Braço direito | Perto do tronco, 202 → 234 quadros; erguido, 71 → 94 |
| Trocas entre ações | KQ_Andar > Parado, 0 → 60 mm; as de KQ_Sentar, KQ_Sentado, KQ_Dancar e KQ_Trotar ficam 16 a 27 mm mais fundas |

**Critério para a próxima versão (definido pelo Caio)**

Não é preciso repetir a trajetória exata do original, porque os pivôs já tinham mudado de lugar. É preciso preservar:

| Exigência | O que esta validação mediu |
|---|---|
| Intenção do gesto | Só em parte: ângulo do braço e caminho da mão |
| Silhueta | Não comparada entre as versões; só entre Blender e Godot |
| Distância natural entre os membros | Só em parte: mediu quando um entra no outro, não a folga entre eles |
| Consistência das transições | Sim, em 104 trocas |

**Situação**

- G25: continua a candidata preferida.
- Cópia corrigida: preservada como variante experimental independente.
- Modelo oficial: congelado. Passo 2: não começou.
- Os 15 vértices da base da cauda: intocáveis.
- Poses, pesos, pivôs, geometria, rig, Shape Keys e animações: nenhum ajuste autorizado.
- Arquivos, hashes, vídeos e relatórios: mantidos, sem sobrescrever nenhuma versão.

Validação encerrada. Aguarda a próxima decisão do Caio.
