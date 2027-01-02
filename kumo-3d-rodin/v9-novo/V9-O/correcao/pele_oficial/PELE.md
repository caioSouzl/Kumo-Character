# Pele da G25 no oficial

24/12. O Caio autorizou uma **cópia** do e1e7 com só a pele da G25 e um vídeo comparando os dois. **Aprovada por ele em 24/12** e salva no oficial como e1e8: `incorporacao/REGISTRO_E1E8.md`.

Neste relatório, "oficial" é o e1e7, o oficial de antes.

- **Cópia:** `V9-O/correcao/experimental/kumo_v9_O_exp_e1e7_pele_G25.blend`, md5 `fe19bb85ae2c7acc3795669e5ae68849`
- **Vídeo:** `video_antes_depois.mp4`. As 29 animações que mudam, primeiro de frente e depois de costas. Corpo inteiro em cima, axilas de perto embaixo.
- **Imagens:** `1_antes_depois.jpg` e `2_piores_quadros.jpg`

## O que mudou

Só a "pele", que é o quanto cada osso puxa cada ponto do corpo (os pesos). São 105 pontos das axilas e dos ombros, copiados da G25 sem nenhuma conta.

| Comparação | O que é diferente |
|---|---|
| Cópia e oficial e1e7 | 1 de 20.736 itens: os pesos do corpo |
| Cópia e G25 | 32 itens: as curvas do aceno aprovado, que a G25 não tem |
| Arquivos do jogo (.glb), cópia e oficial | Só os pesos. Nenhuma animação muda |

## Os quatro critérios

| Critério | Resultado nas 43 animações |
|---|---|
| Intenção do gesto | Igual. Mãos e cabeça não saem do lugar em nenhum dos 1.546 quadros |
| Silhueta | Quase igual. O contorno muda no máximo 0,4% da área do corpo. Nenhuma mão fica mais ou menos legível |
| Distância entre os membros | Os ossos não mudam. Os quadros com mão ou antebraço dentro do corpo são os mesmos, com a mesma pior profundidade. Onde há folga, ela muda até 48 mm, porque a pele da axila mudou |
| Transições | Mesmo movimento em 67 trocas gravadas no Godot. A pele também estica menos durante elas |

O que já era ruim continua: a pele **não resolve** mão perto da cabeça, tranco nas trocas nem os gestos `KQ_`.

## A pele

| Tronco de cima e braços, 43 animações | Oficial | Cópia |
|---|---|---|
| Arestas esticadas a mais que o dobro, somadas nos quadros | 30.465 | 11.536 |
| Pior esticamento | 10,79 vezes | 5,46 vezes |
| Arestas esticadas assim em mais da metade dos quadros | 13 | 0 |
| Dobras fortes (mais de 60°), somadas nos quadros | 29.830 | 16.330 |
| Pele cruzando a própria dobra, pares somados nos quadros | 29.976 | 17.650 |
| Aceno: pior esticamento | 5,34 vezes | 2,35 vezes, igual ao piloto aprovado |

Aresta é a linha entre dois pontos vizinhos da malha.

As 29 animações do corpo melhoram em esticamento e em dobras. As 14 de rosto e cauda não mudam. O que mais se vê é a axila direita: some a mancha verde esticada sobre o peito.

## O que não melhora ou piora

- **`O_Agachar`:** a quina dura no ombro direito continua, com outro formato.
- **`O_Duvida` e `KQ_Levantar`:** aparece um defeito pequeno novo na axila direita. Na primeira, visto por trás; na segunda, de frente.
- **`Comemorar`:** some a faixa esticada na axila direita, mas fica um recorte irregular.
- **34 dos 1.546 quadros têm mais dobras que o oficial:** O_Duvida (15), KQ_Trotar (11), KQ_Levantar (4), KQ_Pousar (2), Pular (1) e Cair (1). O total de cada uma dessas animações ainda cai, mas em KQ_Trotar quase empata (532 → 530).
- **Um ombro sozinho:** o esquerdo tem mais dobras em 185 quadros (até 11 a mais) e o direito em 38 (até 4 a mais). Em 29 quadros de Cair, Comemorar e KQ_Dancar, um dos ombros tem até 3 arestas esticadas a mais. Fotografei o pior quadro do ombro esquerdo em nove animações, e a diferença quase não aparece.
- **Peito e costas:** os esticamentos leves (acima de 30%) sobem de 445 para 663. Nenhum passa de 66%.

## O Kumo parado

Em repouso, sem animação, o Kumo é idêntico: a malha não muda. Na animação `Parado`, a axila direita fica mais limpa e o contorno muda até 0,13%. A regra "a aparência do Kumo parado não muda" é do Caio, e ele foi avisado dessa mudança antes de aprovar (primeira linha de `1_antes_depois.jpg`).

## Como conferir

Os scripts ficam em `kumo-3d-rodin/v9-novo/src/pele_oficial/`. Cada um explica no começo como rodar.

| Número | Medida | Script |
|---|---|---|
| O que o script gravou, com a lista dos 105 pontos | `medidas/registro.json` | `trocar_pele.py` |
| Travas: 17 de 17 testes | `medidas/travas.json` | `testar_trocar_pele.py` |
| Comparação dos arquivos inteiros, peito e costas, cruzamentos | `medidas/conferencia.json` | `conferir.py` |
| Esticamento e dobras, animação por animação | `medidas/pele.json` | `medir_pele.py` |
| Gesto, silhueta, distância e aceno | `medidas/corpo.json` | `medir_corpo.py` |
| Trocas no Godot | `medidas/trocas.json` | `medir_trocas.py` |
| Oficial novo contra a cópia, o e1e7 e a G25 | `incorporacao/conferencia.json` | `conferir_incorporacao.py` |

O `trocar_pele.py` só aceita o e1e7 como base e a G25 como fonte, pelo md5. Ele para sem entregar nada se a diferença passar dos 6 ossos ou dos 105 pontos, se tocar a cauda ou os 15 pontos de `thigh.L`, ou se a saída já existir. Rodar de novo gera o mesmo arquivo, com o mesmo md5.
