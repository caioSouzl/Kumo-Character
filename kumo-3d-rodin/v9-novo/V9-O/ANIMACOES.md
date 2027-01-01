# Animações do Kumo oficial (e1e16)

31/12. São 44: as 29 de corpo estão abaixo, e as outras 15 são de cauda, boca, língua, piscada e pose fixa. Nada foi apagado. O estúdio mostra os mesmos grupos, na aba Animação.

**"Sem defeito medido" não quer dizer aprovada.** Quem aprova é o Caio.

## Aprovadas pelo Caio

| Animação | Observação | Alertas do conferidor | Braço dentro do corpo, pior quadro |
|---|---|---|---|
| `O_Acenar` | aprovada em 24/12 | nenhum | 0 cm² |
| `O_Agachar_2` | aprovada em 28/12 | nenhum | 32 cm² |

## Sem defeito nas medidas, à espera da sua aprovação

| Animação | Observação | Alertas do conferidor | Braço dentro do corpo, pior quadro |
|---|---|---|---|
| `Parado` | — | nenhum | 0 cm² |
| `Acenar` | — | nenhum | 0 cm² |
| `Apontar` | — | nenhum | 27 cm² |
| `O_Andar` | — | nenhum | 36 cm² |
| `O_Correr` | — | nenhum | 32 cm² |
| `Comemorar` | braço esquerdo aprovado em 29/12; há uma versão nova em avaliação | nenhum | 0 cm² |

## Com ressalva: o braço esquerdo entra um pouco na lateral do corpo

| Animação | Observação | Alertas do conferidor | Braço dentro do corpo, pior quadro |
|---|---|---|---|
| `O_Agachar` | trocada pela O_Agachar_2 | nenhum | 154 cm² |
| `O_Apontar` | — | nenhum | 129 cm² |
| `O_Duvida` | — | nenhum | 114 cm² |
| `O_Mostrar` | — | nenhum | 142 cm² |
| `Pular` | a que mais aparece | nenhum | 270 cm² |

## Com defeito

| Animação | Observação | Alertas do conferidor | Braço dentro do corpo, pior quadro |
|---|---|---|---|
| `Cair` | braço esquerdo aprovado em 29/12; os dois braços se movem em espelho e o caminho da mão tem uma quina | braço acima de 120°, arco quebrado, braços em espelho | 0 cm² |
| `Caminhar` | o Kumo flutua em parte do passo; use O_Andar | andar com quadros no ar | 166 cm² |
| `Correr` | a mão entra no corpo e o ciclo não emenda; use O_Correr | mão entra no tronco, loop não emenda | 390 cm² |
| `O_Pensando` | a mão entra na cabeça | mão entra na cabeça, mão some na silhueta de frente | 152 cm² |

## KQ: para refazer (o joelho dobra para o lado errado)

| Animação | Observação | Alertas do conferidor | Braço dentro do corpo, pior quadro |
|---|---|---|---|
| `KQ_Andar` | — | loop não emenda, andar com quadros no ar | 221 cm² |
| `KQ_Conversar` | — | mão entra no tronco | 1950 cm² |
| `KQ_Dancar` | — | mão entra no tronco, loop não emenda, arco quebrado | 278 cm² |
| `KQ_Levantar` | — | mão entra no tronco, mão some na silhueta de frente, arco quebrado, braços em espelho | 1853 cm² |
| `KQ_Levar_Golpe` | — | nenhum | 164 cm² |
| `KQ_Mexer` | — | mão entra no tronco, mão some na silhueta de frente | 1373 cm² |
| `KQ_No_Ar` | — | mão entra no tronco, mão some na silhueta de frente | 1910 cm² |
| `KQ_Parado` | — | loop não emenda | 95 cm² |
| `KQ_Pousar` | — | mão entra no tronco, mão some na silhueta de frente | 1950 cm² |
| `KQ_Sentado` | — | mão entra no tronco | 792 cm² |
| `KQ_Sentar` | — | mão entra no tronco, pé escorrega | 1612 cm² |
| `KQ_Trotar` | — | mão entra no tronco, loop não emenda | 1867 cm² |

## Como os grupos são definidos

- **Com defeito:** o conferidor dá algum alerta.
- **Com ressalva:** nenhum alerta, mas mais de 100 cm² do antebraço ou da mão entram no corpo. O corte é escolha nossa, tirado das [fotos](correcao/trocas/TROCAS.md).
- **Piscada:** nove das dez animações que piscam fecham em 1 quadro e ficam 2 fechadas (1/2/3). O manual pede 2/1/3. Isso não muda o grupo, mas o conferidor agora avisa.

A lista que o computador lê é `animacoes.json`. O comando `python3 src/conferir_tudo.py <pasta de trabalho>`, de dentro de `kumo-3d-rodin/v9-novo`, falha se um grupo não bater com as medidas.
