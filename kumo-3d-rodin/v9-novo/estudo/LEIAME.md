# Estudo das peças separadas

Cada peça Rodin é estudada sozinha: ganha ossos e movimento, e o que se aprende vai para uma ficha. Depois esse estudo é aplicado no **corpo inteiro**, usando a geometria dele mesmo. As peças nunca são coladas no corpo.

## Cauda (`cauda/`)
Para refazer: `blender -b --python cauda/estudo_cauda.py -- <enrolada.glb> <esticada.glb> ../perfil_cauda_enrolada.json ../perfil_cauda_esticada.json cauda`
Arquivos: `ficha_cauda.json`, `estudo_cauda.blend` (ação `Cauda_Esticar`, quadros 1 → 24) e `folha_cauda.png` (quadros 1, 12 e 24, mais a peça esticada real).

O que se aprendeu:
1. **26 ossos** com comprimentos em progressão geométrica: grossos na base, curtos na ponta. A ponta tem 15% do raio da base.
2. **Enrolada:** 1,42 volta. **Esticada:** a ponta continua enrolada (cerca de 1,3 volta); só a metade da base se endireita.
3. A curva esticada precisa ser **alinhada pela ponta**, não esticada pelo comprimento. Alinhada pelo comprimento, a cauda faz um "S" no meio. Alinhada pela ponta, a diferença para a peça real cai de 0,296 para 0,028.
4. **Movimento:** cada osso gira só no próprio eixo X, que é a normal do plano da espiral. O sentido +1 estica.
5. **Pesos:** cada vértice vai para o ponto mais próximo da linha central e fica entre 2 ossos vizinhos. O peso é alisado só entre vértices da mesma volta, para nunca misturar uma volta com outra. A perda de grossura ao esticar fica abaixo de 5%.

**Aplicação no corpo:** a cauda do corpo inteiro tem as voltas grudadas. O caminho da espiral desta peça (já encaixado na cauda do corpo, com 2,3 cm de diferença média) indica onde separar as voltas. Depois disso entram os mesmos ossos, pesos e movimento.
