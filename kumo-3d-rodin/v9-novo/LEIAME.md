# Kumo v9 (modelo novo, Rodin a7ccd1c3)

Cópia experimental. Os arquivos oficiais do v8 não foram alterados.

Para refazer tudo do zero: `sh src/refazer.sh <pasta_tmp>`, rodado de dentro desta pasta.
Ordem: base → rig → pesos → cauda do próprio corpo (`src/cauda_corpo.py`).

## Feito
- Malha fechada (sem buracos), com 1,96 m de altura.
- Esqueleto do v8 (101 ossos) encaixado nas juntas medidas (`juntas.json`), com as 6 animações do v8.
- Cauda: é a cauda do próprio modelo de corpo inteiro, com a pintura original. Nada da peça separada foi colado; só o que se aprendeu no estudo (`estudo/LEIAME.md`):
  - 26 ossos ao longo da cauda, com tamanhos que diminuem até a ponta;
  - cada vértice preso ao trecho certo da espiral, com no máximo 2 ossos vizinhos;
  - a ponta (últimos 24%) refeita em anéis, para dobrar sem amassar;
  - ação `Cauda_Esticar`: quadro 1 enrolada, 24 esticada, 36 reta;
  - ao esticar, a raiz sobe 14° para a cauda não passar do chão.
- A raiz da cauda e a pele das costas em volta seguem o quadril.
- No máximo 4 ossos por vértice.
- Total: 9.756 triângulos, abaixo do limite de 10.742 do Roblox.
- Fotos das três poses: `fotos/cauda_corpo_poses.png`.

## Falta
- Um vinco leve na emenda da ponta, na pose reta.
- Ajustar as animações do v8 à cauda nova.
- Pesos dos ossos corretivos.
- Ossos do rosto, boca e pálpebras a partir dos moldes.
- Conferir IK e limites.
- Mãos (ver PENDENTES.md).
