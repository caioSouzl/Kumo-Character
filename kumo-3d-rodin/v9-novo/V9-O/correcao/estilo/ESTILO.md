# Contorno de desenho e troca de cor no v9 (no estúdio; aprovado em 30/12)

Pedido do Caio em 30/12: "Contorno estilo desenho como na V9. Chromatic Shift do V9". O v9 nunca teve contorno: usei como modelo o do v8. A troca de cor é o **Chromatic Shift** feito para o v8 (branch `ccr-867b61b8-yk8y8d`, pasta `kumo-chromatic-shift`).

No Blender está só na cópia `../experimental/kumo_v9_O_exp_e1e14_estilo.blend`; o oficial não mudou. No estúdio está como botões que começam desligados.

![contorno](contorno.png)
![troca](troca.png)

Vídeo da onda: `troca.mp4`.

## Contorno
- Casca invertida (modificador "Contorno"), marrom `#5B3A2E`, 7 mm num Kumo de 1,96 m. Quase zero dentro do olho.

## Troca de cor
- A cor nova sai da testa e desce pela pele até a cauda. Paletas: cibernético, vulcânico, fantasma e cristal.
- Como no v8 (decisões de 27/11): a barriga fica creme, a pupila e o reflexo ficam.
- Diferente do v8: o dourado do olho fica; só o anel da íris troca. No v9 o dourado é o olho inteiro, e trocado junto o olho sumia.
- Para animar: `cs_progress` (0 a 1), `cs_activation` e `cs_afterglow` no objeto `Kumo`.

## Conferido
- Malha, pesos, formas de correção, ossos e as 44 animações iguais aos do e1e14.

## No estúdio
- Aba Pose, "Visual": "Contorno de desenho" e as cores. Escolher uma cor dispara a onda (2,5 s); "Verde" volta.
- São camadas por cima do modelo, com os dados de `exportar_estilo.py` (`estilo_v9.json`). Desligado, a imagem é idêntica à de antes, ponto a ponto.
- A cor não vale no modo "Sólido" nem no "Aramado".

## Ainda não
- Não está no Godot.
- Visto só parado, de três quartos; não visto em movimento.
- O vídeo não tem o acabamento pintado do v8 (brilho em volta, papel).

Refazer: `v9-novo/src/estilo/estilo_v9.py` (`montar`, `fotos`).
