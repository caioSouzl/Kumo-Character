# Dossiê do Kumo, para o julgamento

31/12/2026. Pedido do Caio: apresentar ao Codex tudo o que fizemos e pensamos, para ele nos julgar.

**Aviso ao tribunal:** quem escreveu este dossiê foi o Claude, que é um dos réus. Não confie: confira. Cada afirmação tem o arquivo de prova. O pedido e as três personalidades estão em [`CONVOCACAO.md`](CONVOCACAO.md).

![Evolução](evolucao.jpg)

## 1. Quem fez o quê

- **Caio:** dono do Kumo. Decide, aprova, manda referências. Não é programador.
- **Claude:** faz modelo, esqueleto, animação, estúdio e relatórios.
- **Codex:** revisa desde 24/12.

## 2. A história

| Quando | O que aconteceu | Como terminou | Prova |
|---|---|---|---|
| 08 a 09/11 | Folha do personagem e modelo feito por código | Arquivado | `character-model-sheet/`, `kumo-3d-toon/ARQUIVADO.md` |
| 10/11 | O modelo gerado no Rodin vira o oficial; ganha malha nova, textura e ossos | Virou a base do v6 ao v8 | `kumo-3d-rodin/README.md` |
| 10 a 11/11 | Olhos v1 a v5, em camadas | Substituídos | `kumo-3d-rodin/olhos-v5/` |
| 11 a 12/11 | v6: 7 tentativas de braço e mão; cabeça e olhos novos ("P2") | O P2 foi reprovado ("ficou uma aberração") e apagado. Nasceu a regra: **a aparência não muda** | `kumo-3d-rodin/v6-dev/DECISOES.md` |
| 12 a 26/11 | Estúdio no navegador, boca, língua, olhos com a arte do Caio, cauda nova, andar, correr, pular (v8) | Em uso até o v9 | `kumo-3d-rodin/v6-dev/` |
| 12/12 | v9: outro modelo do Rodin, com malha única | É a linha atual | `kumo-3d-rodin/v9-novo/LEIAME.md` |
| 12 a 14/12 | Cauda do v9: muitas rodadas até ficar reta e no eixo do corpo | Congelada | idem |
| 17/12 | Separação em V9-R (Roblox) e V9-O (mídia social); esqueleto refeito; 8 gestos | V9-O é o foco | `V9-O/LEIAME.md` |
| 18 a 22/12 | Correções no ombro, pescoço, cotovelo e axila | e1e5, e1e6 e a candidata G25 | `V9-O/correcao/LEIAME.md` |
| 22/12 | Auditoria do corpo inteiro | Mostrou que **as correções pioraram** quadros de braço no tronco | `correcao/auditoria_corpo/RELATORIO.md` |
| 24/12 | Manual de animação; correção dos braços; piloto do aceno | Braços **não aprovados**; aceno aprovado (e1e7); pele (e1e8) | `correcao/giro_bracos/validacao_final/`, `piloto_acenar/`, `pele_oficial/` |
| 25 a 28/12 | Joelho novo, virilha e agachar novo | Aprovados (e1e9, e1e10, e1e11) | `correcao/joelho/`, `virilha/`, `agachar/animar/` |
| 28/12 | Comemorar novo, animado | **Parado, sem resposta** | `correcao/comemorar/` |
| 28 a 29/12 | Mão: 4 tentativas até 3 dedos e polegar iguais dos dois lados | Aprovada (e1e12) | `correcao/mao_espelho/`, `mao_montagem/`, `mao_integrada/`, `mao_tres/` |
| 30/12 | Cor da mão, olhos que giram, olhar com velocidade humana | Aprovados (e1e13, e1e14) | `correcao/cor_emenda/`, `olhos_giro/`, `olhar_vivo/` |
| 30/12 | Cabeça acompanha os olhos, contorno, troca de cor | Aprovados, **só no estúdio** | `correcao/olhar_vivo/CABECA.md`, `estilo/ESTILO.md` |

`correcao/` fica em `kumo-3d-rodin/v9-novo/V9-O/`. Todas as aprovações, com data: [`DECISOES.md`](../estudos-animacao/DECISOES.md).

## 3. O Kumo hoje (e1e14), medido em 31/12

| Item | Valor |
|---|---|
| Malhas | Corpo com 6.026 pontos e 11.960 triângulos; íris com 1.282 pontos; reflexo com 194 |
| Esqueleto | 117 ossos, 101 deformam a pele |
| Formas corretivas | 19 |
| Ações | 44, sendo 12 da biblioteca KinemIQ (`KQ_`) e 9 feitas para os gestos (`O_`) |
| Arquivos antigos | 27 de 27 intactos |

**O conferidor do projeto acusa defeito em 15 das 29 animações que ele lê** ([`medidas/conferidor_e1e14.json`](medidas/conferidor_e1e14.json)):

- 11 das 12 `KQ_`, com a mão até 161 mm dentro do tronco;
- `Cair`, `Caminhar`, `Correr` e `O_Pensando`.

Sem alerta não quer dizer dentro do manual (item 12 da seção 6). E ele pode dar alarme falso: no `O_Agachar_2`, já errou uma vez (`correcao/agachar/animar/ANIMACAO.md`).

## 4. No que acreditamos

