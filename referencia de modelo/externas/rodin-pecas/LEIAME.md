# Peças Rodin (moldes)

Entradas recortadas da cartilha do Caio (`entrada.png` em cada pasta). Gen-2.5-Medium, Quad, qualidade 5000, GLB, 1 imagem cada. Custo total 2 créditos (22,5 → 20,5).

| Peça | ID | Vértices | Triângulos | Não-manifold |
|---|---|---|---|---|
| mao_aberta | e4825004-45a6-44d2-89db-fd37068aff43 | 5193 | 9368 | 996 |
| mao_fechada | e391b937-6833-45ac-9752-725fcf3a96be | 4732 | 8966 | 492 |
| boca_aberta | a6a830a5-3e0c-4d21-94a9-92fbb40a2c5b | 5282 | 9490 | 1052 |
| olho_fechado | c583310a-7e5d-4dab-800f-6cdabb4138b5 | 5006 | 9128 | 870 |

- `folha.png`: entrada x render (frente, 3/4, lado).
- `clay_cabecas.png`: sem textura. Boca aberta tem cavidade real (rasa); olho fechado tem pálpebra esculpida.
- Uso: mãos podem ser encaixadas no Kumo a7ccd1c3 (reduzidas). Cabeças são moldes para shape keys de boca e pálpebra, não peças coladas.

## mao_aberta_4dedos
- ID 1918de2e-e190-4839-a29a-9e8cadd3b85d, 0,5 crédito (20,5 → 20). 5318 vértices, 9468 triângulos, 1146 não-manifold.
- Entrada: mão aberta da cartilha sem o dedinho, palma refeita em curva.
- Polegar + 3 dedos, igual à mão fechada. Defeitos: farpa fina na lateral (vem da linha da entrada) e leve volume onde era o dedinho; limpar no Blender.

## Caudas
| Peça | ID | Vértices | Triângulos | Não-manifold |
|---|---|---|---|---|
| cauda_esticada | 1663ff59-a8bc-4574-b106-c87f847fbaba | 5076 | 9370 | 770 |
| cauda_enrolada | da4ac27e-b085-41e3-b7c2-d0fdc335eec2 | 5349 | 9762 | 920 |

1 crédito (20 → 19). Fiéis à cartilha; base fechada por uma tampa plana. Uso: alvo de forma para a cadeia de ossos da cauda do Kumo a7ccd1c3 (enrolada ↔ esticada). `folha_caudas.png`.
