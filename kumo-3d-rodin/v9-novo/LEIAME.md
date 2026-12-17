# Kumo v9 (modelo novo, Rodin a7ccd1c3)

Cópia experimental. Os arquivos oficiais do v8 não foram alterados.

## Duas versões (17/12)
- **`V9-R/`** (Roblox): segue os limites do jogo (4 ossos por vértice, 10.742 triângulos, só ossos e chaves). Exporta para `roblox/`.
- **`V9-O/`** (Oficial, mídia social): sem os limites do Roblox, para animações com mais qualidade visual. Não vai para o jogo.
- O `kumo_v9.blend` continua sendo a base e não foi alterado. As duas versões saem de `estudo/animacoes_rapidas/kumo_v9_animacoes.blend` por `src/separar_versoes.py`.

Para refazer tudo do zero: `sh src/refazer.sh <pasta_tmp>`, rodado de dentro desta pasta.
Ordem: base → rig → pesos → cauda do próprio corpo (`src/cauda_corpo.py`).

## Feito
- Malha fechada (sem buracos), com 1,96 m de altura.
- Esqueleto do v8 (101 ossos) encaixado nas juntas medidas (`juntas.json`), com as 6 animações do v8.
- Cauda: é a cauda do próprio modelo de corpo inteiro, com a pintura original. Nada da peça separada foi colado; só o que se aprendeu no estudo (`estudo/LEIAME.md`):
  - 26 ossos ao longo da cauda, com tamanhos que diminuem até a ponta;
  - cada vértice preso ao trecho certo da espiral, com no máximo 2 ossos vizinhos;
  - os últimos 85% refeitos em anéis, para dobrar sem amassar;
  - ação `Cauda_Esticar`: quadro 1 enrolada, 24 esticada, 36 reta;
  - ao esticar, a raiz sobe 14° para a cauda não passar do chão.
- A raiz da cauda e a pele das costas em volta seguem o quadril.
- No máximo 4 ossos por vértice.
- Total: 10.684 triângulos (com pálpebras e boca), abaixo do limite de 10.742 do Roblox.
- Fotos das três poses: `fotos/cauda_corpo_poses.png`.

## Falta
- Ajustar as animações do v8 à cauda nova.
- Pesos dos ossos corretivos.
- Expressões da boca (sorriso, fala) por shape keys.
- Língua (Lingua_Lancar) dentro da boca nova.
- Conferir IK e limites.
- Mãos (ver PENDENTES.md).

## Dream-loop da cauda
`src/dl_render.py` renderiza só a cauda (alvo: a peça esticada real do Rodin; produto: a cauda do corpo). Um juiz independente dá nota de 0 a 10. Fotos em `.dream-loop/`. Rodada 1: 2,8. Rodada 2: 4,2. Depois: pintura passada por projeção na cauda original (sem blocos nem emenda), pesos suaves em 3-4 ossos.
Cauda reta (quadro 36): raio da peça medido tinha ondas e crescia para a ponta; agora o afinamento só diminui (`afinar`). Anéis a partir de 40%, mais juntos só na espiral da ponta. A cauda velha entre a raiz e o corte vira tubo liso aos poucos. Fotos em `.dream-loop/reta/`.

## Controles da cauda (12/12)
- `Cauda_Onda` (48 quadros, em loop): a cauda reta balança de lado com uma onda que corre da raiz para a ponta. Foi feita com um osso `CTRL_cauda` e drivers (`sin(fase*3 - k*atraso)*amp`) e depois assada em chaves.
- `Cauda_Curva` (64 quadros): sequência enrolada → esticada → reta → gancho → esticada → enrolada, guiada por uma curva com Spline IK e depois assada em chaves. A espiral fica até 4,5 cm mais solta que a original.
- No `kumo_v9.blend` ficam só ossos e chaves (pronto para o jogo). A curva, a restrição e o osso de controle ficam em `estudo/cauda/controles_cauda.blend`.
- Script: `src/cauda_controles.py`. Estudo dos vídeos: `.claude/skills/animacao-blender/referencias/cauda.md`.

