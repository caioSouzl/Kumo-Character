# Manual de animação do Kumo

Padrão para toda animação nova ou refeita. Vale para quem anima e para quem mexe no rig.

- **Medido** em 24/12/2026 na cópia com os braços corrigidos (`kumo_v9_O_exp_G25_giro_bracos.blend`), só leitura. Nenhum modelo ou animação mudou.
- O porquê de cada regra está na biblioteca: [princípios de animação](04-PRINCIPIOS-ANIMACAO.md) e [deformação e rig](05-DEFORMACAO-E-RIG.md).
- **Proposta** marca o que ainda depende da decisão do Caio. O resto é medida do próprio Kumo ou regra com fonte.

> Movimento certo não conserta rig ruim, e rig bom não salva animação ruim. Antes de corrigir, descubra de quem é o erro (seção 6).

## 1. O corpo manda no movimento

![Centro do peso do Kumo](manual/1_peso.jpg)

A cabeça é **75% do volume**. Cada braço com a mão é cerca de 1%. Então quem decide o equilíbrio é a cabeça.

| Para onde o peso vai | Folga até sair dos pés |
|---|---|
| Para trás | 2 cm |
| Para a esquerda dele | 5 cm |
| Para a direita dele | 20 cm |
| Para a frente | 30 cm |

1. **Inclinou a cabeça 10°, leve o quadril uns 4 cm para o lado contrário.** Para trás ou para a esquerda, sem isso ele parece prestes a cair.
2. **Cabeça para trás é o caso mais delicado:** 4° já tiram o peso de cima dos pés.
3. **Braço não serve de contrapeso.** Quem compensa é quadril, tronco e cauda.
4. **Parado ou gesticulando, o peso fica sobre os pés** (1 cm de tolerância). Andar, correr e cair podem sair, desde que o próximo pé chegue embaixo do peso.

## 2. Onde os braços podem ir

![Zona livre dos braços](manual/2_zona_dos_bracos.png)

1. **O teto é 30° acima da horizontal,** com o braço reto. A partir de 45°, a mão entra na cabeça em qualquer direção e com qualquer cotovelo.
2. **O gesto mora do lado e na diagonal, um pouco abaixo do ombro.** Ali os dois braços são livres com qualquer cotovelo.
3. **Quanto mais dobra o cotovelo, mais baixo fica o braço.** Reto vai até 30° na frente e na diagonal; a 90°, só até a horizontal, e de lado.
4. **Cruzar o corpo não existe para ele.** O direito não cruza; o esquerdo cruza pouco, abaixo do ombro. Nada de braços cruzados ou mão no ombro oposto.
5. **Braço caído fica aberto, a 30° do corpo.** Colado, a mão entra na coxa.

O mapa vale com o corpo em repouso. Se a cabeça ou o tronco inclinam, a palavra final é do conferidor.

## 3. Até onde cada junta dobra

![Limites de cada junta](manual/6_dobras.jpg)

| Junta | Livre abaixo de | Defeito a partir de |
|---|---|---|
| Joelho esquerdo | 45° | 70° |
| Joelho direito | 25° | 45° |
| Cotovelos | 55° | 85° |
| Tornozelo esquerdo, ponta desce | 25° | 50° |
| Tornozelo direito, ponta desce | 20° | 40° |
| Coxa à frente | 65° | 75° |
| Torção do antebraço | 50° | 70° |
| Cabeça para trás | 25° | 35° |
| Cabeça para o lado | 35° | 40° |
| Tronco para o lado | 30° | 35° |

Graus contados a partir do repouso, medidos de 5 em 5. Cabeça para a frente e girando não deram defeito até 60° e 80°, mas o peso limita antes.

**Com os pés no chão, o quadril só desce 4 cm** antes de o joelho direito estragar (8 cm no esquerdo). O Pular desce 11 e o O_Agachar, 20. Agachamento fundo **não se resolve na animação**: espera o rig da perna.

## 4. Como ele se mexe

### Quem começa

- **Quando a ideia manda** (olhar, notar, apontar): olhos, 2 quadros depois a cabeça, depois o tronco e o braço.
- **Quando o corpo manda** (pular, parar, levar um susto): quadril, tronco, cabeça, ponta da cauda. Cada elo atrasa 1 a 2 quadros; a ponta da cauda, uns 6.

![Quanto a cabeça e o tronco se mexem](manual/5_cabeca_e_tronco.png)

Nas ações de corpo a cabeça quase não acompanha o tronco: 0,1° no Correr, 2,4° no Pular. **Isso é proposital no rig:** a trava `Cabeca_estavel` segura 80% da direção dela.

- Andando, falando e gesticulando, a trava ajuda: o olhar fica firme.
- Em pulo, pouso, susto e parada brusca, ela tira o peso da cabeça. Ali, anime o atraso e o assentamento no osso `MCH_cabeca_mundo`, sem mexer na trava.