1. A aparência do Kumo parado não muda.
2. Uma correção por vez, numa cópia, vista no corpo inteiro. O oficial só muda com o sim do Caio.
3. Ordem para corrigir: pose, eixo, peso, osso extra, forma corretiva.
4. Não é preciso perfeição matemática: ele precisa se mover bem e continuar bonito.
5. Um gesto se julga por quatro critérios: intenção, silhueta, distância entre os membros e transições.
6. Animar menos à mão: o olhar e a cabeça já se movem por regra, com velocidade humana.

## 5. A nosso favor

- Todo oficial desde o e1e5 está guardado; voltar atrás é trocar um arquivo.
- **Agachar:** os joelhos mantêm 78% do volume ou mais; a sola anda 0,03 mm.
- **Virilha direita, no agachar:** a pele que entra caiu de 62 para 30 mm.
- **Comemorar e Cair:** a mão e o antebraço esquerdos entravam até 65 mm no corpo e não entram mais. As trocas dessas duas com outras animações **não foram medidas** com o braço novo (achado do Codex).
- **Olhos:** giram sem deformar pupila nem íris, com limite próprio em cada um.
- **Estúdio:** o Caio posa, anima e testa pelo celular; bate com o Blender em até 0,08 mm nas posições testadas.
- Os dois achados do Codex no PR 3 procediam e foram corrigidos.

## 6. Contra nós: o que já sabemos

**Erros do Claude e da dupla**

1. **Giro dos braços:** uma correção deixou a pele do braço girada até 47° em 29 animações. O relatório dizia "erro 0,0°", porque media os ossos e não a pele. A tentativa de desfazer não foi aprovada. O giro **continua no oficial**, menos onde o braço foi refeito depois (`O_Acenar` e o lado esquerdo de `Comemorar` e `Cair`).
2. **P2:** entendeu "autorizo todas as reclamações" como licença para refazer cabeça e olhos.
3. **Mão:** o Caio pediu para testar a de cinco dedos, o Claude avisou que o desenho do Kumo tem 3 e um polegar, e mesmo assim a dupla foi até a costura e os ossos. No dia seguinte, a mão foi descartada.
4. **Medidas erradas:** média de erro da cabeça (0,5° em vez de 1,5°), alcance dos olhos, lados trocados numa imagem, pálpebra escura explicada como "sombra". O Caio ou o Codex acharam três deles.
5. **Relatórios:** três registros (e1e10, e1e11 e e1e12) dizem "no máximo 4 ossos por vértice". O ponto 974 tem 5. O quinto pesa 0,00002, então não aparece, mas a frase está errada.

**Problemas do modelo e das animações**

6. As `KQ_` vieram de outro corpo: mão na barriga e joelho ao contrário. Refazer está em aberto desde 24/12, e elas continuam no oficial.
7. Entre as pernas, perto da cauda, a pele entra até 54 mm em 34 dos 61 quadros do agachar novo (corte proposto: 40).
8. A pupila pode aparecer cortada olhando muito para cima ou para baixo.
9. As animações gravadas continuam com o olhar lento, o antigo.
10. Contorno e troca de cor foram pouco vistos em movimento.

**Problemas do projeto**

11. **O destino não está definido.** O V9-O é para mídia social, mas quase tudo é conferido no Godot. A pergunta "jogo em 3D ou em sprites?" está em aberto.
12. **Regras que se contradizem:** `DECISOES.md` pede até 4 ossos por ponto; `V9-O/LEIAME.md` permite mais. O manual pede piscada 2/1/3, mas a ação `Piscar` é 1/2/3, e nove das dez ações do corpo que piscam a seguem. O conferidor compara com a `Piscar`, não com o manual, e por isso não avisa.
13. **Portas de entrada velhas:** o `README.md` diz que o oficial é o modelo do Rodin em `kumo-3d-rodin/`, sem citar o v9. O `projetos/README.md` também está atrasado.
14. **Peso:** o repositório tem 3.329 arquivos e o histórico ocupa 1,8 GB. São 28 `.blend` só em `experimental`.
15. **`main` parada:** este ramo está 271 commits à frente, num pull request com 426 arquivos.
16. **Sem testes automáticos:** cada conferência roda à mão. Não há CI.
17. **Uma página só:** o estúdio é um `index.html` de 2.344 linhas, que refaz em JavaScript contas que já existem em Python e em GDScript.
18. **O que é do estúdio fica no estúdio:** a cabeça que segue o olhar, o contorno e a troca de cor não estão no Godot nem no modelo oficial.
19. **Pouco vira conteúdo:** depois de 53 dias, o repositório tem testes de post, mas nenhuma peça final marcada como aprovada.

## 7. Perguntas em aberto

- O `Comemorar` novo entra?
- Refazer ou tirar as `KQ_`?
- Jogo 3D, sprites ou só vídeo?
- `Cair` e `O_Pensando` ganham o método do aceno?
- A cabeça, o contorno e a cor vão para o modelo oficial e para o Godot?

## 8. O que assistir

| Tema | Arquivo, dentro de `correcao/` |
|---|---|
| Aceno | `piloto_acenar/video_1_aceno_tres_angulos.mp4` |
| Agachar | `agachar/animar/agachar.mp4` |
| Comemorar, hoje e novo | `comemorar/hoje_e_novo.mp4` |
| Braço esquerdo | `braco_espelho/braco.mp4` |
| Olhos | `olhos_giro/v2/olhar_2.mp4` |
| Cabeça | `olhar_vivo/olhar_cabeca.mp4` |
| Troca de cor | `estilo/troca.mp4` |
| As `KQ_`, em 22/12 | `pernas/etapa1/video_1_sentar_levantar.mp4` |
