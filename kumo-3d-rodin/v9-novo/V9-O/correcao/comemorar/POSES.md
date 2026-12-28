# Comemorar: poses principais

**Atualização de 28/12:** o Caio aprovou animar estas poses numa cópia. O resultado está em [ANIMACAO.md](ANIMACAO.md).

28/12. **Em avaliação.** Nada foi animado, e nenhum `.blend` mudou. A cópia experimental só será criada se o Caio aprovar as poses, a partir do e1e11.

**A ação em uma frase:** "Consegui!" Ele se encolhe, pula com um punho para o alto, cai e ainda vibra.

![As seis poses](1_poses.jpg)

## As poses

| Pose | O que acontece | Quadril |
|---|---|---|
| 1. Em pé | Igual ao `Parado` | 0 |
| 2. Encolhe | Dobra os joelhos e fecha as mãos para juntar força | desce 10 cm |
| 3. Pula | Punho direito no alto, corpo inclinado, uma perna esticada e a outra dobrada, boca aberta | sobe 24 cm |
| 4. Cai | Os joelhos amortecem e os braços abrem para equilibrar | desce 10 cm |
| 5. Vibra | Olhos fechados, punho direito para cima, cabeça tombada | desce 4,5 cm |
| 6. Assenta | Relaxa e volta para a pose 1 | desce 2 cm |

## O que muda em relação ao de hoje

![Hoje e proposta](2_hoje_e_proposta.jpg)

- **Hoje:** os dois braços sobem iguais e ficam colados no rosto.
- **Proposta:** um braço conta a história e o outro equilibra. A cabeça tomba para o lado contrário e abre espaço para o punho.

## Conferência

A coluna "Hoje" mede só quatro quadros do `Comemorar` atual (6, 12, 16 e 26), com a mesma régua.

| Item | Proposta | Hoje |
|---|---|---|
| Mão ou braço dentro do corpo | 0 | até 61 mm |
| Pele entrando em outra parte ou nela mesma (corte 40) | até 24 mm | até 84 mm |
| Menor volume nas juntas (corte 70%) | 80% (joelho direito) | 80% (joelho direito) |
| Punho além do limite da junta | não | não |
| Peso nas poses com os pés no chão | dentro, com 2,5 cm de folga ou mais | dentro |

## O que ainda incomoda

- **Punho no alto:** a mão do Kumo não fecha inteira. De longe, parece uma mão meio fechada.
- **Vista de três quartos pela direita:** no pulo, a mão fica na frente da cabeça, e só 15% dela aparece no contorno. De frente são 94%.
- **Altura do braço:** 42° acima da horizontal. Com a cabeça tombada, o manual vai até 50°.

## Depois da aprovação

Animar numa cópia do e1e11, com o `Comemorar` de hoje guardado, conferir todos os quadros e as trocas no Godot, e apresentar o vídeo.

## Arquivos

- `poses.json` e `medidas/poses.json`.
- Scripts novos em `kumo-3d-rodin/v9-novo/src/comemorar/`: `punhos.py` (direção da mão dentro do limite), `medir_poses.py` e `folhas.py`.
- O `src/agachar/poses.py` ganhou `pes`, `tomba`, `vira`, `boca`, `palpebras`, `do_ombro` e as opções `jogo` e `bracos`. As sete poses do agachar dão as mesmas medidas de antes.
- O `src/agachar/animar/quadros.py` usa agora o `luz.py`, com a mesma conta. O quadro 11 do agachar saiu idêntico.
