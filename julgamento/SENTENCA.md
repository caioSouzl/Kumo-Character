# Sentença do Codex

31/12/2026, sobre o commit `ad911fa`. É um conselho: quem decide é o Caio. Texto completo na [revisão do pull request 3](https://github.com/caioSouzl/Kumo-Character/pull/3#pullrequestreview-6568256615).

O Codex conferiu os 27 hashes antigos e os md5 do e1e6 ao e1e14: todos bateram. Ele abriu imagens, mas **não assistiu aos vídeos** nem rodou Blender, Godot ou navegador.

## Acusador

| # | Acusação | Conferência do Claude |
|---|---|---|
| 1 | O oficial acumula animações que não estão prontas (15 de 29 com alerta) | Procede |
| 2 | O conferidor aceita desvio de piscada sem avisar | Procede, mas a causa é outra (abaixo) |
| 3 | O braço novo de `Comemorar` e `Cair` entrou no oficial sem medir as trocas | Procede. Faltava no dossiê |
| 4 | A dupla construiu antes de fechar o desenho (P2 e mão de cinco dedos) | Procede |
| 5 | A documentação principal leva ao modelo antigo | Procede |

**A piscada:** o Codex atribuiu à tolerância de 1 quadro. Mas o conferidor compara com a ação `Piscar` do próprio arquivo, que já é 1/2/3, e não com o manual, que pede 2/1/3. As nove ações com 1/2/3 batem exatamente com essa referência. Quem passa pela tolerância é o `O_Agachar_2`, o único que segue o manual.

## Analítico

| Fase | Nota |
|---|---|
| Modelo por código | 6 |
| Rodin | 7 |
| Olhos v1 a v5 | 6 |
| v6 e P2 | 3 |
| Estúdio e v8 | 8 |
| v9 | 8 |
| Cauda | 7 |
| Separação Roblox e mídia social | 7 |
| Ombro e pescoço | 4 |
| Auditoria do corpo | 9 |
| Manual, aceno e pele | 8 |
| Joelho, virilha e agachar | 8 |
| Comemorar novo | 7, provisória |
| Mãos e braço | 6 |
| Cor e olhos | 8 |
| Cabeça e estilo | 7 |

Exagero, segundo ele: dizer que tudo é inútil, que a mão de cinco dedos foi feita sem autorização ou que não existe teste.

## Juiz

| Área | Sentença |
|---|---|
| Aparência | Aprovado |
| Esqueleto e pele | Aprovado com condições |
| Animação | **Reprovado** como biblioteca inteira pronta para uso; os clipes aprovados continuam valendo |
| Olhos e cabeça | Aprovado com condições |
| Estúdio | Aprovado com condições |
| Processo | Aprovado com condições |

**Nota geral: 6,5.** "Vocês estão administrando uma oficina de experiências melhor do que uma entrega final."

**Prioridades**
1. O Caio escolhe uma peça curta de mídia social e as ações que entram nela.
2. O Claude valida essa sequência inteira, com as trocas e o resultado final.
3. Atualizar a entrada do projeto e juntar as conferências numa execução só.

**Parar:** abrir outra frente visual antes de encerrar a anterior. O `Comemorar` novo continua sem resposta.

## O que foi feito depois (31/12)

O Caio decidiu corrigir os pontos do julgamento em vez de começar um vídeo.

| Ponto | Situação |
|---|---|
| Animações prontas misturadas com as que não estão | Separadas em cinco grupos ([lista](../kumo-3d-rodin/v9-novo/V9-O/ANIMACOES.md)). As com defeito ainda **não** foram corrigidas |
| Conferidor calado sobre a tolerância e a piscada | Agora avisa. A piscada em si não mudou |
| Trocas do `Comemorar` e do `Cair` | Medidas ([resultado](../kumo-3d-rodin/v9-novo/V9-O/correcao/trocas/TROCAS.md)) |
| Construir antes de fechar o desenho | Regra "Antes de construir" no `AGENTS.md` |
| Entrada do projeto no modelo antigo | Corrigida |
| Conferências espalhadas | Juntas em `src/conferir_tudo.py` |
| Cabeça não testada com andar e correr | Testada; falta ligar às animações |
| Estúdio mostra coisas que não são copiadas | O aviso está na aba do Blender |
| Recorte dos olhos visível na vertical | Não mexido |
| `Comemorar` novo, piscada, `KQ_` e destino do Kumo | Esperam o Caio |
