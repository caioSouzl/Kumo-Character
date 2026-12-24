# Revisão do Codex: o que foi corrigido

24/12. O Codex revisou os scripts, as medidas e o relatório do piloto. O Claude conferiu cada ponto e corrigiu com o ok do Caio. **O modelo, as poses e as animações não mudaram.** A aprovação visual do aceno continua com o Caio.

## Ponto por ponto

| Ponto do Codex | Procede? | O que foi feito |
|---|---|---|
| Palma: sinal negativo e comentário contrário ao código | Sim | O vetor apontava para as costas da mão. Agora aponta para a palma, com um segundo método para conferir. Os valores são apresentados como estimativas |
| "60% na frente do rosto" era só o complemento da legibilidade | Sim | Agora é medido direto: mais da metade da mão na frente da cabeça em 59,8% do tempo. O perfil passou a ser medido dos dois lados |
| Olho "100% tapado" quando ele nem aparece | Sim | Com menos de 50 pixels de olho visíveis, o valor é "não se aplica" (`null`). O relatório não usava esse número |
| Tranco medido na gravação inteira | Sim | Só conta a troca (0 a 0,25 s). O valor fora dela é guardado à parte. O avanço máximo da mão tinha o mesmo defeito e também foi corrigido |
| `aplicar.py` aceita outros ossos e qualquer saída | Sim | Ganhou travas (abaixo) |
| Primeira amostra descartada em `medir_piloto.py` | Não é erro | É a pose de repouso: diferença de 0 mm para o repouso do modelo |
| Ritmo idêntico | Comprovado depois | A mão vira de lado nas mesmas seis amostras (8, 24, 40, 56, 72 e 88, a 48 por segundo) na G25, na corrigida e no piloto |
| Mão relaxada no Parado | Texto trocado | O que está provado é que o Parado é idêntico ao da corrigida |
| "Subir mais encosta na cabeça" | Sim | O texto agora fala só das duas poses testadas |

## Antes e depois

Comparação de `medidas/quatro_criterios_antes_da_revisao.json` com `medidas/quatro_criterios.json`:

| Valores antigos | Quantos |
|---|---|
| Iguais | 608 |
| Olho tapado: de 0% ou 100% para "não se aplica" | 16 |
| Palma: trocados pelos dois métodos, com o sinal certo | 8 |
| **Total** | **632** |

Interpenetração, folga, silhueta, altura, vaivém e tranco não mudaram. Há 108 valores novos. As imagens anteriores estão no commit `ed27b48`.

## Travas do `aplicar.py`

Ele para sem gravar nada se:

- a pose citar um osso fora de `upper_arm.R`, `forearm.R` e `hand.R`;
- o arquivo de saída ou o registro já existir, inclusive a própria base ou um atalho para ela;
- alguma curva fora das 12 autorizadas mudar, entre as 10.337 de todas as ações.

Depois de gravar, ele confere se a base continua com o mesmo md5.

`testar_travas.py` testou sete casos em cópias temporárias: um uso normal e seis que precisam parar. Todos passaram (`medidas/travas.json`). O uso normal gerou um arquivo igual por dentro ao piloto entregue: 20.736 itens comparados.

## Arquivos congelados

Conferidos depois das correções:

| Arquivo | md5 |
|---|---|
| Oficial, `kumo_v9_O_corrigido_e1e6.blend` | `9ab48cd424d56030b1ed147b5b597e55` |
| G25, `kumo_v9_O_exp_juncoes_ABCD_Cr20_G25.blend` | `ef2085e72428a078dbb2b30ddf81e57c` |
| Corrigida, `kumo_v9_O_exp_G25_giro_bracos.blend` | `7573fc1ad2a70e8732a5248de3321d0f` |
| Piloto, `kumo_v9_O_exp_G25_giro_acenar.blend` | `ee94259f8f93cb996a008bc9ee1b3e11` |

`sha256sum -c kumo-3d-rodin/auditoria/hashes-antes.sha256`, na raiz: 27 OK.

## Limite

As medidas partem de gravações do Godot que não estão no repositório. Dá para revisar as contas e os resultados, mas não refazer as medidas só com o que está aqui.