## Base da cauda e cauda reta para trás (12/12)
- A malha antiga do Rodin entre 15% e 40% da cauda tinha poucos pontos e ficava fora do centro dos ossos, o que fazia o afundado perto da base. Agora a cauda é refeita em anéis a partir de 15% (`CORTE_FRAC = 0.15`), com 10.564 triângulos (limite do Roblox: 10.742).
- Na pose reta (quadro 36), os ossos `tail_02` a `tail_09` giram em torno do eixo vertical até a cauda apontar direto para trás. A raiz `tail_01` fica parada para não esticar a pele do quadril. A onda e a curva foram refeitas por cima disso.

## Revisão da base da cauda (método do repositório de revisão)
Contrato congelado em `revisao/contrato_cauda.json`, medido por `src/medir_cauda.py` e conferido por `revisao/verificar.py`. As medidas finais estão em `revisao/medidas_1.json`.
- O que mudou em `src/cauda_corpo.py`:
  - os anéis começam a 10% da cauda e saem do formato real da borda do quadril, virando círculo em 25 cm;
  - o peso da cauda começa na borda, e não antes dela: isso tirou a quina de tubo encaixado;
  - os pesos da raiz são alisados já com o limite de 4 ossos, e a pele do quadril não segue mais os dedos;
  - a aba dobrada embaixo da junção foi relaxada;
  - a espessura respeita o raio da curva, o que tirou as dobras do caracol.
- Resultado: 10.664 triângulos, 0 dobras nas duas poses, cauda reta com 0,25 cm de desvio, 0,2° de direção para trás e −5° de inclinação. O crítico independente deu 7/10 para a junção, sem defeito grande.
- **Pendente:** a medida "afundado" (≥ 0,80) ainda reprova, com 0,52. A faixa que reprova é a dos 3 primeiros cm, que só tem pontos da pele do quadril (até 50 cm de altura), não do tubo da cauda. A partir dela, os anéis ficam entre 0,88 e 1,0. O contrato não foi mudado; mudar essa medida depende da aprovação do Caio.
- Fotos: `fotos/cauda_base_enrolada.png`, `fotos/cauda_base_reta.png`, `fotos/cauda_corpo_poses.png`.

### Contrato v2 (aprovado pelo Caio em 12/12)
`revisao/contrato_cauda_v2.json` mede o afundado só no tubo da cauda, do primeiro anel (`cauda_tubo_ini`, 16 cm) em diante; a v1 ficou guardada. Medidas: `revisao/medidas_2.json`. Veredito: **FALHOU** em um item, `afundado_tubo_reta` = 0,67 (mínimo 0,80). Os outros 11 passam.
- Causa: na pose reta, o centro dos primeiros anéis fica 2 cm fora da linha dos ossos, porque a pele da raiz também segue o quadril (é isso que tira a quina). O formato do próprio anel está bom (0,80 a 0,96 medido no centro do anel, igual ao repouso).

### Teste das duas saídas (12/12)
- **A:** a raiz também segue o quadril (versão anterior). Linha dos ossos: 0,67; centro do anel: 0,75 (enrolada) e 0,78 (reta).
- **B:** o tubo preso nos ossos da cauda; o alisamento dos pesos fica só antes do primeiro anel. Linha dos ossos: 0,75; centro do anel: 0,75 e 0,75.
- Comparação cega do crítico: **B 7,5 × A 6,5** (junção mais suave na cauda reta; enrolada igual). **B foi aplicada** em `kumo_v9.blend`.
- Contrato v2 (linha dos ossos, mínimo 0,80): as duas reprovam. Proposta v3 (`revisao/contrato_cauda_v3_proposta.json`, não congelada): centro do anel, mínimo 0,70. B passa nos 12 itens. Falta a aprovação do Caio para congelar a v3.

### Cauda reta centralizada (12/12)
Na pose reta, os 4 primeiros ossos saíam de lado, como na cauda enrolada, e só depois viravam para trás. Por isso a cauda ficava 23 cm deslocada para a esquerda: torta vista de trás. Agora `para_tras` usa `n_curva=0`: todos os ossos apontam direto para trás desde a raiz, alinhados ao centro do corpo, com inclinação de −5°.
- Medidas em `revisao/medidas_4.json`: desvio 0, direção 0°, afundado no tubo 0,90 (enrolada) e 0,82 (reta).
- **Contrato v2: VERIFICADO**, com os 12 itens passando.

