# Olhar com velocidade humana

30/12. **Aprovado pelo Caio: a velocidade entrou no estúdio** ([registro](../olhos_giro/incorporacao/REGISTRO_E1E14.md)). O texto abaixo é o de antes da aprovação. Funciona em cima da cópia `experimental/kumo_v9_O_exp_e1e13_olhos_giro_2.blend` ([olhos, segunda versão](../olhos_giro/v2/OLHOS_2.md)).

**O pedido do Caio:** olhar com velocidade mais próxima da humana, para não gastar tanto tempo nas animações.

**O vídeo `olhar_vivo.mp4`** mostra o mesmo olhar dos dois jeitos: o suave, parecido com o que há hoje, e o humano.

## A diferença

O olho humano não desliza: fica parado, salta e fica parado.

| | Hoje | Humano |
|---|---|---|
| Duração de um movimento | 3 a 18 quadros (125 a 750 ms) para 1 a 9° | 33 ms para 5°, 45 ms para 11°, 103 ms para 38° |
| Velocidade máxima | 5 a 64 graus/s | 313 a 713 graus/s |
| Quem desenha o movimento | O animador | O programa |

A regra usada é `duração = 21 ms + 2,2 ms por grau`, a medida publicada para o salto do olho ([fonte](https://arxiv.org/pdf/1906.07183)); outros estudos dão números um pouco diferentes. A largada e a chegada são macias.

## Como usar

**No Blender (vídeos),** numa cópia experimental: diga o quadro e para onde olhar.

```python
import olhar
olhar.gravar(rig, 'Meu_olhar', [(1, 0, 0), (24, 1.5, 0), (60, 0, 0)], fim=96, vida=True)
```

**No Godot (jogo),** com o nó `olhar.gd` dentro do esqueleto:

```gdscript
$olhar.olhar_para(inimigo.global_position)   # segue um lugar
$olhar.mover(1.5, 0)                         # direita do Kumo
$olhar.soltar()                              # volta para a animação
```

O que vem junto, sem animar:

- **Piscada** em salto de 25° ou mais (o corte é escolha nossa).
- **Olhadinhas** enquanto nada muda (`vida`).
- **Limite e freio** de cada olho, os mesmos do modelo.
- **Reflexo** seguindo 30%.
- **`calma`:** 1 é humano; 2 é duas vezes mais lento, se ficar rápido demais no desenho.

## Conferências

| Teste | Resultado |
|---|---|
| Giro dos ossos no Godot contra o Blender (252 comparações) | Diferença máxima de 0,056° |
| Duração e velocidade do salto no Godot | As da tabela acima |
| Piscada e reflexo no Godot | Funcionam (vistos em foto) |
| Gravação no Blender: ações antigas que mudaram (44 conferidas) | 0 |

## O que não faz ainda

- **A cabeça não acompanha.** Numa pessoa, em olhar grande, os olhos saltam e a cabeça vai atrás. É o próximo passo natural.
- **As animações que já existem não mudaram.** Elas continuam com o olhar lento; convertê-las precisa de autorização.
- **Os olhos não se cruzam** para olhar algo muito perto.
- **Não testado:** a página do estúdio, o Roblox e o Godot rodando ao vivo com o jogo (os testes foram quadro a quadro).
- **Se os limites dos olhos mudarem,** os números copiados em `olhar.gd` precisam ser atualizados.

## Arquivos

- `kumo-3d-rodin/v9-novo/src/olhar_vivo/`: `olhar.py` (Blender), `olhar.gd` (Godot), `conferir.py`, `testar.gd` e `medir_hoje.py`.
- Números em `medidas/hoje.json`.
