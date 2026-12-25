# Boca: expressões, fala e rig (5 vídeos do TikTok, 10/12)

**Fonte:** 5 vídeos que o Caio mandou em 10/12 (estudados pela fala e por quadros):
- @tutominuto, "Animando expresiones en Blender";
- @mechanical_monkey, mouth zip;
- @dfrog.art, boca 2D por shader;
- @krysidian, SMIRK, Grease Pencil;
- @shakiiart, shape keys para lip sync.

## 1. Expressões por shape keys (@tutominuto, @shakiiart)
- **Criar:** Object Data → Shape Keys. O `+` duas vezes: a primeira é a **Basis** (forma base, não se mexe nela), a segunda é a expressão.
- **Mexer na boca sem puxar o resto:**
  - Edição Proporcional (`O`) com **Connected Only** ligado;
  - sem isso, abrir a boca puxa o lábio de cima junto com o de baixo, que estão perto mas não ligados;
  - liga e desliga a simetria (X) conforme a expressão.
- **O jogo de chaves do vídeo:**
  - **fala:** lábios M, A, O, E, D;
  - **boca:** sorriso, brava, triste;
  - **olhos:** piscar, bravo, triste, confuso, surpresa.
- **Animar:**
  - `I` sobre o valor grava a chave (fica amarelo);
  - grave chave em **todas** as shape keys usadas na cena, até nas que estão em 0, senão uma vaza para a outra;
  - **ordem:** primeiro a boca (fala), depois as expressões do rosto, por último as piscadas.

## 2. Mouth zip, a boca que fecha pelos cantos (@mechanical_monkey)
- **O que é:** técnica de rig vinda do Maya. Os lábios "fecham como zíper" dos cantos para o centro.
- **Montagem:**
  - uma fileira de ossos ao longo do lábio de cima e outra no de baixo;
  - cada par tem uma restrição que o puxa para o meio dos dois;
  - uma propriedade `Mouth_zip` (0 a 1) liga as restrições em sequência, por drivers, dos cantos para o centro.
- **Uso:** dá a boca falando de canto, o "hm" e a boca torta, mais vivas que uma shape key única.

## 3. Boca 2D desenhada por shader (@dfrog.art)
- A boca não é modelada: é **desenhada pelo material**, em cima do rosto.
- Ossos (controles) mexem no formato: abrir, cantos, sorriso, dentes e língua.
- Bom para estilo cartoon chapado e fácil de ajustar. **Limites:** não exporta igual para o Godot e não tem volume de perfil.

## 4. SMIRK, cortar o rosto com Grease Pencil (@krysidian)
- Ferramenta gratuita de Geometry Nodes, Blender 4.4+.
- **Como funciona:**
  - uma camada de Grease Pencil desenhada no rosto vira **máscara de corte** (transparência do material);
  - o complemento gera uma malha simples em volta, para o interior da boca;
  - dá para animar quadro a quadro, como desenho, ou usar uma malha de boca normal.
- **Limite:** depende de transparência e Geometry Nodes, que não vão para o jogo como estão.

## No Kumo
- **Estado em 10/12:**
  - a boca abre pela mandíbula (osso `jaw`) e tem a costura dos lábios presa ao osso `labio_costura`;
  - a borda da boca vem do corte do Rodin, serrilhada, com faces esticadas ao abrir;
  - fechada, aparece uma linha vermelha cheia de pontas.
- **Para expressões e fala:** o caminho que vai igual para o jogo e a Central é o de **shape keys** (seção 1). Shape keys viram morph targets no GLB e no Godot.
  - **Antes:** precisa de **anéis de faces em volta dos lábios**. Sem eles, sorriso e "O" deformam o rosto inteiro.
  - **Mouth zip:** vem depois, com ossos.
- **Boca 2D (seções 3 e 4):** alternativa se o Caio quiser a boca desenhada em vez de modelada. Serve para posts e vídeos; no jogo seria outro trabalho.
