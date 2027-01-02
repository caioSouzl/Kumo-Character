# Kumo para o Roblox: plano (em avaliação)

**Objetivo:** usar o Kumo como skin em qualquer jogo do Roblox.
**Autorização do Caio (02/01):** resolver a versão para o Roblox numa pasta separada e chamar o Codex.
**Regra principal:** tudo fica em `projetos/kumo-roblox/`. O modelo oficial (e1e16) só é lido.

Regras consultadas em 02/01 na documentação oficial (create.roblox.com/docs): *Character body specifications*, *Dynamic head specifications*, *Dynamic head validation*, *Avatar Setup specifications* e *Rigid accessory specifications*.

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
