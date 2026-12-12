# Estudo das peças separadas

Cada peça Rodin é estudada sozinha: ganha ossos e movimento, e o que se aprende vai para uma ficha. Depois esse estudo é aplicado no **corpo inteiro**, usando a geometria dele mesmo. As peças nunca são coladas no corpo.

## Cauda (`cauda/`)
Para refazer: `blender -b --python cauda/estudo_cauda.py -- <enrolada.glb> <esticada.glb> ../perfil_cauda_enrolada.json ../perfil_cauda_esticada.json cauda`
Arquivos: `ficha_cauda.json`, `estudo_cauda.blend` (ação `Cauda_Esticar`: quadro 1 enrolada, 24 como a peça esticada, 36 toda reta) e `folha_cauda.png` (quadros 1, 24 e 36).

O que se aprendeu:
1. **26 ossos** com comprimentos em progressão geométrica: grossos na base, curtos na ponta. A ponta tem 15% do raio da base.
2. **Enrolada:** 1,42 volta. **Esticada:** a ponta continua enrolada (cerca de 1,3 volta); só a metade da base se endireita.
3. A curva esticada precisa ser **alinhada pela ponta**, não esticada pelo comprimento. Alinhada pelo comprimento, a cauda faz um "S" no meio. Alinhada pela ponta, a diferença para a peça real cai de 0,296 para 0,028.
4. **Movimento:** cada osso gira só no próprio eixo X, que é a normal do plano da espiral. O sentido +1 estica.
5. **Pesos:** cada vértice vai para o ponto mais próximo da linha central e fica entre 2 ossos vizinhos. O peso é alisado só entre vértices da mesma volta, para nunca misturar uma volta com outra. A perda de grossura ao esticar fica abaixo de 5%.

6. **Toda reta:** o ângulo de cada osso tem que vir da direção real entre um osso e o próximo, não da curva suavizada. Para ficar reta de verdade, cada osso se alinha com o anterior também fora do plano. Com isso, todos os ângulos ficam em 0°.
7. **Ponta em anéis (só a ponta):** no miolo da espiral a malha do Rodin é amassada, e reta ela ficava ondulada e lascada. Os últimos 24% (a partir de 76% do comprimento) foram refeitos em anéis em volta da linha central, com a grossura medida. O primeiro anel é a própria borda do corte, arredondada. A emenda é alisada, e a pintura vem dos pontos antigos mais próximos. O resto da malha fica como veio. Reta, a ponta fica lisa.
   - Os pontos novos já nascem sabendo onde estão na linha. Recalcular essa posição liga pontos à volta errada.

**Aplicação no corpo:** a cauda do corpo inteiro tem as voltas grudadas. O caminho da espiral desta peça (já encaixado na cauda do corpo, com 2,3 cm de diferença média) indica onde separar as voltas. Depois disso a ponta é refeita em anéis do mesmo jeito, e entram os mesmos ossos, pesos e movimento.
