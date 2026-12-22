# Estilo de animação do Kumo (22/12/2026)

**Recomendação: "para, balança, estala".** O corpo fica quase parado, hesita com um balanço de camaleão e resolve a ação de uma vez, em 2 a 4 quadros. É pantomima (atuação sem fala), com movimento de réptil e não de gente.

Testado em cópia do `kumo_v9_O_corrigido_e1e5.blend`. Malha, pesos e rig não foram alterados, e o oficial não foi tocado.

## 1. O que a anatomia dele pede (medido no V9-O)

| Medida | Valor | Consequência |
|---|---|---|
| Cabeça | 67% do volume e 42% da altura | A cabeça manda no peso. O corpo se move por baixo dela, e ela chega depois |
| Cauda | 1,31 m (altura total: 1,96 m), 26 ossos | É o contrapeso e o melhor membro dele: alcança o rosto |
| Braço | Curto: não alcança o próprio rosto (medido no v6) | Gesto humano de mão no rosto sai forçado. Mãos à frente, em pinça, ou a cauda faz o gesto |
| Perna | 33 cm, reta no repouso | Em pé quase não dá passo. Baixando o quadril 5,5 cm, o pé alcança perto de 18 cm para cada lado |
| Pescoço | Osso de 8 cm | Giro moderado (as animações atuais chegam a 24°). O tronco ajuda a virar |

## 2. Estilos comparados

| Estilo | Serve? | Por quê |
|---|---|---|
| Humano realista ou mocap | Não | Os testes de 17/12 já mostraram mão dentro da barriga e pé escorregando: a proporção é outra |
| Borracha anos 30 | Não | Precisa esticar o corpo; quebra o visual low-poly |
| Pantomima de mascote (Pascal, de *Enrolados*) | **Sim** | Os diretores o deixaram mudo e expressivo, pensando em Chaplin [1] |
| Quadros segurados (*Aranhaverso*, *Gato de Botas 2*) | **Sim** | Poses fortes e estalos combinam com as facetas [2][3] |
| Biomecânica de camaleão e lagarto | **Sim** | Dá identidade: só ele se move assim |

## 3. O que vem do animal

| Comportamento real | No Kumo |
|---|---|
| O camaleão balança para a frente e para trás, parado ou andando devagar [4]. Imitar folha é hipótese, não fato provado | O pé hesita no ar: avança, recua e crava |
| Um camaleão que anda no chão (*Brookesia*) acelera dando passos mais frequentes, não maiores [5] | Pressa = mais passos curtos |
| O basilisco corre em duas pernas com a base da cauda erguida; sem cauda, perde essa capacidade [6] | Corrida inclinada, cauda no ar, braços soltos para trás |
| Os olhos varrem separados e se juntam ao seguir um alvo [7] | Cada olho olha para um lado; os dois juntos = "decidi" |
| Na defesa, infla o corpo, enrola a cauda e abre a boca [8][9] | Susto: abaixa, abre a boca e balança |

## 4. Testes (`estilo_camaleao.mp4`, 24 qps)

| Teste | Quadros | Resultado |
|---|---|---|
| 1 Andar balançando | 88 (22 por passo) | O pé apoiado não escorrega; mãos em pinça |
| 2 Congela e estala | 72 | Só a ponta da cauda mexe; depois a cabeça estala em 3 quadros |
| 3 Corrida de lagarto | 12, em loop | A mão entra 11 mm no tronco: falta corrigir |
| 4 Susto e defesa | 60 | Arma a pose em 4 quadros |
| 5 Cauda como mão | 72 | A ponta chega a 7 mm da cabeça, sem atravessar |

Em todos: nada abaixo do chão, a perna sempre alcança o pé, e a cauda não entra na cabeça (`medir.py`; as colisões foram conferidas a cada 2 quadros). São estudos de movimento em render simples, não animações finais.

## 5. Regras do estilo
1. **Três velocidades:** parado (12 a 36 quadros), balanço (12 a 20) e estalo (2 a 4). Nunca velocidade média o tempo todo.
2. **Quadros:** corpo em 2 (12 desenhos por segundo), estalo em 1.
3. **Ordem:** olhos → 2 quadros → cabeça → corpo → cauda.
4. **Parado não é morto:** respiração leve e ponta da cauda viva.
5. **Quadril baixo** para andar e correr.
6. **A cauda mostra a emoção:** enrolada = medo ou atenção; esticada = ação; gancho = curiosidade.
7. **Evitar:** cruzar braços, mão no queixo, braços balançando como marcha, esticar a malha.

## 6. O que falta no V9-O para o estilo completo

| Falta | Medido | Efeito |
|---|---|---|
| **Olhar** | `olho.L/R` movem 0 vértices; a pupila é pintada na cabeça | As ações com `controle_olhar` não mudam nada na tela. É o item mais importante |
| **Língua** | `lingua_*` movem 0 vértices; não há malha de língua | Sem o bote, que é a assinatura do camaleão (o v8 tem) |
| **Inflar** | Não há shape key | A defesa fica sem o corpo inflado |

## Fontes
Lidas pelos resumos da busca, não pelos artigos completos. As regras de tempo (item 5) são escolha minha a partir dos testes, não vêm de fonte.

1. https://whysoblu.com/a-talk-with-the-directors-of-tangled/
2. https://creativebloq.com/features/how-into-the-spider-verse-got-its-mind-blowing-look
3. https://www.yahoo.com/entertainment/puss-boots-last-wish-upped-140014751.html
4. https://dl.acm.org/doi/fullHtml/10.1145/3493842.3493901
5. https://researchconnect.stonybrook.edu/en/publications/locomotor-characteristics-of-the-ground-walking-chameleon-brookes/
6. https://reed.edu/biology/professors/srenn/pages/teaching/web_2006/JAMPbipedalLizards/mechanism.html
7. https://cris.haifa.ac.il/en/publications/eye-movements-in-chameleons-are-not-truly-independent-evidence-fr/
8. https://cob.silverchair.com/jeb/article/225/10/jeb242955/275451/The-functional-basis-for-variable-antipredatory
9. https://www.madcham.de/en/droh-undabwehrverhalten

## Refazer
`blender -b <V9-O e1e5> --python estilo.py -- <copia.blend> <v9-novo/src/animacoes_v9o.py>`; medir com `blender -b <copia.blend> --python medir.py`.

## 7. Cauda como mão (guardada para melhorar)

Arquivo: `cauda_como_mao.mp4` (72 quadros, 24 qps). Ação: `T_Pensa_com_a_Cauda`.

Gerar de novo, a partir de `kumo_v9_O_corrigido_e1e5.blend` (branch `ccr-effd73df-g3h6ol`, pasta `kumo-3d-rodin/v9-novo/V9-O/correcao/`) e `src/animacoes_v9o.py` (mesma pasta `v9-novo`):

```
DX=.033 AB=.30 blender -b kumo_v9_O_corrigido_e1e5.blend --python estilo.py -- teste.blend animacoes_v9o.py
AC=T_Pensa blender -b teste.blend --python medir.py
```

Ajustes pendentes, em ordem:
1. **Braços:** o pedido foi cruzar os braços. Hoje as mãos ficam na frente do peito, em pinça, sem cruzar.
2. **Coçar:** a ponta da cauda chega a 7 mm da cabeça, mas não faz o vaivém de coçar. Falta o movimento de esfregar.
3. **Contato:** a ponta da cauda deve encostar na cabeça de verdade, sem atravessar (teste atual: 7 mm, sem cruzar).
4. **Olhos:** dependem do olhar, que o V9-O ainda não tem (ver seção 6).