### Tempo, a 24 quadros por segundo

| Ação | Quadros |
|---|---|
| Piscar | 2 fechando, 1 fechado, 3 abrindo |
| Olhada rápida | 3 |
| Olhos antes da cabeça | 2 |
| Preparar o pulo | 2 a 4 no jogo; mais que isso pesa mais |
| Achatar no pouso | 1 a 2 |
| Andar, ciclo | 24, sempre com um pé no chão |
| Correr, ciclo | 12 a 16, com um momento no ar |
| Segurar a pose que conta a ideia | 8 a 12 (proposta) |

### Pulo e queda

![Ritmo do pulo](manual/4_ritmo_do_pulo.png)

1. **No ar, só freia na subida e só acelera na descida.** O Pular acelera de novo no meio da subida, e ali o peso some.
2. **A mesma gravidade em todas as ações.** Contando o Kumo com 1,96 m, o Pular cai com 75% da gravidade real e o Comemorar com 56%. Flutuar no alto pode ser escolha, mas precisa ser escolha.
3. **A altura define o tempo no ar.** Com 70% da gravidade (proposta): 10 cm = 8 quadros, 20 cm = 12, 30 cm = 14, 45 cm = 17.

### Silhueta

![Teste da silhueta](manual/3_silhueta.jpg)

Pinte a pose de preto. Se o gesto some, a pose está errada, por mais bonito que esteja o movimento. No Kumo a cabeça ocupa quase toda a forma: a mão precisa sair para o lado. "Lê" e "não lê" aqui são a minha leitura; o conferidor mede só se a mão sai do contorno.

### Achatar e esticar

A cabeça é rígida: **nunca achata**. O efeito vem de quadril, joelhos e coluna, dentro dos limites da seção 3.

## 5. O jeito dele (proposta, o Caio decide)

Nenhum documento do projeto define a personalidade em movimento. Sem isso, cada animação inventa um Kumo. Minha sugestão parte das expressões que ele já tem (observador, curioso, desconfiado, empolgado):

| Decisão | Proposta |
|---|---|
| Como ele age | Observa, pensa e só então mexe o corpo. Longas pausas e ações rápidas |
| Peso da cabeça | Firme no dia a dia, pesada no impacto: atrasa 2 quadros e assenta devagar |
| Andar com pressa | Mais passos, não passos maiores. Combina com as pernas curtas |
| Cauda | Mostra o que o rosto esconde. Só movimento, sem mexer no rig dela |

