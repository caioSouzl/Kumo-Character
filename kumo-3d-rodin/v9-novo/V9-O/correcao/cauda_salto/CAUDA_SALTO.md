# Cauda sem saltos (31/12)

**Aprovada em 31/12: entrou no oficial como e1e15, com a `Cauda_Irritada` e a `Cauda_Alegre` junto ([registro](incorporacao/REGISTRO_E1E15.md)).** O texto abaixo é o da cópia de três animações, que o Caio viu antes. Ele respondeu "Sim, pode corrigir a cauda numa cópia" à pergunta sobre `Cauda_Contracao`, `Cauda_Curva` e `Cauda_Extensao`.

Cópia: `experimental/kumo_v9_O_exp_e1e14_cauda_sem_salto.blend`, md5 `3e8e5e13a3aaed20ac4f9a54adf0ee7e`, feita a partir do e1e14 (não tem o braço reto).

## Causa
- **`Cauda_Contracao` e `Cauda_Extensao`:** a conta que mistura as poses levava o osso `tail_17` pelo caminho longo, quase uma volta inteira. O defeito está em `mix`, de `src/cauda_biblioteca.py`, que não escolhe o caminho curto.
- **`Cauda_Curva`:** entre as poses, a curva-guia ficava mais curta que a cauda. A sobra dobrava num osso só e o resto ficava reto.

## O que mudou
Só os valores das 312 curvas de giro dos 26 ossos da cauda nas três ações. Mesmos quadros e mesma duração.
- **Contração e Extensão:** a mesma conta de antes, agora pelo caminho curto. Refeita como era, ela dá o movimento de hoje com 0,0° de diferença em todos os ossos fora o `tail_17`.
- **Curva:** as poses principais (quadros 1, 16, 28, 40, 52 e 64) ficam, e cada osso vai de uma à outra sem parar no meio.
- **Pose "meia":** um osso da ponta dobrava 79°. Essa dobra foi espalhada pelos vizinhos. Por isso, os quadros 16 e 52 da Curva mudam um pouco na ponta.

## Medidas (antes → depois)
| | Contração | Curva | Extensão |
|---|---|---|---|
| Maior giro de um osso entre dois quadros | 163° → 32° | 137° → 6° | 91° → 13° |
| Maior dobra numa junta | 187° → 52° | 159° → 51° | 151° → 51° |
| Cauda entrando nela mesma | 193 → 49 cm² | 820 → 19 cm² | 288 → 18 cm² |
| Cauda entrando no corpo | 0 → 0 | 0 → 0 | 0 → 0 |
| Arestas com mais do dobro do tamanho | 15 → 15 | 24 → 15 | **24 → 28** |
| Ponto mais baixo da cauda | 20,1 cm, igual | 8,2 cm, igual | 14,4 cm, igual |

- A primeira e a última pose são iguais nas três (0,0°).
- Arquivo inteiro contra o e1e14: 21.763 itens, 312 mudaram, nenhum fora do autorizado.
- Congelados: 47 de 47.

## Mesmo defeito em outras duas
`Cauda_Irritada` e `Cauda_Alegre` nasceram da mesma conta: o `tail_17` fica torto a ação inteira (102° e 79° de dobra). **Não estão na cópia**, porque o pedido era sobre três. O vídeo mostra uma prévia de como ficariam (16° e 44°).

## Depois da aprovação
O Godot e a conferência completa passaram (registro acima). O script antigo `cauda_biblioteca.py` foi corrigido: não traz mais o defeito de volta.

## Arquivos
`cauda_antes_depois.mp4`, `quadros_1.jpg`, `quadros_2.jpg`, `medidas/`. Scripts em `src/cauda_salto/`.
