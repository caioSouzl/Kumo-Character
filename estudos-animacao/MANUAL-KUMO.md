# Manual de animação do Kumo

**Versão 1.3**, 25/12/2026. Especificação de referência para toda animação nova ou refeita.

- **Não autoriza nada.** Mudar modelo, rig, pesos ou animação depende do Caio, caso a caso.
- Tudo foi medido na cópia com os braços corrigidos (`kumo_v9_O_exp_G25_giro_bracos.blend`), só leitura. Os números do agachar, na seção 3, são do e1e8, o oficial até 26/12; o e1e9, com o joelho novo, ainda não foi medido aqui.
- O que mudou desde a 1.0 e o tipo de cada regra: [revisão técnica](REVISAO-DO-MANUAL.md). Por onde começar: [índice](README.md).

| Etiqueta | Quer dizer |
|---|---|
| **Diagnóstico** | Medido no Kumo de hoje. Muda se o rig mudar |
| **Princípio** | Vale para qualquer personagem, com fonte |
| **Proposta** | Sugestão ou número escolhido por mim. Pode mudar |
| **Decisão do Caio** | Só ele muda. Lista em [decisões](DECISOES.md) |

> Movimento certo não conserta rig ruim, e rig bom não salva animação ruim. Antes de corrigir, descubra de quem é o erro (seção 6).

## 1. O corpo manda no movimento

*Diagnóstico, supondo a mesma densidade no corpo todo.*

![Centro do peso do Kumo](manual/1_peso.jpg)

A cabeça é **69% do volume**. Cada braço com a mão é cerca de 2%. Mesmo se a cabeça fosse três vezes mais leve que o corpo, ainda seria 44% do peso: ela decide o equilíbrio.

| Para onde o peso vai | Folga até sair dos pés |
|---|---|
| Para trás | 4 cm |
| Para a esquerda dele | 11 cm |
| Para a direita dele | 21 cm |
| Para a frente | 28 cm |

1. **Cabeça para trás é o caso delicado:** com uns 10° o peso já sai de cima dos pés. Leve o quadril 3 a 4 cm para a frente.
2. **Para os lados sobra espaço.** 10° de cabeça gastam 4 cm. Compensar com o quadril ali é escolha de pose, não necessidade.
3. **Braço não serve de contrapeso.** Quem compensa é quadril, tronco e cauda.
4. **Parado ou gesticulando, o peso fica sobre os pés** (1 cm de tolerância). Andar, correr e cair podem sair, desde que o próximo pé chegue embaixo do peso.

## 2. Onde os braços podem ir

![Zona livre dos braços](manual/2_zona_dos_bracos.png)

*Diagnóstico. O mapa vale com o corpo em repouso.*

1. **Com a cabeça reta, o teto do braço esticado é 30° acima da horizontal.** De lado, o direito só chega a 20°.
2. **O gesto mora do lado e na diagonal, um pouco abaixo do ombro.** Ali os dois braços são livres com qualquer cotovelo.
3. **Quanto mais dobra o cotovelo, mais baixo fica o braço.** Com 90°, na frente ele fica abaixo da horizontal; de lado, chega a 10° ou 20°.
4. **Cruzar o corpo não funciona hoje.** O direito não cruza; o esquerdo cruza pouco, abaixo do ombro.
5. **Braço caído fica aberto, a 30° do corpo.** Colado, a mão entra na coxa.

**O teto anda junto com a cabeça** (braço esticado, o pior e o melhor caso entre frente e lado):

| Cabeça | Teto |
|---|---|
| Reta, ou girada 30° | 20° a 30° |
| 15° para a frente | 10° a 30° |
| 15° para trás | 20° a 40° |
| 15° para o lado do braço | 0° a 20° |
| 15° para o outro lado | 30° a 50° |

Para levantar mais o braço, incline a cabeça para o outro lado.

## 3. Até onde cada junta dobra

*Diagnóstico do rig de hoje. "Defeito" é perder 30% do volume da junta ou a pele entrar mais de 40 mm: esse corte é proposta.*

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

- Graus contados a partir do repouso, testados de 5 em 5. Leia como faixa, não como muro.
- **O limite é da junta, não da pose.** O joelho murcha no mesmo ângulo com a coxa em 0°, 30° ou 60°, e o cotovelo, em cinco posições do braço. O que muda com a pose é quem encosta em quem.
- Cabeça para a frente e girando não deram defeito até 60° e 80°.
- Os joelhos da tabela têm o pé acompanhando a canela. **Com o pé plantado no chão**, o defeito começa a 55° no esquerdo e a 50° no direito.

