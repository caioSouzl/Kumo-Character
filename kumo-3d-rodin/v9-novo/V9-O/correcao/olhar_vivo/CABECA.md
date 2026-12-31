# A cabeça acompanha os olhos (teste)

30/12. **Em avaliação: experimento, nada mudou no oficial nem no estúdio.** Feito numa cópia do e1e14: `experimental/kumo_v9_O_exp_e1e14_olhar_cabeca.blend`, md5 `b2bd1d89a0e4f12e61df75eb3f4e1fb4`.

**O vídeo `olhar_cabeca.mp4`** compara o mesmo olhar só com os olhos e com a cabeça junto.

## Como se comporta

1. Os olhos saltam até o alvo.
2. A cabeça sai 2 quadros depois (regra do projeto) e vai mais devagar.
3. Enquanto ela gira, os olhos voltam para o meio sem largar o alvo.

| Ajuste | Valor | De onde veio |
|---|---|---|
| Olhada em que a cabeça não se mexe | até 8° | Escolha nossa |
| Quanto a cabeça faz do que passa disso | 75% | Escolha nossa |
| Atraso da cabeça | 2 quadros (83 ms) | Regra do projeto |
| Duração do giro da cabeça | 200 ms + 8 ms por grau | Escolha nossa |
| Limite da cabeça | 35° para o lado, 20° para cima, 15° para baixo | Escolha nossa |
| Divisão com o pescoço | 30% pescoço, 70% cabeça | Escolha nossa |

Os estudos com medida clara são em macacos, onde a cabeça quase não ajuda abaixo de uns [20 a 25°](https://pmc.ncbi.nlm.nih.gov/articles/PMC3191847). O corte de 8° é mais baixo de propósito, para o movimento aparecer num personagem.

## Medidas (`medidas/cabeca.json`)

| Quanto o olhar erra o alvo | Só os olhos | Com a cabeça |
|---|---|---|
| Com tudo parado: média / maior | 3,5° / 16,5° | 0,2° / 1,8° |
| Depois que o olho chega, só nos 38 quadros com a cabeça ainda girando: média / maior | 3,8° / 16,5° | 1,5° / 20,5° |
| Olho fora do meio: média / maior | 14,9° / 28,8° | 10,5° / 41,1° |

- Corrigido depois da revisão do Codex: a linha da cabeça girando misturava quadros com a cabeça parada e mostrava 0,5°.
- A cabeça gira no máximo 15,5° para o lado e 11,5° para cima neste teste.
- As 44 animações antigas não mudaram.

## Como funciona

- O esqueleto tem um **"cabeça estável"** (`cabeca_estavel`, 0,8), que segura a cabeça parada no mundo. A ação de teste o desliga (0); sem isso a cabeça quase não gira.
- Cada olho recebe sua própria correção em `controle_olho.L/R`, porque os dois olhos apontam para lados diferentes.

## O que não faz ainda

- Numa troca grande, de um lado para o outro, o olho chega ao limite e só alcança o alvo quando a cabeça chega (os 20,5° da tabela).
- A olhada é uma direção, não um ponto: não há correção para alvo muito perto.
- Funciona na gravação do Blender e no estúdio. O Godot ainda não tem a cabeça acompanhando.
- O tronco não ajuda em olhadas grandes.
- O tronco e os braços não reagem ao olhar durante uma animação.

## Em cima das animações (31/12)

Medido na memória, com o olhar para a direita, a esquerda, cima e baixo, em 8 animações e 410 poses (`medidas/cabeca_andando.json`). Nada foi gravado.

- **Andar, caminhar e correr:** a dobra que o olhar soma no pescoço é praticamente a mesma do Kumo parado (até uns 90 cm² a mais). Nenhuma pele estica mais do que a própria animação já esticava.
- **Comemorar:** olhar para cima com os braços erguidos é o que mais dobra, 242 cm² contra 146 sem olhar.
- **Falta:** ligar isso às animações gravadas, no estúdio e no Godot. O teste mostra que cabe, não que está pronto.

## No estúdio (aprovado em 30/12)

- Mesmos números, ao mexer nos olhos (losangos, réguas ou linha do tempo). O botão "Cabeça acompanha" desliga.
- O giro entra só na hora de desenhar: a pose montada não muda.
- Conferido contra o Blender em 9 posições do olhar: pele, íris e reflexo diferem no máximo 0,08 mm.
- Não entra nas animações gravadas do arquivo nem no "Copiar animação".

## Arquivos

`kumo-3d-rodin/v9-novo/src/olhar_vivo/`: `cabeca.py`, `testar_cabeca.py` e `video_cabeca.py`.
