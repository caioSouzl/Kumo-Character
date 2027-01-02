# Mão direita com a forma da esquerda (teste, em avaliação)

**Correção de 29/12:** este teste não copiou a mão. Ele só empurrou os pontos da mão direita, que tem um dedo a menos, para perto dos da esquerda. Por isso não prova que copiar a mão seja inviável. A cópia de verdade está em [MONTAGEM.md](../mao_montagem/MONTAGEM.md). As "20 formas" abaixo são 19 e a base.

28/12. **Resultado do teste:** o método funciona como conta, mas **não** dá a mão de cinco dedos. Na pose de repouso, a mão direita da cópia fica mais achatada e com os dedos menos marcados. O Caio ainda não viu isto e não aprovou nada.

- **Cópia:** `experimental/kumo_v9_O_exp_e1e11_mao_espelho.blend`, md5 `b991144b081d5f78545346e6910d1ccd`, feita do e1e11. O e1e11 oficial continua `227e64d64007f1b7341c12524e50d42b`.
- **Imagem:** `maos_frente.png`, em cima a mão de hoje, embaixo a da cópia, na pose de repouso.

## O que foi feito

1. Cada vértice da mão direita (186) foi para a posição do vértice da mão esquerda mais perto, no sistema local do mesmo osso, com o lado trocado.
2. Primeira versão: 96 arestas da mão ficaram com comprimento zero. Correção: relaxamento que aproxima do alvo mantendo o comprimento das arestas. Depois, nenhuma aresta colapsa.
3. As formas de correção (20) recebem o mesmo deslocamento da mão. O efeito delas na mão mudou 0 mm.
4. Os pesos não mudam: 0 vértices diferentes. Fora da mão, tudo igual (0 mm de diferença), incluindo cauda e os 15 vértices de `thigh.L`.

## Números (`medidas/teste.json`)

| Item | Resultado |
|---|---|
| Mão direita movida | 186 de 186 |
| Deslocamento médio / máximo | 14,7 mm / 60,5 mm |
| Distância média / máxima do alvo, depois do relaxamento | 12,3 mm / 50,7 mm |
| Arestas: pior / mediana de proporção | 0,49 / 0,90 |
| Arestas coladas a zero | 0 |

## Por que o espelho no mundo não serve

Espelhar no mundo, em relação ao quadril, piora o resultado: erro de 147 mm. A pose de repouso não é simétrica. Os ossos da mão direita ficam de 190 a 250 mm longe do espelho dos ossos da esquerda. Por isso a comparação é feita por osso (`medidas/erro_por_osso_antes.json`).

## O que não foi testado

- As 44 animações, em todos os quadros (penetração e forma da mão nas poses de ação).
- A importação no Godot.

## Scripts

Em `kumo-3d-rodin/v9-novo/src/mao_espelho/`: `analisar.py` (lê os lados), `erro_por_osso.py` (erro por osso) e `aplicar.py` (grava na cópia; recusa qualquer arquivo sem `experimental` e `mao_espelho` no nome).