**Com os pés no chão, o quadril desce reto uns 4 cm** antes de o joelho direito estragar (5 cm no esquerdo), contando do repouso. O Pular desce 11 e o O_Agachar, 20.

A partir do Parado, a cabeça baixa uns 5 cm com os joelhos indo para a frente. Com o quadril indo para trás, como quem senta, baixa 12, mas o tronco inclina 13° ([estudo do agachar](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/AGACHAR.md)). Com os pés 45% mais abertos e a mesma inclinação, baixa 16 ([pés mais abertos](../kumo-3d-rodin/v9-novo/V9-O/correcao/agachar/abertura/ABERTURA.md)). Mais fundo que isso **não se resolve na animação**: espera o rig da perna.

## 4. Como ele se mexe

*Princípios, com os tempos ajustados ao Kumo.*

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
2. **A mesma gravidade em todas as ações.** Contando o Kumo com 1,96 m, o Pular cai com 69% da gravidade real e o Comemorar com 49%. Flutuar no alto pode ser escolha, mas precisa ser escolha.
3. **A altura define o tempo no ar.** Com 70% da gravidade (proposta): 10 cm = 8 quadros, 20 cm = 12, 30 cm = 14, 45 cm = 17.

### Silhueta

![Teste da silhueta](manual/3_silhueta.jpg)

Pinte a pose de preto. Se o gesto some, a pose está errada, por mais bonito que esteja o movimento. No Kumo a cabeça ocupa quase toda a forma: a mão precisa sair para o lado. "Lê" e "não lê" aqui são a minha leitura; o conferidor mede só se a mão sai do contorno.

### Achatar e esticar

*Proposta.* A cabeça não achata. O efeito vem de quadril, joelhos e coluna, dentro dos limites da seção 3.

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

*Princípio. A ordem de correção foi confirmada na mensagem de 24/12.*

| O que se vê | Primeira pergunta | De quem é |
|---|---|---|
| Mão dentro do corpo | O braço saiu da zona livre (seção 2)? | Pose |
| Joelho ou cotovelo murcho | A junta passou do limite (seção 3)? | Se a ação precisa dessa dobra, rig. Se não, pose |
| Junta murcha **dentro** do limite | | Rig |
| Joelho dobrando ao contrário | | Pose (ou clipe de outro corpo) |
| Mesmo defeito em todas as ações | Aparece também em repouso? | Sim: modelo ou pesos. Não: rig ou exportação |
| Movimento leve, duro ou mole | | Pose e tempo |

**Ordem:** pose, pivô, peso, osso auxiliar, corretiva. Uma pose errada faz o rig parecer pior do que é, e um remendo no rig para esconder pose errada estraga as poses certas.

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
- [ ] Nenhuma mão ou braço dentro do corpo ([escala de contato](07-CONTATO-ENTRE-SUPERFICIES.md))
- [ ] Nenhuma junta além do limite, ou o motivo está anotado
- [ ] Olhos antes da cabeça, ou quadril antes da cabeça
- [ ] A cabeça atrasa e assenta em pulo, pouso, susto e parada brusca
- [ ] Os dois braços não fazem a mesma coisa juntos
- [ ] No ar, a gravidade é a mesma das outras ações
- [ ] O loop emenda e o pé não escorrega
- [ ] A aparência em repouso não mudou
- [ ] Exportada, continua igual no Godot ([módulo 09](09-BLENDER-E-GODOT.md))

## 9. Onde as animações estão hoje

*Diagnóstico.* Das 43, 28 são de corpo. **4 passam, 6 têm só erro de pose, 2 só de rig e 16 têm os dois.** As outras 15 são de cauda, boca, língua, piscada e pose fixa, com regras próprias.

