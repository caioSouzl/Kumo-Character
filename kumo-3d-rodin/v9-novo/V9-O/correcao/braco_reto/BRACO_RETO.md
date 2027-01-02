# Braço sem torção à toa, em quatro gestos

O Caio respondeu "sim, pode" à pergunta: posso tirar a torção à toa de `O_Apontar`, `O_Duvida`, `O_Mostrar` e `O_Pensando` numa cópia, mantendo as mesmas poses, e mandar um vídeo de antes e depois?

**Situação: em avaliação.** O oficial (e1e14) e o estúdio não mudaram.

- **Cópia:** `experimental/kumo_v9_O_exp_e1e14_braco_reto.blend`, md5 `9b68271609fbb9dbc8acb7a19d42195b`.
- **Vídeo:** `braco_reto.mp4`, nesta pasta. Em cima o Kumo, embaixo o braço com faixas pintadas. Se a cor da frente muda e depois volta, o braço torceu à toa.

![Hoje e novo](braco_reto.jpg)

## O que mudou

O braço passa pelos mesmos lugares: ombro, cotovelo e punho não saem do caminho antigo em nenhum quadro inteiro (0,0 mm). Entre um quadro e outro, o caminho difere até 10 mm, e nenhuma das duas versões é claramente mais lisa. Só mudou o giro dele em volta de si mesmo. Antes ia para um lado e voltava; agora vai direto de uma pose à outra, junto com o movimento.

| Gesto | Braço | O braço girava | Agora gira | Grossura do ombro no pior quadro (antes → agora) |
|---|---|---|---|---|
| `O_Pensando` | esquerdo | 195° | 12° | 76% → 95% |
| `O_Pensando` | direito | 80° | 32° | 84% → 84% |
| `O_Apontar` | esquerdo | 264° | 86° | 63% → 81% |
| `O_Apontar` | direito | 89° | 32° | 74% → 75% |
| `O_Mostrar` | esquerdo | 154° | 28° | 75% → 76% |
| `O_Mostrar` | direito | 196° | 94° | 80% → 89% |
| `O_Duvida` | esquerdo | 283° | 38° | 63% → 92% |
| `O_Duvida` | direito | 187° | 7° | 82% → 93% |

O giro é o do osso `upper_arm`. No `RIGIDEZ.md` os números são um pouco menores (189° em vez de 195°) porque lá a conta é feita na pele do ombro.

## Uma pose mudou

No fim do `O_Duvida`, o braço já estava de volta ao lado do corpo, mas ainda torcido: o esquerdo até 63° e o direito até 90° fora da posição do começo. Agora os dois terminam como começaram. As outras poses paradas são as mesmas (até 0,1° de diferença).

## Dois cuidados

- **`O_Apontar`:** o braço esquerdo só começa a girar no quadro 10, depois de passar pela barriga. Girando antes, ele entrava mais nela.
- **`O_Pensando`:** entre os quadros 6 e 12, o giro do braço direito cede um pouco, para o cotovelo não passar do limite dele.

## O que foi conferido

- **Nada mais mudou:** 503.776 itens comparados com o e1e14. Só mudaram as 64 curvas de giro dos braços nas quatro ações.
- **Braço dentro do corpo:** o pior quadro melhora em `O_Mostrar` (142 → 100 cm²), `O_Pensando` esquerdo (152 → 101) e `O_Apontar` (129 → 113). Piora em `O_Duvida` esquerdo (114 → 123) e `O_Pensando` direito (125 → 128).
- **Conferidor de animação:** nenhum alerta novo.
- **O que piora:** no `O_Mostrar`, a mão passa 44 mm da pose final e volta (eram 33).

## O que não foi feito

- As trocas com outras animações e o jogo (Godot) não foram medidos. Isso vem antes de entrar no oficial.
- O corpo ainda não participa do gesto: só o braço se mexe. Era o segundo passo da proposta e depende do Caio.

## O que o Codex disse da análise

Ele concorda em começar por aqui, antes de mexer em pesos ou ossos. Recomendou testar só o `O_Apontar` primeiro; a cópia já trazia os quatro, porque foi isso que o Caio autorizou. Achou um erro na conta do `desnecessaria.py`, já corrigido: muda `Comemorar` e `KQ_Trotar`, e não muda nenhuma conclusão. Pede para tratar a falta de participação do corpo como hipótese.

## Como refazer

Da pasta `v9-novo`:

1. `blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e14.blend --python src/braco_reto/aplicar.py -- <saida em experimental> <medidas.json>`
2. `src/braco_reto/medir.py`, `faixas.py` e `video.py`, com o uso no começo de cada um.

Números em `medidas/`.

## Perguntas para o Codex

O Claude tem o Blender e o Codex não. Então o Codex propõe os testes e o Claude roda, numa cópia, e traz fotos e números. Só entra no oficial o que o Caio aprovar.

1. **Conta (`reto.py`):** trocar o giro do braço e devolver a diferença no antebraço mantém mesmo cotovelo e punho no lugar? Há erro de eixo, sinal ou ordem?
2. **Ritmo:** o giro segue 60% o movimento do braço e 40% uma curva suave. Que valores você testaria, e por quê?
3. **Escrita (`aplicar.py`):** ele só muda as curvas de giro dos braços nas quatro ações, numa cópia nova?
4. **Imagem (`braco_reto.jpg`):** em algum quadro o braço novo ainda parece torcido ou mole?
5. **Próximo teste no Blender:** descreva um teste para o corpo participar do `O_Apontar`: quais ossos, quantos graus, em que quadros e o que medir. O Claude só o constrói depois do "sim" do Caio.

## O que o Codex respondeu (31/12, commit `bc54393`)

Ele não achou erro na conta nem na escrita, e não assistiu ao vídeo. O Claude rodou as três conferências pedidas:

- **Meios de quadro:** a diferença chega a 10 mm no punho (`medidas/meio_quadro.json`, script `meio_quadro.py`). Contra um caminho liso, as duas versões erram parecido.
- **Ritmo de 40, 60 ou 80%:** os 60% ficam. Com 40%, o pior contato com o corpo aumenta em `O_Mostrar` (100 → 112 cm²), `O_Pensando` esquerdo (101 → 117) e `O_Duvida` (123 → 126). Com 80%, o maior giro por quadro sobe em `O_Apontar` (16° → 20°) e o contato quase não muda (`medidas/ritmo.json`).
- **Dobra do `O_Mostrar`, quadros 12 a 16:** não é torção. O cotovelo direito dobra de 11° para 32° em um quadro só, do 13 para o 14. No oficial é igual; a cópia não mudou isso. Não foi corrigido.

**Teste proposto por ele, ainda não autorizado:** no `O_Apontar`, somar −2° em `spine` e −3° em `chest`, em volta do eixo vertical, no sentido do apontar. Começa no quadro 4, cresce até o 10, assenta até o 16 e fica até o 36. Quadril e pés não mudam.