## Pálpebras (estudo da peça `olho_fechado`, feitas na própria cabeça)

Estudo refeito em 2026-12-12. A peça foi alinhada à cabeça do v9 por ICP (escala, giro e posição; erro mediano de 2,8 cm fora dos olhos). Ferramentas em `estudo/palpebra/ferramentas/`. Cortes em `fotos/palpebras_estudo_cortes.png` e `estudo/palpebra/cortes.json`.

O que a peça mostra:
- **Pálpebra rente:** fechada, ela não estufa para fora. Fica rente ao olho, até um pouco para dentro (0,65 a 0,9 do raio do olho do v9) e mais achatada que a esfera.
- **Linha escura:** o fechamento é um traço preto fino, de 5 a 6 graus de altura, num corte raso, e não uma beira verde.
- **Linha baixa:** a linha fica perto do fundo do olho e sobe do canto de dentro (0,07 da altura) para o de fora (0,29). Esse é o perfil da ficha.
- **Mesma pele:** a pálpebra tem a mesma pele camuflada. Em volta continua o anel da órbita.

Como foi aplicado no v9 (`src/palpebras.py`, refeito no mesmo dia pela regra do Caio):

> "Uma fina camada de pele que fica encolhida na parte de cima e desce de encontro com a pálpebra inferior, assim como os olhos humanos. [...] Os olhos do modelo de corpo inteiro, tanto do modelo separado, é uma pele só."

- **Sem esfera:** a versão anterior era uma casca de uma esfera que não existe e por isso estufava.
- **Superfície real:** agora cada ponto da pálpebra fechada fica sobre a superfície real do olho e da órbita, mais 9 a 10 mm de folga. A superfície é medida por raio, do centro do olho para fora.
- **Folga calculada:** a folga é a mínima para nenhum vértice do olho atravessar. Um envelope local impede que a face plana corte o olho.
- **Saída por baixo da sobrancelha:** em cima, a pálpebra sai de debaixo da pele da sobrancelha.
- **Pálpebra de cima:**
  - 4 linhas de vértices, cada uma com um osso (`palpebra_sup_0..3.L/R`) que gira no centro do olho;
  - aberta (repouso), as linhas sobem e ficam dobradas, juntas e escondidas debaixo da pele de cima;
  - fechando, elas descem e se abrem sobre o olho, como uma pálpebra humana.
- **Pálpebra de baixo:** 1 osso (`palpebra_inf.L/R`); sobe pouco.
- **Linha de fechamento:** um arco liso (parábola no ângulo), com uma faixa preta de 4 graus, como o traço da peça.
- **UV:** um ponto de pele verde lisa por pálpebra e o preto da pupila na linha.
- **Ação `Piscar`:** 1 aberta, 3 e 4 fechada, 7 aberta.
- **Conferência:**
  - quadro 1: todos os vértices da pálpebra ficam dentro da pele original, então o Kumo parado não muda;
  - quadro 3: o olho fica todo coberto.
- **Triângulos:** para ter faces suficientes, a ponta da cauda passou de `PASSO` 0,022 para 0,025, que tira dois anéis.
  - O contrato v2 da cauda continua VERIFICADO (`revisao/medidas_5.json`).
  - Com 0,024 falhava por dobras na pose enrolada.
  - Total: 10.716 triângulos, abaixo do limite de 10.742.
- **Fotos:**
  - `fotos/palpebras_piscar.png`: aberta, meio, fechada, frente, lado;
  - `fotos/palpebras_fechada.png`;
  - `fotos/palpebras_fechada_lado.png`;
  - cortes do estudo em `fotos/palpebras_estudo_cortes.png`.
- **Pálpebra lisa (pedido do Caio):** cor verde lisa e sombreamento suave, sem triângulos a mais.
  - A malha tem normais personalizadas, então as normais da pálpebra são calculadas na forma fechada. Elas são guardadas no repouso já giradas pelo osso de cada linha, como o jogo faz no skinning.
  - Conferido: fechada, a normal suave fica a 8° da face na mediana e a no máximo 20° (`estudo/palpebra/ferramentas/conferir_normais.py`).
  - A frente das faces também é decidida na forma fechada.
  - O Blender recalcula normais personalizadas na malha deformada, então o render direto mostra manchas que não existem no jogo. As fotos usam `previa_jogo.py`, que assa o quadro com as normais do jogo.