O camaleão-folha *Brookesia* também acelera dando mais passos, e não passos maiores ([Stony Brook](https://researchconnect.stonybrook.edu/en/publications/locomotor-characteristics-of-the-ground-walking-chameleon-brookes/)).

## 6. O erro é da pose ou do rig?

| O que se vê | Primeira pergunta | De quem é |
|---|---|---|
| Mão dentro do corpo | O braço saiu da zona livre (seção 2)? | Pose |
| Joelho ou cotovelo murcho | A junta passou do limite (seção 3)? | Se a ação precisa dessa dobra, rig. Se não, pose |
| Junta murcha **dentro** do limite | | Rig |
| Joelho dobrando ao contrário | | Pose (ou clipe de outro corpo) |
| Mesmo defeito em todas as ações | Aparece também em repouso? | Sim: modelo ou pesos. Não: rig ou exportação |
| Movimento leve, duro ou mole | | Pose e tempo |

**Ordem:** primeiro a pose, depois o rig. Uma pose errada faz o rig parecer pior do que é, e um remendo no rig para esconder pose errada estraga as poses certas.

## 7. Como fazer uma animação

1. **Uma frase:** o que ele quer ou pensa. Sem frase, sem animação.
2. **3 a 5 poses em degraus,** sem suavizar. Cada pose passa por silhueta, peso, zona dos braços e limites.
3. **O Caio vê as poses antes do resto** (proposta). Refazer pose é barato; refazer animação pronta, não.
4. **Intermediários,** conferindo o arco do quadril e das mãos.
5. **Tempo:** onde segura, onde acelera.
6. **Atrasos:** cabeça, mãos, cauda, nesta ordem.
7. **Conferidor.** Alerta se corrige ou se explica.
8. **Vídeo em 3 vistas.** A aprovação é do Caio, no olho.

O processo completo no Blender está na skill `animacao-blender`.

```
cd kumo-3d-rodin/v9-novo
blender -b <arquivo.blend> --python src/conferir_animacao.py -- relatorio.json Acao1,Acao2
```

## 8. Lista de conferência

- [ ] Dá para dizer em uma frase o que ele quer
- [ ] O gesto se lê na silhueta
- [ ] O peso está sobre os pés, ou o próximo pé chega
- [ ] Nenhuma mão ou braço dentro do corpo
- [ ] Nenhuma junta além do limite
- [ ] Olhos antes da cabeça, ou quadril antes da cabeça
- [ ] A cabeça atrasa e assenta em pulo, pouso, susto e parada brusca
- [ ] Os dois braços não fazem a mesma coisa juntos
- [ ] No ar, a gravidade é a mesma das outras ações
- [ ] O loop emenda e o pé não escorrega
- [ ] A aparência em repouso não mudou

## 9. Onde as animações estão hoje

Das 43, 28 são de corpo. **5 passam, 5 têm só erro de pose, 2 só de rig e 16 têm os dois.** As outras 15 são de cauda, boca, língua, piscada e pose fixa, com regras próprias.

| Ação | Estado | Pose | Rig (juntas além do limite) |
|---|---|---|---|
| Acenar | limpa | ok | ok |
| Apontar | limpa | ok | ok |
| O_Apontar | limpa | ok | ok |
| Parado | limpa | ok | ok |
| KQ_Levar_Golpe | limpa | ok | ok |
| O_Acenar | pose | mão entra na cabeça; peso fora dos pés (até 17 mm) | ok |
| O_Duvida | pose | peso fora dos pés (até 29 mm) | ok |
| KQ_Conversar | pose | mão entra no tronco; limite de rotação cortando; peso fora dos pés (até 14 mm) | ok |
| KQ_Mexer | pose | mão entra no tronco; mão some na silhueta | ok |
| KQ_Parado | pose | loop não emenda | ok |
| O_Andar | rig | ok | joelhos |
| O_Correr | rig | ok | joelhos, cotovelos |
| Cair | pose + rig | braço acima de 120°; mão entra na cabeça; arco quebrado; braços em espelho | joelhos |
| Caminhar | pose + rig | andar sem pé no chão | joelhos |
| Comemorar | pose + rig | mão entra na cabeça; mão some na silhueta; braços em espelho | joelhos |
| Correr | pose + rig | loop não emenda | joelhos |
| O_Agachar | pose + rig | arco quebrado; limite de rotação cortando; peso fora dos pés (até 62 mm) | joelhos, cabeça para trás |
| O_Mostrar | pose + rig | limite de rotação cortando | cotovelos |
| O_Pensando | pose + rig | mão entra na cabeça; mão some na silhueta | cotovelos |
| Pular | pose + rig | mão entra no tronco | joelhos |
| KQ_Andar | pose + rig | mão entra no tronco; loop não emenda; andar sem pé no chão; joelho ao contrário (16 quadros) | joelhos, tornozelos |
| KQ_Dancar | pose + rig | mão entra no tronco; loop não emenda; arco quebrado; joelho ao contrário (12 quadros) | tornozelos |
| KQ_Levantar | pose + rig | mão entra no tronco; mão some na silhueta; arco quebrado; joelho ao contrário (22 quadros) | joelhos, tornozelos |
| KQ_No_Ar | pose + rig | mão entra no tronco; joelho ao contrário (61 quadros) | joelhos, tornozelos |
| KQ_Pousar | pose + rig | mão entra no tronco; mão some na silhueta; joelho ao contrário (18 quadros) | joelhos, tornozelos |
| KQ_Sentado | pose + rig | mão entra no tronco; joelho ao contrário (41 quadros) | joelhos, tornozelos |
| KQ_Sentar | pose + rig | mão entra no tronco; pé escorrega; joelho ao contrário (29 quadros) | joelhos, tornozelos |
| KQ_Trotar | pose + rig | mão entra no tronco; loop não emenda; joelho ao contrário (18 quadros) | joelhos, tornozelos, cabeça para trás |

- "Limpa" quer dizer que passou nestes critérios. Contatos pequenos de pernas e cauda estão na [auditoria do corpo](../kumo-3d-rodin/v9-novo/V9-O/correcao/auditoria_corpo/RELATORIO.md).
- **O joelho aparece em 15 das 18 ações com erro de rig.** É a correção de rig que mais rende.
- **Recomendo refazer as ações `KQ_`, não remendar.** Vieram de outro corpo: 8 das 12 dobram o joelho ao contrário. As `O_`, feitas para ele, erram muito menos.

## 10. Quando atualizar

Os números das seções 1, 2, 3 e 9 mudam se o rig mudar. Rode de novo os scripts de `kumo-3d-rodin/v9-novo/src/manual_animacao/` (cada um explica o uso no topo) e troque as tabelas. Dados completos em `manual/medidas/`.

**O que não sei:** nenhuma fonte que achei trata de personagem de cabeça tão grande. O peso foi calculado pelo volume, como se o corpo todo tivesse a mesma densidade. É o peso que o olho lê, e o olho do Caio decide.
