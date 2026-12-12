# Kumo v9 (modelo novo, Rodin a7ccd1c3)

Cópia experimental. Os arquivos oficiais do v8 não foram alterados.

Para refazer tudo do zero: `sh src/refazer.sh <pasta_tmp>`, rodado de dentro desta pasta.
Ordem: base → rig → pesos → cauda nova → pintura da cauda.

## Feito
- Malha fechada (sem buracos), com 1,96 m de altura.
- Esqueleto do v8 (101 ossos) encaixado nas juntas medidas (`juntas.json`), com as 6 animações do v8.
- Cauda nova: tubo feito a partir da peça "cauda enrolada" do Rodin, com 26 ossos. A curva esticada fica guardada em cada osso (`curva_esticada`).
- Pedaço solto da cauda antiga apagado.
- A cauda fica na mesma posição do modelo de corpo inteiro: `src/encaixe_cauda.py` encaixa o tubo na cauda original, com 2,3 cm de distância média (`encaixe_cauda.json`).
- A raiz da cauda e a pele das costas em volta seguem o quadril, sem abrir aba nas poses. A área tampada agora é alisada de verdade.
- No máximo 4 ossos por vértice.
- A cauda nova usa a pintura da cauda original (`src/cauda_textura.py`): cor, brilho e relevo gravados da cauda do corpo inteiro, com o mesmo material do corpo. A área tampada nas costas usa a pintura da pele vizinha.
- Total: 10.154 triângulos, abaixo do limite de 10.742 do Roblox.

## Falta
- Esticar a cauda sem passar do chão.
- Pesos dos ossos corretivos.
- Ossos do rosto, boca e pálpebras a partir dos moldes.
- Conferir IK e limites.
- Mãos (ver PENDENTES.md).