## Boca (estudo da peça `boca_aberta`, aberta na própria cabeça)

> "Ótimo agora vamos trabalhar a boca, o mais difícil até agora e o que me forçou a trazer esse novo modelo."

Nada da peça foi colado. Da peça veio: a largura da abertura (quase a distância entre os olhos), o céu
vermelho-escuro, a língua rosa enchendo o chão e o lábio de cima quase reto.

`src/boca.py`:
- a linha dos lábios é o vinco que o v9 já tem, alisado como z = 1,3745 − 1,4444u² + 7,1898u⁴ (u = x + 0,0917);
- a malha é cortada nessa linha entre os cantos (|u| < 0,37) e o lábio de baixo ganha vértices próprios; os cantos ficam presos;
- o lábio de baixo é achado andando pela malha a partir do corte (não basta "abaixo da linha": a beira do lábio de cima dobra para baixo dela) e vai para o osso `jaw`, que passa a girar num pivô atrás dos cantos;
- dentro, uma bolsa fechada (sem buracos): céu e garganta vermelhos, chão rosa (língua). Perto dos cantos o chão vai passando da mandíbula para a cabeça, como o lábio;
- nos lados o fundo do olho chega até a linha da boca. As pálpebras não são mexidas (afundar a parte escondida delas muda o piscar); o céu da boca é que passa por baixo delas, com uma fileira logo atrás do lábio;
- cor da bolsa: um canto livre da textura pintado de vermelho e de rosa (normal map plano ali);
- ação `Boca_Abrir` (já existia): abre nos quadros 7–19, ~32°.

`src/simplificar_cabeca.py`: a bolsa passa do limite; dissolvem-se só vértices da cabeça (osso head sozinho), longe dos olhos e da boca, em regiões quase planas (1,5°), sem cruzar costura de UV. As normais ficam as de antes.

Conferido: 10.684 triângulos; no máximo 4 ossos por vértice; boca fechada e piscar iguais aos de antes (diferença só na própria linha do lábio).
Fotos: `fotos/boca_aberta_fechada.png` (em cima aberta, embaixo fechada) e `fotos/boca_abrir.gif`.

### Marcação da boca pela Central (13/12)
`src/boca.py` aceita `MARCAS=<json>` com a linha e a área marcadas na aba Kumo v9 da Central. Rodar sobre `estudo/boca/v9_antes_da_boca.blend` (o v9 com pálpebras, antes da boca); depois `src/simplificar_cabeca.py`.

### Corte pela marcação do Caio (13/12)

Marcação lida do banco da Central (`estudo/boca/marcas_caio.json`: linha com 32 pontos, área com 27). Boca mais estreita que o corte anterior (cantos em x −0,256 e 0,083). `boca.py` agora aceita a linha na borda da área (margem de 3 cm para o corte; pesos da mandíbula caem suavemente em 3 cm fora da área, e a linha desce inteira).

Resultado em teste: `estudo/boca/v9_marcacao_caio.blend` (10.666 triângulos), foto `fotos/boca_marcacao_caio.png`. A Central já mostra este v9 (`central/kumo_v9.glb`); o GLB do corte anterior ficou em `central/kumo_v9_corte_antigo.glb`. O `kumo_v9.blend` só é trocado depois da aprovação.

### Boca mais anatômica (13/12)

Pedido do Caio sobre a marcação dele:
- A abertura agora tem forma de lente, e não de retângulo. O queixo desce inteiro, como uma mandíbula rígida. A beira do lábio de baixo segue um arco: abre por inteiro no meio e vai a zero nos cantos, então a comissura estica.
- Por dentro, o céu da boca tem forma de cúpula, a língua é abaulada (ponta e dorso), a garganta é mais funda e há um sulco atrás do lábio de baixo. Todos os perfis são redondos, com 18 colunas.
- O fundo da boca (K) fica na altura da linha. Antes, a costura do céu da boca cruzava o lábio de baixo e aparecia como pontinhos com a boca fechada.
- Cada face é posta de um lado da linha pelos vértices que não estão nela. Isso tirou um filete verde que esticava no canto esquerdo. Perto dos cantos, o que fica acima da linha não vai para a mandíbula.

