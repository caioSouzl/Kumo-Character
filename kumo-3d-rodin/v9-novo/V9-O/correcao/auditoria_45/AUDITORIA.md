# Auditoria das 45 animações (31/12)

Conferência, no Blender, da análise externa do vídeo que o Caio enviou. **Só leitura: nenhum modelo foi alterado.** O teste do joelho foi feito numa cópia temporária, que não está no repositório.

Arquivo medido: e1e14. `medidas.json` usa a cópia do braço reto, que só difere em `O_Apontar`, `O_Duvida`, `O_Mostrar` e `O_Pensando`. `Comemorar_2` não entrou nas medidas.

## O que se confirmou
| Ponto da análise | Resultado | Causa ou medida |
|---|---|---|
| Ponta no calcanhar (`KQ_Levantar`, `KQ_Sentado`, `KQ_Sentar`) | **Procede** | O joelho dobra para trás, e o tornozelo vai a 105–114°. Não é peso errado |
| Mão na barriga (`KQ_Trotar`) | **Procede, e é maior** | Em 8 das 12 KQ entram de 700 a 1.930 cm² de pele. Nas outras animações, o pior é `Correr`, com 371 |
| Língua não sai | **Procede** | O movimento existe (o osso vai a 2,4 m), mas **o V9-O não tem malha de língua**. Ela existe no `v6-dev/boca` |
| Punhos dobrados demais | **Em parte** | O punho vai a no máximo 37° nesses gestos. O que perde forma é perto do cotovelo do `O_Pensando` (dobra de 93°) |
| Corrida fraca | **Em parte** | `O_Correr` já inclina 12° e fica 6 de 17 quadros no ar. A impressão de pouca força é visual |
| Pulo sem peso | **Procede** | O quadril desce 11 cm antes do salto, contra 27 no `O_Agachar_2`. No pouso, o ponto mais baixo é no próprio quadro em que o pé encosta: não há amortecimento |
| Reinício brusco | **Não procede** | O vídeo repete duas vezes as ações curtas. Veio da montagem |
| Olhar não acompanha | **Procede** | Os olhos do vídeo são os novos, mas giram no máximo 9° nas `O_` e 0° nas sem prefixo |
| Piscada com cara de bravo | **Procede em 1 quadro** | A borda da pálpebra fecha inclinada para o nariz. As duas piscadas seguidas vieram da repetição |
| Cauda angulosa | **Procede, com causa** | Um osso salta de um quadro para o outro (abaixo) |

## Joelho para trás
Mais de 20° para o lado errado em 8 ações: `KQ_Andar`, `KQ_Dancar`, `KQ_Levantar`, `KQ_No_Ar`, `KQ_Pousar`, `KQ_Sentado`, `KQ_Sentar` e `KQ_Trotar`. São as mesmas do [estudo de 22/12](../pernas/etapa1/RELATORIO.md), que não chegou ao oficial porque a virilha e a cauda pioravam.

Repeti aquela correção sobre o modelo atual (`joelho_teste.jpg`):

| Ação | Tornozelo E | Arestas esticadas no pé | na perna | no tronco | na cauda |
|---|---|---|---|---|---|
| `KQ_Levantar` | 105° → 28° | 53 → 15 | 50 → 29 | **68 → 98** | **0 → 14** |
| `KQ_Sentado` | 105° → 21° | 52 → 13 | 27 → 6 | **16 → 31** | **0 → 9** |
| `KQ_Sentar` | 114° → 38° | 73 → 13 | 57 → 13 | **26 → 68** | **0 → 14** |
| `KQ_Pousar` | 155° → 77° | 126 → 26 | 129 → 30 | **82 → 112** | **0 → 14** |

(Arestas que crescem mais de 25 mm, no pior quadro.) A ponta some nas três. O tronco e a cauda ainda pioram, e a mão continua entrando na barriga. Por isso, só o joelho não aprova essas animações.

## Cauda
| Ação | Osso | Salto entre dois quadros |
|---|---|---|
| `Cauda_Contracao` | `tail_17` | 163° (quadros 2 e 3) |
| `Cauda_Curva` | vários, de `tail_12` a `tail_23` | até 137° (quadro 8) |
| `Cauda_Extensao` | `tail_17` | 91° (quadro 9) |

`Cauda_Irritada` não salta, mas dobra 102° numa junta só. `Cauda_Medo` não tem salto nem dobra fora do comum. O defeito está nas chaves de giro, não nos pesos.

## Não feito
- Comparação entre o Blender e o Godot.
- Se os pés escorregam na corrida.
- Dedos entrando nas pernas, em separado: a medida junta mão e antebraço.

## Arquivos
`medidas.json` e `ossos.json` (quadro a quadro), `medidas_joelho_teste.json`, `joelho_teste.jpg`, `cauda_piscada_bracos.jpg`. Scripts em `src/auditoria_45/`.