| Ação | Estado | Pose | Rig (juntas além do limite) |
|---|---|---|---|
| Acenar | limpa | ok | ok |
| Apontar | limpa | ok | ok |
| Parado | limpa | ok | ok |
| KQ_Levar_Golpe | limpa | ok | ok |
| O_Acenar | pose | braço entra na cabeça (82 mm) | ok |
| O_Apontar | pose | braço entra no tronco (41 mm) | ok |
| O_Duvida | pose | braço entra no tronco (28 mm) | ok |
| KQ_Conversar | pose | limite de rotação cortando; braço entra no tronco (187 mm); braço entra no outro braço (168 mm) | ok |
| KQ_Mexer | pose | mão some na silhueta; braço entra no tronco (186 mm) | ok |
| KQ_Parado | pose | loop não emenda | ok |
| O_Andar | rig | ok | joelhos |
| O_Correr | rig | ok | joelhos, cotovelos |
| Cair | pose + rig | braço acima de 120°; arco quebrado; braços em espelho; braço entra na cabeça (81 mm) | joelhos |
| Caminhar | pose + rig | andar sem pé no chão | joelhos |
| Comemorar | pose + rig | mão some na silhueta; braços em espelho; braço entra no tronco (41 mm); braço entra na cabeça (72 mm) | joelhos |
| Correr | pose + rig | loop não emenda; braço entra no tronco (29 mm) | joelhos |
| O_Agachar | pose + rig | arco quebrado; limite de rotação cortando | joelhos, cabeça para trás |
| O_Mostrar | pose + rig | limite de rotação cortando | cotovelos |
| O_Pensando | pose + rig | mão some na silhueta; braço entra no tronco (22 mm); braço entra na cabeça (59 mm) | cotovelos |
| Pular | pose + rig | braço entra no tronco (40 mm) | joelhos |
| KQ_Andar | pose + rig | loop não emenda; andar sem pé no chão; braço entra no tronco (69 mm); braço entra na perna (23 mm); joelho ao contrário (16 quadros) | joelhos, tornozelos |
| KQ_Dancar | pose + rig | loop não emenda; arco quebrado; braço entra no tronco (83 mm); braço entra na perna (53 mm); joelho ao contrário (12 quadros) | tornozelos |
| KQ_Levantar | pose + rig | mão some na silhueta; arco quebrado; braço entra no tronco (188 mm); braço entra na perna (60 mm); braço entra no outro braço (172 mm); joelho ao contrário (22 quadros) | joelhos, tornozelos |
| KQ_No_Ar | pose + rig | braço entra no tronco (137 mm); joelho ao contrário (61 quadros) | joelhos, tornozelos |
| KQ_Pousar | pose + rig | mão some na silhueta; braço entra no tronco (186 mm); braço entra na perna (73 mm); braço entra no outro braço (182 mm); joelho ao contrário (18 quadros) | joelhos, tornozelos |
| KQ_Sentado | pose + rig | braço entra no tronco (97 mm); braço entra na perna (39 mm); joelho ao contrário (41 quadros) | joelhos, tornozelos |
| KQ_Sentar | pose + rig | pé escorrega; braço entra no tronco (154 mm); braço entra na perna (71 mm); joelho ao contrário (29 quadros) | joelhos, tornozelos |
| KQ_Trotar | pose + rig | loop não emenda; braço entra no tronco (165 mm); joelho ao contrário (18 quadros) | joelhos, tornozelos, cabeça para trás |

- Os milímetros são o pior quadro. O_Apontar falha em 1 quadro só, e O_Duvida, em 3.
- "Limpa" quer dizer que passou nestes critérios. Contatos pequenos de pernas e cauda estão na [auditoria do corpo](../kumo-3d-rodin/v9-novo/V9-O/correcao/auditoria_corpo/RELATORIO.md).
- **O joelho aparece em 15 das 18 ações com erro de rig.** É a correção de rig que mais rende. Mudando os limites em 10° para mais ou para menos, o total vai de 15 a 19 ações: a conclusão não depende do número exato.
- **Proposta: refazer as ações `KQ_`, não remendar.** Vieram de outro corpo: 8 das 12 dobram o joelho ao contrário. As `O_`, feitas para ele, erram muito menos.

## 10. Quando atualizar

- A versão 1.0 está guardada no commit `cd71a8b`. Cada mudança ganha um número novo e uma linha na [revisão](REVISAO-DO-MANUAL.md).
- Os números das seções 1, 2, 3 e 9 mudam se o rig mudar. O que medir de novo depois de cada correção está na mesma revisão.
- Os scripts ficam em `kumo-3d-rodin/v9-novo/src/manual_animacao/` e os dados em `manual/medidas/`.

**O que não sei:** nenhuma fonte que achei trata de personagem de cabeça tão grande. O peso foi calculado pelo volume. É o peso que o olho lê, e o olho do Caio decide.
