# Estilos de vídeo (referências para replicar)

Referências de Reels que o Caio quer replicar de vez em quando, principalmente para o vídeo da logo do Kumo.
Antes de produzir, ler também `video.md` (zona segura, olhos e legenda).

---

## Estilo 1: Minimalista P&B com objetos 3D

Referência: reel @osantosslucas (`DhLUy5loRGN`), 96 s, 720×1280, 2.139 curtidas.
Tema do vídeo: como tirar a "cara de IA" das edições feitas com Claude.

**Visual**
- P&B puro, sem cor de acento. Fundo alterna entre preto com vinheta suave e branco com luz difusa.
- Uma única fonte sans bold e compacta, letras coladas. Peso e tamanho mudam dentro da mesma frase para destacar só a palavra que muda o sentido (ex.: "Lucrei **100 mil**").
- Objetos 3D prateados com brilho e sombra de contato no chão (Macintosh antigo com rosto, moeda R$, botão "Skill", caixa de som, disco de vinil).
- Interface falsa: cursor de mouse, campo digitando, botão, seletor de fonte.

**Ritmo**
- Uma ideia por cena, 2 a 4 s, um único elemento no centro, muito espaço vazio.
- Texto e objetos entram com desfoque e foco.
- Anima o caminho da ideia (quanto entrou, pra onde foi, quanto sobrou), nunca a palavra solta (moeda girando para "dinheiro").
- Efeito sonoro só em mudança importante. Pausa antes do resultado cria expectativa.

**Receita medida (rea-video, `referencias/osantosslucas/`)**
- 12 planos em 96,7 s (média de ~8 s; o mais curto tem 1,5 s, o mais longo 18 s). Cortes secos com transições de 0,1 a 1,2 s (wipe, zoom e slide, vários em máscara circular).
- 61 rótulos de texto e 11 linhas de legenda. A legenda fica no meio da tela, branca, com altura de linha ~5% do quadro (~64 px em 1280), entrada seca ou fade, e a palavra-chave muda de cor ao ser falada.
- 59 efeitos sonoros (~1 a cada 1,6 s): a maioria marca entrada de rótulo (9), legenda (5) ou corte (4). Ou seja, não é em toda palavra: é em mudança de elemento.
- Música ~112 BPM, fim cortado seco. Voz clonada do autor.
- Plano de refazer: ~6 planos 3D (render) + 1 projeto em código (Remotion ou HyperFrames).

**Não copiar**
- CTA de venda ("comenta EDIÇÃO" para vender a skill dele). Nosso CTA é só de interação.
- Música com direitos autorais. Usar áudio livre.

**Para o Kumo**
- Kumo no lugar do Macintosh: personagem fixo com expressões, reage a cada cena.
- Logo (espiral + "kumo") no lugar do botão "Skill": objeto 3D com sombra, aparece no fim.
- As 4 famílias de cor valem. A estrutura (uma ideia por cena, destaque tipográfico, pausa antes do resultado) funciona em qualquer cor.

---

## Estilo 2: Aula surreal com personagens e legenda de rótulo

Referência: reel do perfil "Lemon" (`DfnLpaPoNIf`), 39 s, 960×720 (horizontal), 60.905 curtidas, 7.629 comentários. Vídeo em inglês, gerado por IA (hashtag #seedance).
Tema do vídeo: lentes em milímetros para pedir close-up certo à IA.

**Formato**
- Diálogo entre dois personagens fixos num cenário único e estranho: campo aberto, céu rosa, planeta ao fundo, posto de gasolina. Cores suaves de filme.
  - Um é uma figura sentada numa poltrona azul, com máscara lisa (a "IA", que responde).
  - O outro é um urso de pelúcia de terno (quem pergunta).
- Pergunta curta no começo, resposta em uma frase, depois uma lista com os exemplos.

**Gramática visual**
- Cada exemplo ganha um rótulo fixo: tipo do plano no topo (WIDE, MEDIUM, PORTRAIT, CLOSE-UP), frase pequena embaixo à esquerda e o número grande laranja embaixo à direita (24 mm, 50 mm, 85 mm, 135 mm, 200 mm).
- O mesmo plano aparece mudando só o parâmetro, então o espectador vê a diferença sem explicação.
- Legenda em maiúsculas, fonte sans bold, em branco e laranja.
- Fecho em piada: o urso entende o contrário, as legendas viram "OOOW! NO." e depois "OHH! MORE MILLIMETERS".
- CTA "comenta LENS" para mandar uma cola (cheat sheet). Gancho de comentário, não é venda direta; para nós, cola gratuita serve.

**Por que funciona**
- Responde a uma dor concreta numa pergunta de 1 linha.
- Ensina com comparação lado a lado, não com texto.
- Personagens fixos criam identidade e permitem série.
- Termina com uma piada e um CTA de comentário.

**Para o Kumo**
- Kumo como o "urso" (quem pergunta) e um segundo personagem fixo como o "professor".
- Rótulo fixo por cena no estilo Biotech: tipo do plano em Fredoka, número grande na cor da família.
- Fórmula: pergunta curta, resposta em 1 frase, 4 a 5 exemplos com rótulo, piada final, CTA "comenta X".
- Para curiosidades e IA: "por que a IA erra X?", "1 palavra muda tudo", "o que cada parâmetro faz".

---

## Pendências

- Teste de 10 a 15 s do Estilo 1 com a logo do Kumo (precisa do arquivo da logo em SVG ou PNG; senão usa a espiral dos templates).
- Definir se o Estilo 2 usa vídeo gerado por IA ou animação própria (HTML/GSAP renderizado).
- Confirmar @ do TikTok e do YouTube.