Resultado: `estudo/boca/v9_marcacao_caio.blend` (10.692 triângulos), foto em `fotos/boca_anatomica.png`. O resultado já está na Central.

## Cabeça alinhada, base da cauda e mandíbula em cunha (14/12)

Pedidos do Caio (fotos da Central e desenho no IbisPaint):

- **Cabeça alinhada com o tronco (corrigido em 14/12).** O tronco do v9 é torcido: a frente da barriga está ~6 cm à esquerda das costas, então só deslocar a cabeça acertava a vista de frente e errava a de costas. A solução foi **girar** a cabeça 11,3° em volta do pescoço (`GIRO=-11.3`, sem deslocar). Medido nas vistas ortográficas da Central: olhos − eixo da barriga e dos pés = 0 px (antes +21); linha das cristas da cabeça − linha das cristas do corpo = −1 px (antes +32). Vale também para os ossos da cabeça (olhos, pálpebras, mandíbula, corretivos).
- **Base da cauda na linha das cristas.** A raiz da cauda nascia ~4 cm à direita da linha das costas (ajuste da reta das cristas em z 0,55–1,05, extrapolada até a altura da raiz). Ela vai 4 cm para o meio (`CAUDA_DX=-0.04`) e o deslocamento some ao longo dos 5 primeiros ossos; a ponta e o caracol não mudam.
- **Mandíbula em cunha.** Antes, a parte de baixo descia como uma placa reta. Agora a articulação fica 13 cm atrás dos cantos da boca, na altura da parte de baixo da cabeça. Por isso o queixo gira inteiro e a parte de baixo desce em rampa da ponta até a garganta, como no desenho. A boca abre até 45° (ação `Boca_Abrir`), e o limite do osso passou a −50°. Variáveis em `src/boca.py`: `PIVO_DY`, `PIVO_Z`, `BOCA_GRAUS`.

```
GIRO=-11.3 CAUDA_DX=-0.04 blender -b estudo/boca/v9_antes_da_boca.blend --python src/alinhar.py -- alinhado.blend estudo/boca/marcas_caio.json marcas.json
MARCAS=marcas.json blender -b alinhado.blend --python src/boca.py -- boca.blend ficha.json
blender -b boca.blend --python src/simplificar_cabeca.py -- s.blend
blender -b s.blend --python central/exportar_central.py -- central/kumo_v9.glb
```

Conferência: 10.696 triângulos (limite 10.742), no máximo 4 ossos por vértice, faces esticadas conferidas a 45° (ver ficha), pálpebras sem mudança (só acompanham a cabeça). Resultado: `estudo/boca/v9_cunha_alinhado.blend`; fotos `fotos/alinhamento_cabeca_cauda.png` e `fotos/mandibula_cunha.png`. A Central abre a boca do v9 até 50° (o v8 continua até 35°). O `kumo_v9.blend` oficial foi trocado em 14/12 (ver seção abaixo).

## Cauda no eixo do corpo e troca do oficial (14/12)

Segunda auditoria (`estudo/cauda_alinhamento/auditoria2/DIAGNOSTICO.md`): a cauda inteira estava num plano girado 62,8° em relação ao corpo, com a raiz 19,7 cm à esquerda do eixo (x = −0,09, rumo 0°). `src/alinhar_cauda.py` com `DELTA0=62.8` gira o plano da cauda como peça rígida (mesmo perfil, comprimento e espiral), põe a raiz no eixo e refaz só a emenda; ossos e Cauda_Esticar acompanham.
Depois: cabeça (`GIRO=-11.3`), boca com as marcas do Caio, simplificação. Aprovado pelo Caio; `kumo_v9.blend` substituído e `src/refazer.sh` atualizado com esses passos.
Conferência: raiz 0,0 cm do eixo, direção inicial −1°, plano da espiral 0°, 10.696 triângulos, no máximo 4 ossos por vértice. Central v28.
