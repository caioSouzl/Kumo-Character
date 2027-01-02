# Kumo para o Roblox: plano e resultado (em avaliação)

**Objetivo:** usar o Kumo como skin nos jogos do Roblox que aceitam o avatar R15 do jogador. Jogos que exigem R6, trocam o corpo ou tiram acessórios ficam de fora.
**Passo a passo para o Caio:** [`GUIA.md`](GUIA.md).
**Autorização do Caio (02/01):** resolver a versão para o Roblox numa pasta separada e chamar o Codex.
**Regra principal:** tudo fica em `projetos/kumo-roblox/`. O modelo oficial (e1e16) só é lido.

Regras consultadas em 02/01 na documentação oficial (create.roblox.com/docs): *Character body specifications*, *Dynamic head specifications*, *Dynamic head validation*, *Avatar Setup specifications* e *Rigid accessory specifications*.

## Resultado (02/01)
A primeira versão está em `entrega/`. O `src/conferir.py` reabre os arquivos exportados e confere as regras; a lista completa está em `entrega/conferencia.txt`.

| Medida | Limite | Kumo |
|---|---|---|
| Triângulos no total | 10.742 | 8.592 |
| Cabeça / tronco | 4.000 / 1.750 | 3.834 / 1.274 |
| Cada braço / cada perna | 1.248 | 884 / 858 |
| Tamanho da cabeça (studs) | 3 × 3 × 3 | 2,79 × 2,80 × 2,38 |
| Expressões obrigatórias | 17 | 17, mais 3 do olhar e a neutra no quadro 0 |
| Olho à mostra na piscada, visto de 60 direções | sem número oficial | 0% nos dois lados, com as bordas |
| Cauda: triângulos | 4.000 | 2.328 |
| Cauda no encaixe da cintura | caixa de cada escala | cabe nas 3 escalas |

Imagens: [comparação com o oficial](imagens/comparacao.jpg), [expressões](imagens/expressoes.jpg) e [poses de teste](imagens/poses.jpg).

**Defeitos conhecidos:** no aceno, a mão encosta na cabeça; o sorriso é discreto, porque o bico é pontudo.

**Para refazer tudo:** `bash src/construir.sh <oficial e1e16> <pasta temporária> entrega`. Ele confere que o oficial não mudou.

## O que o Codex apontou (02/01)
1. **Ligação de cada quadro com a sua expressão:** feita. O arquivo leva os nomes dos quadros e o `RootFaceJoint`, e o conferidor checa.
2. **Tamanho da cauda por encaixe:** medido. Ela vai na cintura.
3. **"Qualquer jogo" era promessa demais:** objetivo corrigido acima.
4. **A medida da piscada só olhava o centro do olho:** agora ela confere tudo que se vê com o olho aberto. A piscada já estava certa.
5. **O `construir.sh` seguia em frente depois de um erro:** agora para, não toca na entrega e não reaproveita dados antigos.

## Caminho escolhido
O Roblox Studio tem a ferramenta **Avatar Setup**. Ela recebe um corpo bem preparado e cria o que falta: as 15 peças, as tampas, os moldes de roupa e os encaixes de acessório. Então o trabalho aqui é entregar o corpo do jeito que ela exige, e levar prontos o esqueleto e as expressões.

| Exigência | Kumo oficial | O que será feito |
|---|---|---|
| Até 10.742 triângulos: cabeça 4.000, tronco 1.750, cada braço ou perna 1.248 | 15.792, sendo cerca de 8.700 na cabeça | Simplificar, com folga para as tampas |
| Corpo simétrico, virado para a frente, em pose A | Corpo girado de 8° a 18°; braços baixos | Endireitar pelos ossos, espelhar o lado esquerdo (a mão original) e abrir os braços |
| 2 olhos em meia esfera, soltos da pele, com bolsa atrás | O branco do olho faz parte da pele | Recortar o branco, criar a bolsa e um olho novo por lado |
| Dentes de cima, dentes de baixo e língua, soltos, dentro da boca | Há boca por dentro e língua, sem dentes | Ligar a língua e criar duas gengivas discretas, da cor da boca |
| Malha fechada, menos nos olhos e na boca | 17 arestas com defeito | Consertar |
| Uma textura só | 9 imagens | Juntar numa de 1024 (cor, relevo, brilho) |
| Esqueleto R15 com os nomes deles, até 4 ossos por vértice | 117 ossos próprios | Esqueleto novo de 15 partes, com pesos novos |
| 17 expressões gravadas por ossos do rosto | Pálpebras e queixo por ossos | Ossos do rosto filhos de `DynamicHead`, uma expressão por quadro |
| Sem cauda no corpo | Cauda presa | Cauda vira acessório rígido à parte (até 4.000 triângulos) |

## O que se perde
- A cauda fica parada, porque acessório rígido não dobra.
- As 44 animações não vão junto: cada jogo usa as suas.
- Os dedos ficam numa pose fixa na primeira versão.
- O desenho das manchas fica espelhado.

## O que não dá para testar aqui
O Roblox Studio só roda em Windows e Mac. Aqui a conferência é feita por um script próprio, com as regras da tabela, e reabrindo o arquivo exportado. A palavra final é do Studio, no computador do Caio, e da moderação do Roblox.

## Perguntas para o Codex
1. **Caminho:** entregar um corpo de uma peça só, com esqueleto e rosto prontos, para o Avatar Setup completar é melhor do que montar à mão as 15 peças, os moldes e os encaixes?
2. **Simetria:** espelhar o lado esquerdo é a melhor escolha, ou vale manter as manchas de cada lado e espelhar só a forma?
3. **Olhos:** com olhos tão grandes e laterais, o que pode reprovar na validação de piscada? Como evitar?
4. **Expressões:** o bico do Kumo é pontudo. Como fazer sorriso e tristeza que a validação reconheça?
5. **Cauda:** acessório rígido nas costas ou na cintura? Existe jeito permitido de ela se mover?
6. O que mais falta nesta lista?

## Perguntas para o Codex, com o resultado
1. **Contas (`montar.py`, `expressoes.py`, `cauda.py`):** há erro de lado, unidade ou escala?
2. **Conferência (`conferir.py`):** alguma regra passa sem medir o que o nome diz? Falta alguma exigência do Avatar Setup?
3. **Escrita:** algum script poderia gravar por cima do oficial?
